import argparse
from pathlib import Path
import sys

from .errors import Blocked, InvalidInput


def main(argv=None):
    parser = argparse.ArgumentParser(prog="ewt", description="Local EWT validation and guarded checkpoints (not an authorization service).")
    parser.add_argument("--repo", type=Path, default=Path.cwd(), help="target Git working-tree root")
    commands = parser.add_subparsers(dest="command", required=True)
    validate = commands.add_parser("validate", help="validate supported records, references and current subjects")
    validate.add_argument("run_id")
    verify = commands.add_parser("verify", help="run a policy check with bounded capture and guarded evidence")
    verify.add_argument("run_id")
    verify.add_argument("check_id")
    verify.add_argument("--host-permission", help="retained sources/ receipt for actual host permission and output adapter")
    verify.add_argument("--stage", choices=("baseline", "candidate"), default="candidate")
    verify.add_argument("--skip", help="record a deliberate nonpassing skip with this explicit reason")
    checkpoint = commands.add_parser("checkpoint", help="validate a proposal and atomically commit one sequence")
    checkpoint.add_argument("run_id")
    checkpoint.add_argument("--expect-sequence", required=True, type=int)
    checkpoint.add_argument("next_state_file", help="run-relative proposal; keep its old sequence/time fields")
    checkpoint.add_argument("--decision", help="run-relative cancellation or risk-downgrade control decision")
    checkpoint.add_argument("--adopt-current", help="reviewed adoption decision for an existing nonzero manual run")
    recover = commands.add_parser("recover-lock", help="explicitly clear an unclean marker after the kernel lock is free")
    recover.add_argument("run_id")
    recover.add_argument("--expect-sequence", required=True, type=int)
    recover.add_argument("--expect-lock-digest", required=True)
    recover.add_argument("decision_file", help="run-relative, scoped stale-lock recovery decision")
    args = parser.parse_args(argv)
    try:
        if args.command == "validate":
            from .validation import validate_run
            errors = validate_run(args.repo, args.run_id)
            if errors:
                for error in errors:
                    print(error, file=sys.stderr)
                return 2
            print(f"VALID: {args.run_id}. Records/current declared subjects are consistent; no action, acceptance or host authority is granted.")
        elif args.command == "verify":
            from .verification import verify as execute
            check = execute(args.repo, args.run_id, args.check_id, permission_file=args.host_permission,
                            stage=args.stage, skip_reason=args.skip)
            print(f"OBSERVED: {check['id']} {check['check_id']} {check['result']}; {check['log_ref']}.")
            return 0 if check["result"] == "passed" else 1
        elif args.command == "checkpoint":
            from .checkpoint import checkpoint as commit
            state = commit(args.repo, args.run_id, args.expect_sequence, args.next_state_file,
                           decision_file=args.decision, adopt_current=args.adopt_current)
            print(f"CHECKPOINTED: {args.run_id} sequence {state['sequence']} {state['current_phase']}/{state['status']}.")
        else:
            from .checkpoint import recover_lock
            sequence = recover_lock(args.repo, args.run_id, args.expect_sequence, args.expect_lock_digest, args.decision_file)
            print(f"RECOVERED: writer marker cleared; state sequence {sequence} was preserved. Reconcile retained artifacts before retrying.")
    except Blocked as exc:
        print(f"BLOCKED: {exc}", file=sys.stderr)
        return 1
    except ModuleNotFoundError as exc:
        print(f"Missing validation dependency ({exc.name}); install .engineering/tools/requirements.lock in an isolated environment.", file=sys.stderr)
        return 2
    except (InvalidInput, OSError, ValueError, TypeError, KeyError) as exc:
        print(str(exc), file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
