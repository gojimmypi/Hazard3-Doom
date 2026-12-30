import importlib.util
from pathlib import Path
import tempfile
import unittest

SPEC = importlib.util.spec_from_file_location(
    "por", Path(__file__).resolve().parents[2] / "scripts/check-ulx5m-por-pin.py"
)
por = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(por)


class PorPinTests(unittest.TestCase):
    def check(self, text, func):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "fixture"
            path.write_text(text, encoding="utf-8")
            return func(path)

    def test_unused(self):
        self.assertFalse(self.check('# IO_WA_A3 reserved\nPin_out "led" Loc = "IO_SB_A3";', por.check_ccf))

    def test_all_directions_rejected(self):
        for direction in ("out", "inout", "in"):
            with self.subTest(direction=direction):
                self.assertTrue(self.check(f'Pin_{direction} "renamed" Loc = "IO_WA_A3";', por.check_ccf))

    def test_aliases(self):
        for pad in ("U1", "POR_EN", "io_wa_a3"):
            self.assertTrue(self.check(f'Pin_out "x" Loc = "{pad}";', por.check_ccf))

    def test_multiline(self):
        self.assertTrue(self.check('Pin_out "x"\n Loc = "IO_WA_A3";', por.check_ccf))

    def test_resolved_safe(self):
        self.assertFalse(self.check("Info:     Constraining 'led' to pad 'IO_SB_A3'.\n", por.check_log))

    def test_resolved_reserved(self):
        for pad in ("IO_WA_A3", "U1", "POR_EN"):
            self.assertTrue(self.check(f"Info:     Constraining 'arbitrary$obuf' to pad '{pad}'.\n", por.check_log))

    def test_missing_evidence(self):
        self.assertTrue(self.check("", por.check_log))
        self.assertTrue(self.check("Info: Routing complete.\n", por.check_log))


if __name__ == "__main__":
    unittest.main()
