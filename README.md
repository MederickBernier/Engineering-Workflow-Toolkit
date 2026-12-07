# Engineering Workflow Toolkit

EWT turns a ticket and an existing repository into a verified, reviewable change
package. It records decisions, scope, checks and checkpoints so work can resume in
a fresh session. Consequential decisions remain with the appropriate human.

**Status: EWT-B02 complete; MVP 1 implementation is in progress.**
The [portable runbook](.engineering/RUNBOOK.md), three templates, five skill files
and [operator walkthroughs](.engineering/README.md#start-walkthrough-with-pasted-ticket-text)
are available. Active policy and fixture exercises remain before live-ticket use.
Native skill discovery depends on the host; the portable entry works from text.
There is no CLI at this stage.

## Start here

- [Implementation handoff](EWT-Implementation-Handoff.md): source specification.
- [Build plan](docs/BUILD-PLAN.md): ordered work packages, dependencies and exit gates.
- [Decisions and open inputs](docs/DECISIONS.md): defaults, limits and when input is needed.
- [Acceptance matrix](docs/ACCEPTANCE-MATRIX.md): all sixteen handoff cases and planned evidence.
- [Preparation results](docs/PREPARATION.md): repository inspection and actual checks.
- [Runbook implementation results](docs/B01-RESULTS.md): B01 verification and limits.
- [Skill implementation results](docs/B02-RESULTS.md): B02 verification and limits.
- [Prepared contracts and fixtures](.engineering/README.md): versioned preparation assets.

## Delivery sequence

1. **MVP 1:** five composable skills, a portable Markdown runbook, repository policy,
   templates, schemas and labeled fixture exercises.
2. **MVP 2:** a small local CLI for validation, guarded checkpoints, verification and
   readiness, backed by deterministic tests.
3. **Pilot:** ten real tickets with intervention, correctness, review and effort metrics.
   Expand packaging or integrations only when the results justify them.

The next work item is **EWT-B03** in the build plan. Implement MVP 1 before starting
the CLI. Build this toolkit in this repository; adopt and configure it separately
in each consuming repository.

## Development workflow

Keep each commit focused on one reviewable work package or a coherent part of it.
Run the applicable checks before committing and record the result. Push passing,
coherent checkpoints at milestone boundaries and before handing work off.

The operator authorized commits and sensible pushes for this repository in the
preparation request. This does not grant remote actions to future toolkit users
or consuming repositories. Preserve `master`, the existing branch, for initial
bootstrap; use `codex/<topic>` when a new working branch is useful. Never force-push
or merge as part of the toolkit's ticket runner.

Windows preparation uses `python` and Git. Python 3.13.3 is available on the initial
machine; its `py` launcher fails to find an installation. No runtime or third-party
dependency has been added. Unix support must be exercised before being claimed.

## Local records

`/.engineering/runs/` is ignored. Live tickets, logs, decisions and candidate
snapshots belong there by default, subject to the consuming repository's retention
rules. Versioned examples under `.engineering/fixtures/` are synthetic. Their
approvals, identities, fingerprints and reported passes are never live evidence.
