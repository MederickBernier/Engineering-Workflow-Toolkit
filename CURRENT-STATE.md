# Current state and resume handoff

Read this first when resuming toolkit development, including after a fresh clone.
This file is maintained with source changes; the original
[implementation handoff](EWT-Implementation-Handoff.md) remains the specification.
The [build plan](docs/BUILD-PLAN.md), [decisions](docs/DECISIONS.md) and
[runbook](.engineering/RUNBOOK.md) contain the detailed requirements and lifecycle.

## Current position

Last substantive review: **2026-12-07 (America/Toronto)**.
**B00–B07 are complete. Next: EWT-B08 — readiness, delivery and acceptance validation.**
MVP 2 is still in progress; B09 platform/case coverage and B10's ten-ticket pilot
have not been completed. B08 implementation has not started.

The latest implementation milestone is B07, delivered in `fd127df` and `989d960`.
This maintenance change adds the resume handoff and its freshness check. Obtain
the actual checkout revision and local state on every resume:

```text
git status --short --branch
git log -5 --oneline
git remote -v
```

Expected origin is `https://github.com/MederickBernier/Engineering-Workflow-Toolkit.git`.
The existing development branch is master; preserve it unless a new branch is
useful, in which case use codex/. Inspect and preserve any local changes before
starting; this document never proves that a particular checkout is clean or pushed.

## What is implemented

| Stage | Delivered | Evidence |
|---|---|---|
| B00–B03 | Build plan, original schemas/mapper fixtures, portable runbook, templates, five skills and confirmed source policy. | [Preparation](docs/PREPARATION.md), [B01](docs/B01-RESULTS.md), [B02](docs/B02-RESULTS.md), [B03](docs/B03-RESULTS.md). |
| B04 / MVP 1 | Fifteen labeled manual dry runs; zero complete executed EWT workflow scenarios. | [B04 results](docs/B04-RESULTS.md). |
| B05 | Read-only validate, strict records, scope and plan/candidate identity. | [B05 results](docs/B05-RESULTS.md). |
| B06 | Guarded checkpoint, append history, atomic state replacement and explicit lock recovery. | [B06 results](docs/B06-RESULTS.md). |
| B07 | Bounded Windows verify, permission receipts, sanitized capture, durable observations and child-process cleanup. | [B07 results](docs/B07-RESULTS.md). |

The CLI exposes validate, checkpoint, recover-lock and verify. There is no init or
ready command yet. Use the [tool guide](.engineering/tools/README.md) and
[machine record conventions](.engineering/tools/RECORDS.md) for exact commands,
permission receipt shapes and recovery. Do not infer readiness or authority from
a schema-valid fixture or a successful validate operation.

## Resume from a fresh clone

Clone to any suitable local directory; no original workstation path is required:

```text
git clone https://github.com/MederickBernier/Engineering-Workflow-Toolkit.git
cd Engineering-Workflow-Toolkit
```

Read [AGENTS.md](AGENTS.md), this document, the build plan and decisions before
editing. Read machine conventions before changing record formats. Windows and
Python **3.13.3** are the exercised runtime; Git must be available. Create a local
environment and install the pinned dependencies using actual host/network permission:

```powershell
python --version
git --version
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r .engineering/tools/requirements.lock
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe .engineering/tools/ewt.py --help
```

Direct validation dependencies are jsonschema 4.26.0 and rfc3339-validator 0.1.4;
the lock file includes their resolved dependencies. Use python on the original
Windows workstation: its py launcher did not find an installation. Check the new
host instead of assuming the same launcher failure. No global package install is
required. Unix setup equivalents are documented in the tool guide, but Unix
verification execution currently reports unavailable and is not platform-verified.

Ignored .venv, credentials and `/.engineering/runs/` do not travel in a clone.
Cloning resumes the committed toolkit implementation. Resuming a specific live
ticket additionally requires its approved retained run records, sources and
environment to be transferred through an authorized retention path. Never commit
those records or secrets merely to make a clone self-contained.

## Checks and evidence

Run these from the repository root, using the isolated interpreter for core tests:

```powershell
git diff --check HEAD
python scripts/check_repository.py
python -m unittest discover -s scripts/tests -p 'test_*.py' -v
.\.venv\Scripts\python.exe .engineering/tools/run_tests.py
```

The core suite requires a positive discovered count. Source policy allows it
900 seconds; the B07 full run took 603.587 seconds. Run checks appropriate to the
changed boundary and record actual outcomes, skips and limitations. Historical
results are evidence for their recorded revision, not proof that a new checkout
or new host has passed.

- B07 full core suite: **106 discovered, 105 passed, 1 capability skip**. The real
  Windows symlink test lacked host privilege (WinError 1314); simulated reparse
  rejection passed. Unix cleanup and real junction/symlink escapes remain unverified.
- B07 source checker suite: **12 passed**. Its later handoff-maintenance tests are
  described below; the historical B07 count is unchanged.
- B07 CLI smoke: permission denied/missing/stale blocks launch, an authorized
  check commits once, invalid input returns 2, and validate remains read-only.
- Current maintenance change: **17 source checker tests passed**, including
  stale content/addition/deletion/rename detection, missing/duplicate handoffs,
  LF/CRLF portability and binary preservation. Source-policy schema validation
  passed for the exact handoff edit root. Core implementation is unchanged; its full suite is
  not rerun solely for this documentation/source-check change.
- Fresh local clone of **e2578f5**: repository check and all **17 source checker
  tests passed**. A disposable source edit was rejected as stale at exit 1;
  reviewing/refreshing its handoff restored a passing check. Git's Windows helper
  required host permission outside the restricted sandbox for the clone itself.

## Next work: B08

Implement [EWT-B08](docs/BUILD-PLAN.md#ewt-b08--add-readiness-delivery-and-acceptance-validation)
using existing validation, identity, checkpoint and observation modules:

1. Add ewt ready with current plan/candidate recomputation and exact scope checks.
2. Require the union of configured checks, latest attempts and matching grants;
   baseline, failed, missing or stale observations cannot satisfy candidate gates.
3. Require current criterion evidence, required-mode review and no unresolved
   blocking decisions/findings, including carried findings across candidates.
4. Generate candidate-bound local delivery/PR draft only after validation.
5. Keep final acceptance as a separate validated transition from READY_FOR_REVIEW.
   Readiness must have no remote side effects.
6. Test revoked grants, changed plans/candidates, repeat findings, later failures
   and absent final acceptance. Record evidence in a B08 results document, then
   update this handoff and the build/acceptance records before committing/pushing.

Useful starting points: [CLI entry](.engineering/tools/ewt/__main__.py),
[validation](.engineering/tools/ewt/validation.py),
[checkpoint gates](.engineering/tools/ewt/checkpoint.py),
[identity](.engineering/tools/ewt/identity.py),
[verification](.engineering/tools/ewt/verification.py),
[observations](.engineering/tools/ewt/observations.py) and
[core tests](.engineering/tools/tests/).

## Constraints and open inputs

Preserve the original handoff, four schemas and original mapper JSON. The mapper
is synthetic, not this toolkit's application source. Source development under the
operator's instructions is distinct from executing a ticket under EWT policy.
The source operator confirmed all six approver roles and standard tier gates;
see [policy adoption](docs/POLICY-ADOPTION.md). Every consumer needs its own real
policy, checks, identities, retention decisions and review path.
Source tickets routed through EWT must include CURRENT-STATE.md maintenance in
their reviewed scope; its exact path is an allowed source-policy root.

Actual host controls govern effects. Permission receipts record existing actual
authorization; they do not authenticate identities, grant access or require a new
human approval for every unchanged authorized check. Independent review for T2+
needs an actual separate context/human. No subagents or external messages are
authorized by default. Use focused commits and sensible normal pushes under the
operator's source-repository authorization; never force-push.

B07 supports explicit unittest/exit-code adapters and Windows Job Objects. It
does not sandbox arbitrary filesystem/network effects or detect every secret.
Interrupted/stale observations require explicit reconciliation; a sealing CLI is
not implemented. Distribution/license, real consumer configuration, reviewer
availability, CI/connectors/releases and pilot tickets remain scoped future inputs
in the decisions document. No known owner input blocks starting B08 source work.

## Keeping this handoff current

Update this file in every change set, including maintenance/documentation changes.
Review current stage, behavior, setup, checks, limitations, decisions, unfinished
work and the exact next step. Record failures or work in progress if interrupted;
never replace observed evidence with an assumed pass. Remove stale instructions
instead of accumulating contradictory current states.

After the final source edits and checks, refresh the acknowledgement below:

```text
python scripts/update_handoff.py --note "Describe the change and its resume impact"
python scripts/check_repository.py
```

The note is mandatory. Refreshing the fingerprint does not write the substantive
handoff for you or prove its claims; review the prose first. Commit the handoff in
the same change set as its source changes. The existing required repository check
rejects a missing or stale snapshot. It hashes Git-listed tracked and nonignored
untracked files except this handoff, normalizing known text line endings for fresh
clones (UTF-8 text without NUL bytes; binary bytes stay exact). Ignored local
environments/runs and Git metadata are excluded. No hook,
background watcher or automatic rewrite is installed; agents must follow AGENTS.md
and run the check before commits and handoff. Resolve any newly added, deleted or
renamed source files, then refresh again if the source changes.

<!-- source-snapshot:start -->
Source snapshot: sha256:448fd7369fbd3684dd8987eab37f5cc99dd58d94d952bee69f9f0ca9c29e7ac1
Source files: 86
Latest change: Added and verified the maintained clone-ready handoff. Fresh local clone of e2578f5 passed source checks/17 tests; stale edits failed until reviewed refresh. B08 remains next.
<!-- source-snapshot:end -->
