"""Real record writes/process contention; all approval/review sources are injected."""

import copy
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import subprocess
import sys
import time
from unittest.mock import patch

from ewt import journal, storage
from ewt.checkpoint import bundle, checkpoint, recover_lock
from ewt.errors import Blocked, InvalidInput
from ewt.identity import candidate_snapshot, index, working_identity
from ewt.records import bytes_digest, digest, load_json
from ewt.validation import PHASES, RunValidator
from support import RepositoryCase, SOURCE


class CheckpointTests(RepositoryCase):
    def current(self):
        return load_json(self.run / "state.json")

    def proposal(self, **changes):
        value = self.current()
        value.update(changes)
        if "current_phase" in changes and "completed_phases" not in changes:
            value["completed_phases"] = PHASES[:PHASES.index(value["current_phase"])]
        self.run_save("proposal.json", value)
        return value

    def step(self, *, decision_file=None, adopt_current=None, fault=None, **changes):
        old = self.current()
        self.proposal(**changes)
        result = checkpoint(self.repo, self.run_id, old["sequence"], "proposal.json",
                            decision_file=decision_file, adopt_current=adopt_current, _fault=fault)
        self.state = result
        return result

    def control(self, action, **bindings):
        old = self.current()
        value = {"schema_version": "0.1.0", "run_id": self.run_id, "sequence": old["sequence"],
                 "state_digest": digest(old), "action": action, "actor": "owner",
                 "at": datetime.now(timezone.utc).isoformat(), "origin": "Injected fixture owner decision",
                 "reason": "Reviewed disposable test inputs.", **bindings}
        name = f"sources/control-{action}-{old['sequence']}.json"
        self.run_save(name, value)
        return name

    def adopt(self):
        validator = RunValidator(self.repo, self.run_id, managed=False)
        self.assertEqual(validator.validate(), [])
        filename = self.control("adopt-current", bundle_digest=digest(bundle(validator)))
        return self.step(adopt_current=filename)

    def source(self, approval):
        self.run_save(approval["source_ref"], {key: value for key, value in approval.items() if key != "source_ref"} |
                      {"origin": "Injected fixture approval, not a real human decision"})

    def child(self, fault_code="", expect=0):
        script = f"""import os,sys,time
from pathlib import Path
sys.path.insert(0, {str(SOURCE / '.engineering/tools')!r})
from ewt.checkpoint import checkpoint
def fault(stage):
{fault_code or '    pass'}
checkpoint(Path({str(self.repo)!r}), {self.run_id!r}, {expect}, 'proposal.json', _fault=fault)
"""
        return subprocess.Popen([sys.executable, "-c", script], stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                text=True, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))

    def wait_signal(self, path, process):
        deadline = time.monotonic() + 8
        while not path.exists() and time.monotonic() < deadline:
            if process.poll() is not None:
                self.fail("child stopped before signal: " + process.communicate()[1])
            time.sleep(0.02)
        self.assertTrue(path.exists(), "child did not reach the barrier")

    def test_single_commit_increments_once_and_preserves_proposal(self):
        proposed = self.proposal(current_phase="discovery")
        raw = (self.run / "proposal.json").read_bytes()
        result = checkpoint(self.repo, self.run_id, 0, "proposal.json")
        self.assertEqual(result["sequence"], 1)
        self.assertEqual(result["current_phase"], "discovery")
        self.assertEqual((self.run / "proposal.json").read_bytes(), raw)
        self.assertEqual(self.errors(), [])
        with self.assertRaisesRegex(Blocked, "stale sequence"):
            checkpoint(self.repo, self.run_id, 0, "proposal.json")
        self.assertEqual(self.current()["sequence"], 1)

    def test_schema_failure_leaves_state_and_proposal_untouched(self):
        before = (self.run / "state.json").read_bytes()
        self.run_write("proposal.json", '{"schema_version":"0.1.0","schema_version":"0.1.0"}')
        proposed = (self.run / "proposal.json").read_bytes()
        with self.assertRaisesRegex(InvalidInput, "duplicate JSON"):
            checkpoint(self.repo, self.run_id, 0, "proposal.json")
        self.assertEqual((self.run / "state.json").read_bytes(), before)
        self.assertEqual((self.run / "proposal.json").read_bytes(), proposed)
        self.assertEqual(list(self.run.glob(".ewt/checkpoints/*.json")), [])

    def test_proposal_sequence_and_time_are_owned_by_writer(self):
        self.proposal(sequence=1)
        with self.assertRaisesRegex(InvalidInput, "leave proposal"):
            checkpoint(self.repo, self.run_id, 0, "proposal.json")
        self.proposal(updated_at="2026-01-15T16:01:00Z")
        with self.assertRaisesRegex(InvalidInput, "leave proposal"):
            checkpoint(self.repo, self.run_id, 0, "proposal.json")

    def test_paths_and_committed_state_alias_rejected(self):
        for name in ("../outside.json", "C:relative.json", "C:/absolute.json", "state.json", ".ewt/writer.lock"):
            with self.subTest(name=name), self.assertRaises(InvalidInput):
                checkpoint(self.repo, self.run_id, 0, name)
        self.assertEqual(self.current()["sequence"], 0)

    def test_phase_skip_and_ticket_reassignment_rejected(self):
        with self.assertRaisesRegex(InvalidInput, "skip forward"):
            self.step(current_phase="impact", base_revision=self.base)
        with self.assertRaisesRegex(InvalidInput, "identity are immutable"):
            self.step(ticket_id="OTHER")

    def test_discovery_needs_base_before_completion_and_base_stays_fixed(self):
        self.step(current_phase="discovery")
        with self.assertRaisesRegex(Blocked, "actual Git base"):
            self.step(current_phase="impact")
        self.step(current_phase="impact", base_revision=self.base)
        with self.assertRaisesRegex(InvalidInput, "recorded Git base"):
            self.step(base_revision=None)

    def test_waiting_decision_requires_explicit_answer_before_resumption(self):
        self.run_write("questions/D1.md", "Injected material question.\n")
        decision = {"id": "D1", "category": "A2", "question": "Which behavior?", "evidence_refs": ["ticket.md"],
                    "blocking": True, "resolution": None}
        self.step(status="WAITING_FOR_INPUT", decisions=[decision], blocker={
            "reason": "D1 pending", "resume_when": "Owner answers D1", "reference": "questions/D1.md"})
        with self.assertRaisesRegex(Blocked, "explicit answers"):
            self.step(status="IN_PROGRESS", blocker=None)
        resolution = {"answer": "Choose A.", "actor": "owner", "at": storage.now(), "source_ref": "sources/D1.json"}
        self.run_save("sources/D1.json", {key: value for key, value in resolution.items() if key != "source_ref"} |
                      {"origin": "Injected fixture answer"})
        decision["resolution"] = resolution
        self.step(status="IN_PROGRESS", decisions=[decision], blocker=None)
        with self.assertRaisesRegex(InvalidInput, "decision history changed"):
            revised = dict(decision, question="Rewrite the old question")
            self.step(decisions=[revised])

    def test_cancel_and_terminal_run_need_explicit_bound_decision(self):
        with self.assertRaisesRegex(Blocked, "retained control decision"):
            self.step(status="CANCELLED")
        filename = self.control("cancel")
        self.step(status="CANCELLED", decision_file=filename)
        self.assertEqual(self.errors(), [])
        with self.assertRaisesRegex(Blocked, "terminal runs"):
            self.step(status="IN_PROGRESS")

    def test_risk_downgrade_needs_specific_owner_decision(self):
        self.step(tier="T3")
        with self.assertRaisesRegex(InvalidInput, "risk tier cannot be cleared"):
            self.step(tier=None)
        with self.assertRaisesRegex(Blocked, "risk-downgrade"):
            self.step(tier="T2")
        filename = self.control("risk-downgrade", from_tier="T3", to_tier="T2")
        self.step(tier="T2", decision_file=filename)
        self.assertEqual(self.current()["tier"], "T2")

    def test_invalid_control_actor_cannot_cancel(self):
        filename = self.control("cancel")
        value = load_json(self.run / filename)
        value["actor"] = "not-an-owner"
        self.run_save(filename, value)
        with self.assertRaisesRegex(InvalidInput, "actor is not authorized"):
            self.step(status="CANCELLED", decision_file=filename)

    def test_existing_manual_run_needs_explicit_reviewed_adoption(self):
        self.make_ready()
        with self.assertRaisesRegex(Blocked, "adopt-current"):
            self.step()
        self.adopt()
        self.assertEqual(self.current()["sequence"], 9)
        self.assertEqual(self.errors(), [])

    def test_append_history_and_immutable_log_are_preserved(self):
        self.make_ready()
        self.adopt()
        before = (self.run / "state.json").read_bytes()
        changed = copy.deepcopy(self.evidence)
        changed["checks"][0]["notes"] = "Rewritten past observation"
        self.run_save("evidence.json", changed)
        with self.assertRaisesRegex(InvalidInput, "check history"):
            self.step()
        self.assertEqual((self.run / "state.json").read_bytes(), before)
        self.run_save("evidence.json", self.evidence)
        self.run_write("logs/E1.txt", "Changed already-credited log.\n")
        with self.assertRaisesRegex(InvalidInput, "immutable artifact"):
            self.step()

    def test_proposed_ready_cannot_jump_straight_to_accepted(self):
        self.make_ready()
        self.state.update(status="IN_PROGRESS")
        self.flush_state()
        validator = RunValidator(self.repo, self.run_id, managed=False)
        name = self.control("adopt-current", bundle_digest=digest(bundle(validator)))
        # A valid final grant does not waive the prior READY_FOR_REVIEW transition.
        grant = {"gate": "final", "subject": "candidate", "digest": self.state["candidate"], "outcome": "approved",
                 "actor": "owner", "at": storage.now(), "source_ref": "sources/final.json"}
        self.source(grant)
        with self.assertRaisesRegex(Blocked, "only from ready"):
            self.step(status="ACCEPTED", approvals=self.state["approvals"] + [grant], adopt_current=name)

    def test_ready_acceptance_preserves_subject_and_records_final_grant(self):
        self.make_ready()
        self.adopt()
        state = self.current()
        grant = {"gate": "final", "subject": "candidate", "digest": state["candidate"], "outcome": "approved",
                 "actor": "owner", "at": storage.now(), "source_ref": "sources/final.json"}
        self.source(grant)
        self.step(status="ACCEPTED", approvals=state["approvals"] + [grant])
        self.assertEqual(self.errors(), [])

    def test_authoritative_artifact_and_proposal_races_preserve_old_state(self):
        self.step()
        original = (self.run / "state.json").read_bytes()
        def mutate(stage):
            if stage == "validated":
                self.run_write("discovery.md", "Another writer's changed notes.\n")
        with self.assertRaisesRegex(Blocked, "changed during validation"):
            self.step(fault=mutate)
        self.assertEqual((self.run / "state.json").read_bytes(), original)
        self.assertEqual((self.run / "discovery.md").read_text(), "Another writer's changed notes.\n")
        def change_proposal(stage):
            if stage == "before_replace":
                self.run_write("proposal.json", "Another writer's proposal.\n")
        with self.assertRaisesRegex(Blocked, "proposal changed"):
            self.step(fault=change_proposal)
        self.assertEqual((self.run / "state.json").read_bytes(), original)

    def test_failed_replace_and_controlled_interruption_leave_retryable_orphans(self):
        original = (self.run / "state.json").read_bytes()
        actual = storage.os.replace
        def fail_state(source, destination):
            if Path(destination).name == "state.json":
                raise OSError("Injected state replacement failure")
            return actual(source, destination)
        with patch("ewt.storage.os.replace", fail_state):
            with self.assertRaisesRegex(OSError, "Injected"):
                self.step()
        self.assertEqual((self.run / "state.json").read_bytes(), original)
        self.assertTrue(list(self.run.glob("state.json.*.tmp")))
        self.assertEqual(self.errors(), [])
        def interrupt(stage):
            if stage == "journal_written":
                raise KeyboardInterrupt()
        with self.assertRaises(KeyboardInterrupt):
            self.step(fault=interrupt)
        self.assertEqual(self.current()["sequence"], 0)
        self.step()
        self.assertEqual(self.current()["sequence"], 1)

    def test_prior_journal_edit_is_detected(self):
        self.step()
        entry = journal.current_entry(self.run, self.current())
        path = self.run / entry["previous"]["file"]
        value = load_json(path)
        value["bundle"]["context"] = {"tampered": True}
        path.write_text(json.dumps(value), encoding="utf-8")
        with self.assertRaisesRegex(InvalidInput, "prior checkpoint"):
            self.step()

    def test_plan_verification_and_review_gates_precede_forward_phases(self):
        self.make_candidate()
        self.state.update(current_phase="plan", completed_phases=PHASES[:3], candidate=None)
        self.flush_state()
        self.adopt()
        with self.assertRaisesRegex(Blocked, "approved plan"):
            self.step(current_phase="implement")
        grant = {"gate": "plan", "subject": "implementation-plan", "digest": self.state["plan_digest"],
                 "outcome": "approved", "actor": "policy", "at": storage.now(),
                 "source_ref": "repo:.engineering/policy.json#/tiers/T2"}
        self.step(current_phase="implement", approvals=[grant])
        candidate = digest(load_json(self.run / "snapshots/candidate.json"))
        self.step(current_phase="verify", candidate=candidate)
        with self.assertRaisesRegex(Blocked, "latest required check"):
            self.step(current_phase="review")
        # Inject passing candidate observations; this test never executes a check.
        evidence = {"schema_version": "0.1.0", "run_id": self.run_id, "reviews": [],
                    "checks": [{"id": "E1", "check_id": "unit", "stage": "candidate", "snapshot": candidate,
                                **{key: self.policy["checks"]["unit"][key] for key in ("argv", "cwd")},
                                "started_at": storage.now(), "ended_at": storage.now(), "exit_code": 0,
                                "counts": {"passed": 1, "failed": 0, "skipped": 0}, "result": "passed",
                                "log_ref": "logs/E1.txt", "criterion_ids": ["AC1"], "notes": "Injected check"}],
                    "criteria": [{"id": "AC1", "candidate": candidate, "result": "satisfied",
                                  "evidence_ids": ["E1"], "notes": "Injected assessment"}]}
        self.run_write("logs/E1.txt", "Injected check output.\n")
        self.run_save("evidence.json", evidence)
        self.step(current_phase="review")
        with self.assertRaisesRegex(Blocked, "latest required-mode review"):
            self.step(current_phase="delivery")
        evidence["reviews"] = [self.review()]
        self.run_save("evidence.json", evidence)
        self.step(current_phase="delivery")

    def test_review_return_counts_once(self):
        self.make_ready()
        self.adopt()
        finding = {"id": "F1", "severity": "blocking", "status": "open", "location": "src/mod.py",
                   "evidence": "Injected explanation", "follow_up": "Resolve the injected issue"}
        self.evidence["reviews"].append(self.review("R2", "changes_requested", [finding]))
        self.run_save("evidence.json", self.evidence)
        # Going through verification must not bypass the review-return counter.
        self.step(current_phase="verify", status="IN_PROGRESS")
        with self.assertRaisesRegex(InvalidInput, "increment exactly once"):
            self.step(current_phase="implement", status="IN_PROGRESS")
        self.step(current_phase="implement", status="IN_PROGRESS", remediation_cycles=1)
        self.step(remediation_cycles=1)
        with self.assertRaisesRegex(InvalidInput, "increment exactly once"):
            self.step(remediation_cycles=2)

    def test_review_return_cannot_exceed_remediation_limit(self):
        self.make_ready()
        self.state["remediation_cycles"] = 3
        self.flush_state()
        self.adopt()
        self.evidence["reviews"].append(self.review("R2", "changes_requested"))
        self.run_save("evidence.json", self.evidence)
        with self.assertRaisesRegex(InvalidInput, "remediation limit"):
            self.step(current_phase="implement", status="IN_PROGRESS", remediation_cycles=4)

    def test_t4_pre_batch_receipt_survives_intended_output_changes(self):
        self.make_candidate("T4", [{"id": "C1", "before": "Injected critical batch",
                                   "evidence_required": "Current injected input subject"}])
        self.state.update(current_phase="plan", completed_phases=PHASES[:3], candidate=None)
        plan_grant = {"gate": "plan", "subject": "implementation-plan", "digest": self.state["plan_digest"],
                      "outcome": "approved", "actor": "owner", "at": self.state["updated_at"], "source_ref": "sources/plan.json"}
        self.source(plan_grant)
        self.state["approvals"] = [plan_grant]
        self.flush_state()
        self.adopt()
        self.context["active_checkpoint"] = "C1"
        self.context["snapshots"]["checkpoints"] = {"C1": "snapshots/C1.json"}
        subject = {"plan_digest": self.state["plan_digest"], "checkpoint_id": "C1", "action": "Injected bounded edit",
                   "candidate": None, "inputs": [{"path": "src/mod.py", **working_identity(self.repo, "src/mod.py", index(self.repo))}]}
        self.run_save("snapshots/C1.json", subject)
        self.run_save("context.json", self.context)
        with self.assertRaisesRegex(Blocked, "current approval"):
            self.step(current_phase="implement")
        checkpoint_grant = {"gate": "checkpoint", "subject": "checkpoint:C1", "digest": digest(subject),
                            "outcome": "approved", "actor": "owner", "at": storage.now(), "source_ref": "sources/C1.json"}
        self.source(checkpoint_grant)
        self.step(current_phase="implement", approvals=self.state["approvals"] + [checkpoint_grant])
        self.write("src/mod.py", "value = 3\n")
        start = load_json(self.run / "snapshots/start.json")
        candidate = candidate_snapshot(self.repo, self.base, self.contract["scope"]["paths"], start,
                                       self.context["verification_inputs"])
        self.run_save("snapshots/after-C1.json", candidate)
        self.context["active_checkpoint"] = None
        self.context["snapshots"]["candidate"] = "snapshots/after-C1.json"
        self.run_save("context.json", self.context)
        self.step(candidate=digest(candidate))
        self.step(current_phase="verify")
        self.assertEqual(self.errors(), [])
        revoked = dict(checkpoint_grant, outcome="revoked", at=storage.now(), source_ref="sources/C1-revoked.json")
        self.source(revoked)
        with self.assertRaisesRegex(Blocked, "current approval"):
            self.step(approvals=self.state["approvals"] + [revoked])

    def test_two_process_writers_reject_the_loser(self):
        self.proposal()
        signal, release = self.run / "locked.signal", self.run / "release.signal"
        fault = f"    if stage == 'locked':\n        Path({str(signal)!r}).write_text('ready')\n        while not Path({str(release)!r}).exists(): time.sleep(0.01)"
        first = self.child(fault)
        try:
            self.wait_signal(signal, first)
            result = subprocess.run([sys.executable, str(SOURCE / '.engineering/tools/ewt.py'), '--repo', str(self.repo),
                                     'checkpoint', self.run_id, '--expect-sequence', '0', 'proposal.json'],
                                    capture_output=True, text=True, timeout=8)
            self.assertEqual(result.returncode, 1, result.stderr)
            self.assertIn("kernel lock", result.stderr)
            with self.assertRaises(Blocked):
                recover_lock(self.repo, self.run_id, 0, "irrelevant", "missing.json")
            release.write_text("release", encoding="utf-8")
            _, error = first.communicate(timeout=8)
            self.assertEqual(first.returncode, 0, error)
        finally:
            if first.poll() is None:
                first.terminate()
                first.communicate(timeout=5)
        self.assertEqual(self.current()["sequence"], 1)
        self.assertEqual(self.errors(), [])

    def test_crash_before_replace_requires_explicit_recovery_then_safe_retry(self):
        self.proposal()
        process = self.child("    if stage == 'before_replace': os._exit(91)")
        _, error = process.communicate(timeout=10)
        self.assertEqual(process.returncode, 91, error)
        self.assertEqual(self.current()["sequence"], 0)
        with self.assertRaisesRegex(Blocked, "unclean writer"):
            checkpoint(self.repo, self.run_id, 0, "proposal.json")
        with storage.writer_lock(self.run, recovery=True) as lock:
            fingerprint = bytes_digest(lock.payload())
        filename = self.control("recover-lock", lock_digest=fingerprint)
        with self.assertRaisesRegex(Blocked, "marker changed"):
            recover_lock(self.repo, self.run_id, 0, "sha256:" + "0" * 64, filename)
        recover_lock(self.repo, self.run_id, 0, fingerprint, filename)
        self.assertEqual(self.current()["sequence"], 0)
        self.assertTrue(list(self.run.glob(".ewt/recovery/*.json")))
        checkpoint(self.repo, self.run_id, 0, "proposal.json")
        self.assertEqual(self.current()["sequence"], 1)

    def test_crash_after_replace_does_not_replay_committed_transition(self):
        self.proposal()
        process = self.child("    if stage == 'state_replaced': os._exit(92)")
        _, error = process.communicate(timeout=10)
        self.assertEqual(process.returncode, 92, error)
        self.assertEqual(self.current()["sequence"], 1)
        with storage.writer_lock(self.run, recovery=True) as lock:
            fingerprint = bytes_digest(lock.payload())
        filename = self.control("recover-lock", lock_digest=fingerprint)
        recover_lock(self.repo, self.run_id, 1, fingerprint, filename)
        with self.assertRaisesRegex(Blocked, "stale sequence"):
            checkpoint(self.repo, self.run_id, 0, "proposal.json")
        self.assertEqual(self.current()["sequence"], 1)
        self.assertEqual(self.errors(), [])
