# Engineering Workflow Toolkit

EWT turns a ticket and an existing repository into a verified, reviewable change
package. It records decisions, scope, checks and checkpoints so work can resume in
a fresh session. Consequential decisions remain with the appropriate human.

**Status: MVP 1 delivered; MVP 2 bounded verification complete (EWT-B07).**
The [portable runbook](.engineering/RUNBOOK.md), three templates, five skill files
and [operator walkthroughs](.engineering/README.md#start-walkthrough-with-pasted-ticket-text)
are available, along with the [confirmed source policy](docs/POLICY-ADOPTION.md)
and complete synthetic fixture materials. B04 passed fifteen labeled dry runs;
it exercised no complete live workflow or automated enforcement. See the
[adoption guide and first-ticket invocation](docs/ADOPTION.md).
Native skill discovery depends on the host; the portable entry works from text.
The [local CLI](.engineering/tools/README.md) provides `validate`, guarded
`checkpoint`, explicit `recover-lock` and bounded Windows `verify` with durable
observations. The readiness command remains B08 work.

## Start here

- [Current state and resume handoff](CURRENT-STATE.md): read first after cloning or resuming; maintained with every change set.
- [Implementation handoff](EWT-Implementation-Handoff.md): source specification.
- [Build plan](docs/BUILD-PLAN.md): ordered work packages, dependencies and exit gates.
- [Decisions and open inputs](docs/DECISIONS.md): defaults, limits and when input is needed.
- [Acceptance matrix](docs/ACCEPTANCE-MATRIX.md): all sixteen handoff cases and planned evidence.
- [Preparation results](docs/PREPARATION.md): repository inspection and actual checks.
- [Runbook implementation results](docs/B01-RESULTS.md): B01 verification and limits.
- [Skill implementation results](docs/B02-RESULTS.md): B02 verification and limits.
- [Policy and fixture results](docs/B03-RESULTS.md): B03 checks and manual schema review.
- [MVP 1 exercise results](docs/B04-RESULTS.md): fifteen dry runs, actual observations and limits.
- [Validator implementation results](docs/B05-RESULTS.md): actual core tests, schema validation and limits.
- [Checkpoint implementation results](docs/B06-RESULTS.md): guarded writes, process contention and recovery checks.
- [Verification implementation results](docs/B07-RESULTS.md): bounded command execution, sanitized observations and process cleanup.
- [Prepared contracts and fixtures](.engineering/README.md): versioned preparation assets.

## Delivery sequence

1. **MVP 1:** five composable skills, a portable Markdown runbook, repository policy,
   templates, schemas and labeled fixture exercises.
2. **MVP 2:** a small local CLI for validation, guarded checkpoints, verification and
   readiness, backed by deterministic tests.
3. **Pilot:** ten real tickets with intervention, correctness, review and effort metrics.
   Expand packaging or integrations only when the results justify them.

The next work item is **EWT-B08**, readiness, delivery and acceptance validation. Build this
toolkit in this repository; adopt and configure it separately in each consuming repository.

## Development workflow

Keep each commit focused on one reviewable work package or a coherent part of it.
Run the applicable checks before committing and record the result. Push passing,
coherent checkpoints at milestone boundaries and before handing work off.
Update the current-state handoff with every change set, then run
`python scripts/update_handoff.py --note "Describe the change and resume impact"`
after final source edits. The existing repository check rejects an absent or stale
source snapshot; see the handoff for the full maintenance/resume procedure.

The operator authorized commits and sensible pushes for this repository in the
preparation request. This does not grant remote actions to future toolkit users
or consuming repositories. Preserve `master`, the existing branch, for initial
bootstrap; use `codex/<topic>` when a new working branch is useful. Never force-push
or merge as part of the toolkit's ticket runner.

Windows preparation uses `python` and Git. Python 3.13.3 is available on the initial
machine; its `py` launcher fails to find an installation. The validator's pinned
dependencies are isolated in ignored `.venv`; see the local CLI setup guide.
Unix support must be exercised before being claimed.

Run `python scripts/check_repository.py` and
`python -m unittest discover -s scripts/tests -p 'test_*.py' -v` for the source
repository checks. Their limits and actual policy argv are in the adoption guide.
Run `.\.venv\Scripts\python.exe .engineering/tools/run_tests.py` for the core suite.

## Local records

`/.engineering/runs/` is ignored. Live tickets, logs, decisions and candidate
snapshots belong there by default, subject to the consuming repository's retention
rules. Versioned examples under `.engineering/fixtures/` are synthetic. Their
approvals, identities, fingerprints and reported passes are never live evidence.
