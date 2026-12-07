"""Refresh the reviewed handoff's source acknowledgement; does not infer its prose."""

import argparse
import os
from pathlib import Path
import subprocess
import sys
import uuid

from check_repository import HANDOFF, refresh_handoff, source_snapshot


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--note", required=True, help="one-line change and resume impact, after reviewing the handoff")
    args = parser.parse_args(argv)
    root = Path(__file__).resolve().parents[1]
    path = root / HANDOFF
    try:
        if not path.is_file() or path.is_symlink() or not path.resolve().is_relative_to(root):
            raise ValueError("resume handoff is missing or unsafe")
        snapshot, count = source_snapshot(root)
        updated = refresh_handoff(path.read_text(encoding="utf-8"), snapshot, count, args.note)
        # Publish a complete sibling last; retain it for inspection if replacement
        # fails. Only this document is replaced; Git metadata stays intact.
        temporary = path.with_name(path.name + "." + uuid.uuid4().hex + ".tmp")
        with temporary.open("x", encoding="utf-8", newline="\n") as stream:
            stream.write(updated)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, path)
    except (OSError, ValueError, subprocess.SubprocessError) as exc:
        print(f"Handoff refresh failed: {exc}", file=sys.stderr)
        return 2
    print(f"Updated {HANDOFF}: {count} source files, {snapshot}.")
    print("Review the prose, run the repository check, and commit the handoff with its source changes.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
