"""Immutable checkpoint envelopes; state.json remains the commit pointer."""

from pathlib import Path
import re

from .errors import InvalidInput
from .paths import reference, safe_path
from .records import bytes_digest, digest, load_json, schema_errors

MUTABLE = {"contract.json", "evidence.json", "context.json", "plan.md", "discovery.md",
           "delivery.md", "pr-draft.md", "review-packet.md"}


def journal_name(state):
    return f".ewt/checkpoints/{state['sequence']}-{digest(state)[7:]}.json"


def capture(repo, run, state, policy, contract, evidence, context):
    """Capture declared artifacts, not arbitrary local payloads or unused logs."""
    files = {}
    def add(path, immutable=False):
        path = Path(path)
        if path.is_relative_to(run):
            name = path.relative_to(run).as_posix()
            key = "run:" + name
            immutable = immutable and name not in MUTABLE
        else:
            key = "repo:" + path.relative_to(repo).as_posix()
            immutable = False  # Source edits are covered by the candidate, not frozen as logs.
        raw = path.read_bytes()
        previous = files.get(key, {})
        files[key] = {"hash": bytes_digest(raw), "immutable": immutable or previous.get("immutable", False)}
    def ref(value, immutable=True):
        add(reference(repo, run, value), immutable)
    add(safe_path(repo, ".engineering/policy.json", must_exist=True))
    for name in (*MUTABLE, "ticket.md"):
        path = safe_path(run, name)
        if path.is_file():
            add(path, name == "ticket.md")
    if contract:
        ref(contract["source_ref"])
    for decision in state["decisions"]:
        for value in decision["evidence_refs"]:
            ref(value)
        if decision["resolution"]:
            ref(decision["resolution"]["source_ref"])
    for approval in state["approvals"]:
        ref(approval["source_ref"])
    if state["blocker"]:
        ref(state["blocker"]["reference"])
    if evidence:
        for item in evidence["checks"]:
            if item["log_ref"]:
                ref(item["log_ref"])
        for item in evidence["reviews"]:
            ref(item["source_ref"])
    snapshots = context.get("snapshots", {})
    for key in ("start", "plan", "candidate"):
        if key in snapshots:
            ref(snapshots[key])
    for value in snapshots.get("checkpoints", {}).values():
        ref(value)
    for name in context.get("instruction_paths", []) + context.get("verification_inputs", []):
        add(safe_path(repo, name, must_exist=True))
    from .observations import retained
    for path in retained(run, evidence, allow_pending=True):
        add(path, immutable=True)
    return {"state": state, "policy": policy, "contract": contract, "evidence": evidence,
            "context": context, "files": dict(sorted(files.items()))}


def current_entry(run, state):
    path = safe_path(run, journal_name(state))
    directory = safe_path(run, ".ewt/checkpoints")
    if not path.exists():
        if directory.exists() and any(directory.glob("*.json")):
            raise InvalidInput("state has no matching committed journal entry; inspect out-of-band edits/recovery")
        return None
    entry = load_json(path)
    validate_chain(run, entry, state)
    return entry


def validate_chain(run, entry, state):
    seen = set()
    while True:
        if not isinstance(entry, dict) or set(entry) != {"schema_version", "bundle", "previous", "decision", "gates"} or entry["schema_version"] != "0.1.0":
            raise InvalidInput("invalid/unknown checkpoint journal envelope")
        bundle = entry["bundle"]
        if not isinstance(bundle, dict) or set(bundle) != {"state", "policy", "contract", "evidence", "context", "files"} or bundle["state"] != state:
            raise InvalidInput("journal bundle disagrees with committed state")
        if (not all(isinstance(bundle[key], dict) for key in ("policy", "context", "files")) or
                any(bundle[key] is not None and not isinstance(bundle[key], dict) for key in ("contract", "evidence"))):
            raise InvalidInput("malformed journal bundle records")
        if schema_errors(state, "state"):
            raise InvalidInput("journal state does not match the supported schema")
        gates = entry["gates"]
        if (not isinstance(gates, dict) or set(gates) != {"checkpoints"} or
                not isinstance(gates["checkpoints"], dict) or
                any(not isinstance(key, str) or not isinstance(value, str) or
                    not re.fullmatch(r"sha256:[0-9a-f]{64}", value)
                    for key, value in gates["checkpoints"].items())):
            raise InvalidInput("invalid checkpoint gate receipt")
        if gates["checkpoints"] and (state["current_phase"] != "implement" or state["status"] != "IN_PROGRESS" or
                len(gates["checkpoints"]) != 1 or bundle["context"].get("active_checkpoint") not in gates["checkpoints"]):
            raise InvalidInput("checkpoint receipt is not a guarded pre-batch implementation entry")
        identity = digest(entry)
        if identity in seen:
            raise InvalidInput("checkpoint journal cycle")
        seen.add(identity)
        previous = entry["previous"]
        if previous is None:
            control = entry["decision"]
            if state["sequence"] != 0 and (not isinstance(control, dict) or
                    not isinstance(control.get("record"), dict) or control["record"].get("action") != "adopt-current"):
                raise InvalidInput("nonzero journal baseline lacks explicit adoption decision")
            return
        if not isinstance(previous, dict) or set(previous) != {"file", "digest"}:
            raise InvalidInput("invalid previous checkpoint reference")
        parent = load_json(safe_path(run, previous["file"], must_exist=True))
        if digest(parent) != previous["digest"]:
            raise InvalidInput("prior checkpoint journal was modified")
        try:
            old = parent["bundle"]["state"]
            if old["sequence"] + 1 != state["sequence"] or previous["file"] != journal_name(old):
                raise InvalidInput("checkpoint journal sequence/path is inconsistent")
        except (TypeError, KeyError) as exc:
            raise InvalidInput("malformed prior checkpoint") from exc
        entry, state = parent, old


def immutable_history(repo, run, entry):
    if entry is None:
        return
    while True:
        decision = entry["decision"]
        if decision is not None:
            if not isinstance(decision, dict) or set(decision) != {"file", "hash", "record"}:
                raise InvalidInput("invalid retained control decision")
            path = safe_path(run, decision["file"], must_exist=True)
            if bytes_digest(path.read_bytes()) != decision["hash"]:
                raise InvalidInput("retained control decision changed")
        files = entry["bundle"]["files"]
        if not isinstance(files, dict):
            raise InvalidInput("journal artifact manifest is not an object")
        for key, item in files.items():
            if not isinstance(key, str):
                raise InvalidInput("journal artifact key must be a string")
            if not isinstance(item, dict) or set(item) != {"hash", "immutable"} or type(item["immutable"]) is not bool:
                raise InvalidInput("malformed journal artifact identity")
            if key.startswith("run:"):
                path = safe_path(run, key[4:])
            elif key.startswith("repo:"):
                path = safe_path(repo, key[5:])
            else:
                raise InvalidInput("invalid journal artifact namespace")
            if item["immutable"] and (not path.is_file() or bytes_digest(path.read_bytes()) != item["hash"]):
                raise InvalidInput(f"previous immutable artifact changed or disappeared: {key}")
        previous = entry["previous"]
        if previous is None:
            return
        entry = load_json(safe_path(run, previous["file"], must_exist=True))


def check_managed(repo, run, state, actual):
    entry = current_entry(run, state)
    if entry:
        immutable_history(repo, run, entry)
        if entry["bundle"] != actual:
            raise InvalidInput("run has uncommitted artifact changes; checkpoint a validated proposal or reconcile them")


def checkpoint_receipt(run, entry, checkpoint_id, subject_digest, plan_digest):
    """Only an actually committed, guarded pre-batch entry counts as a receipt."""
    while entry is not None:
        state = entry["bundle"]["state"]
        if (state["current_phase"] == "implement" and state["status"] == "IN_PROGRESS" and
                state["plan_digest"] == plan_digest and
                entry.get("gates", {}).get("checkpoints", {}).get(checkpoint_id) == subject_digest):
            return True
        parent = entry["previous"]
        entry = load_json(safe_path(run, parent["file"], must_exist=True)) if parent else None
    return False
