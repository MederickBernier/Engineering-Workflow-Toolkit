"""Failure-mode tests for the source repository's structural check."""

import importlib.util
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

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

    def handoff(self, names):
        text = ("# Resume\n\n<!-- source-snapshot:start -->\nSource snapshot: pending\n"
                "Source files: 0\nLatest change: Initial.\n<!-- source-snapshot:end -->\n")
        snapshot, count = CHECKER.source_snapshot(self.root, names)
        self.write(CHECKER.HANDOFF, CHECKER.refresh_handoff(text, snapshot, count, "Reviewed source changes."))

    def test_handoff_detects_changed_added_removed_and_renamed_source(self):
        self.write("source.py", "value = 1\n")
        names = ["source.py", CHECKER.HANDOFF]
        self.handoff(names)
        self.assertEqual(CHECKER.check_handoff(self.root, names), [])
        self.write("source.py", "value = 2\n")
        self.assertIn("stale", CHECKER.check_handoff(self.root, names)[0])
        self.handoff(names)
        self.write("added.bin", "new source")
        self.assertIn("stale", CHECKER.check_handoff(self.root, names + ["added.bin"])[0])
        (self.root / "source.py").unlink()
        self.assertIn("stale", CHECKER.check_handoff(self.root, names)[0])
        # A tracked deletion and the same deletion after commit are equivalent.
        self.assertEqual(CHECKER.source_snapshot(self.root, names), CHECKER.source_snapshot(self.root, [CHECKER.HANDOFF]))
        self.write("renamed.py", "value = 2\n")
        self.assertIn("stale", CHECKER.check_handoff(self.root, ["renamed.py", CHECKER.HANDOFF])[0])

    def test_handoff_portable_line_endings_self_edits_and_binary_bytes(self):
        path = self.write("requirements.lock", "dependency==1\n")
        binary = self.root / "asset.bin"
        binary.write_bytes(b"\x00\r\n")
        names = ["requirements.lock", "asset.bin", CHECKER.HANDOFF]
        self.handoff(names)
        path.write_bytes(b"dependency==1\r\n")
        self.write(CHECKER.HANDOFF, (self.root / CHECKER.HANDOFF).read_text() + "\nUpdated resume details.\n")
        self.assertEqual(CHECKER.check_handoff(self.root, names), [])
        binary.write_bytes(b"\x00\n")
        self.assertIn("stale", CHECKER.check_handoff(self.root, names)[0])

    def test_handoff_missing_duplicate_blocks_and_empty_note_rejected(self):
        self.assertIn("missing", CHECKER.check_handoff(self.root, [])[0])
        self.handoff([])
        text = (self.root / CHECKER.HANDOFF).read_text()
        for note in ("", "   ", "two\nlines"):
            with self.subTest(note=note), self.assertRaises(ValueError):
                CHECKER.refresh_handoff(text, "unused", 0, note)
        self.write(CHECKER.HANDOFF, text + text)
        self.assertIn("exactly one", CHECKER.check_handoff(self.root, [])[0])

    def test_handoff_rejects_paths_outside_repo_before_reading(self):
        with self.assertRaisesRegex(ValueError, "outside"):
            CHECKER.source_snapshot(self.root, ["../outside.bin"])

    def test_main_repository_check_requires_handoff(self):
        self.write("source.py", "value = 1\n")
        names = ["source.py", CHECKER.HANDOFF]
        with patch.object(CHECKER, "repository_paths", return_value=names):
            self.assertTrue(CHECKER.check(self.root)[1])
            self.handoff(names)
            self.assertEqual(CHECKER.check(self.root)[1], [])


if __name__ == "__main__":
    unittest.main()
