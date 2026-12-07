import argparse
from pathlib import Path
import sys

from .errors import InvalidInput


def main(argv=None):
    parser = argparse.ArgumentParser(prog="ewt", description="Read-only EWT record validation (not an authorization service).")
    parser.add_argument("--repo", type=Path, default=Path.cwd(), help="target Git working-tree root")
    commands = parser.add_subparsers(dest="command", required=True)
    validate = commands.add_parser("validate", help="validate supported records, references and current subjects")
    validate.add_argument("run_id")
    args = parser.parse_args(argv)
    try:
        from .validation import validate_run
        errors = validate_run(args.repo, args.run_id)
        if errors:
            for error in errors:
                print(error, file=sys.stderr)
            return 2
    except ModuleNotFoundError as exc:
        print(f"Missing validation dependency ({exc.name}); install .engineering/tools/requirements.lock in an isolated environment.", file=sys.stderr)
        return 2
    except (InvalidInput, OSError, ValueError) as exc:
        print(str(exc), file=sys.stderr)
        return 2
    print(f"VALID: {args.run_id}. Records/current declared subjects are consistent; no action, acceptance or host authority is granted.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
