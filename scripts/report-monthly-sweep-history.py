#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Report historical or explicitly selected sweeps without changing defaults."""
import csv
import json
import math
import os
import re
import subprocess
import tempfile
import time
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


def matches_board(run, board, repo_id, branch):
    # Match the exact board token, not a substring of the optional breadcrumb.
    # Anchor the match at the end: the optional breadcrumb can contain a board
    # name, but only the actual target precedes the part, clock and seed range.
    # Older titles may omit the part or clock. LFE5 covers ECP5/5G variants.
    # GitHub returns literal newlines from folded run-name expressions. Normalize
    # whitespace in titles only, leaving the exact target and suffix checks intact.
    return (str((run.get('head_repository') or {}).get('id')) == repo_id
            and run.get('head_branch') == branch
            and re.search(r' - ' + re.escape(board) +
                          r'(?: - (?:LFE5[\w-]+|GateMate))?(?: - \d+ MHz)? - seeds \d+-\d+$',
                          ' '.join((run.get('display_title') or '').split())))


def matching_runs(runs, board, repo_id, branch):
    candidates = [run for run in runs if run.get('status') == 'completed'
                  and matches_board(run, board, repo_id, branch)]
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


def wait_for_runs(repo, branch, repo_id, run_ids, wait_seconds=330*60, poll_seconds=60):
    # Use a monotonic deadline rather than counting polls: API calls consume
    # part of the hosted runner time budget. Keep the last verified state so
    # transient API errors cannot erase a previously observed run.
    deadline = time.monotonic() + wait_seconds
    states = {}
    pending = dict(run_ids)
    while pending:
        for board, run_id in list(pending.items()):
            try:
                run = api(f'repos/{repo}/actions/runs/{run_id}')
                if (str(run.get('id')) != run_id or not matches_board(run, board, repo_id, branch)
                        or run.get('event') != 'workflow_dispatch'
                        or run.get('path') != '.github/workflows/' + os.environ.get('SWEEP_WORKFLOW', 'ulx4m-ld-seed-sweep.yml')):
                    warning(f'Unexpected identity for {board}, run {run_id}; refusing its results.')
                    states.pop(board, None)
                    del pending[board]
                    continue
                states[board] = run
                if run.get('status') == 'completed':
                    del pending[board]
            except (OSError, subprocess.SubprocessError, ValueError, KeyError) as error:
                warning(f'Cannot read status of {board}, run {run_id}; will retry', error)
        if not pending:
            break
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            warning('Completion wait expired; unfinished sweeps are not cancelled.')
            break
        print('Waiting for: ' + ', '.join(f'{board} ({run_id})' for board, run_id in pending.items()), flush=True)
        time.sleep(min(poll_seconds, remaining))
    return states


def count(row, key):
    # Missing and malformed measurements are unknown, never zero.
    value = str(row.get(key, ''))
    return int(value) if value.isascii() and value.isdecimal() else None


def pass_rate(row):
    passing, seeds = count(row, 'pass_count'), count(row, 'seeds')
    return f'{100 * passing / seeds:.1f}%' if seeds and passing is not None and passing <= seeds else 'N/A'


def run_seed_range(run):
    # The normalized sweep title ends with the requested inclusive range.
    # Collection-only runs can have different ranges; never assume 1-260.
    match = re.search(r' - seeds ([0-9]+)-([0-9]+)$', ' '.join((run.get('display_title') or '').split()))
    if match:
        first, last = map(int, match.groups())
        if 1 <= first <= last <= 2**31 - 1:
            return first, last
    return None


def collection_run_ids(raw):
    # Reject duplicate JSON keys instead of silently replacing a board's ID.
    def unique_keys(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise ValueError(f'Duplicate collection board: {key}')
            result[key] = value
        return result
    run_ids = json.loads(raw, object_pairs_hook=unique_keys)
    if not isinstance(run_ids, dict) or not run_ids:
        raise ValueError('collection_run_ids must be a nonempty JSON object of board names and run IDs')
    # Accept JSON integer IDs or decimal strings, but not booleans or floats.
    return {board: str(value) if type(value) is int else value for board, value in run_ids.items()}


def completion_report(run_ids, csv_rows, collection_only=False):
    repo = os.environ['GITHUB_REPOSITORY']
    branch = os.environ['TARGET_REF']
    boards = os.environ['SWEEP_TARGETS'].split()
    repo_id = os.environ['GITHUB_REPOSITORY_ID']
    server = os.environ['GITHUB_SERVER_URL']
    # Only accept positive decimal IDs for configured boards. Never query a
    # caller-provided URL, or silently select a newer unrelated workflow.
    if (not isinstance(run_ids, dict) or set(run_ids) - set(boards)
            or any(not isinstance(value, str) or not re.fullmatch(r'[1-9][0-9]*', value)
                   for value in run_ids.values()) or len(set(run_ids.values())) != len(run_ids)):
        raise ValueError('Invalid monthly dispatch run ID map')
    if collection_only:
        if not run_ids:
            raise ValueError('No collection run IDs supplied')
        # A deliberately selected subset is not a partial dispatch failure.
        boards = [board for board in boards if board in run_ids]
        requested_range = None
    else:
        seed_first, seed_last = int(os.environ['SEED_FIRST']), int(os.environ['SEED_LAST'])
        requested_range = (seed_first, seed_last)
    states = wait_for_runs(repo, branch, repo_id, run_ids)
    with ThreadPoolExecutor(max_workers=5) as pool:
        results = list(pool.map(lambda board: get_result(repo, branch, board, states[board])
                                if states.get(board, {}).get('status') == 'completed'
                                else ({}, 'Unavailable'), boards))
    title = 'existing run IDs' if collection_only else 'new dispatches'
    origin = 'supplied for collection' if collection_only else 'returned by this monthly dispatch'
    lines = [f'## Consolidated monthly sweep results ({title})', '',
             f'Source: `{branch}`; exact run IDs {origin}. No historical fallback.', '',
             '| Board | Child run / status | Recommended CI/default | Highest margin | Fastest PASS | PASS / seeds | PASS rate | Source |',
             '| --- | --- | --- | --- | --- | --- | --- | --- |']
    details = []
    complete = successful = measured = passing_total = seed_total = requested_total = known_ranges = 0
    failed = False
    for board, (row, source) in zip(boards, results):
        run = states.get(board, {})
        run_id = run_ids.get(board, '')
        status = run.get('status', 'Status unavailable' if run_id else 'Dispatch failed / untracked')
        actual_range = run_seed_range(run)
        expected_range = actual_range if collection_only else requested_range
        expected = expected_range[1] - expected_range[0] + 1 if expected_range else None
        if expected is not None:
            known_ranges += 1
            requested_total += expected
        conclusion = run.get('conclusion') or ''
        terminal = status == 'completed'
        complete += terminal
        successful += terminal and conclusion == 'success'
        # A failed/cancelled child can still have useful partial observations,
        # but it must fail the parent completion job after the report is saved.
        passing, seeds = count(row, 'pass_count'), count(row, 'seeds')
        valid_counts = passing is not None and seeds is not None and 0 <= passing <= seeds and seeds > 0
        # Check both endpoints, not merely the count: disjoint ranges may have
        # equal lengths. Legacy log rows may omit endpoints; the run title still
        # provides the requested range in that case.
        row_first, row_last = count(row, 'seed_first'), count(row, 'seed_last')
        range_matches = (expected_range is not None and actual_range == expected_range
                         and (not row.get('seed_first') or row_first == expected_range[0])
                         and (not row.get('seed_last') or row_last == expected_range[1]))
        has_result = (valid_counts and seeds == expected and range_matches
                      and all(row.get(prefix + '_seed') for prefix in SELECTIONS.values()))
        if terminal and not range_matches:
            warning(f'Seed range mismatch or unavailable for {board}, run {run_id}.')
        failed |= not (terminal and conclusion == 'success' and has_result)
        if valid_counts:
            measured += 1
            passing_total += passing
            seed_total += seeds
        if run_id:
            url = f'{server}/{repo}/actions/runs/{run_id}'
            if run.get('run_attempt'):
                url += f'/attempts/{run["run_attempt"]}'
            run_cell = f'[#{run_id}]({url}) ({md(conclusion or status)})'
        else:
            run_cell = md(status)
        cells = [board, run_cell, *(seed_cell(row, prefix) for prefix in SELECTIONS.values()),
                 f'{md(row.get("pass_count"))} / {md(row.get("seeds"))}', pass_rate(row), source]
        lines.append('| ' + ' | '.join(cells) + ' |')
        csv_rows.append(dict(row, board=board, run_id=run_id,
                             run_attempt=str(run.get('run_attempt', '')), status=status,
                             conclusion=conclusion, created_at=run.get('created_at', ''),
                             updated_at=run.get('updated_at', ''), source=source,
                             pass_rate=pass_rate(row), head_sha=run.get('head_sha', ''),
                             requested_seed_first=str(expected_range[0]) if expected_range else '',
                             requested_seed_last=str(expected_range[1]) if expected_range else ''))
        suite, route_suite = row.get('suite_version', ''), row.get('route_suite_version', '')
        toolchain = suite if suite == route_suite else f'{suite or "N/A"} / {route_suite or "N/A"}'
        seed_range = f'{row["seed_first"]}-{row["seed_last"]}' if row.get('seed_first') and row.get('seed_last') else 'N/A'
        if seed_range == 'N/A' and actual_range:
            seed_range = f'{actual_range[0]}-{actual_range[1]} (run title)'
        fmax = ' / '.join(md(row.get(f'clk_sys_{key}_mhz')) for key in ('median', 'max'))
        details.append([board, md(row.get('device')), md(row.get('clk_sys_required_mhz')), md(toolchain), seed_range, fmax,
                        md(row.get('synthesis_seconds')), md(row.get('median_route_seconds')),
                        md(row.get('timing_fail_count')), md(row.get('timeout_count')), md(row.get('tool_error_count')),
                        md(row.get('missing_count')), md((row.get('git_sha') or run.get('head_sha') or '')[:12])])
    range_summary = (f'- Requested seeds across known run ranges: {requested_total} ({known_ranges} / {len(boards)} boards)'
                     if collection_only else f'- Requested seed range: {seed_first}-{seed_last}; total requested: {requested_total}')
    id_label = 'Collection IDs supplied' if collection_only else 'Dispatch IDs recorded'
    lines += ['', f'- {id_label}: {len(run_ids)} / {len(boards)}',
              f'- Child workflows completed: {complete} / {len(boards)}; successful: {successful}',
              range_summary,
              f'- Timing counts available: {measured} / {len(boards)} boards',
              f'- Timing PASS across reported boards only: {passing_total} / {seed_total} ({100 * passing_total / seed_total:.1f}%)'
              if seed_total else '- Timing PASS: N/A',
              '- Completion status: INCOMPLETE / FAILED' if failed else '- Completion status: SUCCESS', '',
              '### Collected sweep configuration and performance' if collection_only else '### Newly completed sweep configuration and performance', '',
              '| Board | FPGA | Required sys MHz | OSS CAD synth / route | Seed range | Sys Fmax median / max MHz | Synthesis (s) | Median route (s) | Timing misses | Timeouts | Tool errors | Missing | Commit |',
              '| --- | --- | ---: | --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |']
    lines += ['| ' + ' | '.join(row) + ' |' for row in details]
    lines += ['', 'Timing misses are not tool failures. A successful child workflow does not mean every seed passed.',
              'Recommended favors fast routing with at least 10% worst-clock margin; otherwise highest margin.',
              'N/A means unavailable; none means no qualifying seed. No default seed is changed.', '']
    return '\n'.join(lines) + '\n', failed


if __name__ == '__main__':
    csv_rows = []
    completion = 'MONTHLY_DISPATCH_RUNS' in os.environ
    failed = False
    if completion:
        collection_only = os.environ.get('MONTHLY_COLLECTION_ONLY') == 'true'
        raw_ids = os.environ['MONTHLY_DISPATCH_RUNS']
        run_ids = collection_run_ids(raw_ids) if collection_only else json.loads(raw_ids)
        output, failed = completion_report(run_ids, csv_rows, collection_only=collection_only)
    else:
        output = report(csv_rows)
    print(output, end='')
    with open(os.environ['GITHUB_STEP_SUMMARY'], 'a', encoding='utf-8') as summary:
        summary.write(output)
    if os.environ.get('MONTHLY_REPORT_DIR'):
        directory = Path(os.environ['MONTHLY_REPORT_DIR'])
        directory.mkdir(parents=True, exist_ok=True)
        filename = 'monthly-sweep-completion' if completion else 'monthly-sweep-summary'
        (directory / f'{filename}.md').write_text(output, encoding='utf-8')
        # Preserve all available metadata across differing history schemas.
        fields = list(dict.fromkeys(['board', 'run_id', 'run_attempt', 'latest_run_id', 'source',
                                     'conclusion', 'created_at'] +
                                    [key for row in csv_rows for key in row]))
        with (directory / f'{filename}.csv').open('w', newline='', encoding='utf-8') as handle:
            writer = csv.DictWriter(handle, fieldnames=fields)
            writer.writeheader()
            writer.writerows(csv_rows)
    if failed:
        print('::error::Monthly completion report has failed, unfinished, untracked or unavailable sweep results. See the summary and report artifact.')
        raise SystemExit(1)
