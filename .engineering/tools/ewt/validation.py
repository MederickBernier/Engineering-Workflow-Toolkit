"""Record invariants. Validating a record does not authenticate its human sources."""

from datetime import datetime
import copy
from pathlib import Path
import re

from jsonschema import Draft202012Validator

from .errors import InvalidInput
from .identity import (applicable_instructions, candidate_snapshot, index, plan_snapshot,
                       validate_base, validate_repository, working_identity)
from .paths import normalized, pointer, reference, safe_path, within
from .records import digest, load_json, read_record, schema_errors

PHASES = ["intake", "discovery", "impact", "plan", "implement", "verify", "review", "delivery"]
RUN_ID = re.compile(r"ewt-[a-z0-9][a-z0-9-]{0,62}")
CONTEXT_SCHEMA = {
    "type": "object", "additionalProperties": False,
    "required": ["schema_version", "writer", "writer_context"],
    "properties": {
        "schema_version": {"const": "0.1.0"},
        "writer": {"type": "string", "minLength": 1},
        "writer_context": {"type": "string", "minLength": 1},
        "instruction_paths": {"type": "array", "uniqueItems": True, "items": {"type": "string"}},
        "verification_inputs": {"type": "array", "uniqueItems": True, "items": {"type": "string"}},
        "active_checkpoint": {"type": ["string", "null"]},
        "snapshots": {
            "type": "object", "additionalProperties": False,
            "properties": {
                "start": {"type": "string"}, "plan": {"type": "string"},
                "candidate": {"type": "string"},
                "checkpoints": {"type": "object", "additionalProperties": {"type": "string"}}
            }
        }
    }
}


def required_checks(policy, contract):
    result = set(policy["tiers"][contract["tier"]]["required_checks"])
    result.update(contract["additional_checks"])
    for criterion in contract["criteria"]:
        result.update(criterion["check_ids"])
    return result


def latest_approval(state, gate, subject, fingerprint):
    return next((item for item in reversed(state["approvals"]) if
                 (item["gate"], item["subject"], item["digest"]) ==
                 (gate, subject, fingerprint)), None)


def latest_checks(evidence, candidate):
    return {item["check_id"]: item for item in evidence["checks"]
            if item["stage"] == "candidate" and item["snapshot"] == candidate}


def open_findings(reviews, required_mode):
    unresolved = set()
    for review in reviews:
        for finding in review["findings"]:
            if finding["severity"] == "blocking" and finding["status"] == "open":
                unresolved.add(finding["id"])
            elif (finding["status"] in ("resolved", "dismissed") and
                  review["mode"] == required_mode and finding["evidence"].strip()):
                unresolved.discard(finding["id"])
    return unresolved


class RunValidator:
    def __init__(self, repo, run_id, *, state_override=None, managed=True, history_entry=None):
        self.repo = Path(repo).resolve()
        validate_repository(self.repo)
        if not RUN_ID.fullmatch(run_id):
            raise InvalidInput("run_id: expected ewt- plus 1–63 lowercase letters/digits/hyphens")
        self.run = safe_path(self.repo, f".engineering/runs/{run_id}", must_exist=True)
        if not self.run.is_dir():
            raise InvalidInput("run path must be a directory")
        if state_override is None:
            self.state = read_record(safe_path(self.run, "state.json", must_exist=True), "state")
        else:
            errors = schema_errors(state_override, "state")
            if errors:
                raise InvalidInput("proposed state: " + "; ".join(errors))
            self.state = copy.deepcopy(state_override)
        self.managed = managed and state_override is None
        self.history_entry = history_entry
        self.policy = read_record(safe_path(self.repo, ".engineering/policy.json", must_exist=True), "policy")
        self.contract = self.optional("contract.json", "contract")
        self.evidence = self.optional("evidence.json", "evidence")
        self.context = {}
        context_path = safe_path(self.run, "context.json")
        if context_path.exists():
            self.context = load_json(context_path)
            errors = list(Draft202012Validator(CONTEXT_SCHEMA).iter_errors(self.context))
            if errors:
                raise InvalidInput("context.json: " + "; ".join(
                    f"/{'/'.join(map(str, error.path))}: {error.message}" for error in errors))
        self.errors = []
        self.run_id = run_id

    def optional(self, name, kind):
        path = safe_path(self.run, name)
        return read_record(path, kind) if path.exists() else None

    def require(self, condition, location, message):
        if not condition:
            self.errors.append(f"{location}: {message}")

    def ref(self, value, location):
        try:
            return reference(self.repo, self.run, value)
        except InvalidInput as exc:
            self.errors.append(f"{location}: {exc}")
            return None

    def path(self, value, location, cwd=False):
        try:
            return safe_path(self.repo, value, allow_root=cwd)
        except InvalidInput as exc:
            self.errors.append(f"{location}: {exc}")
            return None

    def unique(self, records, location):
        values = [item["id"] for item in records]
        self.require(len(values) == len(set(values)), location, "duplicate IDs")

    def source_matches(self, record, location, extras=()):
        path = self.ref(record["source_ref"], location + "/source_ref")
        if path is None:
            return {}
        try:
            source = load_json(path)
            if "#" in record["source_ref"]:
                source = pointer(source, record["source_ref"].split("#", 1)[1])
        except InvalidInput as exc:
            self.errors.append(f"{location}: machine provenance requires a retained JSON snapshot: {exc}")
            return {}
        keys = set(record) - {"source_ref"}
        if not isinstance(source, dict):
            self.errors.append(f"{location}: source snapshot must be an object")
            return {}
        self.require(set(source) <= keys | set(extras) | {"origin"}, location, "unknown provenance fields")
        self.require(isinstance(source.get("origin"), str) and bool(source["origin"].strip()),
                     location, "source snapshot needs an original host/approved-source reference")
        for key in keys:
            self.require(source.get(key) == record[key], location + "/" + key, "source snapshot disagrees")
        return source

    def check_policy(self):
        policy = self.policy
        for root in policy["edit_roots"]:
            self.path(root, "policy.json/edit_roots")
        self.require(bool(policy["edit_roots"]), "policy.json/edit_roots", "empty scope")
        self.require(policy["max_remediation_cycles"] <= 3, "policy.json/max_remediation_cycles",
                     "cannot exceed the three-cycle default boundary")
        for role, actors in policy["approvers"].items():
            self.require(bool(actors), f"policy.json/approvers/{role}", "unresolved approver mapping")
            self.require("policy" not in actors, f"policy.json/approvers/{role}", "policy is not a human identity")
        for check_id, spec in policy["checks"].items():
            path = self.path(spec["cwd"], f"policy.json/checks/{check_id}/cwd", cwd=True)
            if path:
                self.require(path.is_dir(), f"policy.json/checks/{check_id}/cwd", "working directory unavailable")
        for tier_id, tier in policy["tiers"].items():
            location = f"policy.json/tiers/{tier_id}"
            self.require(bool(tier["required_checks"]), location, "required check set must not be empty")
            self.require(set(tier["required_checks"]) <= policy["checks"].keys(), location, "unconfigured check ID")
            if tier_id != "T1":
                self.require(tier["review"] == "independent" and tier["final_acceptance"] == "human",
                             location, "T2+ requires independent review and human final acceptance")
            if tier_id in ("T3", "T4"):
                self.require(tier["plan_approval"] == "human", location, "T3+ plan approval must be human")

    def check_state(self):
        state = self.state
        self.require(state["run_id"] == self.run_id, "state.json/run_id", "directory and record disagree")
        phase = PHASES.index(state["current_phase"])
        prefix = PHASES[:phase]
        self.require(state["completed_phases"] == prefix or (
            state["status"] == "ACCEPTED" and state["completed_phases"] == PHASES),
            "state.json/completed_phases", "expected contiguous prefix before current phase")
        waiting = state["status"] in ("WAITING_FOR_INPUT", "BLOCKED")
        self.require(not waiting or state["blocker"] is not None, "state.json/blocker", "waiting/blocked needs recovery details")
        if state["status"] in ("IN_PROGRESS", "READY_FOR_REVIEW", "ACCEPTED"):
            self.require(state["blocker"] is None, "state.json/blocker", "active/ready/accepted requires null blocker")
        if state["blocker"]:
            self.ref(state["blocker"]["reference"], "state.json/blocker/reference")
        self.require(state["remediation_cycles"] <= self.policy["max_remediation_cycles"],
                     "state.json/remediation_cycles", "remediation limit exceeded")
        if state["sequence"] == 0:
            self.require(phase == 0 and state["status"] == "IN_PROGRESS" and
                         not state["completed_phases"] and not state["decisions"] and
                         not state["approvals"] and state["remediation_cycles"] == 0 and
                         all(state[key] is None for key in ("tier", "base_revision", "plan_digest", "candidate", "blocker")),
                         "state.json/sequence", "sequence zero must have the initialization shape")
        self.require(phase < 3 or self.contract is not None, "contract.json", "required after impact")
        self.require(phase < 4 or state["plan_digest"] is not None, "state.json/plan_digest", "required before implementation")
        self.require(phase < 4 or state["base_revision"] is not None, "state.json/base_revision", "required before implementation")
        self.require(phase < 5 or self.evidence is not None, "evidence.json", "required at verification and later")
        self.require(phase < 5 or state["candidate"] is not None, "state.json/candidate", "required at verification and later")
        self.unique(state["decisions"], "state.json/decisions")
        for decision in state["decisions"]:
            location = f"state.json/decisions/{decision['id']}"
            for value in decision["evidence_refs"]:
                self.ref(value, location + "/evidence_refs")
            if decision["resolution"]:
                resolved = decision["resolution"]
                actors = self.policy["approvers"]["decision"]
                if decision["category"] in ("A0", "A1"):
                    actors = [*actors, self.context.get("writer")]
                    self.ref(resolved["source_ref"], location + "/resolution/source_ref")
                else:
                    self.source_matches(resolved, location + "/resolution")
                self.require(resolved["actor"] in actors, location, "decision actor is not authorized for this category")
                self.before_checkpoint(resolved["at"], location)

    def before_checkpoint(self, value, location):
        self.require(datetime.fromisoformat(value) <= datetime.fromisoformat(self.state["updated_at"]),
                     location, "artifact timestamp is newer than state; reconcile incomplete checkpoint")

    def check_contract(self):
        contract = self.contract
        if contract is None:
            return
        self.require(contract["ticket_id"] == self.state["ticket_id"], "contract.json/ticket_id", "state disagrees")
        self.require(contract["tier"] == self.state["tier"], "contract.json/tier", "state disagrees")
        self.ref(contract["source_ref"], "contract.json/source_ref")
        for path in contract["scope"]["paths"]:
            if self.path(path, "contract.json/scope/paths"):
                self.require(within(path, self.policy["edit_roots"]), "contract.json/scope/paths", "outside policy roots")
                self.require(not within(path, [".engineering/runs"]), "contract.json/scope/paths",
                             "mutable run records cannot be product edit scope")
        self.unique(contract["criteria"], "contract.json/criteria")
        self.unique(contract["checkpoints"], "contract.json/checkpoints")
        ids = required_checks(self.policy, contract)
        ids.update(check_id for risk in contract["risks"] for check_id in risk["check_ids"])
        self.require(ids <= self.policy["checks"].keys(), "contract.json", "unconfigured required/criterion/risk check")
        self.require(bool(ids), "contract.json", "no required checks")
        if contract["tier"] == "T4":
            self.require(bool(contract["checkpoints"]), "contract.json/checkpoints", "T4 needs at least one named checkpoint")

    def check_snapshots(self):
        state, context = self.state, self.context
        snapshots = context.get("snapshots", {})
        for name in context.get("instruction_paths", []) + context.get("verification_inputs", []):
            self.path(name, "context.json/inputs")
        for key in ("plan", "candidate"):
            expected = state["plan_digest"] if key == "plan" else state["candidate"]
            if expected is None:
                continue
            self.require(bool(context) and key in snapshots, f"context.json/snapshots/{key}", "missing subject artifact")
            if key not in snapshots:
                continue
            self.require("#" not in snapshots[key], f"context.json/snapshots/{key}", "snapshots require whole immutable files, not fragments")
            path = self.ref(snapshots[key], f"context.json/snapshots/{key}")
            if path is None:
                continue
            snapshot = load_json(path)
            self.require(digest(snapshot) == expected, f"state.json/{key}", "snapshot digest mismatch")
            if self.contract is None:
                continue
            if key == "plan":
                plan = safe_path(self.run, "plan.md", must_exist=True).read_text(encoding="utf-8")
                instructions = context.get("instruction_paths", [])
                for relative in applicable_instructions(self.repo, self.contract["scope"]["paths"],
                                                        context.get("verification_inputs", [])):
                    self.require(relative in instructions, "context.json/instruction_paths", f"missing applicable {relative}")
                actual = plan_snapshot(self.repo, self.contract, plan, instructions)
                self.require(actual == snapshot, "context.json/snapshots/plan", "contract/plan/policy/instructions/checks changed; replan")
            else:
                start_path = self.ref(snapshots.get("start", ""), "context.json/snapshots/start")
                if start_path:
                    start = load_json(start_path)
                    actual = candidate_snapshot(self.repo, state["base_revision"], self.contract["scope"]["paths"],
                                                start, context.get("verification_inputs", []))
                    self.require(actual == snapshot, "context.json/snapshots/candidate", "current candidate changed; reverify/review")
        if state["base_revision"]:
            validate_base(self.repo, state["base_revision"])

    def check_approvals(self):
        tier_id = self.state["tier"]
        previous_at = None
        checkpoint_digests = set()
        for value in self.context.get("snapshots", {}).get("checkpoints", {}).values():
            path = self.ref(value, "context.json/snapshots/checkpoints")
            if path:
                checkpoint_digests.add(digest(load_json(path)))
        for number, approval in enumerate(self.state["approvals"]):
            location = f"state.json/approvals/{number}"
            at = datetime.fromisoformat(approval["at"])
            self.require(previous_at is None or previous_at <= at, location, "approval append/time order disagrees")
            previous_at = at
            gate = approval["gate"]
            patterns = {"plan": r"implementation-plan", "final": r"candidate",
                        "scope": r"scope:[A-Za-z0-9_-]+", "checkpoint": r"checkpoint:[A-Za-z0-9_-]+",
                        "equivalent_check": r"equivalent_check:[a-z][a-z0-9_-]*:[a-z][a-z0-9_-]*"}
            self.require(re.fullmatch(patterns[gate], approval["subject"]) is not None,
                         location, "subject does not follow the gate convention")
            current = approval["digest"] in {self.state["plan_digest"], self.state["candidate"], *checkpoint_digests}
            self.before_checkpoint(approval["at"], location)
            if approval["actor"] == "policy":
                allowed = (gate in ("plan", "final") and (not current or (tier_id is not None and
                    self.policy["tiers"][tier_id]["plan_approval" if gate == "plan" else "final_acceptance"] == "policy")
                    ))
                self.require(allowed, location, "policy actor cannot approve this gate/tier")
                if current:
                    self.require(approval["source_ref"] == f"repo:.engineering/policy.json#/tiers/{tier_id}",
                                 location, "policy grant must reference the applicable tier snapshot")
                self.ref(approval["source_ref"], location)
                continue
            source = self.source_matches(approval, location, extras=("details",))
            role = "verification" if gate == "equivalent_check" else gate
            if current:
                self.require(approval["actor"] in self.policy["approvers"][role], location, "actor is not in the gate's approver role")
            if gate == "equivalent_check":
                parts = approval["subject"].split(":")
                self.require(len(parts) == 3 and parts[0] == "equivalent_check", location, "invalid equivalent-check subject")
                if len(parts) == 3:
                    _, original, replacement = parts
                    details = source.get("details", {})
                    criteria = [item["id"] for item in (self.contract or {}).get("criteria", []) if original in item["check_ids"]]
                    self.require(not current or (original in self.policy["checks"] and replacement in self.policy["checks"] and original != replacement),
                                 location, "equivalent check IDs must be distinct and configured")
                    self.require(isinstance(details, dict) and set(details) == {"original_id", "replacement_id", "plan_digest", "criterion_ids", "rationale"} and details.get("original_id") == original and
                                 details.get("replacement_id") == replacement and details.get("plan_digest") == approval["digest"] and
                                 (not current or details.get("criterion_ids") == criteria) and
                                 isinstance(details.get("rationale"), str) and bool(details["rationale"].strip()),
                                 location, "equivalent details must bind IDs, rationale, criteria and plan")
            elif gate == "scope":
                details = source.get("details", {})
                self.require(isinstance(details, dict) and set(details) == {"action", "destination", "bounds"}, location, "scope details missing/unknown")
                self.require(isinstance(details, dict) and isinstance(details.get("destination"), str) and bool(details["destination"]),
                             location, "scope destination must be a nonempty normalized path")
                if isinstance(details, dict) and isinstance(details.get("destination"), str):
                    path = self.path(details["destination"], location + "/destination")
                    if path:
                        self.require(within(details["destination"], self.policy["edit_roots"]), location, "scope grant cannot bypass policy roots")
                    self.require(all(isinstance(details.get(key), str) and bool(details[key].strip()) for key in ("action", "bounds")), location, "scope action/bounds required")
                    if current and self.contract and path:
                        self.require(within(details["destination"], self.contract["scope"]["paths"]), location, "scope destination is outside current contract")

    def check_evidence(self):
        if self.evidence is None:
            return
        evidence, state = self.evidence, self.state
        self.require(evidence["run_id"] == state["run_id"], "evidence.json/run_id", "state disagrees")
        self.unique(evidence["checks"] + evidence["reviews"], "evidence.json/checks+reviews")
        criterion_ids = {item["id"] for item in (self.contract or {}).get("criteria", [])}
        check_by_id = {item["id"]: item for item in evidence["checks"]}
        previous_end = None
        for number, check in enumerate(evidence["checks"]):
            location = f"evidence.json/checks/{number}"
            configured = self.policy["checks"].get(check["check_id"])
            current = check["stage"] == "candidate" and check["snapshot"] == state["candidate"]
            if current:
                self.require(configured is not None, location, "unconfigured check ID")
                self.require(set(check["criterion_ids"]) <= criterion_ids, location, "unknown criterion reference")
            start, end = map(datetime.fromisoformat, (check["started_at"], check["ended_at"]))
            self.require(start <= end and (previous_end is None or previous_end <= end), location, "inconsistent append/time order")
            previous_end = end
            self.before_checkpoint(check["ended_at"], location)
            self.path(check["cwd"], location + "/cwd", cwd=True)
            if check["log_ref"] is not None:
                self.ref(check["log_ref"], location + "/log_ref")
            if check["result"] == "passed":
                counts = check["counts"]
                self.require(check["exit_code"] == 0 and (counts is None or counts["failed"] == 0), location, "pass needs exit zero and no applicable failures")
                if configured and configured["requires_tests"]:
                    self.require(counts is not None and counts["passed"] > 0, location, "required tests need a positive pass count")
            if check["result"] in ("skipped", "unavailable"):
                self.require(check["exit_code"] is None, location, "unexecuted checks require null exit")
            if check["stage"] == "candidate" and check["snapshot"] == state["candidate"] and configured:
                self.require(check["argv"] == configured["argv"] and check["cwd"] == configured["cwd"], location, "current evidence command differs from policy")
        assessments = set()
        latest = latest_checks(evidence, state["candidate"])
        for number, item in enumerate(evidence["criteria"]):
            location = f"evidence.json/criteria/{number}"
            key = (item["id"], item["candidate"])
            self.require(key not in assessments, location, "duplicate assessment for criterion/candidate")
            assessments.add(key)
            if item["candidate"] == state["candidate"]:
                self.require(item["id"] in criterion_ids, location, "unknown criterion ID")
            self.require(set(item["evidence_ids"]) <= check_by_id.keys(), location, "dangling evidence ID")
            if item["result"] == "satisfied":
                self.require(bool(item["evidence_ids"]), location, "satisfaction needs evidence")
                for check_id in item["evidence_ids"]:
                    check = check_by_id.get(check_id)
                    self.require(check is not None and check["stage"] == "candidate" and
                                 check["snapshot"] == item["candidate"] and check["result"] == "passed" and
                                 item["id"] in check["criterion_ids"], location, "criterion needs passing same-candidate nonbaseline evidence")
                    if check and item["candidate"] == state["candidate"]:
                        self.require(latest.get(check["check_id"]) == check, location, "criterion relies on an earlier attempt")
                        criterion = next((entry for entry in (self.contract or {}).get("criteria", []) if entry["id"] == item["id"]), None)
                        if criterion:
                            allowed = check["check_id"] in criterion["check_ids"]
                            for original in criterion["check_ids"]:
                                grant = latest_approval(state, "equivalent_check", f"equivalent_check:{original}:{check['check_id']}", state["plan_digest"])
                                allowed = allowed or (grant is not None and grant["outcome"] == "approved")
                            self.require(allowed, location, "criterion evidence needs its configured check or an approved equivalent")
        previous_at = None
        for number, review in enumerate(evidence["reviews"]):
            location = f"evidence.json/reviews/{number}"
            self.unique(review["findings"], location + "/findings")
            at = datetime.fromisoformat(review["at"])
            self.require(previous_at is None or previous_at <= at, location, "review append/time order disagrees")
            previous_at = at
            self.before_checkpoint(review["at"], location)
            source = self.source_matches(review, location, extras=("reviewer_context",))
            if review["mode"] == "independent":
                self.require(bool(self.context) and review["reviewer"] != self.context.get("writer") and
                             isinstance(source.get("reviewer_context"), str) and bool(source["reviewer_context"]) and
                             source["reviewer_context"] != self.context.get("writer_context"),
                             location, "independent review needs distinct recorded reviewer/context provenance")

    def check_verification_claim(self):
        state, contract, evidence = self.state, self.contract, self.evidence
        if contract is None or evidence is None:
            self.errors.append("verification gate requires contract and evidence")
            return
        latest = latest_checks(evidence, state["candidate"])
        for check_id in required_checks(self.policy, contract):
            result = latest.get(check_id)
            if result and result["result"] == "passed":
                continue
            equivalent = False
            for replacement in self.policy["checks"]:
                grant = latest_approval(state, "equivalent_check", f"equivalent_check:{check_id}:{replacement}", state["plan_digest"])
                passed = latest.get(replacement)
                if grant and grant["outcome"] == "approved" and passed and passed["result"] == "passed":
                    equivalent = True
            self.require(equivalent, "evidence.json/checks", f"latest required check does not pass: {check_id}")
        for criterion in contract["criteria"]:
            current = [item for item in evidence["criteria"] if item["id"] == criterion["id"] and item["candidate"] == state["candidate"]]
            self.require(len(current) == 1 and current[0]["result"] == "satisfied", "evidence.json/criteria", f"criterion not satisfied: {criterion['id']}")

    def check_review_claim(self):
        state, contract, evidence = self.state, self.contract, self.evidence
        if contract is None or evidence is None:
            self.errors.append("review gate requires contract and evidence")
            return
        mode = self.policy["tiers"][contract["tier"]]["review"]
        reviews = [item for item in evidence["reviews"] if item["candidate"] == state["candidate"] and item["mode"] == mode]
        self.require(bool(reviews) and reviews[-1]["verdict"] == "pass", "evidence.json/reviews", "latest required-mode review does not pass")
        self.require(not open_findings(evidence["reviews"], mode), "evidence.json/reviews", "unresolved blocking finding carried forward")

    def check_checkpoint_claims(self, checkpoint_ids=None, *, historical=True):
        state, contract = self.state, self.contract
        if contract is None:
            self.errors.append("checkpoint gate requires contract")
            return
        if contract["tier"] == "T4":
            paths = self.context.get("snapshots", {}).get("checkpoints", {})
            for checkpoint in contract["checkpoints"]:
                if checkpoint_ids is not None and checkpoint["id"] not in checkpoint_ids:
                    continue
                path = self.ref(paths.get(checkpoint["id"], ""), "context.json/snapshots/checkpoints")
                if path:
                    subject = load_json(path)
                    if not isinstance(subject, dict):
                        self.errors.append("checkpoint subject must be an object")
                        continue
                    receipt = False
                    if historical:
                        from .journal import checkpoint_receipt, current_entry
                        entry = self.history_entry
                        if entry is None and self.managed:
                            entry = current_entry(self.run, self.state)
                        receipt = checkpoint_receipt(self.run, entry, checkpoint["id"], digest(subject), state["plan_digest"])
                    self.require(set(subject) == {"plan_digest", "checkpoint_id", "action", "inputs", "candidate"} and
                                 subject.get("plan_digest") == state["plan_digest"] and
                                 subject.get("checkpoint_id") == checkpoint["id"] and
                                 isinstance(subject.get("action"), str) and bool(subject["action"].strip()) and
                                 isinstance(subject.get("inputs"), list) and bool(subject["inputs"]) and
                                 (receipt or subject.get("candidate") in (None, state["candidate"])),
                                 "context.json/snapshots/checkpoints", "checkpoint subject lacks plan/action/inputs")
                    if isinstance(subject.get("inputs"), list) and not receipt:
                        names = set()
                        modes = index(self.repo)
                        for item in subject["inputs"]:
                            if not isinstance(item, dict) or set(item) != {"path", "hash", "mode"}:
                                self.errors.append("checkpoint input needs exact path/hash/mode fields")
                                continue
                            name = item["path"]
                            self.require(name not in names, "checkpoint/inputs", "duplicate input path")
                            names.add(name)
                            self.require(within(name, contract["scope"]["paths"]) or name in self.context.get("verification_inputs", []),
                                         "checkpoint/inputs", "input not declared in scope/verification inputs")
                            actual = working_identity(self.repo, name, modes)
                            self.require(actual == {"hash": item["hash"], "mode": item["mode"]},
                                         "checkpoint/inputs", "checkpoint input changed")
                    grant = latest_approval(state, "checkpoint", "checkpoint:" + checkpoint["id"], digest(subject))
                    self.require(grant is not None and grant["outcome"] == "approved", "state.json/approvals", "named T4 checkpoint lacks current approval")

    def check_ready_claim(self):
        state, contract, evidence = self.state, self.contract, self.evidence
        if state["status"] not in ("READY_FOR_REVIEW", "ACCEPTED"):
            return
        self.require(state["current_phase"] == "delivery", "state.json/current_phase", "ready/accepted must be at delivery")
        if contract is None or evidence is None:
            return
        self.require(state["plan_digest"] is not None and state["candidate"] is not None,
                     "state.json", "ready claims need plan and candidate")
        plan = latest_approval(state, "plan", "implementation-plan", state["plan_digest"])
        self.require(plan is not None and plan["outcome"] == "approved", "state.json/approvals", "no current approved plan")
        self.check_verification_claim()
        self.check_review_claim()
        self.require(not any(item["blocking"] and item["resolution"] is None for item in state["decisions"]),
                     "state.json/decisions", "unresolved blocking decision")
        for name in ("delivery.md", "pr-draft.md"):
            path = self.ref(name, name)
            if path:
                text = path.read_text(encoding="utf-8")
                self.require(state["candidate"] is not None and state["candidate"] in text and
                             state["plan_digest"] is not None and state["plan_digest"] in text,
                             name, "output not tied to current candidate and plan")
        self.check_checkpoint_claims()
        if state["status"] == "ACCEPTED":
            final = latest_approval(state, "final", "candidate", state["candidate"])
            self.require(final is not None and final["outcome"] == "approved", "state.json/approvals", "accepted claim lacks current final approval")

    def validate(self):
        for operation in (self.check_policy, self.check_state, self.check_contract,
                          self.check_snapshots, self.check_approvals, self.check_evidence,
                          self.check_ready_claim):
            try:
                operation()
            except (InvalidInput, OSError, ValueError, TypeError, KeyError) as exc:
                self.errors.append(f"{operation.__name__}: {exc}")
        from .observations import retained
        try:
            retained(self.run, self.evidence)
        except (InvalidInput, OSError, ValueError, TypeError, KeyError) as exc:
            self.errors.append(f"verification observations: {exc}")
        if self.managed and not self.errors:
            from .journal import capture, check_managed
            try:
                actual = capture(self.repo, self.run, self.state, self.policy, self.contract,
                                 self.evidence, self.context)
                check_managed(self.repo, self.run, self.state, actual)
            except (InvalidInput, OSError, ValueError, TypeError, KeyError) as exc:
                self.errors.append(f"checkpoint journal: {exc}")
        return self.errors


def validate_run(repo, run_id):
    return RunValidator(repo, run_id).validate()
