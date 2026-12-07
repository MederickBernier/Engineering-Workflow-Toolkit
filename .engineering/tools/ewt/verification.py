"""Bounded policy command execution with durable observations and guarded evidence."""

import copy
from datetime import datetime
import re
import uuid

from . import journal, output, process, storage
from .checkpoint import bundle, checkpoint, run_directory
from .errors import Blocked, InvalidInput
from .identity import candidate_snapshot
from .paths import safe_path
from .records import bytes_digest, digest, load_json, utc_timestamp
from .validation import RunValidator, latest_approval


def fingerprint(validator):
    state, context = validator.state, validator.context
    start = load_json(safe_path(validator.run, context["snapshots"]["start"], must_exist=True))
    return candidate_snapshot(validator.repo, state["base_revision"], validator.contract["scope"]["paths"],
                              start, context.get("verification_inputs", []))


def permission(validator, check_id, stage, filename):
    if filename is None:
        raise Blocked("execution needs an explicit retained host-permission receipt; policy is not host permission")
    path = safe_path(validator.run, filename, must_exist=True)
    if not filename.startswith("sources/"):
        raise InvalidInput("retain host-permission receipts under sources/ with unique immutable names")
    data = load_json(path)
    keys = {"schema_version", "run_id", "sequence", "state_digest", "plan_digest", "check_id", "stage", "snapshot",
            "argv", "cwd", "timeout_seconds", "actor", "at", "origin", "allowed", "effects", "adapter",
            "max_output_bytes", "redact_values"}
    if not isinstance(data, dict) or set(data) != keys or data.get("schema_version") != "0.1.0":
        raise InvalidInput("invalid/unknown host-permission receipt fields or version")
    state = validator.state
    command = validator.policy["checks"][check_id]
    expected = {"run_id": state["run_id"], "sequence": state["sequence"], "state_digest": digest(state),
                "plan_digest": state["plan_digest"], "check_id": check_id, "stage": stage,
                "snapshot": digest(fingerprint(validator)), **{key: command[key] for key in ("argv", "cwd", "timeout_seconds")}}
    if type(data["sequence"]) is not int or any(data[key] != value for key, value in expected.items()):
        raise Blocked("host-permission receipt does not bind the current state, command and snapshot")
    if data["allowed"] is not True or data["actor"] not in validator.policy["approvers"]["verification"]:
        raise Blocked("host permission was denied or its recording actor is not a verification approver")
    if any(not isinstance(data[key], str) or not data[key].strip() for key in ("at", "origin", "effects")):
        raise InvalidInput("host permission needs timestamp, original host source and reviewed command effects")
    if not utc_timestamp(data["at"]) or not (datetime.fromisoformat(state["updated_at"]) <= datetime.fromisoformat(data["at"]) <= datetime.fromisoformat(storage.now())):
        raise InvalidInput("host-permission time must be current UTC after the reviewed checkpoint")
    if data["adapter"] not in output.ADAPTERS or command["requires_tests"] and data["adapter"] != "unittest":
        raise InvalidInput("select a supported check-specific adapter; required tests need unittest")
    if type(data["max_output_bytes"]) is not int or not 1024 <= data["max_output_bytes"] <= 1048576:
        raise InvalidInput("output limit must be 1024 through 1048576 bytes")
    if (not isinstance(data["redact_values"], list) or len(data["redact_values"]) > 100 or
            any(not isinstance(value, str) or not 1 <= len(value) <= 4096 for value in data["redact_values"])):
        raise InvalidInput("redact_values needs at most 100 literal strings of 1 through 4096 characters")
    return data, {"file": filename, "hash": bytes_digest(path.read_bytes())}


def verify(repo, run_id, check_id, *, permission_file=None, stage="candidate", skip_reason=None, _fault=None):
    repo, run = run_directory(repo, run_id)
    if not isinstance(check_id, str) or not re.fullmatch(r"[a-z][a-z0-9_-]*", check_id) or stage not in ("baseline", "candidate"):
        raise InvalidInput("invalid check ID or stage")
    if skip_reason is not None and (not isinstance(skip_reason, str) or not skip_reason.strip()):
        raise InvalidInput("a deliberate skip needs a nonempty reason")
    fault = _fault or (lambda name: None)
    with storage.writer_lock(run) as lock:
        validator = RunValidator(repo, run_id)
        errors = validator.validate()
        if errors:
            raise InvalidInput("cannot verify invalid/unreconciled current records: " + "; ".join(errors))
        state = validator.state
        entry = journal.current_entry(run, state)
        if entry is None:
            raise Blocked("establish or explicitly adopt a managed checkpoint before executing checks")
        if state["status"] != "IN_PROGRESS" or state["current_phase"] not in ("plan", "implement", "verify"):
            raise Blocked("checks run only in an active plan/implement/verify phase; return to verification before rerunning later work")
        if validator.contract is None or state["plan_digest"] is None or state["base_revision"] is None:
            raise Blocked("checks need a complete contract, current plan and recorded Git base")
        planned = load_json(safe_path(run, validator.context["snapshots"]["plan"], must_exist=True))["planned_checks"]
        if check_id not in {item["id"] for item in planned}:
            raise Blocked("check is not in the current approved planned-check set")
        if stage == "candidate":
            if state["candidate"] is None or state["current_phase"] == "plan":
                raise Blocked("candidate verification needs a recorded current candidate in implement/verify")
            grant = latest_approval(state, "plan", "implementation-plan", state["plan_digest"])
            if grant is None or grant["outcome"] != "approved":
                raise Blocked("candidate verification needs the current plan approval")
        command = validator.policy["checks"][check_id]
        before = fingerprint(validator)
        permit, permit_ref = permission(validator, check_id, stage, permission_file)
        cwd = safe_path(repo, command["cwd"], allow_root=True, must_exist=True)
        if not cwd.is_dir():
            raise InvalidInput("configured check cwd is not a directory")
        # Reject implicit batch dispatch before creating an execution intent.
        if skip_reason is None and process.os.name == "nt":
            process.executable(command["argv"], cwd)
        original = bundle(validator)
        old_raw = safe_path(run, "state.json", must_exist=True).read_bytes()
        attempt_id = "V" + uuid.uuid4().hex
        prefix = "observations/" + attempt_id
        started = storage.now()
        intent = {"schema_version": "0.1.0", "attempt_id": attempt_id, "run_id": run_id,
                  "sequence": state["sequence"], "state_digest": digest(state), "plan_digest": state["plan_digest"],
                  "check_id": check_id, "stage": stage, "snapshot": digest(before), "before": before,
                  "argv": command["argv"], "cwd": command["cwd"], "timeout_seconds": command["timeout_seconds"],
                  "adapter": permit["adapter"], "max_output_bytes": permit["max_output_bytes"],
                  "permission": permit_ref, "started_at": started}
        redactions = output.secrets(permit["redact_values"])
        def unchanged():
            lock.check_identity()
            if safe_path(run, "state.json", must_exist=True).read_bytes() != old_raw:
                raise Blocked("state changed outside the verification lock")
            if bytes_digest(safe_path(run, permission_file, must_exist=True).read_bytes()) != permit_ref["hash"]:
                raise Blocked("host-permission receipt changed")
            fresh = RunValidator(repo, run_id, managed=False)
            if bundle(fresh) != original or fingerprint(fresh) != before:
                raise Blocked("authoritative inputs changed; verification evidence is stale")
        unchanged()
        storage.atomic_json(run, run / (prefix + "/intent.json"), intent)
        fault("intent_written")
        unchanged()
        cwd = safe_path(repo, command["cwd"], allow_root=True, must_exist=True)
        if not cwd.is_dir():
            raise Blocked("configured cwd changed before launch")
        if skip_reason is not None:
            outcome = {"kind": "skipped", "exit_code": None, "output": b"", "truncated": False, "reason": "Deliberate skip: " + skip_reason}
        else:
            try:
                outcome = process.run(command["argv"], cwd, command["timeout_seconds"], permit["max_output_bytes"])
            except OSError as exc:
                outcome = {"kind": "failed" if getattr(exc, "started", True) else "unavailable", "exit_code": None, "output": b"", "truncated": False,
                           "reason": "Execution/capture failed; completion unknown unless marked unavailable. Inspect host constraints before retrying."}
            except KeyboardInterrupt:
                outcome = {"kind": "failed", "exit_code": None, "output": b"", "truncated": False,
                           "reason": "Execution interrupted; outcome unknown and process job closed."}
        fault("executed")
        stable = True
        try:
            after = fingerprint(RunValidator(repo, run_id, managed=False))
        except (InvalidInput, OSError):
            after = None
        try:
            unchanged()
        except (InvalidInput, OSError, Blocked):
            stable = False
        result, counts, reason = outcome["kind"], None, outcome["reason"]
        if result == "executed":
            result, counts, reason = output.evaluate(outcome["output"], outcome["exit_code"], permit["adapter"],
                                                     command["requires_tests"], truncated=outcome["truncated"])
        if not stable:
            result, reason = "failed", "Authoritative inputs changed during the check; evidence is stale and must be reconciled."
        elif result in ("skipped", "unavailable"):
            reason += " Command not executed; argv/cwd are planned only."
        ended = storage.now()
        check = {"id": attempt_id, "check_id": check_id, "stage": stage, "snapshot": digest(before),
                 "argv": command["argv"], "cwd": command["cwd"], "started_at": started, "ended_at": ended,
                 "exit_code": outcome["exit_code"], "counts": counts, "result": result,
                 "log_ref": prefix + "/log.json", "criterion_ids": next(item["criterion_ids"] for item in planned if item["id"] == check_id),
                 "notes": output.sanitize(reason, redactions)}
        log = {"schema_version": "0.1.0", "attempt_id": attempt_id, "output": output.sanitize(outcome["output"], redactions, incomplete=outcome["truncated"]),
               "truncated": outcome["truncated"], "notes": check["notes"]}
        storage.atomic_json(run, run / check["log_ref"], log)
        observation = {"schema_version": "0.1.0", "attempt_id": attempt_id, "intent_digest": digest(intent),
                       "after": after, "stable": stable, "log": {"file": check["log_ref"], "hash": bytes_digest((run / check["log_ref"]).read_bytes())}, "check": check}
        storage.atomic_json(run, run / (prefix + "/result.json"), observation)
        fault("observation_written")
        if not stable:
            raise Blocked("stale observation retained under " + prefix + "; reconcile it before another operation")
        evidence = copy.deepcopy(validator.evidence) if validator.evidence else {
            "schema_version": "0.1.0", "run_id": run_id, "checks": [], "criteria": [], "reviews": []}
        evidence["checks"].append(check)
        # New attempts invalidate assessments using older observations. A passing
        # command does not automatically prove the criterion's behavior.
        if stage == "candidate":
            for item in evidence["criteria"]:
                if item["candidate"] == state["candidate"] and any(
                        old["id"] in item["evidence_ids"] and old["check_id"] == check_id for old in evidence["checks"][:-1]):
                    item.update(result="unknown", evidence_ids=[], notes="Reassess against the latest check attempt.")
        # Final race check before any mutable artifact update. The observation is
        # already durable if a later write/commit fails.
        unchanged()
        storage.atomic_json(run, run / "evidence.json", evidence, replace=True)
        proposal = prefix + "/state.next.json"
        storage.atomic_json(run, run / proposal, state)
        fault("evidence_written")
        checkpoint(repo, run_id, state["sequence"], proposal, _held_lock=lock)
        return check
