#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Report the latest completed sweep for each board without changing defaults."""
import csv
import json
import math
import os
import re
import subprocess
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

SELECTIONS = {
    'Recommended CI/default': 'recommended',
    'Highest timing margin': 'highest_margin',
    'Fastest timing PASS': 'fastest_pass',
}


def gh(*args):
    return subprocess.run(['gh', *args], check=True, capture_output=True,
                          text=True, timeout=25).stdout


def api(endpoint, *args):
    return json.loads(gh('api', '--method', 'GET', endpoint, *args))


def matching_runs(runs, board, repo_id, branch):
    # Match the exact board token, not a substring of the optional breadcrumb.
    # Anchor the match at the end: the optional breadcrumb can contain a board
    # name, but only the actual target precedes the part, clock and seed range.
    # Older titles may omit the part or clock. LFE5 covers ECP5/5G variants.
    # GitHub returns literal newlines from folded run-name expressions. Normalize
    # whitespace in titles only, leaving the exact target and suffix checks intact.
    candidates = [run for run in runs
                  if str((run.get('head_repository') or {}).get('id')) == repo_id
                  and run.get('head_branch') == branch
                  and run.get('status') == 'completed'
                  and re.search(r' - ' + re.escape(board) +
                                r'(?: - (?:LFE5[\w-]+|GateMate))?(?: - \d+ MHz)? - seeds \d+-\d+$',
                                ' '.join((run.get('display_title') or '').split()))]
    return sorted(candidates, key=lambda r: (r['created_at'], int(r['id'])), reverse=True)


def latest_run(runs, board, repo_id, branch):
    return next(iter(matching_runs(runs, board, repo_id, branch)), None)


def history_row(path, board, run, branch):
    # A rolled-forward artifact includes older attempts and runs. Never attribute
    # one of those rows to the latest run or silently use a different branch.
    with path.open(newline='', encoding='utf-8') as source:
        return next((row for row in csv.DictReader(source)
                     if row.get('board') == board
                     and row.get('run_id') == str(run['id'])
                     and row.get('run_attempt') == str(run['run_attempt'])
                     and row.get('ref') == f'refs/heads/{branch}'), {})


def legacy_selections(log):
    # Older compact histories did not store seed IDs. The final summary job
    # prints the same selection table to its log; only parse its data rows.
    result = {}
    for label, prefix in SELECTIONS.items():
        # Job logs prepend timestamps; match the table cells, not line starts.
        # Capture only a seed number or "none", then the four remaining cells.
        match = re.search(r'\| ' + re.escape(label) + r' \| (\d+|none) \| ([^|\r\n]*) \| ([^|\r\n]*) \| ([^|\r\n]*) \| ([^|\r\n]*) \|', log)
        if match:
            result[prefix + '_seed'] = match[1]
            result[prefix + '_margin_display'] = match[4].strip()
            result[prefix + '_route_display'] = match[5].strip()
    for label, key in [('Seeds expected', 'seeds'), ('Timing-passing seeds', 'pass_count'),
                       ('Routes completed', 'completed'), ('Timed-out seeds', 'timeout_count'),
                       ('Route/tool failures', 'tool_error_count'), ('Missing seed results', 'missing_count')]:
        match = re.search(r'- ' + re.escape(label) + r': (\d+)\b', log)
        if match:
            result[key] = match[1]
    return result


def legacy_log(repo, board, run):
    endpoint = f'repos/{repo}/actions/runs/{run["id"]}/attempts/{run["run_attempt"]}/jobs'
    # The summary job may follow hundreds of matrix jobs. Use the attempt-
    # specific endpoint and every page to avoid mixing rerun results.
    pages = api(endpoint, '--paginate', '--slurp', '-f', 'per_page=100')
    for page in pages:
        for job in page['jobs']:
            if job['name'] == f'Summarize {board} sweep':
                return legacy_selections(gh('api', f'repos/{repo}/actions/jobs/{job["id"]}/logs'))
    return {}


def warning(message, error=None):
    # GitHub workflow commands require escaping percent and newline characters.
    if error is not None:
        detail = getattr(error, 'stderr', None) or str(error)
        message += ': ' + str(detail).strip()
    print('::warning::' + message.replace('%', '%25').replace('\r', '%0D').replace('\n', '%0A'))


def get_result(repo, branch, board, run):
    row = {}
    source = 'Unavailable'
    if not run:
        return row, source
    try:
        with tempfile.TemporaryDirectory() as directory:
            gh('run', 'download', str(run['id']), '--repo', repo,
               '--name', f'toolchain-history-{board}', '--dir', directory)
            row = history_row(Path(directory) / 'toolchain-history.csv', board, run, branch)
            if row:
                source = 'Compact history'
            else:
                warning(f'Compact history has no matching row for {board}, run {run["id"]}.')
    except (OSError, subprocess.SubprocessError, ValueError, csv.Error) as error:
        warning(f'Compact history unavailable for {board}, run {run["id"]}; trying summary log', error)
    if not all(row.get(prefix + '_seed') for prefix in SELECTIONS.values()):
        try:
            recovered = legacy_log(repo, board, run)
            if recovered:
                # Prefer the structured history when both sources report a
                # field. Older CSV schemas contain empty seed-selection cells.
                for key, value in recovered.items():
                    if not row.get(key):
                        row[key] = value
                source = 'History + summary log' if source == 'Compact history' else 'Summary log'
            else:
                warning(f'No seed selections recovered from summary log for {board}, run {run["id"]}.')
        except (OSError, subprocess.SubprocessError, ValueError, KeyError) as error:
            warning(f'Summary log unavailable for {board}, run {run["id"]}', error)
    return row, source


def latest_result(repo, branch, board, candidates):
    # Bound recovery work per board so expired artifacts cannot indefinitely
    # delay the dispatcher. Retain the newest partial result if no complete
    # set of seed selections is available. Never merge different runs.
    partial = None
    for run in candidates[:3]:
        row, source = get_result(repo, branch, board, run)
        if all(row.get(prefix + '_seed') for prefix in SELECTIONS.values()):
            return run, row, source
        if row and partial is None:
            partial = (run, row, source)
    if partial is not None:
        return partial
    return (candidates[0] if candidates else None), {}, 'Unavailable'


def md(value):
    # Keep arbitrary metadata from breaking Markdown table boundaries.
    return str(value or 'N/A').replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;').replace('|', '&#124;').replace('\n', ' ').replace('\r', ' ')


def seed_cell(row, prefix):
    seed = row.get(prefix + '_seed')
    if not seed:
        return 'N/A'
    if seed == 'none':
        return 'none'
    ratio = row.get(prefix + '_worst_ratio')
    margin = row.get(prefix + '_margin_display', '')
    if ratio:
        # Corrupt or older history must not prevent the other boards from
        # being reported. Keep any recovered display margin as a fallback.
        try:
            number = float(ratio)
            if math.isfinite(number):
                margin = f'{(number - 1) * 100:.1f}%'
        except ValueError:
            pass
    seconds = row.get(prefix + '_route_seconds')
    duration = f'{seconds}s' if seconds else row.get(prefix + '_route_display', '')
    details = ', '.join(v for v in (margin, duration) if v and v != '-')
    return md(seed) + (f' ({md(details)})' if details else '')


def report(csv_rows=None):
    repo = os.environ['GITHUB_REPOSITORY']
    branch = os.environ['TARGET_REF']
    workflow = os.environ['SWEEP_WORKFLOW']
    boards = os.environ['SWEEP_TARGETS'].split()
    repo_id = os.environ['GITHUB_REPOSITORY_ID']
    server = os.environ['GITHUB_SERVER_URL']
    lines = ['## Latest best seeds (previous completed sweeps)', '',
             f'Source: `{branch}`; latest usable result among the three newest completed dispatches per board. ',
             'Historical results may use different clocks, parts, toolchains, seed ranges or RTL. They do not qualify the new build.', '',
             '| Board | Run / result | Recommended CI/default | Highest margin | Fastest PASS | PASS / seeds | Source |',
             '| --- | --- | --- | --- | --- | --- | --- |']
    try:
        pages = api(f'repos/{repo}/actions/workflows/{workflow}/runs',
                    '--paginate', '--slurp', '-f', f'branch={branch}', '-f', 'status=completed',
                    '-f', 'event=workflow_dispatch', '-f', 'per_page=100')
        runs = [run for page in pages for run in page['workflow_runs']]
    except (OSError, subprocess.SubprocessError, ValueError, KeyError) as error:
        warning('Previous sweep lookup failed. Check Actions read access and API availability', error)
        return '\n'.join(lines[:4] + ['', 'Previous sweep lookup unavailable. Dispatch is unaffected.', ''])
    selected = [matching_runs(runs, board, repo_id, branch) for board in boards]
    # The five independent artifact/log lookups run concurrently to keep the
    # dispatcher short even if older artifacts have expired.
    with ThreadPoolExecutor(max_workers=5) as pool:
        results = list(pool.map(lambda item: latest_result(repo, branch, *item), zip(boards, selected)))
    details = []
    for board, candidates, (run, row, source) in zip(boards, selected, results):
        if csv_rows is not None:
            csv_rows.append(dict(row, board=board, source=source,
                                 run_id=str(run['id']) if run else '',
                                 run_attempt=str(run['run_attempt']) if run else '',
                                 conclusion=run.get('conclusion', '') if run else '',
                                 created_at=run.get('created_at', '') if run else '',
                                 latest_run_id=str(candidates[0]['id']) if candidates else ''))
        if run is None:
            lines.append(f'| {board} | No matching run | N/A | N/A | N/A | N/A | N/A |')
            continue
        link = f'[{run["created_at"][:10]} #{run["run_number"]}.{run["run_attempt"]}]({server}/{repo}/actions/runs/{run["id"]}/attempts/{run["run_attempt"]})'
        run_cell = f'{link} ({md(run.get("conclusion"))})'
        if run['id'] != candidates[0]['id']:
            latest = candidates[0]
            run_cell += f'; fallback (newest [#{latest["run_number"]}]({server}/{repo}/actions/runs/{latest["id"]}))'
        cells = [board, run_cell, *(seed_cell(row, prefix) for prefix in SELECTIONS.values()),
                 f'{md(row.get("pass_count"))} / {md(row.get("seeds"))}', source]
        lines.append('| ' + ' | '.join(cells) + ' |')
        suite = row.get('suite_version', '')
        route_suite = row.get('route_suite_version', '')
        toolchain = suite if suite == route_suite else f'{suite or "N/A"} / {route_suite or "N/A"}'
        seed_range = f'{row["seed_first"]}-{row["seed_last"]}' if row.get('seed_first') and row.get('seed_last') else 'N/A'
        fmax = ' / '.join(md(row.get(f'clk_sys_{key}_mhz')) for key in ('median', 'max'))
        details.append([board, md(row.get('device')), md(row.get('clk_sys_required_mhz')), md(toolchain), seed_range, fmax,
                        md(row.get('median_route_seconds')), md(row.get('timeout_count')), md(row.get('tool_error_count')),
                        md(row.get('missing_count')), md((row.get('git_sha') or run.get('head_sha') or '')[:12])])
    lines += ['', 'Seed selections use baseline timing PASS, not experimental timing targets. '
              'Recommended favors fast routing with at least 10% worst-clock margin; otherwise highest margin. '
              'A failed run may contain partial observations, not a qualified build. N/A means unavailable; none means no qualifying seed.', '',
              '### Previous sweep configuration and performance', '',
              '| Board | FPGA | Required sys MHz | OSS CAD synth / route | Seed range | Sys Fmax median / max MHz | Median route (s) | Timeouts | Tool errors | Missing | Commit |',
              '| --- | --- | ---: | --- | --- | --- | ---: | ---: | ---: | ---: | --- |']
    lines += ['| ' + ' | '.join(row) + ' |' for row in details]
    return '\n'.join(lines) + '\n'


if __name__ == '__main__':
    csv_rows = []
    output = report(csv_rows)
    print(output, end='')
    with open(os.environ['GITHUB_STEP_SUMMARY'], 'a', encoding='utf-8') as summary:
        summary.write(output)
    if os.environ.get('MONTHLY_REPORT_DIR'):
        directory = Path(os.environ['MONTHLY_REPORT_DIR'])
        directory.mkdir(parents=True, exist_ok=True)
        (directory / 'monthly-sweep-summary.md').write_text(output, encoding='utf-8')
        # Preserve all available metadata across differing history schemas.
        fields = list(dict.fromkeys(['board', 'run_id', 'run_attempt', 'latest_run_id', 'source',
                                     'conclusion', 'created_at'] +
                                    [key for row in csv_rows for key in row]))
        with (directory / 'monthly-sweep-summary.csv').open('w', newline='', encoding='utf-8') as handle:
            writer = csv.DictWriter(handle, fieldnames=fields)
            writer.writeheader()
            writer.writerows(csv_rows)
