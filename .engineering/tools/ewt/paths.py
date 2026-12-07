"""Conservative cross-platform path checks, independent of command execution."""

import ntpath
import os
from pathlib import Path
import re
import stat

from .errors import InvalidInput


def normalized(name, allow_root=False):
    if name == "." and allow_root:
        return name
    if (not isinstance(name, str) or not name or "\\" in name or ":" in name or
            ntpath.splitdrive(name)[0] or name.startswith("/") or "\x00" in name):
        raise InvalidInput(f"unsafe repository-relative path: {name!r}")
    parts = name.split("/")
    reserved = {"CON", "PRN", "AUX", "NUL"} | {f"COM{n}" for n in range(1, 10)} | {
        f"LPT{n}" for n in range(1, 10)}
    if any(part in ("", ".", "..") or part.endswith((" ", ".")) or
           part.split(".")[0].upper() in reserved or
           any(ord(char) < 32 or char in '<>"|?*' for char in part) for part in parts):
        raise InvalidInput(f"non-normalized or aliased path: {name!r}")
    return name


def safe_path(root, name, allow_root=False, must_exist=False):
    normalized(name, allow_root=allow_root)
    root = Path(root).resolve()
    current = root
    for component in (() if name == "." else name.split("/")):
        current = current / component
        try:
            info = current.lstat()
        except FileNotFoundError:
            continue
        except OSError as exc:
            raise InvalidInput(f"{name}: cannot inspect path: {exc}") from exc
        if stat.S_ISLNK(info.st_mode) or getattr(info, "st_file_attributes", 0) & 0x400:
            raise InvalidInput(f"{name}: symlink/junction/reparse components are unsupported")
    if not current.resolve().is_relative_to(root):
        raise InvalidInput(f"{name}: resolved path escapes repository")
    if must_exist and not current.exists():
        raise InvalidInput(f"{name}: referenced path is missing")
    return current


def within(name, roots):
    normalized(name)
    parts = tuple(os.path.normcase(part) for part in name.split("/"))
    for root in roots:
        normalized(root)
        prefix = tuple(os.path.normcase(part) for part in root.split("/"))
        if parts[:len(prefix)] == prefix:
            return True
    return False


def reference(repo, run, value):
    if not isinstance(value, str) or not value:
        raise InvalidInput("artifact reference must be a nonempty string")
    path, separator, fragment = value.partition("#")
    if path.startswith("repo:"):
        target = safe_path(repo, path[5:], must_exist=True)
    else:
        # MVP 2 uses retained local snapshots for external/host provenance. No fetch.
        target = safe_path(run, path, must_exist=True)
    if not target.is_file():
        raise InvalidInput(f"reference is not a regular file: {value}")
    if separator:
        if not fragment.startswith("/"):
            raise InvalidInput(f"reference fragments must be JSON pointers: {value}")
        from .records import load_json
        pointer(load_json(target), fragment)
    return target


def pointer(item, fragment):
    try:
        if not fragment.startswith("/"):
            raise ValueError("JSON pointer must start with /")
        for token in fragment[1:].split("/"):
            if re.search(r"~(?![01])", token):
                raise ValueError("invalid JSON pointer escape")
            token = token.replace("~1", "/").replace("~0", "~")
            if isinstance(item, list):
                if not re.fullmatch(r"0|[1-9][0-9]*", token):
                    raise ValueError("invalid JSON array index")
                item = item[int(token)]
            else:
                item = item[token]
        return item
    except (KeyError, IndexError, TypeError, ValueError) as exc:
        raise InvalidInput(f"dangling/invalid JSON pointer: #{fragment}") from exc
