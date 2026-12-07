import json
import os

from ewt.errors import InvalidInput
from ewt.identity import candidate_snapshot, plan_snapshot, starting_snapshot
from ewt.records import digest
from support import RepositoryCase


class IdentityTests(RepositoryCase):
    def test_bytes_untracked_paths_and_local_inputs_change_identity(self):
        scope, inputs = ["src"], ["tests/test_unit.py"]
        start = starting_snapshot(self.repo, self.base, scope, inputs)
        first = candidate_snapshot(self.repo, self.base, scope, start, inputs)
        self.write("src/mod.py", "value = 2\n")
        second = candidate_snapshot(self.repo, self.base, scope, start, inputs)
        self.assertNotEqual(digest(first), digest(second))
        self.write("src/new.py", "new = True\n")
        third = candidate_snapshot(self.repo, self.base, scope, start, inputs)
        self.assertNotEqual(digest(second), digest(third))
        self.assertIn("src/new.py", [entry["path"] for entry in third["manifest"]])
        self.write("tests/test_unit.py", "# changed verification input\n")
        self.assertNotEqual(digest(third), digest(candidate_snapshot(self.repo, self.base, scope, start, inputs)))

    def test_mode_changes_are_bound(self):
        scope = ["src"]
        start = starting_snapshot(self.repo, self.base, scope)
        before = candidate_snapshot(self.repo, self.base, scope, start)
        if os.name == "nt":
            self.git("update-index", "--chmod=+x", "src/mod.py")
        else:
            path = self.repo / "src/mod.py"
            path.chmod(path.stat().st_mode | 0o111)
        after = candidate_snapshot(self.repo, self.base, scope, start)
        self.assertNotEqual(digest(before), digest(after))
        self.assertEqual(after["manifest"][0]["after"]["mode"], "100755")

    def test_preexisting_changes_and_unrelated_work_preserved(self):
        self.write("unrelated.txt", "User-owned dirty work.\n")
        self.write("src/mod.py", "preexisting = True\n")
        start = starting_snapshot(self.repo, self.base, ["src"])
        snapshot = candidate_snapshot(self.repo, self.base, ["src"], start)
        self.assertEqual(snapshot["manifest"][0]["origin"], "pre-existing-used")
        self.assertEqual((self.repo / "unrelated.txt").read_text(), "User-owned dirty work.\n")
        self.write("unrelated.txt", "Another writer changed this.\n")
        with self.assertRaisesRegex(InvalidInput, "unrelated starting work changed"):
            candidate_snapshot(self.repo, self.base, ["src"], start)

    def test_new_out_of_scope_change_is_not_silently_ignored(self):
        start = starting_snapshot(self.repo, self.base, ["src"])
        self.write("unrelated.txt", "Unknown new change.\n")
        with self.assertRaisesRegex(InvalidInput, "unexplained change"):
            candidate_snapshot(self.repo, self.base, ["src"], start)

    def test_deleted_files_and_mutable_run_logs(self):
        start = starting_snapshot(self.repo, self.base, ["src"])
        (self.repo / "src/mod.py").unlink()
        before = candidate_snapshot(self.repo, self.base, ["src"], start)
        self.assertEqual(before["manifest"][0]["change_type"], "D")
        self.run_write("logs/observation.txt", "Mutable output.\n")
        self.assertEqual(before, candidate_snapshot(self.repo, self.base, ["src"], start))

    def test_mixed_staged_and_unstaged_bytes_rejected(self):
        self.write("src/mod.py", "value = 2\n")
        self.git("add", "--", "src/mod.py")
        self.write("src/mod.py", "value = 3\n")
        with self.assertRaisesRegex(InvalidInput, "staged and unstaged"):
            starting_snapshot(self.repo, self.base, ["src"])

    def test_staged_delete_with_untracked_replacement_is_ambiguous(self):
        self.git("rm", "--cached", "--", "src/mod.py")
        with self.assertRaisesRegex(InvalidInput, "staged deletion"):
            starting_snapshot(self.repo, self.base, ["src"])

    def test_malformed_start_snapshot_rejected(self):
        start = starting_snapshot(self.repo, self.base, ["src"])
        start["entries"][0]["working"]["mode"] = "120000"
        with self.assertRaisesRegex(InvalidInput, "hash/mode"):
            candidate_snapshot(self.repo, self.base, ["src"], start)

    def test_new_nested_instructions_change_plan_requirements(self):
        from ewt.identity import applicable_instructions
        self.write("src/AGENTS.md", "Nested fixture instructions.\n")
        self.assertEqual(applicable_instructions(self.repo, ["src/mod.py"]), {"AGENTS.md", "src/AGENTS.md"})

    def test_mutable_run_scope_and_nonfrozen_inputs_rejected(self):
        with self.assertRaisesRegex(InvalidInput, "mutable run records"):
            starting_snapshot(self.repo, self.base, [".engineering/runs"])
        with self.assertRaisesRegex(InvalidInput, "must be frozen"):
            starting_snapshot(self.repo, self.base, ["src"], [f".engineering/runs/{self.run_id}/state.json"])
        name = f".engineering/runs/{self.run_id}/inputs/fixture.txt"
        self.write(name, "Approved frozen fixture input.\n")
        start = starting_snapshot(self.repo, self.base, ["src"], [name])
        snapshot = candidate_snapshot(self.repo, self.base, ["src"], start, [name])
        self.assertIn(name, [item["path"] for item in snapshot["manifest"]])

    def test_unborn_or_mismatched_base_fails_safely(self):
        with self.assertRaises(InvalidInput):
            starting_snapshot(self.repo, "0" * 40, ["src"])
        start = starting_snapshot(self.repo, self.base, ["src"])
        start["base_revision"] = "0" * 40
        with self.assertRaisesRegex(InvalidInput, "base disagrees"):
            candidate_snapshot(self.repo, self.base, ["src"], start)

    def test_plan_normalizes_lf_and_binds_policy_and_instructions(self):
        self.make_candidate()
        first = plan_snapshot(self.repo, self.contract, "Plan\r\n", ["AGENTS.md"])
        same = plan_snapshot(self.repo, self.contract, "Plan\n", ["AGENTS.md"])
        self.assertEqual(digest(first), digest(same))
        self.write("AGENTS.md", "Changed instructions.\n")
        self.assertNotEqual(digest(first), digest(plan_snapshot(self.repo, self.contract, "Plan\n", ["AGENTS.md"])))
