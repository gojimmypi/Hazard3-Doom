"""Ensure report checks reject missing, duplicated, failed and skipped tests."""
import contextlib
import importlib.util
import io
from pathlib import Path
import tempfile
import unittest
import xml.etree.ElementTree as ET

SPEC = importlib.util.spec_from_file_location(
    'check_robot_results', Path(__file__).resolve().parents[1] / 'tools/check-robot-results.py')
CHECK = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(CHECK)


class RobotReportTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.path = Path(self.temp.name) / 'robot_output.xml'
        self.root = ET.Element('robot')
        self.suite = ET.SubElement(self.root, 'suite')
        for name in sorted(CHECK.EXPECTED):
            test = ET.SubElement(self.suite, 'test', name=name)
            ET.SubElement(test, 'status', status='PASS')

    def check(self):
        ET.ElementTree(self.root).write(self.path)
        with contextlib.redirect_stdout(io.StringIO()):
            CHECK.check(self.path)

    def test_all_pass(self):
        self.check()

    def test_missing_case(self):
        self.suite.remove(self.suite[0])
        with self.assertRaises(ValueError):
            self.check()

    def test_duplicate_case(self):
        self.suite.append(self.suite[0])
        with self.assertRaises(ValueError):
            self.check()

    def test_bad_status(self):
        for state in ('FAIL', 'SKIP', 'NOT RUN'):
            with self.subTest(state=state):
                self.suite[0].find('status').set('status', state)
                with self.assertRaises(ValueError):
                    self.check()

    def test_missing_status(self):
        self.suite[0].remove(self.suite[0].find('status'))
        with self.assertRaises(ValueError):
            self.check()

    def test_malformed_xml(self):
        self.path.write_text('<robot>', encoding='ascii')
        with self.assertRaises(ET.ParseError):
            CHECK.check(self.path)


if __name__ == '__main__':
    unittest.main()
