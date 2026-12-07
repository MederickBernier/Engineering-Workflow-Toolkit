"""Failure-mode tests for the source repository's structural check."""

import importlib.util
from pathlib import Path
import tempfile
import unittest

SPEC = importlib.util.spec_from_file_location(
    "check_repository", Path(__file__).resolve().parents[1] / "check_repository.py")
CHECKER = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(CHECKER)


class RepositoryCheckTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory(prefix="ewt-repository-check-")
        self.root = Path(self.directory.name).resolve()
        self.assertEqual(self.root.parent, Path(tempfile.gettempdir()).resolve())
        self.assertTrue(self.root.name.startswith("ewt-repository-check-"))
        self.addCleanup(self.directory.cleanup)

    def write(self, name, content):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
        return path

    def test_duplicate_json_keys_rejected(self):
        path = self.write("record.json", '{"id":1,"id":2}')
        with self.assertRaisesRegex(ValueError, "duplicate JSON key"):
            CHECKER.load_json(path)

    def test_nonfinite_json_rejected(self):
        for value in ("NaN", "Infinity", "-Infinity"):
            with self.subTest(value=value):
                path = self.write("record.json", '{"value":' + value + '}')
                with self.assertRaisesRegex(ValueError, "non-finite"):
                    CHECKER.load_json(path)

    def test_valid_unicode_json(self):
        path = self.write("record.json", '{"label":"é", "count":2}')
        self.assertEqual(CHECKER.load_json(path), {"label": "é", "count": 2})

    def test_existing_file_and_anchor(self):
        self.write("target.md", "# Ticket review\n")
        path = self.write("source.md", "[review](target.md#ticket-review)\n")
        self.assertEqual(CHECKER.check_markdown(path, self.root), [])

    def test_missing_file_reported(self):
        path = self.write("source.md", "[missing](absent.md)\n")
        self.assertIn("missing link target", CHECKER.check_markdown(path, self.root)[0])

    def test_missing_anchor_reported(self):
        self.write("target.md", "# Ticket review\n")
        path = self.write("source.md", "[review](target.md#absent)\n")
        self.assertIn("missing heading anchor", CHECKER.check_markdown(path, self.root)[0])

    def test_directory_link_allowed_without_fragment(self):
        (self.root / "schemas").mkdir()
        path = self.write("source.md", "[schemas](schemas/)\n")
        self.assertEqual(CHECKER.check_markdown(path, self.root), [])

    def test_traversal_link_rejected(self):
        path = self.write("source.md", "[outside](../outside.md)\n")
        self.assertIn("escapes repository", CHECKER.check_markdown(path, self.root)[0])

    def test_external_links_are_not_fetched(self):
        path = self.write("source.md", "[external](https://example.invalid/page)\n")
        self.assertEqual(CHECKER.check_markdown(path, self.root), [])

    def test_links_and_headings_in_fences_are_ignored(self):
        text = "```md\n# Not a heading\n[example](missing.md)\n```\n# Actual\n"
        path = self.write("source.md", text)
        self.assertEqual(CHECKER.check_markdown(path, self.root), [])
        self.assertEqual(CHECKER.anchors(text), {"actual"})

    def test_unclosed_fence_rejected(self):
        with self.assertRaisesRegex(ValueError, "unclosed"):
            CHECKER.prose("```python\nexample\n")

    def test_repeated_heading_suffixes(self):
        self.assertEqual(CHECKER.anchors("# Review\n# Review\n"), {"review", "review-1"})


if __name__ == "__main__":
    unittest.main()
