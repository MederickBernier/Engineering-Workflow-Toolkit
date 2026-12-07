"""Check versioned/untracked EWT text assets; this is not an EWT run validator."""

from __future__ import annotations

import json
import hashlib
from pathlib import Path
import re
import subprocess
import sys
import unicodedata

HANDOFF = "CURRENT-STATE.md"
SNAPSHOT = re.compile(
    r"<!-- source-snapshot:start -->\n"
    r"Source snapshot: (pending|sha256:[0-9a-f]{64})\n"
    r"Source files: ([0-9]+)\n"
    r"Latest change: ([^\n]+)\n"
    r"<!-- source-snapshot:end -->")


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON key: {key}")
        result[key] = value
    return result


def reject_constant(value):
    raise ValueError(f"non-finite JSON number: {value}")


def load_json(path):
    return json.loads(path.read_text(encoding="utf-8"),
                      object_pairs_hook=unique_object, parse_constant=reject_constant)


def prose(text):
    """Remove fenced code before inspecting Markdown links and headings."""
    output = []
    marker = None
    length = 0
    for line in text.splitlines():
        fence = re.match(r"^\s*(`{3,}|~{3,})(.*)$", line)
        if fence:
            token, suffix = fence.groups()
            if marker is None:
                marker, length = token[0], len(token)
            elif token[0] == marker and len(token) >= length and not suffix.strip():
                marker = None
            continue
        if marker is None:
            output.append(line)
    if marker is not None:
        raise ValueError("unclosed fenced code block")
    return "\n".join(output)


def anchors(text):
    result = set()
    for heading in re.findall(r"^#{1,6}\s+(.+?)\s*#*\s*$", prose(text), re.M):
        heading = heading.lower().replace("`", "")
        slug = "".join(c for c in heading if c in "-_ " or
                       unicodedata.category(c)[0] in "LN" or c == "_").replace(" ", "-")
        candidate = slug
        number = 0
        while candidate in result:
            number += 1
            candidate = f"{slug}-{number}"
        result.add(candidate)
    return result


def check_markdown(path, root):
    errors = []
    text = prose(path.read_text(encoding="utf-8"))
    for target in re.findall(r"\[[^\]\n]+\]\(([^)]+)\)", text):
        if re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*:", target):
            continue  # External references are not fetched by a local check.
        name, separator, fragment = target.partition("#")
        destination = (path.parent / name).resolve() if name else path.resolve()
        if not destination.is_relative_to(root.resolve()):
            errors.append(f"link escapes repository: {target}")
        elif not destination.exists():
            errors.append(f"missing link target: {target}")
        elif separator and (not destination.is_file() or
                            fragment not in anchors(destination.read_text(encoding="utf-8"))):
            errors.append(f"missing heading anchor: {target}")
    return errors


def repository_paths(root):
    raw = subprocess.check_output(
        ["git", "ls-files", "--cached", "--others", "--exclude-standard", "-z"], cwd=root)
    return sorted(set(raw.decode("utf-8").split("\0")) - {""})


def source_snapshot(root, names=None):
    """Portable content acknowledgement, independent of HEAD/commit metadata."""
    manifest = []
    for name in sorted(set(repository_paths(root) if names is None else names)):
        if name == HANDOFF:
            continue  # A document cannot contain its own content digest.
        path = root / name
        if path.is_symlink() or not path.resolve().is_relative_to(root.resolve()):
            raise ValueError(f"cannot fingerprint aliased/outside source: {name}")
        if not path.exists():
            continue  # A tracked deletion and its committed removal hash alike.
        if not path.is_file():
            raise ValueError(f"cannot fingerprint non-regular source: {name}")
        raw = path.read_bytes()
        if b"\0" not in raw:
            try:
                # UTF-8 text, including extensionless files and dependency locks.
                raw = raw.decode("utf-8").replace("\r\n", "\n").replace("\r", "\n").encode("utf-8")
            except UnicodeDecodeError:
                pass  # Binary/non-UTF-8 payloads retain their exact bytes.
        manifest.append([name, hashlib.sha256(raw).hexdigest()])
    encoded = json.dumps(manifest, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    return "sha256:" + hashlib.sha256(encoded).hexdigest(), len(manifest)


def refresh_handoff(text, snapshot, count, note):
    if not isinstance(note, str) or not note.strip() or "\n" in note or "\r" in note:
        raise ValueError("provide a nonempty one-line change/resume-impact note")
    matches = list(SNAPSHOT.finditer(text))
    if len(matches) != 1:
        raise ValueError("handoff needs exactly one supported source-snapshot block")
    block = ("<!-- source-snapshot:start -->\n"
             f"Source snapshot: {snapshot}\nSource files: {count}\n"
             f"Latest change: {note.strip()}\n<!-- source-snapshot:end -->")
    match = matches[0]
    return text[:match.start()] + block + text[match.end():]


def check_handoff(root, names=None):
    path = root / HANDOFF
    if not path.is_file() or path.is_symlink() or not path.resolve().is_relative_to(root.resolve()):
        return [f"{HANDOFF}: missing or unsafe resume handoff"]
    matches = list(SNAPSHOT.finditer(path.read_text(encoding="utf-8")))
    if len(matches) != 1:
        return [f"{HANDOFF}: expected exactly one source-snapshot block"]
    snapshot, count = source_snapshot(root, names)
    match = matches[0]
    if match[1] != snapshot or int(match[2]) != count or not match[3].strip():
        return [f"{HANDOFF}: stale source snapshot; review/update resume details, then run "
                'python scripts/update_handoff.py --note "Describe the change and resume impact"']
    return []


def check(root):
    errors = []
    checked = 0
    names = repository_paths(root)
    for name in names:
        path = root / name
        if path.suffix not in {".md", ".json", ".py", ".txt"}:
            continue
        if not path.exists():
            continue  # A tracked deletion is inspected separately in the candidate diff.
        try:
            if not path.resolve().is_relative_to(root.resolve()) or path.is_symlink():
                raise ValueError("asset resolves outside the repository or is a symlink")
            text = path.read_text(encoding="utf-8")
            if any(line.rstrip() != line for line in text.splitlines()):
                errors.append(f"{name}: trailing whitespace")
            if text and not text.endswith("\n"):
                errors.append(f"{name}: missing final newline")
            if path.suffix == ".json":
                load_json(path)
            elif path.suffix == ".md":
                errors.extend(f"{name}: {error}" for error in check_markdown(path, root))
            checked += 1
        except (OSError, ValueError) as exc:
            errors.append(f"{name}: {exc}")
    try:
        errors.extend(check_handoff(root, names))
    except (OSError, ValueError) as exc:
        errors.append(f"{HANDOFF}: {exc}")
    return checked, errors


def main():
    root = Path(__file__).resolve().parents[1]
    try:
        checked, errors = check(root)
    except (OSError, subprocess.SubprocessError, UnicodeError) as exc:
        print(f"Repository check could not run: {exc}", file=sys.stderr)
        return 2
    if errors:
        print("\n".join(errors), file=sys.stderr)
        return 1
    print(f"PASS: {checked} repository text assets; strict JSON, local Markdown links and whitespace.")
    print(f"PASS: {HANDOFF} acknowledges the current source snapshot.")
    print("LIMIT: no JSON Schema, EWT transition/readiness, external URL or native skill validation.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
