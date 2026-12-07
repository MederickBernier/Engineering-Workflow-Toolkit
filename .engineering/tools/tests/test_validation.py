import copy
import json
import os
import subprocess
import sys

from ewt.errors import InvalidInput
from ewt.identity import index, working_identity
from ewt.records import digest
from ewt.validation import PHASES, latest_approval, open_findings
from support import RepositoryCase, SOURCE


class ValidationTests(RepositoryCase):
    def test_initialization_allows_absent_contract_and_evidence(self):
        self.assertEqual(self.errors(), [])

    def test_waiting_run_is_valid_not_implicitly_ready(self):
        self.run_write("questions/D1.md", "Please supply the ticket text.\n")
        self.state.update(sequence=1, status="WAITING_FOR_INPUT", blocker={
            "reason": "Ticket text missing", "resume_when": "Operator supplies ticket text",
            "reference": "questions/D1.md"})
        self.flush_state()
        self.assertEqual(self.errors(), [])

    def test_phase_prefix_and_blocker_rules(self):
        self.state.update(sequence=1, current_phase="discovery", completed_phases=[])
        self.flush_state()
        self.assertInvalid("contiguous prefix")
        self.state.update(current_phase="intake", status="BLOCKED", blocker=None)
        self.flush_state()
        self.assertInvalid("recovery details")

    def test_sequence_zero_cannot_claim_later_work(self):
        self.state["candidate"] = "sha256:" + "a" * 64
        self.flush_state()
        self.assertInvalid("initialization shape")

    def test_contract_required_after_impact(self):
        self.state.update(sequence=3, current_phase="plan", completed_phases=PHASES[:3])
        self.flush_state()
        self.assertInvalid("required after impact")

    def test_contract_ids_scope_and_tier_agree(self):
        self.make_candidate()
        self.contract["ticket_id"] = "different"
        self.contract["scope"]["paths"] = ["unrelated.txt"]
        self.run_save("contract.json", self.contract)
        self.assertInvalid("state disagrees")
        self.assertInvalid("outside policy roots")

    def test_duplicate_criteria_and_check_references_rejected(self):
        self.make_candidate()
        self.contract["criteria"].append(copy.deepcopy(self.contract["criteria"][0]))
        self.contract["additional_checks"] = ["absent"]
        self.run_save("contract.json", self.contract)
        self.assertInvalid("duplicate IDs")
        self.assertInvalid("unconfigured")

    def test_policy_tier_floor_empty_checks_and_actor_mapping(self):
        self.policy["tiers"]["T3"]["plan_approval"] = "policy"
        self.policy["tiers"]["T2"]["review"] = "self"
        self.policy["tiers"]["T1"]["required_checks"] = []
        self.policy["approvers"]["final"] = []
        self.save(".engineering/policy.json", self.policy)
        self.assertInvalid("T3+ plan approval")
        self.assertInvalid("independent review")
        self.assertInvalid("must not be empty")
        self.assertInvalid("unresolved approver")

    def test_t4_requires_named_checkpoint(self):
        self.make_candidate(tier="T4")
        self.assertInvalid("named checkpoint")

    def test_candidate_and_plan_freshness(self):
        self.make_candidate()
        self.assertEqual(self.errors(), [])
        self.write("src/mod.py", "value = 3\n")
        self.assertInvalid("current candidate changed")
        self.run_write("plan.md", "Changed plan.\n")
        self.assertInvalid("replan")

    def test_unknown_context_fields_and_bad_run_id(self):
        self.run_save("context.json", {"schema_version": "0.1.0", "writer": "x", "writer_context": "a", "unexpected": True})
        with self.assertRaisesRegex(InvalidInput, "context.json"):
            self.errors()
        from ewt.validation import validate_run
        with self.assertRaises(InvalidInput):
            validate_run(self.repo, "../escape")

    def test_missing_instruction_not_silently_omitted(self):
        self.make_candidate()
        self.context["instruction_paths"] = []
        self.run_save("context.json", self.context)
        self.assertInvalid("missing applicable AGENTS.md")

    def test_ready_record_is_consistent_with_injected_provenance(self):
        self.make_ready()
        self.assertEqual(self.errors(), [])

    def test_zero_tests_or_reported_failure_cannot_be_a_pass(self):
        self.make_ready()
        self.evidence["checks"][0]["counts"]["passed"] = 0
        self.run_save("evidence.json", self.evidence)
        self.assertInvalid("positive pass count")
        self.evidence["checks"][0]["counts"].update(passed=1, failed=1)
        self.run_save("evidence.json", self.evidence)
        self.assertInvalid("no applicable failures")

    def test_duplicate_evidence_ids_and_dangling_log(self):
        self.make_ready()
        self.evidence["reviews"][0]["id"] = "E1"
        self.evidence["checks"][0]["log_ref"] = "logs/missing.txt"
        self.run_save("evidence.json", self.evidence)
        self.assertInvalid("duplicate IDs")
        self.assertInvalid("referenced path is missing")

    def test_later_failed_attempt_defeats_prior_pass(self):
        self.make_ready()
        later = copy.deepcopy(self.evidence["checks"][0])
        later.update(id="E2", result="failed", exit_code=1, counts={"passed": 0, "failed": 1, "skipped": 0})
        self.evidence["checks"].append(later)
        self.run_save("evidence.json", self.evidence)
        self.assertInvalid("earlier attempt")
        self.assertInvalid("latest required check")

    def test_baseline_cannot_satisfy_candidate_criterion(self):
        self.make_ready()
        self.evidence["checks"][0]["stage"] = "baseline"
        self.run_save("evidence.json", self.evidence)
        self.assertInvalid("nonbaseline evidence")

    def test_unexecuted_outcome_requires_null_exit(self):
        self.make_candidate()
        # A record with planned argv is not observed execution.
        self.evidence["checks"] = [{"id": "E1", "check_id": "unit", "stage": "candidate", "snapshot": self.state["candidate"],
                                    "argv": self.policy["checks"]["unit"]["argv"], "cwd": ".",
                                    "started_at": "2026-01-15T15:00:00Z", "ended_at": "2026-01-15T15:00:00Z",
                                    "exit_code": 0, "counts": None, "result": "unavailable", "log_ref": None,
                                    "criterion_ids": ["AC1"], "notes": "Not executed."}]
        self.run_save("evidence.json", self.evidence)
        self.assertInvalid("null exit")

    def test_artifact_time_newer_than_checkpoint_requires_reconciliation(self):
        self.make_ready()
        self.evidence["checks"][0]["ended_at"] = "2026-01-15T17:00:00Z"
        self.run_save("evidence.json", self.evidence)
        self.assertInvalid("newer than state")

    def test_same_context_review_is_not_independent(self):
        self.make_ready()
        source = json.loads((self.run / "sources/R1.json").read_text())
        source["reviewer_context"] = self.context["writer_context"]
        self.run_save("sources/R1.json", source)
        self.assertInvalid("distinct recorded reviewer/context")

    def test_latest_review_rejection_defeats_earlier_pass(self):
        self.make_ready()
        self.evidence["reviews"].append(self.review("R2", verdict="changes_requested"))
        self.run_save("evidence.json", self.evidence)
        self.assertInvalid("latest required-mode review")

    def test_omitted_blocker_is_carried_across_candidates(self):
        self.make_ready()
        finding = {"id": "F1", "severity": "blocking", "status": "open", "location": "src/mod.py:1",
                   "evidence": "Injected failure.", "follow_up": "Fix the issue."}
        old = self.review("R0", verdict="changes_requested", findings=[finding], candidate="sha256:" + "c" * 64)
        self.evidence["reviews"].insert(0, old)
        self.run_save("evidence.json", self.evidence)
        self.assertInvalid("carried forward")
        closure = copy.deepcopy(finding)
        closure.update(status="dismissed", evidence="Injected reproduction disproves this finding.")
        self.evidence["reviews"].append(self.review("R2", findings=[closure]))
        self.run_save("evidence.json", self.evidence)
        self.assertEqual(self.errors(), [])

    def test_later_denial_revokes_current_plan(self):
        self.make_ready()
        denied = copy.deepcopy(self.state["approvals"][0])
        denied.update(outcome="denied", at="2026-01-15T14:41:00Z")
        self.state["approvals"].append(denied)
        self.flush_state()
        self.assertEqual(latest_approval(self.state, "plan", "implementation-plan", self.state["plan_digest"])["outcome"], "denied")
        self.assertInvalid("no current approved plan")

    def test_out_of_order_approval_timestamp_requires_reconciliation(self):
        self.make_ready()
        old = dict(self.state["approvals"][0], at="2026-01-15T14:00:00Z")
        self.state["approvals"].append(old)
        self.flush_state()
        self.assertInvalid("approval append/time order")

    def test_policy_cannot_supply_t2_final_acceptance(self):
        self.make_ready()
        self.state["status"] = "ACCEPTED"
        self.state["approvals"].append({"gate": "final", "subject": "candidate", "digest": self.state["candidate"],
                                       "actor": "policy", "outcome": "approved", "at": "2026-01-15T15:10:00Z",
                                       "source_ref": "repo:.engineering/policy.json#/tiers/T2"})
        self.flush_state()
        self.assertInvalid("policy actor cannot approve")

    def test_forged_decision_role_rejected(self):
        self.make_candidate()
        resolution = {"answer": "Choose A.", "actor": "stranger", "at": "2026-01-15T14:00:00Z", "source_ref": "sources/D1.json"}
        self.run_save("sources/D1.json", {key: value for key, value in resolution.items() if key != "source_ref"} |
                      {"origin": "Injected fixture decision"})
        self.state["decisions"] = [{"id": "D1", "category": "A2", "question": "A or B?", "evidence_refs": ["ticket.md"],
                                    "blocking": True, "resolution": resolution}]
        self.flush_state()
        self.assertInvalid("decision actor is not authorized")

    def grant_source(self, approval, details=None):
        source = {key: value for key, value in approval.items() if key != "source_ref"}
        source["origin"] = "Injected fixture approval, no human approval performed"
        if details is not None:
            source["details"] = details
        self.run_save(approval["source_ref"], source)

    def test_equivalent_requires_current_role_grant_and_maps_criteria(self):
        self.policy["checks"]["alternate"] = copy.deepcopy(self.policy["checks"]["unit"])
        self.save(".engineering/policy.json", self.policy)
        self.make_ready()
        original = self.evidence["checks"][0]
        replacement = copy.deepcopy(original)
        replacement.update(id="E2", check_id="alternate")
        original.update(result="failed", exit_code=1, counts={"passed": 0, "failed": 1, "skipped": 0})
        self.evidence["checks"].append(replacement)
        self.evidence["criteria"][0]["evidence_ids"] = ["E2"]
        self.run_save("evidence.json", self.evidence)
        self.assertInvalid("approved equivalent")
        grant = {"gate": "equivalent_check", "subject": "equivalent_check:unit:alternate", "digest": self.state["plan_digest"],
                 "outcome": "approved", "actor": "owner", "at": "2026-01-15T15:05:00Z", "source_ref": "sources/equivalent.json"}
        details = {"original_id": "unit", "replacement_id": "alternate", "plan_digest": self.state["plan_digest"],
                   "criterion_ids": ["AC1"], "rationale": "Injected equivalent behavior coverage."}
        self.grant_source(grant, details)
        self.state["approvals"].append(grant)
        self.flush_state()
        self.assertEqual(self.errors(), [])
        revoked = dict(grant, outcome="revoked", source_ref="sources/revoked.json")
        self.grant_source(revoked, details)
        self.state["approvals"].append(revoked)
        self.flush_state()
        self.assertInvalid("latest required check")

    def test_scope_grant_cannot_expand_beyond_policy_or_contract(self):
        self.make_ready()
        grant = {"gate": "scope", "subject": "scope:S1", "digest": self.state["plan_digest"], "outcome": "approved",
                 "actor": "owner", "at": "2026-01-15T14:45:00Z", "source_ref": "sources/scope.json"}
        self.grant_source(grant, {"action": "edit", "destination": "README.md", "bounds": "An out-of-contract edit."})
        self.state["approvals"].append(grant)
        self.flush_state()
        self.assertInvalid("outside current contract")

    def test_scope_grant_requires_typed_destination(self):
        self.make_ready()
        grant = {"gate": "scope", "subject": "scope:S1", "digest": self.state["plan_digest"], "outcome": "approved",
                 "actor": "owner", "at": "2026-01-15T14:45:00Z", "source_ref": "sources/scope.json"}
        self.grant_source(grant, {"action": "edit", "destination": 7, "bounds": "Injected malformed path."})
        self.state["approvals"].append(grant)
        self.flush_state()
        self.assertInvalid("destination must be")

    def test_mutable_run_records_cannot_be_product_scope(self):
        self.make_candidate()
        self.policy["edit_roots"].append(".engineering/runs")
        self.save(".engineering/policy.json", self.policy)
        self.contract["scope"]["paths"] = [".engineering/runs/ewt-test-01/state.json"]
        self.run_save("contract.json", self.contract)
        self.assertInvalid("mutable run records")

    def test_human_final_approval_with_nested_json_pointer(self):
        self.make_ready()
        grant = {"gate": "final", "subject": "candidate", "digest": self.state["candidate"], "outcome": "approved",
                 "actor": "owner", "at": "2026-01-15T15:10:00Z", "source_ref": "sources/final.json#/approval"}
        self.run_save("sources/final.json", {"approval": {key: value for key, value in grant.items() if key != "source_ref"} |
                      {"origin": "Injected fixture final approval"}})
        self.state["status"] = "ACCEPTED"
        self.state["approvals"].append(grant)
        self.flush_state()
        self.assertEqual(self.errors(), [])

    def test_t4_named_checkpoint_binds_actual_affected_inputs(self):
        self.make_ready(tier="T4", checkpoints=[{"id": "C1", "before": "Boundary edit", "evidence_required": "Rollback/test inputs"}])
        plan_grant = self.state["approvals"][0]
        plan_grant.update(actor="owner", source_ref="sources/plan.json")
        self.grant_source(plan_grant)
        subject = {"plan_digest": self.state["plan_digest"], "checkpoint_id": "C1", "action": "Fixture boundary edit",
                   "inputs": [{"path": "src/mod.py", **working_identity(self.repo, "src/mod.py", index(self.repo))}],
                   "candidate": self.state["candidate"]}
        self.run_save("snapshots/C1.json", subject)
        self.context["snapshots"]["checkpoints"] = {"C1": "snapshots/C1.json"}
        self.run_save("context.json", self.context)
        checkpoint = {"gate": "checkpoint", "subject": "checkpoint:C1", "digest": digest(subject), "outcome": "approved",
                      "actor": "owner", "at": "2026-01-15T14:50:00Z", "source_ref": "sources/C1.json"}
        self.grant_source(checkpoint)
        self.state["approvals"].append(checkpoint)
        self.flush_state()
        self.assertEqual(self.errors(), [])
        self.write("src/mod.py", "value = 9\n")
        self.assertInvalid("checkpoint input changed")

    def test_historical_criterion_ids_are_retained_without_current_gate_credit(self):
        self.make_ready()
        historical = copy.deepcopy(self.evidence["checks"][0])
        historical.update(id="E-old", snapshot="sha256:" + "d" * 64, criterion_ids=["AC9"])
        self.evidence["checks"].insert(0, historical)
        self.evidence["criteria"].append({"id": "AC9", "candidate": historical["snapshot"], "result": "satisfied",
                                          "evidence_ids": ["E-old"], "notes": "Historical assessment preserved."})
        self.run_save("evidence.json", self.evidence)
        self.assertEqual(self.errors(), [])

    def test_cli_exit_codes_and_no_run_writes(self):
        launcher = SOURCE / ".engineering/tools/ewt.py"
        before = {path.relative_to(self.run).as_posix(): path.read_bytes() for path in self.run.rglob("*") if path.is_file()}
        result = subprocess.run([sys.executable, str(launcher), "--repo", str(self.repo), "validate", self.run_id], capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("no action", result.stdout)
        after = {path.relative_to(self.run).as_posix(): path.read_bytes() for path in self.run.rglob("*") if path.is_file()}
        self.assertEqual(before, after)
        bad = subprocess.run([sys.executable, str(launcher), "--repo", str(self.repo), "validate", "../bad"], capture_output=True, text=True)
        self.assertEqual(bad.returncode, 2)
        self.assertNotIn("Traceback", bad.stderr)
