import json
import os
from pathlib import Path
import tempfile
import unittest
from types import SimpleNamespace
from unittest.mock import patch

from ewt.errors import InvalidInput
from ewt.paths import normalized, reference, safe_path, within
from ewt.records import canonical_bytes, digest, load_json, read_record, schema_errors
from support import RepositoryCase, SOURCE


class CanonicalTests(unittest.TestCase):
    def test_unicode_keys_and_array_order(self):
        self.assertEqual(canonical_bytes({"b": [2, 1], "a": "é"}), '{"a":"é","b":[2,1]}'.encode("utf-8"))
        self.assertEqual(digest({"b": 1, "a": 2}), digest({"a": 2, "b": 1}))
        self.assertNotEqual(digest([1, 2]), digest([2, 1]))

    def test_floats_and_custom_types_rejected_recursively(self):
        for value in (1.0, float("nan"), {"a": [0.5]}, (1, 2), {1: "x"}):
            with self.subTest(value=value), self.assertRaises(InvalidInput):
                canonical_bytes(value)

    def test_original_schema_fixtures_validate_with_formats(self):
        for kind in ("policy", "contract", "state", "evidence"):
            read_record(SOURCE / f".engineering/fixtures/mapper-{kind}.json", kind)
        read_record(SOURCE / ".engineering/fixtures/initial-state.json", "state")


class RecordsPathsTests(RepositoryCase):
    def test_duplicate_key_is_rejected_at_any_depth(self):
        path = self.run_write("duplicate.json", '{"a":{"x":1,"x":2}}')
        with self.assertRaisesRegex(InvalidInput, "duplicate JSON key"):
            load_json(path)

    def test_nonfinite_and_decimal_record_numbers_rejected(self):
        for number in ("1.0", "NaN", "Infinity"):
            path = self.run_write("bad.json", '{"count":' + number + '}')
            with self.assertRaises(InvalidInput):
                load_json(path)

    def test_unknown_version_and_fields_rejected(self):
        self.state["schema_version"] = "9.0.0"
        self.flush_state()
        with self.assertRaisesRegex(InvalidInput, "supported version"):
            self.errors()
        self.state["schema_version"] = "0.1.0"
        self.state["unexpected"] = True
        self.flush_state()
        with self.assertRaisesRegex(InvalidInput, "Additional properties"):
            self.errors()

    def test_invalid_and_non_utc_timestamps_rejected(self):
        for stamp in ("2026-02-30T12:00:00Z", "2026-01-01", "2026-01-01T12:00:00+02:00"):
            self.state["updated_at"] = stamp
            self.assertTrue(schema_errors(self.state, "state"), stamp)

    def test_path_bypasses_rejected_on_every_platform(self):
        for path in ("../outside", "a/../b", "C:relative", "C:/absolute", "/absolute", "\\\\host\\share", "a\\b",
                     "a//b", "a/./b", "x:stream", "NUL.txt", "name.", "name "):
            with self.subTest(path=path), self.assertRaises(InvalidInput):
                normalized(path)

    def test_scope_matching_uses_components(self):
        self.assertTrue(within("src/mod.py", ["src"]))
        self.assertFalse(within("src-elsewhere/mod.py", ["src"]))
        self.assertFalse(within("src", ["src/mod.py"]))

    def test_root_dot_only_for_cwd(self):
        self.assertEqual(safe_path(self.repo, ".", allow_root=True), self.repo)
        with self.assertRaises(InvalidInput):
            safe_path(self.repo, ".")

    def test_reference_missing_unknown_scheme_and_bad_pointer(self):
        for value in ("absent.md", "https://example.invalid/ticket", "fixture:D1", "repo:../outside"):
            with self.subTest(value=value), self.assertRaises(InvalidInput):
                reference(self.repo, self.run, value)
        self.assertEqual(reference(self.repo, self.run, "repo:.engineering/policy.json#/tiers/T1"),
                         self.repo / ".engineering/policy.json")
        with self.assertRaises(InvalidInput):
            reference(self.repo, self.run, "repo:.engineering/policy.json#/tiers/absent")

    def test_symlink_component_rejected_when_available(self):
        link = self.repo / "linked"
        try:
            link.symlink_to(self.repo / "src", target_is_directory=True)
        except OSError as exc:
            self.skipTest(f"symlink creation unavailable: {exc}")
        with self.assertRaisesRegex(InvalidInput, "symlink/junction"):
            safe_path(self.repo, "linked/mod.py")

    def test_reparse_metadata_rejected_without_needing_link_privileges(self):
        original = Path.lstat
        def inspect(path, *args, **kwargs):
            info = original(path, *args, **kwargs)
            if path == self.repo / "src":
                return SimpleNamespace(st_mode=info.st_mode, st_file_attributes=0x400)
            return info
        with patch.object(Path, "lstat", inspect):
            with self.assertRaisesRegex(InvalidInput, "reparse"):
                safe_path(self.repo, "src/mod.py")

    def test_json_pointer_array_indices_cannot_use_python_negative_aliases(self):
        self.run_save("array.json", ["only"])
        for fragment in ("/-1", "/00", "/+0", "/~2"):
            with self.subTest(fragment=fragment), self.assertRaises(InvalidInput):
                reference(self.repo, self.run, "array.json#" + fragment)
        reference(self.repo, self.run, "array.json#/0")

    def test_external_schema_reference_is_rejected_without_fetch(self):
        import ewt.records as records
        schema = json.loads((SOURCE / ".engineering/schemas/policy.schema.json").read_text(encoding="utf-8"))
        schema["properties"]["schema_version"] = {"$ref": "https://example.invalid/schema"}
        self.save("local-schemas/policy.schema.json", schema)
        with patch.object(records, "SCHEMAS", self.repo / "local-schemas"):
            with self.assertRaisesRegex(InvalidInput, "local fragment"):
                records.schema_errors(self.policy, "policy")

    def test_dangling_internal_schema_reference_is_actionable(self):
        import ewt.records as records
        schema = json.loads((SOURCE / ".engineering/schemas/policy.schema.json").read_text(encoding="utf-8"))
        schema["properties"]["schema_version"] = {"$ref": "#/$defs/absent"}
        self.save("local-schemas/policy.schema.json", schema)
        with patch.object(records, "SCHEMAS", self.repo / "local-schemas"):
            with self.assertRaisesRegex(InvalidInput, "JSON pointer"):
                records.schema_errors(self.policy, "policy")
