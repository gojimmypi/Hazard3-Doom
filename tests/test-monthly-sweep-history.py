#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Offline regression checks for the monthly sweep reporting helper."""
import os
import runpy
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

MODULE = runpy.run_path(str(Path(__file__).resolve().parents[1] / 'scripts/report-monthly-sweep-history.py'))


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

    def test_compact(self):
        self.assertEqual(MODULE['seed_cell']({'recommended_seed': '17', 'recommended_worst_ratio': '1.123', 'recommended_route_seconds': '85'}, 'recommended'), '17 (12.3%, 85s)')

    def test_report(self):
        env = {'GITHUB_REPOSITORY': 'owner/repo', 'TARGET_REF': 'develop', 'SWEEP_WORKFLOW': 'sweep.yml', 'SWEEP_TARGETS': 'ulx3s-85f ulx5m-gs', 'GITHUB_REPOSITORY_ID': '7', 'GITHUB_SERVER_URL': 'https://github.com'}
        # Mock API and downloads so these checks never dispatch or require a token.
        with patch.dict(os.environ, env), patch.dict(MODULE['report'].__globals__, {
            'api': lambda *args: [{'workflow_runs': []}, {'workflow_runs': [run()]}],
            'get_result': lambda repo, branch, board, r: ({'recommended_seed': '17', 'pass_count': '0', 'seeds': '260'}, 'Compact history') if r else ({}, 'Unavailable')
        }):
            output = MODULE['report']()
        self.assertIn('17 |', output)
        self.assertIn('0 / 260', output)
        self.assertIn('No matching run', output)
        self.assertIn('/actions/runs/1/attempts/1', output)


if __name__ == '__main__':
    unittest.main()
