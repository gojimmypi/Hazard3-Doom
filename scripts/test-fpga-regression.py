#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Exercise the regression runner with fake sweep commands in a temporary Git repo."""

import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest


RUNNER = Path(__file__).with_name('test-fpga-regression.sh')
FIXTURES = RUNNER.parent / 'test-fixtures' / 'fpga-regression'


class RunnerTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        scripts = self.root / 'scripts'
        scripts.mkdir()
        shutil.copy2(RUNNER, scripts / RUNNER.name)
        # Copy real fixture files into the temporary repository. The Python
        # tests control the inputs and assert results; Bash owns mock behavior.
        shutil.copytree(FIXTURES, scripts / 'test-fixtures' / 'fpga-regression')
        self.install_fixture('test-scripts.sh', scripts / 'test-scripts.sh')
        # Avoid recursion when the runner invokes its own test suite.
        self.install_fixture('noop.py', scripts / 'test-fpga-regression.py')
        self.install_fixture('noop.sh', scripts / 'test-readthedocs.sh')
        self.install_fixture('build.sh', scripts / 'build.sh')
        self.install_fixture('make-boot-hex.sh', scripts / 'make-boot-hex.py')
        self.install_fixture('sweep-ecp5.sh', scripts / 'sweep-ecp5.sh')
        subprocess.run(['git', 'init', '-q'], cwd=self.root, check=True)
        subprocess.run(['git', 'add', 'scripts'], cwd=self.root, check=True)
        subprocess.run(['git', '-c', 'user.name=Test', '-c', 'user.email=test@example.invalid',
                        'commit', '-qm', 'fixture'], cwd=self.root, check=True)
        # Always exercise the installed-actionlint branch without depending on
        # the caller's tools or trying to lint the synthetic repository.
        bindir = self.root / 'mock-bin'
        bindir.mkdir()
        self.install_fixture('actionlint.sh', bindir / 'actionlint')
        self.install_fixture('noop.sh', bindir / 'shellcheck')
        self.env = dict(os.environ, PATH=f'{bindir}:{os.environ["PATH"]}')

    def install_fixture(self, name, destination):
        shutil.copy2(FIXTURES / name, destination)
        destination.chmod(0o755)

    def run_runner(self, *args, **settings):
        env = dict(self.env, **settings)
        result = subprocess.run(['bash', str(self.root / 'scripts' / RUNNER.name), *args],
                                cwd=self.root, env=env, text=True, capture_output=True)
        summaries = list(self.root.glob('build/fpga-regression/run.*/summary.tsv'))
        summary = summaries[0].read_text() if summaries else ''
        return result, summary

    def test_fixture_bash_syntax(self):
        for fixture in sorted(FIXTURES.glob('*.sh')):
            with self.subTest(fixture=fixture.name):
                subprocess.run(['bash', '-n', str(fixture)], check=True)

    def test_fast(self):
        result, summary = self.run_runner()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn('PASS\tExisting script regression suite', summary)
        self.assertIn('PASS\tGit revisions and toolchain versions\tbuild-environment.log', summary)
        logs = list(self.root.glob('build/fpga-regression/run.*/build-environment.log'))
        self.assertEqual(len(logs), 1)
        self.assertIn('Mode: fast', logs[0].read_text())
        self.assertNotIn('prepare netlist', summary)
        self.assertIn('PASS\tGitHub Actions workflow lint', summary)
        self.assertIn('PASS\tGitHub Actions embedded shell lint', summary)

    def test_embedded_shell_findings_are_advisory(self):
        result, summary = self.run_runner(MOCK_EMBEDDED_SHELL_STATUS='1')
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn('PASS\tGitHub Actions workflow lint', summary)
        self.assertIn('WARN\tGitHub Actions embedded shell lint: exit 1\tactionlint-shellcheck.log', summary)
        logs = list(self.root.glob('build/fpga-regression/run.*/actionlint-shellcheck.log'))
        self.assertEqual(len(logs), 1)
        self.assertIn('Embedded shell validation', logs[0].read_text())

    def test_workflow_lint_failure_is_mandatory(self):
        result, summary = self.run_runner(MOCK_ACTIONLINT_STATUS='1', MOCK_EMBEDDED_SHELL_STATUS='1')
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn('FAIL\tGitHub Actions workflow lint: exit 1\tactionlint.log', summary)
        self.assertIn('WARN\tGitHub Actions embedded shell lint: exit 1', summary)

    def test_static_failure_does_not_stop_checks(self):
        result, summary = self.run_runner(MOCK_STATIC_STATUS='1')
        self.assertEqual(result.returncode, 1)
        self.assertIn('FAIL\tExisting script regression suite', summary)
        self.assertIn('PASS\tGitHub Actions workflow lint', summary)

    def test_synthesis(self):
        result, summary = self.run_runner('--synthesis')
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(summary.count('prepare netlist'), 5)
        self.assertNotIn('timing PASS', summary)

    def test_route_pass_and_environment(self):
        result, summary = self.run_runner('--route', SWEEP_TEST_INHERITED='bad')
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(summary.count('timing PASS'), 5)

    def test_timing_fail_is_warning(self):
        result, summary = self.run_runner('--route', MOCK_VERDICT='FAIL')
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(summary.count('completed, timing FAIL'), 5)

    def test_strict_timing_fail(self):
        result, summary = self.run_runner('--route', '--require-timing-pass', MOCK_VERDICT='FAIL')
        self.assertEqual(result.returncode, 1)
        self.assertEqual(summary.count('timing FAIL'), 5)

    def test_bad_results(self):
        result, summary = self.run_runner('--route', MOCK_VERDICT='ERROR')
        self.assertEqual(result.returncode, 1)
        self.assertEqual(summary.count('routing/report/packing error'), 5)

    def test_missing_result(self):
        result, summary = self.run_runner('--route', MOCK_NO_RESULT='1')
        self.assertEqual(result.returncode, 1)
        self.assertEqual(summary.count('routing/report/packing error'), 5)

    def test_wrong_seed(self):
        result, summary = self.run_runner('--route', MOCK_WRONG_SEED='1')
        self.assertEqual(result.returncode, 1)
        self.assertEqual(summary.count('routing/report/packing error'), 5)

    def test_missing_clock_data(self):
        result, summary = self.run_runner('--route', MOCK_BAD_CLOCK='1')
        self.assertEqual(result.returncode, 1)
        self.assertEqual(summary.count('routing/report/packing error'), 5)

    def test_prepare_failure(self):
        result, summary = self.run_runner('--route', MOCK_PREPARE_FAILURE='ulx3s-12f')
        self.assertEqual(result.returncode, 1)
        self.assertIn('routing (prepare failed)', summary)
        self.assertEqual(summary.count('timing PASS'), 4)

    def test_monitor_failure(self):
        result, summary = self.run_runner('--route', MOCK_MONITOR_FAILURE='1')
        self.assertEqual(result.returncode, 1)
        self.assertEqual(summary.count('netlist and routing (monitor failed)'), 2)
        self.assertIn('FAIL\tulx4m-serv: prepare monitor: exit 1\tulx4m-serv-monitor.log', summary)
        self.assertIn('FAIL\tulx5m-gs: prepare monitor: exit 1\tulx5m-gs-monitor.log', summary)
        self.assertEqual(summary.count('timing PASS'), 3)

    def test_full(self):
        result, summary = self.run_runner('--full')
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(summary.count('timing PASS'), 13)
        self.assertIn('PASS\tDocumentation (en, fr, hr)', summary)

    def test_invalid_options(self):
        result, _ = self.run_runner('--route', '--synthesis')
        self.assertEqual(result.returncode, 2)


if __name__ == '__main__':
    unittest.main()
