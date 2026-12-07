"""Retained verification attempts; unresolved attempts cannot leave an old pass current."""

import re

from .errors import InvalidInput
from .paths import safe_path
from .records import bytes_digest, digest, load_json, schema_errors

ATTEMPT = re.compile(r"V[0-9a-f]{32}")


def retained(run, evidence, *, allow_pending=False):
    """Validate attempts and return their immutable artifact paths for the journal."""
    root = safe_path(run, "observations")
    if not root.exists():
        return []
    if not root.is_dir():
        raise InvalidInput("observations must be a directory")
    checks = {item["id"]: item for item in (evidence or {}).get("checks", [])}
    files = []
    children = list(root.iterdir())
    if len(children) > 10000:
        raise InvalidInput("too many observation entries; operator retention review required")
    for directory in children:
        if not ATTEMPT.fullmatch(directory.name):
            raise InvalidInput("unknown observation directory; reconcile without deleting unrelated files")
        prefix = "observations/" + directory.name
        safe_path(run, prefix, must_exist=True)
        # A directory/failed temp before intent publication proves no process launch.
        intent_path = safe_path(run, prefix + "/intent.json")
        if not intent_path.exists():
            continue
        intent = load_json(intent_path)
        keys = {"schema_version", "attempt_id", "run_id", "sequence", "state_digest", "plan_digest", "check_id", "stage",
                "snapshot", "before", "argv", "cwd", "timeout_seconds", "adapter", "max_output_bytes", "permission", "started_at"}
        if not isinstance(intent, dict) or set(intent) != keys or intent["schema_version"] != "0.1.0" or intent["attempt_id"] != directory.name:
            raise InvalidInput("malformed verification intent")
        if intent["run_id"] != run.name or type(intent["sequence"]) is not int or intent["sequence"] < 0:
            raise InvalidInput("verification intent run/sequence mismatch")
        if digest(intent["before"]) != intent["snapshot"]:
            raise InvalidInput("verification intent snapshot disagrees")
        if allow_pending and directory.name not in checks:
            continue
        result_path = safe_path(run, prefix + "/result.json")
        if not result_path.is_file():
            raise InvalidInput(f"{prefix}: interrupted attempt needs explicit failed/unknown reconciliation")
        result = load_json(result_path)
        if not isinstance(result, dict) or set(result) != {"schema_version", "attempt_id", "intent_digest", "after", "stable", "log", "check"}:
            raise InvalidInput("malformed verification observation")
        if result["schema_version"] != "0.1.0" or result["attempt_id"] != directory.name or result["intent_digest"] != digest(intent):
            raise InvalidInput("verification observation/intent identity mismatch")
        check = result["check"]
        errors = schema_errors({"schema_version": "0.1.0", "run_id": intent["run_id"], "checks": [check], "criteria": [], "reviews": []}, "evidence")
        if errors:
            raise InvalidInput("observation check: " + "; ".join(errors))
        for key in ("check_id", "stage", "snapshot", "argv", "cwd", "started_at"):
            if check[key] != intent[key]:
                raise InvalidInput("verification observation changed its intended command/subject")
        if check["id"] != directory.name or check != checks.get(directory.name):
            raise InvalidInput(f"{prefix}: uncommitted observation must be appended exactly before further work")
        if type(result["stable"]) is not bool or not result["stable"] and check["result"] == "passed":
            raise InvalidInput("stale verification cannot pass")
        if result["stable"] and result["after"] != intent["before"]:
            raise InvalidInput("stable observation does not retain the same before/after identity")
        log = result["log"]
        if not isinstance(log, dict) or set(log) != {"file", "hash"} or log["file"] != prefix + "/log.json" or check["log_ref"] != log["file"]:
            raise InvalidInput("invalid retained verification log")
        log_path = safe_path(run, log["file"], must_exist=True)
        if bytes_digest(log_path.read_bytes()) != log["hash"]:
            raise InvalidInput("retained verification log changed")
        permission = intent["permission"]
        if not isinstance(permission, dict) or set(permission) != {"file", "hash"}:
            raise InvalidInput("invalid retained execution permission reference")
        path = safe_path(run, permission["file"], must_exist=True)
        if bytes_digest(path.read_bytes()) != permission["hash"]:
            raise InvalidInput("retained execution permission receipt changed")
        files.extend([intent_path, result_path, log_path, path])
    return files
