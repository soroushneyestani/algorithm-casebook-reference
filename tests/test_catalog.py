import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

from casebook.catalog import REQUIRED_SECTIONS, load_catalog, validate


class CatalogTests(unittest.TestCase):
    def setUp(self):
        temporary = TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.row = {"case_id": "sample_case", "title": "Sample",
                    "pattern": "Example", "difficulty": "Foundational"}
        self.write_rows([self.row])
        self.write("docs/CASEBOOK_INDEX.md", "[Case](../cases/sample_case.md)")
        self.write("docs/ENGINEERING_DEFENSE.md", "Reflect on sample_case.")
        self.write("docs/PRACTICE_PROTOCOL.md", "Record the declared rules.")
        self.write("docs/ASSESSMENT_RUBRIC.md", "Cite evidence for each score.")
        self.write("casebook/solutions/sample_case.py", "def baseline(): pass\ndef optimized(): pass\n")
        self.write("tests/test_sample_case.py", "import unittest\n")
        sections = "\n".join(f"## {name}\nSample body." for name in REQUIRED_SECTIONS)
        self.markdown = ("# Sample\n" + sections + "\n"
                         "[Source](../casebook/solutions/sample_case.py) "
                         "[Tests](../tests/test_sample_case.py)")
        self.write("cases/sample_case.md", self.markdown)

    def write(self, name, content):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")

    def write_rows(self, rows):
        self.write("catalog.json", json.dumps(rows))

    def test_valid_local_links_and_case(self):
        self.write("README.md", "[Reasoning](cases/sample_case.md#reasoning)")
        self.assertEqual(validate(self.root), (1, 4))

    def test_duplicate_case_ids(self):
        self.write_rows([self.row, self.row])
        with self.assertRaisesRegex(ValueError, "Duplicate case ID"):
            load_catalog(self.root)

    def test_duplicate_json_fields(self):
        self.write("catalog.json", '[{"case_id":"first","case_id":"second"}]')
        with self.assertRaisesRegex(ValueError, "Duplicate JSON fields"):
            load_catalog(self.root)

    def test_invalid_slug_difficulty_and_shape(self):
        for row in (None, {}, self.row | {"case_id": "../outside"},
                    self.row | {"difficulty": "Unrated"}, self.row | {"title": ""}):
            with self.subTest(row=row):
                self.write_rows([row])
                with self.assertRaises(ValueError):
                    load_catalog(self.root)

    def test_missing_case_sections(self):
        self.write("cases/sample_case.md", self.markdown.replace("## Complexity", "## Cost"))
        with self.assertRaisesRegex(ValueError, "Missing case section"):
            validate(self.root)

    def test_missing_solution_or_tests(self):
        (self.root / "tests/test_sample_case.py").unlink()
        with self.assertRaisesRegex(ValueError, "Missing documentation, source or tests"):
            validate(self.root)

    def test_missing_entry_point(self):
        self.write("casebook/solutions/sample_case.py", "def baseline(): pass\n")
        with self.assertRaisesRegex(ValueError, "Missing solution entry point"):
            validate(self.root)

    def test_broken_local_links_and_anchors(self):
        for target in ("missing.md", "cases/sample_case.md#cost", "../outside.md", "/absolute"):
            with self.subTest(target=target):
                self.write("README.md", f"[Link]({target})")
                with self.assertRaises(ValueError):
                    validate(self.root)

    def test_wrong_worksheet_case(self):
        self.write("docs/ENGINEERING_DEFENSE.md", "Reflect on a different case.")
        with self.assertRaisesRegex(ValueError, "Missing index or defense worksheet"):
            validate(self.root)

    def test_uncataloged_case_document(self):
        self.write("cases/stray.md", "# Stray")
        with self.assertRaisesRegex(ValueError, "inventory differ"):
            validate(self.root)

    def test_browse_and_reject_unknown_suite_via_cli(self):
        listing = subprocess.run([sys.executable, "-B", "-m", "casebook", "list",
                                  "--by", "difficulty"],
                                 capture_output=True, check=True, text=True, encoding="utf-8")
        rows = [line.split("\t") for line in listing.stdout.splitlines()]
        self.assertEqual(len(rows), len(load_catalog()))
        self.assertEqual([row[2] for row in rows], sorted(row[2] for row in rows))
        invalid = subprocess.run([sys.executable, "-B", "-m", "casebook", "test",
                                  "unknown_case"],
                                 capture_output=True, check=False, text=True, encoding="utf-8")
        self.assertEqual(invalid.returncode, 2)
        self.assertIn("Unknown case", invalid.stderr)
