"""Read-only Git/filesystem identity construction; never stages or edits files."""

import os
from pathlib import Path
import re
import stat
import subprocess

from .errors import InvalidInput
from .paths import normalized, safe_path, within
from .records import bytes_digest, digest

RUNS = ".engineering/runs/"


def git(repo, *args):
    env = dict(os.environ)
    env["GIT_OPTIONAL_LOCKS"] = "0"
    for key in ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_OBJECT_DIRECTORY",
                "GIT_ALTERNATE_OBJECT_DIRECTORIES", "GIT_COMMON_DIR"):
        env.pop(key, None)
    try:
        result = subprocess.run(["git", "--literal-pathspecs", *args], cwd=repo, env=env,
                                capture_output=True, timeout=30)
    except (OSError, subprocess.SubprocessError) as exc:
        raise InvalidInput(f"Git inspection failed: {exc}") from exc
    if result.returncode:
        raise InvalidInput(f"git {args[0]} failed: {result.stderr.decode('utf-8', errors='replace').strip()}")
    return result.stdout


def validate_base(repo, base):
    if not isinstance(base, str) or not re.fullmatch(r"[0-9a-f]{40}|[0-9a-f]{64}", base):
        raise InvalidInput("base_revision must be a full lowercase Git object ID")
    validate_repository(repo)
    if git(repo, "rev-parse", "--verify", base + "^{commit}").decode().strip() != base:
        raise InvalidInput("base_revision must identify a commit directly")


def validate_repository(repo):
    actual_root = Path(git(repo, "rev-parse", "--show-toplevel").decode().strip()).resolve()
    if actual_root != Path(repo).resolve():
        raise InvalidInput("repository context must be the Git working-tree root")


def tree(repo, base):
    result = {}
    for record in git(repo, "ls-tree", "-r", "-z", "--full-tree", base).split(b"\0"):
        if not record:
            continue
        meta, raw_path = record.split(b"\t", 1)
        mode, kind, oid = meta.decode().split()
        name = raw_path.decode("utf-8")
        normalized(name)
        result[name] = (mode, kind, oid)
    return result


def index(repo):
    result = {}
    for record in git(repo, "ls-files", "--stage", "-z").split(b"\0"):
        if not record:
            continue
        meta, raw_path = record.split(b"\t", 1)
        mode, oid, stage = meta.decode().split()
        if stage != "0":
            raise InvalidInput("unmerged index: reconcile conflicts before fingerprinting")
        name = raw_path.decode("utf-8")
        normalized(name)
        result[name] = (mode, oid)
    return result


def working_identity(repo, name, modes):
    path = safe_path(repo, name)
    if not path.exists():
        return None
    before = path.stat()
    if not stat.S_ISREG(before.st_mode):
        raise InvalidInput(f"{name}: only regular file inputs are supported")
    raw = path.read_bytes()
    after = safe_path(repo, name, must_exist=True).stat()
    if (before.st_ino, before.st_size, before.st_mtime_ns) != (
            after.st_ino, after.st_size, after.st_mtime_ns):
        raise InvalidInput(f"{name}: input changed during hashing")
    mode = modes.get(name, ("100644", ""))[0] if os.name == "nt" else (
        "100755" if before.st_mode & 0o111 else "100644")
    if mode not in ("100644", "100755"):
        raise InvalidInput(f"{name}: unsupported index mode {mode}")
    return {"hash": bytes_digest(raw), "mode": mode}


def inventory(repo, base, scope, inputs):
    validate_base(repo, base)
    for name in scope:
        if within(name, [".engineering/runs"]):
            raise InvalidInput("mutable run records cannot be product edit scope")
    for name in inputs:
        normalized(name)
        if name.startswith(RUNS):
            parts = name.split("/")
            if len(parts) < 5 or parts[3] != "inputs":
                raise InvalidInput("run-local verification data must be frozen under <run-id>/inputs/")
    for name in [*scope, *inputs]:
        safe_path(repo, name)
        if name == ".git" or name.startswith(".git/"):
            raise InvalidInput("Git metadata cannot be a candidate input")
    base_tree, modes = tree(repo, base), index(repo)
    current = {name.decode("utf-8") for name in git(
        repo, "ls-files", "--cached", "--others", "--exclude-standard", "-z").split(b"\0") if name}
    def changed(*args):
        return {name.decode("utf-8") for name in git(repo, "diff", "--no-ext-diff",
                "--no-textconv", "--no-renames", "--name-only", "-z", *args, "--").split(b"\0") if name}
    dirty = changed(base) | changed("--cached", base) | (current - modes.keys())
    mixed = changed() & changed("--cached", base)
    if any(within(name, scope) or name in inputs for name in mixed):
        raise InvalidInput("included paths have both staged and unstaged changes; reconcile intended bytes")
    # Mutable run output must not change the candidate as evidence is recorded.
    visible = lambda name: not name.startswith(RUNS) or name in inputs
    dirty = {name for name in dirty if visible(name)}
    selected = {name for name in current | base_tree.keys()
                if visible(name) and (within(name, scope) or name in inputs)}
    selected.update(inputs)
    for name in scope:
        path = safe_path(repo, name)
        if not path.is_dir() and (name not in base_tree or base_tree[name][1] == "blob"):
            selected.add(name)
    for name in dirty | selected:
        normalized(name)
    if any(name in base_tree and name not in modes and safe_path(repo, name).exists()
           for name in selected):
        raise InvalidInput("included staged deletion still has untracked working content; reconcile intended bytes")
    aliases = [os.path.normcase(name) for name in selected]
    if len(set(aliases)) != len(aliases):
        raise InvalidInput("candidate paths collide under platform case rules")
    return base_tree, modes, dirty, selected


def index_identity(repo, name, modes):
    if name not in modes:
        return None
    mode, oid = modes[name]
    if mode not in ("100644", "100755"):
        raise InvalidInput(f"{name}: unsupported index mode")
    return {"hash": bytes_digest(git(repo, "cat-file", "blob", oid)), "mode": mode}


def starting_snapshot(repo, base, scope, inputs=()):
    _, modes, dirty, selected = inventory(repo, base, scope, inputs)
    return {"base_revision": base, "dirty_paths": sorted(dirty),
            "excluded_paths": sorted(dirty - selected),
            "entries": [{"path": name, "working": working_identity(repo, name, modes),
                         "index": index_identity(repo, name, modes)}
                        for name in sorted(dirty | selected)]}


def candidate_snapshot(repo, base, scope, start, inputs=()):
    base_tree, modes, dirty, selected = inventory(repo, base, scope, inputs)
    if not isinstance(start, dict):
        raise InvalidInput("starting snapshot must be an object")
    if start.get("base_revision") != base:
        raise InvalidInput("starting snapshot base disagrees with candidate base")
    if set(start) != {"base_revision", "dirty_paths", "excluded_paths", "entries"}:
        raise InvalidInput("starting snapshot has missing or unknown fields")
    for key in ("dirty_paths", "excluded_paths"):
        values = start[key]
        if not isinstance(values, list) or any(not isinstance(name, str) for name in values) or values != sorted(set(values)):
            raise InvalidInput(f"starting snapshot {key} must be a sorted unique path list")
        for name in values:
            normalized(name)
    if not set(start["excluded_paths"]) <= set(start["dirty_paths"]):
        raise InvalidInput("excluded starting paths must be recorded dirty paths")
    if not isinstance(start["entries"], list):
        raise InvalidInput("starting snapshot entries must be an array")
    for entry in start["entries"]:
        if not isinstance(entry, dict) or set(entry) != {"path", "working", "index"}:
            raise InvalidInput("starting snapshot entry has missing or unknown fields")
        normalized(entry["path"])
        for key in ("working", "index"):
            value = entry[key]
            if value is not None and (not isinstance(value, dict) or set(value) != {"hash", "mode"} or
                    not isinstance(value["hash"], str) or not re.fullmatch(r"sha256:[0-9a-f]{64}", value["hash"]) or
                    value["mode"] not in ("100644", "100755")):
                raise InvalidInput("invalid starting hash/mode identity")
    initial = {entry["path"]: entry for entry in start.get("entries", [])}
    if len(initial) != len(start.get("entries", [])):
        raise InvalidInput("duplicate starting snapshot path")
    if list(initial) != sorted(initial) or not set(start["dirty_paths"]) <= initial.keys():
        raise InvalidInput("starting entries must be sorted and include dirty paths")
    excluded = set(start.get("excluded_paths", []))
    for name in dirty - selected | excluded:
        if name not in initial or name not in excluded:
            raise InvalidInput(f"{name}: unexplained change outside candidate scope")
        if (working_identity(repo, name, modes) != initial[name]["working"] or
                index_identity(repo, name, modes) != initial[name]["index"]):
            raise InvalidInput(f"{name}: unrelated starting work changed; reconcile ownership")
    manifest = []
    for name in sorted(selected):
        before = None
        if name in base_tree:
            mode, kind, oid = base_tree[name]
            if kind != "blob" or mode not in ("100644", "100755"):
                raise InvalidInput(f"{name}: symlinks/submodules need a tailored identity method")
            before = {"hash": bytes_digest(git(repo, "cat-file", "blob", oid)), "mode": mode}
        after = working_identity(repo, name, modes)
        changed = name in dirty
        if not changed:
            before = initial.get(name, {}).get("working", after)
            kind, origin = "INPUT", "verification-input"
        else:
            kind = "A" if before is None else "D" if after is None else "M"
            origin = "pre-existing-used" if name in start["dirty_paths"] else "run"
        manifest.append({"path": name, "change_type": kind, "before": before,
                         "after": after, "origin": origin})
    return {"base_revision": base, "starting_state": digest(start), "manifest": manifest}


def plan_snapshot(repo, contract, plan_text, instruction_paths, policy_path=".engineering/policy.json"):
    from .records import load_json
    policy = load_json(safe_path(repo, policy_path, must_exist=True))
    ids = set(policy["tiers"][contract["tier"]]["required_checks"])
    ids.update(contract["additional_checks"])
    for criterion in contract["criteria"]:
        ids.update(criterion["check_ids"])
    for risk in contract["risks"]:
        ids.update(risk["check_ids"])
    checks = []
    for check_id in sorted(ids):
        if check_id not in policy["checks"]:
            raise InvalidInput(f"unconfigured planned check: {check_id}")
        checks.append({"id": check_id, **policy["checks"][check_id],
                       "criterion_ids": [item["id"] for item in contract["criteria"]
                                         if check_id in item["check_ids"]],
                       "risk_ids": [number for number, item in enumerate(contract["risks"])
                                    if check_id in item["check_ids"]]})
    instructions = [{"path": name, "hash": bytes_digest(
        safe_path(repo, name, must_exist=True).read_bytes())} for name in sorted(set(instruction_paths))]
    return {"contract": contract, "plan_text": plan_text.replace("\r\n", "\n").replace("\r", "\n"),
            "instructions": instructions,
            "policy": {"path": policy_path, "hash": bytes_digest(safe_path(repo, policy_path).read_bytes())},
            "effective_scope": contract["scope"], "planned_checks": checks,
            "checkpoint_ids": [item["id"] for item in contract["checkpoints"]]}


def applicable_instructions(repo, scope, inputs=()):
    names = {name.decode("utf-8") for name in git(repo, "ls-files", "--cached", "--others",
             "--exclude-standard", "-z").split(b"\0") if name}
    relevant = {name for name in names if not name.startswith(RUNS) and within(name, scope)} | set(scope) | set(inputs)
    candidates = {"AGENTS.md"}
    for name in relevant:
        normalized(name)
        parts = name.split("/")
        for length in range(1, len(parts) + 1):
            candidates.add("/".join(parts[:length] + ["AGENTS.md"]))
    result = set()
    for name in candidates:
        # A filename followed by /AGENTS.md is not a directory ancestor.
        parent = safe_path(repo, name.rpartition("/")[0], allow_root=True) if "/" in name else repo
        if parent.is_dir():
            path = safe_path(repo, name)
            if path.is_file():
                result.add(name)
    return result
