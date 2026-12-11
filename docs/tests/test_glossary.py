# SPDX-License-Identifier: Apache-2.0
#
# Called in scripts/test-readthedocs.sh via:
#
#  PYTHONDONTWRITEBYTECODE=1 "${VENV_PYTHON}" -m unittest discover \
#    -s tests -p 'test_*.py' -v
#
"""Glossary matching, localization parity, and optional Sphinx HTML regression."""

import importlib.util
from html.parser import HTMLParser
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest

DOCS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(DOCS / "_ext"))
from glossary_match import build_matcher


class MatchingTests(unittest.TestCase):
    def test_boundaries_case_alias_and_longest(self):
        catalog = {"ram": ("RAM", ""), "sdram": ("SDRAM", ""),
                   "spi": ("SPI", ""), "flash": ("SPI Flash", ""),
                   "fpga": ("FPGA", ""), "ghidra": ("Ghidra", ""),
                   "wolfboot": ("wolfBoot", ""), "gate": ("Gate", ""),
                   "file": (".bin", ""), "uri": ("URI / URL", "")}
        matcher, groups = build_matcher(catalog, ["Gate"], {"mémoire vive": "RAM"})
        prose = "RAM SDRAM spi SPI flash FPGA fpga Ghidra ghidra wolfBoot wolfboot Gate file.bin /RAM/ SRAM RAM2 URL mémoire vive"
        result = [(m.group(), groups[m.lastgroup]) for m in matcher.finditer(prose)]
        self.assertEqual(result, [("RAM", "ram"), ("SDRAM", "sdram"),
            ("SPI flash", "flash"), ("FPGA", "fpga"), ("Ghidra", "ghidra"),
            ("ghidra", "ghidra"), ("wolfBoot", "wolfboot"), ("URL", "uri"),
            ("mémoire vive", "ram")])

    def test_canonical_beats_alias_and_conflicts(self):
        catalog = {"a": ("Alpha / Beta", ""), "b": ("Beta", ""),
                   "c": ("Gamma / Delta", ""), "d": ("Delta / Epsilon", "")}
        matcher, groups = build_matcher(catalog)
        self.assertEqual([(m.group(), groups[m.lastgroup]) for m in matcher.finditer("Beta Delta Alpha")],
                         [("Beta", "b"), ("Alpha", "a")])

    def test_empty(self):
        self.assertEqual(build_matcher({}), (None, {}))


class SourceTests(unittest.TestCase):
    def test_term_keys_and_ghidra_commands_match(self):
        def terms(path):
            return re.findall(r"(?m)^   (\S[^\n]*)$", path.read_text(encoding="utf-8"))

        def commands(path):
            chunks = path.read_text(encoding="utf-8").split("\n\n")
            return [chunks[i + 1] for i, block in enumerate(chunks[:-1])
                    if re.match(r"^\s*\.\. code-block::", block)]

        for lang in ("fr", "hr"):
            self.assertEqual(terms(DOCS / "glossary.rst"), terms(DOCS / lang / "glossary.rst"))
            for page in ("ghidra-wolfboot.rst", "ghidra-wolfboot-import.rst"):
                self.assertEqual(commands(DOCS / "user-guide" / page),
                                 commands(DOCS / lang / "user-guide" / page))
            for directory in (DOCS, DOCS / lang):
                self.assertIn("ghidra-wolfboot-import", (directory / "user-guide/index.rst").read_text(encoding="utf-8"))
                self.assertIn(":doc:`user-guide/ghidra-wolfboot-import`", (directory / "whats-new.rst").read_text(encoding="utf-8"))


    def test_renode_walkthrough_localization(self):
        # Commands and expected output must not be translated. Collect complete
        # literal blocks, including blank lines inside multi-command examples.
        def code_blocks(text):
            return re.findall(
                r"(?m)^\.\. code-block:: (\S+)\n\n((?: {3}[^\n]*\n|\n(?= {3}))+)",
                text,
            )

        page = "walkthroughs/renode.rst"
        english = (DOCS / page).read_text(encoding="utf-8")
        expected = code_blocks(english)
        self.assertGreaterEqual(len(expected), 15)
        required = {"Renode", "Renode Monitor", "Robot Framework", ".NET",
                    ".repl", ".resc", ".robot", "C#", "Functional simulation",
                    "GPIO_OUT", "CPU probe", "Virtual LED", "Platform description",
                    "Guest", "Instruction cycle", "Mi-V", "PT_LOAD", "sysbus",
                    "Zba", "Zbb", "Zbs", "Pull request (PR)"}
        for directory in (DOCS, DOCS / "fr", DOCS / "hr"):
            with self.subTest(language=directory.name):
                text = (directory / page).read_text(encoding="utf-8")
                self.assertEqual(code_blocks(text), expected)
                self.assertIn("sudo apt install dotnet-runtime-10.0", text)
                self.assertNotIn("sudo apt install dotnet-sdk-10.0", text)
                self.assertIn("47424362161", text)
                glossary = (directory / "glossary.rst").read_text(encoding="utf-8")
                terms = set(re.findall(r"(?m)^   (\S[^\n]*)$", glossary))
                self.assertTrue(required <= terms, required - terms)
                for reference in re.findall(r":term:`([^`]+)`", text):
                    term = reference.rsplit("<", 1)[-1].rstrip(">")
                    self.assertIn(term, terms)
                for reference in re.findall(r":doc:`([^`]+)`", text):
                    target = (DOCS / page).parent / (reference + ".rst")
                    self.assertTrue(target.is_file(), reference)
                self.assertIn("   renode\n", (directory / "walkthroughs/index.rst").read_text(encoding="utf-8"))
                for name in ("index.rst", "whats-new.rst", "glossary.rst"):
                    self.assertIn(":doc:`walkthroughs/renode`", (directory / name).read_text(encoding="utf-8"))


class Links(HTMLParser):
    def __init__(self, html):
        super().__init__()
        self.links = []
        self.feed(html)

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "a":
            self.links.append(attrs)


@unittest.skipUnless(importlib.util.find_spec("sphinx"), "Sphinx is not installed")
class SphinxTests(unittest.TestCase):
    def test_html_and_incremental_update(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            src = root / "src"
            out = root / "html"
            src.mkdir()
            (src / "nested").mkdir()
            (src / "_static").mkdir()
            for name in ("glossary.css", "glossary.js"):
                (src / "_static" / name).write_bytes((DOCS / "_static" / name).read_bytes())
            (src / "conf.py").write_text(
                f"import sys\nsys.path.insert(0, {str(DOCS / '_ext')!r})\n"
                "extensions = ['glossary_autolink']\nproject = 'fixture'\n"
                "html_static_path = ['_static']\n", encoding="utf-8")
            (src / "index.rst").write_text("Home\n====\n\n.. toctree::\n\n   glossary\n   nested/page\n", encoding="utf-8")
            glossary = src / "glossary.rst"
            glossary.write_text("Glossary\n========\n\n.. glossary::\n\n   FPGA\n      Old definition.\n\n   RAM\n      Memory.\n", encoding="utf-8")
            (src / "nested/page.rst").write_text(
                "FPGA heading\n============\n\n"
                "`FPGA <https://example.com>`_ FPGA FPGA. ``FPGA`` SDRAM.\n\n"
                ":term:`RAM` RAM.\n\n.. code-block:: text\n\n   FPGA RAM\n\n"
                ".. rst-class:: no-glossary\n\n   FPGA RAM\n", encoding="utf-8")

            def build():
                subprocess.run([sys.executable, "-m", "sphinx", "-W", "-b", "html", str(src), str(out)],
                               check=True, capture_output=True, text=True)
                return Links((out / "nested/page.html").read_text(encoding="utf-8")).links

            links = build()
            automatic = [a for a in links if "glossary-auto" in a.get("class", "").split()]
            self.assertEqual(len(automatic), 1)
            self.assertEqual(automatic[0]["href"].casefold(), "../glossary.html#term-fpga")
            self.assertEqual(automatic[0]["title"], "Old definition.")
            self.assertTrue(any(a.get("href") == "https://example.com" for a in links))
            self.assertTrue(any(a.get("href", "").casefold().endswith("#term-ram") and a.get("title") == "Memory." for a in links))
            glossary.write_text(glossary.read_text().replace("Old definition.", "New definition."), encoding="utf-8")
            links = build()
            self.assertTrue(any(a.get("title") == "New definition." for a in links))


if __name__ == "__main__":
    unittest.main()
