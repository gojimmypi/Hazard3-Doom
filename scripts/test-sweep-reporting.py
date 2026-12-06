#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Check sweep summary classification and rolling history without FPGA tools."""
import csv
import json
import os
import runpy
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch


SCRIPT_DIR = Path(__file__).resolve().parent


class ReportingTests(unittest.TestCase):
    def test_workflow_matrix_boundaries(self):
        generator = str(SCRIPT_DIR / 'generate-ecp5-seed-matrix.py')
        for board in ('ulx3s-12f', 'ulx3s-45f', 'ulx3s-85f', 'ulx4m-ld-85f', 'ulx5m-gs'):
            preflight = board != 'ulx5m-gs'
            capacity = 512 + int(preflight)
            for count in (1, 2, 512, capacity, capacity + 1):
                with self.subTest(board=board, count=count):
                    result = subprocess.run([sys.executable, generator, '--first', '750',
                                             '--last', str(749 + count), '--per-job', '2',
                                             '--target', board], capture_output=True, text=True)
                    if count > capacity:
                        self.assertNotEqual(result.returncode, 0)
                        continue
                    self.assertEqual(result.returncode, 0, result.stderr)
                    plan = json.loads(result.stdout)
                    first = plan['preflight_matrix']['include']
                    self.assertEqual(first, [{'group': 'preflight', 'seeds': '750'}] if preflight else [])
                    remaining = plan['matrix']['include']
                    self.assertLessEqual(len(remaining), 256)
                    self.assertEqual(plan['has_remaining'], bool(remaining))
                    seeds = [int(seed) for group in first + remaining for seed in group['seeds'].split()]
                    self.assertEqual(seeds, list(range(750, 750 + count)))

    def test_completed_seed_validation(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            metadata = root / 'metadata.txt'
            metadata.write_text('result_columns=seed,clk_sys_mhz,clk_video_mhz,clk_tmds_mhz,route_seconds,timing_status\n'
                                'clk_sys_required_mhz=25\nclk_video_required_mhz=25\nclk_tmds_required_mhz=125\n')
            command = [sys.executable, str(SCRIPT_DIR / 'summarize-ecp5-sweep.py'),
                       '--target', 'ulx3s-85f', '--seed-first', '1', '--seed-last', '1',
                       '--seed-dir', str(root), '--metadata', str(metadata), '--validate-completed-seed']
            cases = [('0', '1,30,40,200,100,PASS', True),
                     ('0', '1,20,40,200,100,FAIL', True),
                     ('0', '1,30,40,200,100,FAIL', True),
                     ('0', '1,20,40,200,100,PASS', False),
                     ('0', '2,30,40,200,100,PASS', False),
                     ('0', '1,NaN,40,200,100,PASS', False),
                     ('0', '1,30,40,200,-1,PASS', False),
                     ('0', None, False),
                     ('1', '1,30,40,200,100,PASS', False),
                     ('124', '1,30,40,200,100,FAIL', False)]
            for status, row, valid in cases:
                with self.subTest(status=status, row=row):
                    (root / 'exit-1.txt').write_text(status + '\n')
                    path = root / 'result-seed-1.csv'
                    if row is None:
                        path.unlink(missing_ok=True)
                    else:
                        path.write_text(row + '\n')
                    result = subprocess.run(command, capture_output=True, text=True)
                    self.assertEqual(result.returncode == 0, valid, result.stdout + result.stderr)
            self.assertFalse((root / 'summary.csv').exists())

    def test_history_multiple_attempts_and_schema(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            older = root / 'older.csv'
            newer = root / 'newer.csv'
            current = root / 'current.csv'
            merged = root / 'merged.csv'
            older.write_text('run_id,run_attempt,board,pass_count\n100,1,ulx3s-85f,1\n101,1,ulx3s-85f,2\n')
            newer.write_text('run_id,run_attempt,board,pass_count,nextpnr_version\n100,1,ulx3s-85f,1,old\n102,1,ulx3s-85f,3,new\n')
            current.write_text('run_id,run_attempt,board,pass_count,nextpnr_version\n100,2,ulx3s-85f,4,new\n')
            subprocess.run([sys.executable, str(SCRIPT_DIR / 'merge-sweep-history.py'),
                            '--output', str(merged), str(older), str(newer), str(current)], check=True)
            with merged.open(newline='') as handle:
                rows = list(csv.DictReader(handle))
            self.assertEqual([(row['run_id'], row['run_attempt']) for row in rows],
                             [('100', '1'), ('100', '2'), ('101', '1'), ('102', '1')])
            self.assertEqual(rows[0]['nextpnr_version'], 'old')

    def test_effective_clock_requirement(self):
        # Source the actual Bash helper; avoid inventory checks in this fixture.
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            helper = root / 'sweep-ecp5-common.sh'
            helper.write_bytes((SCRIPT_DIR / helper.name).read_bytes())
            inventory = root / 'inventory.sh'
            inventory.write_text('#!/bin/bash\nexit 0\n')
            inventory.chmod(0o755)
            for floor, requested, effective in (('40', '0', '40'),
                                                ('40', '35', '40'),
                                                ('40', '45.125', '45.125'),
                                                ('60.01', '60', '60.01')):
                with self.subTest(floor=floor, requested=requested):
                    result = subprocess.run([
                        'bash', '-c', 'source "$1"; effective="$(sweep_ecp5_effective_clock_requirement "$2" "$3")"; sweep_ecp5_write_clock_requirement test "$3" "$effective"',
                        'test', str(helper), floor, requested], check=True,
                        capture_output=True, text=True)
                    self.assertEqual(result.stdout.splitlines(), [
                        f'test_requested_mhz={requested}', f'test_required_mhz={effective}'])

    def test_invalid_metadata_and_result_rows(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            seeds = root / 'seeds'
            seeds.mkdir()
            metadata = root / 'metadata.txt'
            schema = ('result_columns=seed,clk_sys_mhz,clk_video_mhz,clk_tmds_mhz,'
                      'route_seconds,timing_status\n')
            requirements = ('clk_sys_required_mhz=25\nclk_video_required_mhz=25\n'
                            'clk_tmds_required_mhz=125\n')
            command = [sys.executable, str(SCRIPT_DIR / 'summarize-ecp5-sweep.py'),
                       '--target', 'ulx3s-85f', '--seed-first', '1', '--seed-last', '1',
                       '--seed-dir', str(seeds), '--metadata', str(metadata),
                       '--output-dir', str(root)]
            (seeds / 'exit-1.txt').write_text('0\n')
            result_file = seeds / 'result-seed-1.csv'
            result_file.write_text('1,30,40,200,100,PASS\n')
            for invalid in (requirements.replace('clk_tmds_required_mhz=125\n', ''),
                            requirements.replace('=125', '=0'),
                            requirements.replace('=125', '=NaN')):
                with self.subTest(metadata=invalid):
                    metadata.write_text(schema + invalid)
                    result = subprocess.run(command, capture_output=True, text=True)
                    self.assertNotEqual(result.returncode, 0)
                    self.assertIn('Missing or invalid clock requirement', result.stderr)
            metadata.write_text(schema.replace('clk_tmds_mhz,', '') + requirements)
            result = subprocess.run(command, capture_output=True, text=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn('Invalid result schema', result.stderr)
            metadata.write_text(schema + requirements)
            for invalid in ('2,30,40,200,100,PASS', '1,30,40,200,-1,PASS',
                            '1,30,40,200,0.5,PASS', '1,30,40,200,,PASS',
                            '1,30,40,0,100,PASS', '1,30,-40,200,100,PASS',
                            '1,24.99,40,200,100,PASS'):
                with self.subTest(row=invalid):
                    result_file.write_text(invalid + '\n')
                    result = subprocess.run(command, capture_output=True, text=True)
                    self.assertEqual(result.returncode, 1, result.stderr)
                    with (root / 'summary.csv').open(newline='') as handle:
                        row = next(csv.DictReader(handle))
                    self.assertEqual(row['timing_status'], 'ERROR')
                    self.assertEqual(row['all_timing_pass'], 'FAIL')

    def test_summary_all_board_schemas(self):
        profiles = {
            'ulx3s-12f': {'clk_sys': 40, 'clk_video': 50, 'clk_tmds': 250},
            'ulx3s-45f': {'clk_sys': 40, 'clk_video': 50, 'clk_tmds': 250},
            'ulx3s-85f': {'clk_sys': 25, 'clk_video': 25, 'clk_tmds': 125},
            'ulx4m-ld-85f': {'clk_sys': 40, 'litedram_user': 60.01, 'clk_video': 50,
                            'clk_tmds': 250, 'init_clk': 25},
            'ulx5m-gs': {'clk_sys': 12},
        }
        for board, requirements in profiles.items():
            with self.subTest(board=board), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                columns = ['seed', *(name + '_mhz' for name in requirements),
                           'route_seconds', 'timing_status']
                metadata = root / 'metadata.txt'
                metadata.write_text('result_columns=' + ','.join(columns) + '\n' +
                                    ''.join(f'{name}_required_mhz={value}\n'
                                            for name, value in requirements.items()))
                (root / 'exit-1.txt').write_text('0\n')
                (root / 'result-seed-1.csv').write_text(','.join([
                    '1', *(str(value + 1) for value in requirements.values()), '10', 'PASS']) + '\n')
                result = subprocess.run([
                    sys.executable, str(SCRIPT_DIR / 'summarize-ecp5-sweep.py'),
                    '--target', board, '--seed-first', '1', '--seed-last', '1',
                    '--seed-dir', str(root), '--metadata', str(metadata),
                    '--output-dir', str(root)], capture_output=True, text=True)
                self.assertEqual(result.returncode, 0, result.stderr)
                with (root / 'summary.csv').open(newline='') as handle:
                    self.assertEqual(next(csv.DictReader(handle))['all_timing_pass'], 'PASS')

    def test_summary_and_history(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            seeds = root / 'seeds'
            seeds.mkdir()
            metadata = root / 'metadata.txt'
            metadata.write_text(
                'result_columns=seed,clk_sys_mhz,clk_video_mhz,clk_tmds_mhz,route_seconds,timing_status\n'
                'clk_sys_required_mhz=25\nclk_video_required_mhz=25\nclk_tmds_required_mhz=125\n'
                'synthesis_seconds=31\nnetlist_sha256=test\n')
            config = root / 'configuration.txt'
            config.write_text('git_sha=test\nsynth_oss_cad_suite_version=2026-11-24\n')
            rows = {
                1: ('0', '1,30,40,200,100,PASS'),
                2: ('0', '2,20,50,220,120,FAIL'),
                3: ('1', '3,ERROR,ERROR,ERROR,15,ERROR'),
                4: ('124', '4,TIMEOUT,TIMEOUT,TIMEOUT,600,TIMEOUT'),
                5: ('0', '5,NaN,50,200,110,PASS'),
                6: ('0', None),
            }
            # Seed 7 is missing entirely. Malformed or absent reports with a
            # successful process exit must count as errors, not timing misses.
            for seed, (exit_code, row) in rows.items():
                (seeds / f'exit-{seed}.txt').write_text(exit_code + '\n')
                if row is not None:
                    (seeds / f'result-seed-{seed}.csv').write_text(row + '\n')
            env = dict(os.environ, GITHUB_RUN_ID='100', GITHUB_RUN_ATTEMPT='1')
            result = subprocess.run([
                sys.executable, str(SCRIPT_DIR / 'summarize-ecp5-sweep.py'),
                '--target', 'ulx3s-85f', '--seed-first', '1', '--seed-last', '7',
                '--seed-dir', str(seeds), '--metadata', str(metadata),
                '--configuration', str(config), '--output-dir', str(root),
            ], env=env, capture_output=True, text=True)
            self.assertEqual(result.returncode, 1, result.stderr)
            performance = root / 'toolchain-performance.csv'
            with performance.open(newline='') as handle:
                row = next(csv.DictReader(handle))
            expected = dict(seeds='7', completed='2', pass_count='1', timing_fail_count='1',
                            timeout_count='1', missing_count='1', tool_error_count='3',
                            clk_sys_min_mhz='20.00', clk_sys_median_mhz='25.00',
                            clk_sys_max_mhz='30.00', median_route_seconds='110.0',
                            recommended_seed='1', highest_margin_seed='1', fastest_pass_seed='1',
                            recommended_worst_ratio='1.200000', recommended_route_seconds='100')
            for key, value in expected.items():
                self.assertEqual(row[key], value, key)
            history = root / 'toolchain-history.csv'
            subprocess.run([sys.executable, str(SCRIPT_DIR / 'merge-sweep-history.py'),
                            '--output', str(history), str(performance), str(performance)], check=True)
            with history.open(newline='') as handle:
                self.assertEqual(len(list(csv.DictReader(handle))), 1)


MODULE = runpy.run_path(str(SCRIPT_DIR / 'report-monthly-sweep-history.py'))


def run(id=1, board='ulx3s-85f', branch='develop', repo_id=7, attempt=1):
    return {'id': id, 'head_repository': {'id': repo_id}, 'head_branch': branch,
            'status': 'completed', 'created_at': f'2026-12-{id:02d}T00:00:00Z',
            'display_title': f'FPGA seed sweep - monthly - {board} - LFE5U-85F-6 - 25 MHz - seeds 1-260',
            'run_number': id, 'run_attempt': attempt, 'conclusion': 'success', 'head_sha': 'a'*40}


class TestMonthlyReport(unittest.TestCase):
    def test_latest_run(self):
        candidates = [run(), run(2), run(3, branch='main'), run(4, repo_id=8), run(5, board='ulx3s-12f')]
        candidates.append(dict(run(6), status='in_progress'))
        candidates.append(dict(run(7, board='ulx3s-12f'), display_title='FPGA seed sweep - ulx3s-85f - ulx3s-12f - 40 MHz - seeds 1-260'))
        self.assertEqual(MODULE['latest_run'](candidates, 'ulx3s-85f', '7', 'develop')['id'], 2)
        self.assertIsNone(MODULE['latest_run'](candidates, 'ulx5m-gs', '7', 'develop'))

    def test_multiline_api_titles(self):
        # GitHub returns newlines in actual run names even though the web UI
        # displays them as spaces. Cover the December 6 API title formats.
        profiles = [
            ('ulx3s-85f', 'LFE5U-85F-6', 25),
            ('ulx3s-12f', 'LFE5U-12F-6', 40),
            ('ulx3s-45f', 'LFE5U-45F-6', 40),
            ('ulx4m-ld-85f', 'LFE5UM-85F-8', 40),
            ('ulx5m-gs', 'GateMate', 12),
        ]
        candidates = [run()]
        for number, (board, device, clock) in enumerate(profiles, 2):
            candidate = run(number, board=board)
            candidate['display_title'] = (
                f'FPGA seed sweep - monthly - {board} - {device} -\n'
                f'{clock} MHz -\nseeds 1-260')
            candidates.append(candidate)
        for number, (board, _, _) in enumerate(profiles, 2):
            with self.subTest(board=board):
                self.assertEqual(MODULE['latest_run'](candidates, board, '7', 'develop')['id'], number)

    def test_latest_usable_result(self):
        candidates = [run(3), run(2), run(1)]
        full = {'recommended_seed': '17', 'highest_margin_seed': '31',
                'fastest_pass_seed': '17'}
        def result(repo, branch, board, candidate):
            if candidate['id'] == 3:
                return {'pass_count': '2'}, 'Compact history'
            return full, 'Compact history'
        with patch.dict(MODULE['latest_result'].__globals__, {'get_result': result}):
            chosen, row, source = MODULE['latest_result']('owner/repo', 'develop', 'ulx3s-85f', candidates)
        self.assertEqual(chosen['id'], 2)
        self.assertEqual(row, full)
        self.assertEqual(source, 'Compact history')

    def test_history_identity(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'history.csv'
            path.write_text('board,run_id,run_attempt,ref,recommended_seed\nulx3s-85f,1,1,refs/heads/develop,99\nulx3s-85f,1,2,refs/heads/develop,17\nulx3s-85f,1,2,refs/heads/main,88\n', encoding='utf-8')
            row = MODULE['history_row'](path, 'ulx3s-85f', run(attempt=2), 'develop')
            self.assertEqual(row['recommended_seed'], '17')
            self.assertEqual(MODULE['history_row'](path, 'ulx3s-85f', run(attempt=3), 'develop'), {})

    def test_legacy(self):
        log = 'timestamp | Recommended CI/default | 17 | clk_sys | 1.123x | 12.3% | 1:25 |\n- Timing-passing seeds: 20\n- Seeds expected: 260\n| Highest timing margin | 31 | clk_sys | 1.30x | 30.0% | 2:00 |\n| Fastest timing PASS | none | - | - | - | - |'
        row = MODULE['legacy_selections'](log)
        self.assertEqual(MODULE['seed_cell'](row, 'recommended'), '17 (12.3%, 1:25)')
        self.assertEqual(MODULE['seed_cell'](row, 'fastest_pass'), 'none')
        self.assertEqual(row['pass_count'], '20')
        self.assertEqual(MODULE['seed_cell']({}, 'recommended'), 'N/A')

    def test_legacy_history_keeps_structured_values(self):
        # The legacy log supplies fields missing from an older CSV, but must
        # not replace authoritative counts already recorded by the summarizer.
        with patch.dict(MODULE['get_result'].__globals__, {
            'gh': lambda *args: '',
            'history_row': lambda *args: {'pass_count': '2', 'recommended_seed': ''},
            'legacy_log': lambda *args: {'pass_count': '1', 'recommended_seed': '17'},
        }):
            row, source = MODULE['get_result']('owner/repo', 'develop', 'ulx3s-85f', run())
        self.assertEqual(row['pass_count'], '2')
        self.assertEqual(row['recommended_seed'], '17')
        self.assertEqual(source, 'History + summary log')

    def test_compact(self):
        self.assertEqual(MODULE['seed_cell']({'recommended_seed': '17', 'recommended_worst_ratio': '1.123', 'recommended_route_seconds': '85'}, 'recommended'), '17 (12.3%, 85s)')
        self.assertEqual(MODULE['seed_cell']({'recommended_seed': '17', 'recommended_worst_ratio': 'invalid'}, 'recommended'), '17')
        self.assertEqual(MODULE['seed_cell']({'recommended_seed': '17', 'recommended_worst_ratio': 'NaN'}, 'recommended'), '17')

    def test_report(self):
        env = {'GITHUB_REPOSITORY': 'owner/repo', 'TARGET_REF': 'develop', 'SWEEP_WORKFLOW': 'sweep.yml', 'SWEEP_TARGETS': 'ulx3s-85f ulx5m-gs', 'GITHUB_REPOSITORY_ID': '7', 'GITHUB_SERVER_URL': 'https://github.com'}
        # Mock API and downloads so these checks never dispatch or require a token.
        with patch.dict(os.environ, env), patch.dict(MODULE['report'].__globals__, {
            'api': lambda *args: [{'workflow_runs': []}, {'workflow_runs': [run()]}],
            'get_result': lambda repo, branch, board, r: ({'recommended_seed': '17', 'pass_count': '1', 'seeds': '260'}, 'Compact history') if r else ({}, 'Unavailable')
        }):
            csv_rows = []
            output = MODULE['report'](csv_rows)
        self.assertEqual(len(csv_rows), 2)
        self.assertEqual(csv_rows[0]['run_id'], '1')
        self.assertEqual(csv_rows[1]['source'], 'Unavailable')
        self.assertIn('17 |', output)
        self.assertIn('1 / 260', output)
        self.assertIn('No matching run', output)
        self.assertIn('/actions/runs/1/attempts/1', output)



class TestMonthlyCompletion(unittest.TestCase):
    def setUp(self):
        self.env = {'GITHUB_REPOSITORY': 'owner/repo', 'TARGET_REF': 'develop',
                    'SWEEP_TARGETS': 'ulx3s-85f ulx5m-gs', 'GITHUB_REPOSITORY_ID': '7',
                    'GITHUB_SERVER_URL': 'https://github.com', 'SEED_FIRST': '1', 'SEED_LAST': '260'}
        self.ids = {'ulx3s-85f': '1', 'ulx5m-gs': '2'}
        self.states = {board: dict(run(int(run_id), board=board), event='workflow_dispatch',
                                   path='.github/workflows/ulx4m-ld-seed-sweep.yml')
                       for board, run_id in self.ids.items()}
        self.row = {'recommended_seed': '17', 'highest_margin_seed': '31', 'fastest_pass_seed': '17',
                    'pass_count': '200', 'seeds': '260', 'timing_fail_count': '60',
                    'synthesis_seconds': '37', 'median_route_seconds': '88'}

    def test_wait_for_exact_runs(self):
        calls = []
        def api(endpoint):
            run_id = endpoint.rsplit('/', 1)[-1]
            calls.append(run_id)
            if run_id == '1' and calls.count('1') == 1:
                raise subprocess.CalledProcessError(1, 'gh', stderr='temporary API error')
            if run_id == '2' and calls.count('2') == 1:
                return dict(self.states['ulx5m-gs'], status='queued')
            return self.states[next(board for board, value in self.ids.items() if value == run_id)]
        with patch.dict(MODULE['wait_for_runs'].__globals__, {'api': api}), patch('time.sleep'):
            states = MODULE['wait_for_runs']('owner/repo', 'develop', '7', self.ids, wait_seconds=10)
        self.assertEqual(states, self.states)
        self.assertEqual(calls, ['1', '2', '1', '2'])

    def test_completed_run_is_not_polled_again(self):
        calls = []
        def api(endpoint):
            run_id = endpoint.rsplit('/', 1)[-1]
            calls.append(run_id)
            if run_id == '2' and calls.count('2') == 1:
                return dict(self.states['ulx5m-gs'], status='in_progress')
            return self.states[next(board for board, value in self.ids.items() if value == run_id)]
        with patch.dict(MODULE['wait_for_runs'].__globals__, {'api': api}), patch('time.sleep'):
            states = MODULE['wait_for_runs']('owner/repo', 'develop', '7', self.ids, wait_seconds=10)
        self.assertEqual(states, self.states)
        self.assertEqual(calls, ['1', '2', '2'])

    def test_wait_timeout_preserves_pending_status(self):
        queued = dict(self.states['ulx3s-85f'], status='queued')
        with patch.dict(MODULE['wait_for_runs'].__globals__, {'api': lambda endpoint: queued}), patch('time.sleep') as sleep:
            states = MODULE['wait_for_runs']('owner/repo', 'develop', '7', {'ulx3s-85f': '1'}, wait_seconds=0)
        self.assertEqual(states, {'ulx3s-85f': queued})
        sleep.assert_not_called()

    def test_wait_refuses_wrong_identity(self):
        for wrong in (dict(self.states['ulx3s-85f'], id=99),
                      dict(self.states['ulx3s-85f'], head_branch='main'),
                      dict(self.states['ulx3s-85f'], path='.github/workflows/other.yml'),
                      self.states['ulx5m-gs']):
            with patch.dict(MODULE['wait_for_runs'].__globals__, {'api': lambda endpoint: wrong}):
                self.assertEqual(MODULE['wait_for_runs']('owner/repo', 'develop', '7', {'ulx3s-85f': '1'}), {})

    def test_completion_report_uses_only_dispatched_ids(self):
        calls = []
        def result(repo, branch, board, candidate):
            calls.append((board, str(candidate['id'])))
            return self.row, 'Compact history'
        with patch.dict(os.environ, self.env), patch.dict(MODULE['completion_report'].__globals__, {
            'wait_for_runs': lambda *args: self.states,
            'get_result': result,
            'latest_result': lambda *args: self.fail('Completion must never use historical fallback'),
        }):
            rows = []
            output, failed = MODULE['completion_report'](self.ids, rows)
        self.assertFalse(failed)
        self.assertCountEqual(calls, list(self.ids.items()))
        self.assertEqual([row['run_id'] for row in rows], ['1', '2'])
        self.assertIn('400 / 520 (76.9%)', output)
        self.assertIn('Completion status: SUCCESS', output)
        self.assertIn('/actions/runs/2/attempts/1', output)
        self.assertIn('Timing misses', output)
        self.assertIn('Synthesis (s)', output)

    def test_partial_completion_and_failure(self):
        for status, conclusion, tracked in [('completed', 'failure', True), ('completed', 'cancelled', True),
                                            ('in_progress', None, True), ('queued', None, True),
                                            ('completed', 'success', False)]:
            with self.subTest(status=status, conclusion=conclusion, tracked=tracked):
                ids = self.ids if tracked else {'ulx3s-85f': '1'}
                states = {'ulx3s-85f': self.states['ulx3s-85f']}
                if tracked:
                    states['ulx5m-gs'] = dict(self.states['ulx5m-gs'], status=status, conclusion=conclusion)
                def result(repo, branch, board, candidate):
                    self.assertEqual(candidate['status'], 'completed')
                    return (self.row, 'Compact history') if board == 'ulx3s-85f' else ({}, 'Unavailable')
                with patch.dict(os.environ, self.env), patch.dict(MODULE['completion_report'].__globals__, {
                    'wait_for_runs': lambda *args: states, 'get_result': result,
                }):
                    rows = []
                    output, failed = MODULE['completion_report'](ids, rows)
                self.assertTrue(failed)
                self.assertIn('200 / 260 (76.9%)', output)
                self.assertIn('Timing counts available: 1 / 2 boards', output)
                self.assertIn('Completion status: INCOMPLETE / FAILED', output)
                self.assertEqual(rows[1]['run_id'], '2' if tracked else '')

    def test_missing_result_fails_even_when_child_succeeds(self):
        with patch.dict(os.environ, self.env), patch.dict(MODULE['completion_report'].__globals__, {
            'wait_for_runs': lambda *args: self.states,
            'get_result': lambda *args: ({}, 'Unavailable'),
        }):
            output, failed = MODULE['completion_report'](self.ids, [])
        self.assertTrue(failed)
        self.assertIn('Timing PASS: N/A', output)

    def test_invalid_dispatch_map(self):
        with patch.dict(os.environ, self.env):
            for invalid in ([], {'unknown': '1'}, {'ulx3s-85f': '-1'}, {'ulx3s-85f': 1},
                            {'ulx3s-85f': '1', 'ulx5m-gs': '1'}):
                with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                    MODULE['completion_report'](invalid, [])


    def test_collection_map_parsing(self):
        parse = MODULE['collection_run_ids']
        self.assertEqual(parse('{"ulx3s-85f":1,"ulx5m-gs":"2"}'), self.ids)
        for invalid in ('{}', '[]', 'null', '{', '{"ulx3s-85f":1,"ulx3s-85f":2}'):
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                parse(invalid)
        with patch.dict(os.environ, self.env):
            for invalid in ('{"ulx3s-85f":true}', '{"ulx3s-85f":1.0}', '{"ulx3s-85f":0}',
                            '{"ulx3s-85f":[]}', '{"unknown":1}', '{"ulx3s-85f":1,"ulx5m-gs":1}'):
                with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                    MODULE['completion_report'](parse(invalid), [], collection_only=True)
            with self.assertRaises(ValueError):
                MODULE['completion_report']({}, [], collection_only=True)

    def test_collection_subset_and_mixed_seed_ranges(self):
        # Collection uses each run's own range, ignoring the dispatch defaults.
        states = dict(self.states)
        states['ulx5m-gs'] = dict(states['ulx5m-gs'], display_title='FPGA seed sweep - ulx5m-gs - GateMate -\n12 MHz -\nseeds 750-799')
        custom = dict(self.row, seeds='50', pass_count='40', seed_first='750', seed_last='799',
                      recommended_seed='750', highest_margin_seed='799', fastest_pass_seed='750')
        calls = []
        def result(repo, branch, board, candidate):
            calls.append(board)
            return (custom if board == 'ulx5m-gs' else self.row), 'Compact history'
        with patch.dict(os.environ, dict(self.env, SEED_FIRST='ignored', SEED_LAST='')), patch.dict(MODULE['completion_report'].__globals__, {
            'wait_for_runs': lambda *args: {board: states[board] for board in args[3]},
            'get_result': result,
        }):
            rows = []
            output, failed = MODULE['completion_report']({'ulx5m-gs': '2'}, rows, collection_only=True)
            self.assertFalse(failed)
            self.assertEqual(calls, ['ulx5m-gs'])
            self.assertEqual(rows[0]['requested_seed_first'], '750')
            self.assertIn('Collection IDs supplied: 1 / 1', output)
            self.assertIn('40 / 50 (80.0%)', output)
            self.assertNotIn('ulx3s-85f', output)
            rows = []
            output, failed = MODULE['completion_report'](self.ids, rows, collection_only=True)
            self.assertFalse(failed)
            self.assertIn('Requested seeds across known run ranges: 310 (2 / 2 boards)', output)
            self.assertIn('240 / 310 (77.4%)', output)
            self.assertEqual([row['requested_seed_last'] for row in rows], ['260', '799'])

    def test_custom_dispatch_range(self):
        board = 'ulx3s-85f'
        state = dict(self.states[board], display_title='FPGA seed sweep - monthly - ulx3s-85f - 25 MHz - seeds 501-600')
        row = dict(self.row, seeds='100', pass_count='90', seed_first='501', seed_last='600',
                   recommended_seed='501', highest_margin_seed='600', fastest_pass_seed='501')
        with patch.dict(os.environ, dict(self.env, SWEEP_TARGETS=board, SEED_FIRST='501', SEED_LAST='600')), patch.dict(MODULE['completion_report'].__globals__, {
            'wait_for_runs': lambda *args: {board: state}, 'get_result': lambda *args: (row, 'Compact history'),
        }):
            output, failed = MODULE['completion_report']({board: '1'}, [])
            self.assertFalse(failed)
            self.assertIn('Requested seed range: 501-600; total requested: 100', output)
            self.assertIn('90 / 100 (90.0%)', output)

    def test_same_count_wrong_range_rejected(self):
        # A matching count is insufficient if either endpoint is wrong.
        board = 'ulx3s-85f'
        row = dict(self.row, seed_first='261', seed_last='520')
        with patch.dict(os.environ, dict(self.env, SWEEP_TARGETS=board)), patch.dict(MODULE['completion_report'].__globals__, {
            'wait_for_runs': lambda *args: {board: self.states[board]}, 'get_result': lambda *args: (row, 'Compact history'),
        }):
            for collection_only in (False, True):
                output, failed = MODULE['completion_report']({board: '1'}, [], collection_only=collection_only)
                self.assertTrue(failed)
                self.assertIn('Completion status: INCOMPLETE / FAILED', output)
        state = dict(self.states[board], display_title='FPGA seed sweep - ulx3s-85f - 25 MHz - seeds 261-520')
        with patch.dict(os.environ, dict(self.env, SWEEP_TARGETS=board)), patch.dict(MODULE['completion_report'].__globals__, {
            'wait_for_runs': lambda *args: {board: state}, 'get_result': lambda *args: (row, 'Compact history'),
        }):
            output, failed = MODULE['completion_report']({board: '1'}, [])
            self.assertTrue(failed)


if __name__ == '__main__':
    unittest.main(verbosity=2)
