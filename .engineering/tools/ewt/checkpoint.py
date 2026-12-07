"""Guarded state commits. Direct writes outside this CLI remain subject to host controls."""

from datetime import datetime
from contextlib import nullcontext
from pathlib import Path

from .errors import Blocked, InvalidInput
from . import journal, storage
from .paths import safe_path
from .records import bytes_digest, digest, load_json, read_record, utc_timestamp
from .validation import PHASES, RUN_ID, RunValidator, latest_approval, open_findings
from .identity import validate_repository


def run_directory(repo, run_id):
    repo = Path(repo).resolve()
    validate_repository(repo)
    if not isinstance(run_id, str) or not RUN_ID.fullmatch(run_id):
        raise InvalidInput("invalid run ID")
    run = safe_path(repo, f".engineering/runs/{run_id}", must_exist=True)
    if not run.is_dir():
        raise InvalidInput("run path is not a directory")
    return repo, run


def bundle(validator):
    return journal.capture(validator.repo, validator.run, validator.state, validator.policy,
                           validator.contract, validator.evidence, validator.context)


def decision(repo, run, filename, action, state, policy, *, ceiling=None, **bindings):
    if filename is None:
        raise Blocked(f"{action} needs an explicit retained control decision")
    path = safe_path(run, filename, must_exist=True)
    data = load_json(path)
    keys = {"schema_version", "run_id", "sequence", "state_digest", "action", "actor", "at", "origin", "reason"} | bindings.keys()
    if not isinstance(data, dict) or set(data) != keys or data.get("schema_version") != "0.1.0":
        raise InvalidInput("control decision has missing/unknown fields or version")
    if type(data["sequence"]) is not int:
        raise InvalidInput("control decision sequence must be an integer")
    for key, value in {"run_id": state["run_id"], "sequence": state["sequence"],
                       "state_digest": digest(state), "action": action, **bindings}.items():
        if data.get(key) != value:
            raise InvalidInput(f"control decision {key} does not match the reviewed subject")
    role = "decision" if action == "cancel" else "scope"
    if data["actor"] not in policy["approvers"][role]:
        raise InvalidInput("control decision actor is not authorized for this operation")
    if any(not isinstance(data[key], str) or not data[key].strip() for key in ("origin", "reason")):
        raise InvalidInput("control decision needs original source and explicit reason")
    try:
        valid_time = utc_timestamp(data["at"]) and (
            datetime.fromisoformat(state["updated_at"]) <= datetime.fromisoformat(data["at"]) <= datetime.fromisoformat(ceiling or storage.now()))
    except (ValueError, TypeError):
        valid_time = False
    if not valid_time:
        raise InvalidInput("control decision needs a current UTC time after the reviewed checkpoint")
    return {"file": filename, "hash": bytes_digest(path.read_bytes()), "record": data}


def append_only(old, new, label):
    if len(new) < len(old) or new[:len(old)] != old:
        raise InvalidInput(f"{label} history cannot be removed, rewritten or reordered")


def histories(previous, proposed):
    old, new = previous["state"], proposed.state
    append_only(old["approvals"], new["approvals"], "approval")
    if len(new["decisions"]) < len(old["decisions"]):
        raise InvalidInput("decision history cannot be removed")
    for before, after in zip(old["decisions"], new["decisions"]):
        comparable = dict(after, resolution=before["resolution"])
        if comparable != before or (before["resolution"] is not None and after != before):
            raise InvalidInput("decision history changed; only an unresolved answer may be filled explicitly")
    evidence = previous["evidence"]
    if evidence is not None:
        if proposed.evidence is None:
            raise InvalidInput("existing evidence cannot be removed")
        append_only(evidence["checks"], proposed.evidence["checks"], "check")
        append_only(evidence["reviews"], proposed.evidence["reviews"], "review")
        current = {(item["id"], item["candidate"]): item for item in proposed.evidence["criteria"]}
        for item in evidence["criteria"]:
            key = (item["id"], item["candidate"])
            if key not in current or (item["candidate"] != new["candidate"] and current[key] != item):
                raise InvalidInput("historical criterion assessments must be retained unchanged")
    context = previous["context"]
    if context:
        for key in ("writer", "writer_context"):
            if context[key] != proposed.context.get(key):
                raise InvalidInput("logical writer identity/context cannot be replaced within a managed run")
        old_start = context.get("snapshots", {}).get("start")
        if old_start and old_start != proposed.context.get("snapshots", {}).get("start"):
            raise InvalidInput("the original starting snapshot cannot be replaced")


def transition(repo, run, previous, validator, decision_file, entry):
    old, new = previous["state"], validator.state
    if old["status"] in ("ACCEPTED", "CANCELLED"):
        raise Blocked("terminal runs cannot be changed; start a follow-up run")
    if (old["run_id"], old["ticket_id"], old["schema_version"]) != (new["run_id"], new["ticket_id"], new["schema_version"]):
        raise InvalidInput("run, ticket and schema identity are immutable")
    if old["base_revision"] is not None and old["base_revision"] != new["base_revision"]:
        raise InvalidInput("a managed run keeps its recorded Git base; use a new reviewed run to rebase")
    before, after = PHASES.index(old["current_phase"]), PHASES.index(new["current_phase"])
    if after > before + 1:
        raise InvalidInput("phase transitions cannot skip forward gates")
    if after > before and old["status"] != "IN_PROGRESS":
        raise Blocked("resume the interrupted phase before advancing it")
    if after > before and after >= 2 and new["base_revision"] is None:
        raise Blocked("record the actual Git base before completing discovery")
    if new["status"] == "ACCEPTED" and (old["status"] != "READY_FOR_REVIEW" or
            new["candidate"] != old["candidate"] or new["plan_digest"] != old["plan_digest"]):
        raise Blocked("acceptance is only from ready with the same candidate and plan")
    control = None
    if old["tier"] is not None and new["tier"] is None:
        raise InvalidInput("recorded risk tier cannot be cleared to bypass downgrade approval")
    if new["status"] == "CANCELLED":
        control = decision(repo, run, decision_file, "cancel", old, validator.policy, ceiling=new["updated_at"])
    if old["tier"] and new["tier"] and int(new["tier"][1]) < int(old["tier"][1]):
        if control is not None:
            raise InvalidInput("cancel and risk downgrade are separate decisions")
        control = decision(repo, run, decision_file, "risk-downgrade", old, validator.policy,
                           ceiling=new["updated_at"], from_tier=old["tier"], to_tier=new["tier"])
    if decision_file and control is None:
        raise InvalidInput("unused control decision; supply it only for cancellation or risk downgrade")
    histories(previous, validator)
    old_context, context = previous["context"], validator.context
    material = (previous["policy"] != validator.policy or previous["contract"] != validator.contract or
                old_context.get("instruction_paths", []) != context.get("instruction_paths", []) or
                old_context.get("verification_inputs", []) != context.get("verification_inputs", []) or
                old["plan_digest"] != new["plan_digest"])
    if material and old["plan_digest"] is not None and (after > 3 or new["candidate"] is not None):
        raise Blocked("material inputs changed; return to plan or earlier and clear the candidate")
    if old["candidate"] is not None and old["candidate"] != new["candidate"] and after > 4:
        raise Blocked("candidate changed; return to implementation or earlier and recheck downstream gates")
    if old["status"] == "WAITING_FOR_INPUT" and new["status"] == "IN_PROGRESS":
        pending = {item["id"] for item in old["decisions"] if item["blocking"] and item["resolution"] is None}
        answered = {item["id"] for item in new["decisions"] if item["resolution"] is not None}
        if not pending <= answered:
            raise Blocked("waiting material decisions still need explicit answers")
    remediating = False
    if before >= 5 and after <= 4 and validator.contract and validator.evidence:
        mode = validator.policy["tiers"][validator.contract["tier"]]["review"]
        reviews = validator.evidence["reviews"]
        remediating = bool(open_findings(reviews, mode)) or bool(reviews and reviews[-1]["verdict"] == "changes_requested")
    expected_cycles = old["remediation_cycles"] + int(remediating)
    if new["remediation_cycles"] != expected_cycles:
        raise InvalidInput("remediation counter must increment exactly once on a blocking review return")
    if expected_cycles > validator.policy["max_remediation_cycles"]:
        raise Blocked("remediation limit reached; escalate before another edit cycle")
    gates = {"checkpoints": {}}
    progressing = after > before or new["status"] == "IN_PROGRESS"
    if progressing and after >= 3 and any(item["blocking"] and item["resolution"] is None for item in new["decisions"]):
        raise Blocked("material decisions must be resolved before completing impact")
    if progressing and after >= 4:
        grant = latest_approval(new, "plan", "implementation-plan", new["plan_digest"])
        if not grant or grant["outcome"] != "approved":
            raise Blocked("implementation requires a current approved plan")
        if validator.contract["tier"] == "T4" and after == 4 and new["status"] == "IN_PROGRESS":
            active = context.get("active_checkpoint")
            ids = {item["id"] for item in validator.contract["checkpoints"]}
            closing = (active is None and before == 4 and old["status"] == "IN_PROGRESS" and
                       old_context.get("active_checkpoint") is not None)
            if not closing and (active not in ids or active not in context.get("snapshots", {}).get("checkpoints", {})):
                raise Blocked("T4 implementation requires an explicit active named checkpoint subject")
            if not closing:
                validator.check_checkpoint_claims([active], historical=False)
                subject = load_json(validator.ref(context["snapshots"]["checkpoints"][active], "active checkpoint"))
                gates["checkpoints"][active] = digest(subject)
        if validator.contract["tier"] == "T4" and after >= 5:
            for checkpoint in validator.contract["checkpoints"]:
                value = context.get("snapshots", {}).get("checkpoints", {}).get(checkpoint["id"])
                if value is None:
                    raise Blocked("a named T4 batch has no retained subject")
                subject = load_json(validator.ref(value, "checkpoint subject"))
                if not journal.checkpoint_receipt(run, entry, checkpoint["id"], digest(subject), new["plan_digest"]):
                    raise Blocked("complete T4 implementation only after guarded pre-batch checkpoint receipts")
            validator.check_checkpoint_claims()
    if progressing and after >= 6:
        validator.check_verification_claim()
    if progressing and after >= 7:
        validator.check_review_claim()
    if validator.errors:
        raise Blocked("phase gate failed: " + "; ".join(validator.errors))
    return control, gates


def checkpoint(repo, run_id, expect_sequence, next_state_file, *, decision_file=None, adopt_current=None, _fault=None, _held_lock=None):
    repo, run = run_directory(repo, run_id)
    if type(expect_sequence) is not int or expect_sequence < 0:
        raise InvalidInput("expected sequence must be a nonnegative integer")
    if next_state_file == "state.json" or next_state_file.startswith(".ewt/"):
        raise InvalidInput("proposal must be a separate run-relative file outside control storage")
    fault = _fault or (lambda stage: None)
    with (storage.writer_lock(run) if _held_lock is None else nullcontext(_held_lock)) as lock:
        if not lock.owner or lock.run != run:
            raise InvalidInput("checkpoint needs this run's owned writer lock")
        lock.check_identity()
        fault("locked")
        state_path = safe_path(run, "state.json", must_exist=True)
        old_raw = state_path.read_bytes()
        old = read_record(state_path, "state")
        if old["sequence"] != expect_sequence:
            raise Blocked(f"stale sequence: expected {expect_sequence}, observed {old['sequence']}")
        proposal_path = safe_path(run, next_state_file, must_exist=True)
        if proposal_path.samefile(state_path):
            raise InvalidInput("proposal aliases the committed state")
        proposal_raw = proposal_path.read_bytes()
        new = read_record(proposal_path, "state")
        if new["sequence"] != expect_sequence or new["updated_at"] != old["updated_at"]:
            raise InvalidInput("leave proposal sequence/updated_at unchanged; checkpoint owns both fields")
        stamp = storage.now()
        if datetime.fromisoformat(stamp) < datetime.fromisoformat(old["updated_at"]):
            raise Blocked("clock is older than the committed checkpoint")
        new.update(sequence=expect_sequence + 1, updated_at=stamp)
        entry = journal.current_entry(run, old)
        baseline_decision = None
        if entry is None:
            baseline = RunValidator(repo, run_id, managed=False)
            errors = baseline.validate()
            if errors:
                raise InvalidInput("cannot establish a baseline from changed/invalid current artifacts: " + "; ".join(errors))
            previous = bundle(baseline)
            if old["sequence"] != 0:
                baseline_decision = decision(repo, run, adopt_current, "adopt-current", old, baseline.policy,
                                             ceiling=stamp, bundle_digest=digest(previous))
            elif adopt_current:
                raise InvalidInput("initial sequence zero needs no adoption decision")
        else:
            if adopt_current:
                raise InvalidInput("run already has managed history; do not adopt it again")
            journal.immutable_history(repo, run, entry)
            previous = entry["bundle"]
        validator = RunValidator(repo, run_id, state_override=new, managed=False, history_entry=entry)
        observed = bundle(validator)
        errors = validator.validate()
        if errors:
            raise InvalidInput("proposed checkpoint: " + "; ".join(errors))
        control, gates = transition(repo, run, previous, validator, decision_file, entry)
        fault("validated")
        def recheck():
            lock.check_identity()
            if (safe_path(run, "state.json", must_exist=True).read_bytes() != old_raw or
                    safe_path(run, next_state_file, must_exist=True).read_bytes() != proposal_raw):
                raise Blocked("state or proposal changed outside the writer lock")
            journal.immutable_history(repo, run, entry)
            fresh = RunValidator(repo, run_id, state_override=new, managed=False, history_entry=entry)
            errors = fresh.validate()
            if errors or bundle(fresh) != observed:
                raise Blocked("authoritative artifacts/subjects changed during validation; retry after reconciliation")
            if transition(repo, run, previous, fresh, decision_file, entry) != (control, gates):
                raise Blocked("control decision or action gate changed during validation")
        recheck()
        if entry is None:
            entry = {"schema_version": "0.1.0", "bundle": previous, "previous": None, "decision": baseline_decision, "gates": {"checkpoints": {}}}
            storage.atomic_json(run, run / journal.journal_name(old), entry)
        current = {"schema_version": "0.1.0", "bundle": observed,
                   "previous": {"file": journal.journal_name(old), "digest": digest(entry)}, "decision": control, "gates": gates}
        storage.atomic_json(run, run / journal.journal_name(new), current)
        fault("journal_written")
        def before_replace():
            fault("before_replace")
            recheck()
        storage.atomic_json(run, state_path, new, replace=True, before_replace=before_replace)
        fault("state_replaced")
        return new


def recover_lock(repo, run_id, expect_sequence, expect_lock_digest, decision_file):
    repo, run = run_directory(repo, run_id)
    if type(expect_sequence) is not int or expect_sequence < 0:
        raise InvalidInput("expected sequence must be a nonnegative integer")
    with storage.writer_lock(run, recovery=True) as lock:
        payload = lock.payload()
        if not payload:
            raise Blocked("no unclean writer marker to recover")
        actual = bytes_digest(payload)
        if actual != expect_lock_digest:
            raise Blocked("writer marker changed; inspect the current digest before recovery")
        state_path = safe_path(run, "state.json", must_exist=True)
        state_raw = state_path.read_bytes()
        state = read_record(state_path, "state")
        if state["sequence"] != expect_sequence:
            raise Blocked("state sequence changed; recovery must bind the actual current checkpoint")
        policy = read_record(safe_path(repo, ".engineering/policy.json", must_exist=True), "policy")
        control = decision(repo, run, decision_file, "recover-lock", state, policy, lock_digest=actual)
        audit = {"schema_version": "0.1.0", "state_digest": digest(state), "lock_digest": actual,
                 "previous_marker_hex": payload.hex(), "decision": control}
        storage.atomic_json(run, run / (".ewt/recovery/" + digest(audit)[7:] + ".json"), audit)
        if (safe_path(run, "state.json", must_exist=True).read_bytes() != state_raw or
                read_record(safe_path(repo, ".engineering/policy.json", must_exist=True), "policy") != policy or
                bytes_digest(safe_path(run, decision_file, must_exist=True).read_bytes()) != control["hash"]):
            raise Blocked("recovery inputs changed; inspect them before retrying")
        if lock.payload() != payload:
            raise Blocked("writer marker changed during recovery")
        lock.set_payload(b"")
        return state["sequence"]
