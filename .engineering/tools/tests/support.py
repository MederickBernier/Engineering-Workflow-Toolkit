"""Disposable repositories and explicitly injected records for validator tests."""

import copy
import json
from pathlib import Path
import subprocess
import tempfile
import unittest

from ewt.identity import candidate_snapshot, plan_snapshot, starting_snapshot
from ewt.records import digest
from ewt.validation import PHASES

SOURCE = Path(__file__).resolve().parents[3]


class RepositoryCase(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory(prefix="ewt-core-test-")
        self.repo = Path(self.directory.name).resolve()
        self.assertEqual(self.repo.parent, Path(tempfile.gettempdir()).resolve())
        self.assertTrue(self.repo.name.startswith("ewt-core-test-"))
        self.addCleanup(self.directory.cleanup)
        self.write(".gitignore", "/.engineering/runs/\n__pycache__/\n")
        self.write("AGENTS.md", "Fixture instructions.\n")
        self.write("README.md", "Fixture.\n")
        self.write("src/mod.py", "value = 1\n")
        self.write("tests/test_unit.py", "# Retained verification input; never executed by these fixtures.\n")
        self.write("unrelated.txt", "Original unrelated work.\n")
        self.policy = json.loads((SOURCE / ".engineering/policy.json").read_text(encoding="utf-8"))
        self.policy["edit_roots"] = ["src", "tests", "README.md"]
        self.policy["approvers"] = {role: ["owner"] for role in self.policy["approvers"]}
        self.policy["checks"] = {"unit": {"argv": ["python", "-m", "unittest", "discover", "-s", "tests"],
                                          "cwd": ".", "timeout_seconds": 30, "requires_tests": True}}
        for tier in self.policy["tiers"].values():
            tier["required_checks"] = ["unit"]
        self.save(".engineering/policy.json", self.policy)
        self.git("init", "-q")
        self.git("add", "--all")
        self.git("-c", "user.name=EWT fixture", "-c", "user.email=fixture@example.invalid",
                 "-c", "commit.gpgsign=false", "-c", "core.hooksPath=" + str(self.repo / "no-hooks"),
                 "commit", "-qm", "fixture baseline")
        self.base = self.git("rev-parse", "HEAD").decode().strip()
        self.run_id = "ewt-test-01"
        self.run = self.repo / ".engineering/runs" / self.run_id
        self.run.mkdir(parents=True)
        self.state = json.loads((SOURCE / ".engineering/fixtures/initial-state.json").read_text(encoding="utf-8"))
        self.state.update(run_id=self.run_id, ticket_id="TEST-1", updated_at="2026-01-15T16:00:00Z")
        self.run_write("ticket.md", "Injected test ticket, not a live request.\n")
        self.run_write("discovery.md", "Injected fixture writer/provenance; no human authority is established.\n")
        self.flush_state()

    def git(self, *args):
        result = subprocess.run(["git", *args], cwd=self.repo, capture_output=True, timeout=10)
        if result.returncode:
            raise AssertionError(result.stderr.decode(errors="replace"))
        return result.stdout

    def write(self, name, value):
        path = self.repo / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(value, encoding="utf-8", newline="\n")
        return path

    def save(self, name, value):
        return self.write(name, json.dumps(value, ensure_ascii=False, indent=2) + "\n")

    def run_write(self, name, value):
        return self.write(f".engineering/runs/{self.run_id}/{name}", value)

    def run_save(self, name, value):
        return self.save(f".engineering/runs/{self.run_id}/{name}", value)

    def flush_state(self):
        self.run_save("state.json", self.state)

    def make_candidate(self, tier="T2", checkpoints=None):
        self.contract = json.loads((SOURCE / ".engineering/fixtures/mapper-contract.json").read_text(encoding="utf-8"))
        self.contract.update(ticket_id="TEST-1", tier=tier)
        self.contract["scope"]["paths"] = ["src/mod.py"]
        self.contract["criteria"] = [{"id": "AC1", "statement": "Injected criterion.", "check_ids": ["unit"]}]
        self.contract["risks"] = []
        self.contract["checkpoints"] = checkpoints or []
        self.run_save("contract.json", self.contract)
        self.run_write("plan.md", "Injected bounded plan.\n")
        self.context = {"schema_version": "0.1.0", "writer": "implementer", "writer_context": "session-a",
                        "instruction_paths": ["AGENTS.md"], "verification_inputs": ["tests/test_unit.py"],
                        "snapshots": {"start": "snapshots/start.json", "plan": "snapshots/plan.json",
                                      "candidate": "snapshots/candidate.json"}}
        start = starting_snapshot(self.repo, self.base, self.contract["scope"]["paths"], self.context["verification_inputs"])
        self.run_save("snapshots/start.json", start)
        self.write("src/mod.py", "value = 2\n")
        plan = plan_snapshot(self.repo, self.contract, "Injected bounded plan.\n", ["AGENTS.md"])
        candidate = candidate_snapshot(self.repo, self.base, self.contract["scope"]["paths"], start,
                                       self.context["verification_inputs"])
        self.run_save("snapshots/plan.json", plan)
        self.run_save("snapshots/candidate.json", candidate)
        self.run_save("context.json", self.context)
        self.state.update(sequence=5, current_phase="verify", completed_phases=PHASES[:5], tier=tier,
                          base_revision=self.base, plan_digest=digest(plan), candidate=digest(candidate))
        self.evidence = {"schema_version": "0.1.0", "run_id": self.run_id, "checks": [], "criteria": [], "reviews": []}
        self.run_save("evidence.json", self.evidence)
        self.flush_state()

    def review(self, review_id="R1", verdict="pass", findings=None, candidate=None, mode="independent"):
        record = {"id": review_id, "candidate": candidate or self.state["candidate"], "mode": mode,
                  "reviewer": "peer" if mode == "independent" else "implementer",
                  "at": "2026-01-15T15:02:00Z", "source_ref": f"sources/{review_id}.json",
                  "verdict": verdict, "findings": findings or []}
        source = {key: value for key, value in record.items() if key != "source_ref"}
        source.update(origin="Injected fixture response, not a real review",
                      reviewer_context="peer-session" if mode == "independent" else "session-a")
        self.run_save(record["source_ref"], source)
        return record

    def make_ready(self, tier="T2", checkpoints=None):
        self.make_candidate(tier, checkpoints)
        self.state.update(sequence=8, current_phase="delivery", completed_phases=PHASES[:7], status="READY_FOR_REVIEW")
        self.state["approvals"] = [{"gate": "plan", "subject": "implementation-plan", "digest": self.state["plan_digest"],
                                    "outcome": "approved", "actor": "policy", "at": "2026-01-15T14:40:00Z",
                                    "source_ref": "repo:.engineering/policy.json#/tiers/" + tier}]
        self.evidence["checks"] = [{"id": "E1", "check_id": "unit", "stage": "candidate", "snapshot": self.state["candidate"],
                                    **{key: self.policy["checks"]["unit"][key] for key in ("argv", "cwd")},
                                    "started_at": "2026-01-15T15:00:00Z", "ended_at": "2026-01-15T15:01:00Z",
                                    "exit_code": 0, "counts": {"passed": 1, "failed": 0, "skipped": 0},
                                    "result": "passed", "log_ref": "logs/E1.txt", "criterion_ids": ["AC1"],
                                    "notes": "Injected observation, no command executed."}]
        self.run_write("logs/E1.txt", "Injected fixture output.\n")
        self.evidence["criteria"] = [{"id": "AC1", "candidate": self.state["candidate"], "result": "satisfied",
                                      "evidence_ids": ["E1"], "notes": "Injected assessment."}]
        self.evidence["reviews"] = [self.review()]
        self.run_save("evidence.json", self.evidence)
        for name in ("delivery.md", "pr-draft.md"):
            self.run_write(name, "Injected local output.\n" + self.state["candidate"] + "\n" + self.state["plan_digest"] + "\n")
        self.flush_state()

    def errors(self):
        from ewt.validation import validate_run
        return validate_run(self.repo, self.run_id)

    def assertInvalid(self, text):
        errors = self.errors()
        self.assertTrue(any(text in error for error in errors), errors)
