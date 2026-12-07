# EWT build plan

Prepared 2026-12-06 from the v0.1 implementation handoff. The supplied specification
defines the target; this plan sequences implementation without treating examples
as executed work or grants. Check off work only with an inspectable result.
For current checkout/setup context and the exact resume step, read
[CURRENT-STATE.md](../CURRENT-STATE.md) first and maintain it with every change set.

## Current position

- [x] EWT-B00: inspect the source repository, preserve the handoff, prepare this plan,
  extract four schemas and four synthetic mapper records, and set Git hygiene.
- [x] EWT-B01: author the portable runbook and three templates; see
  [verification and limits](B01-RESULTS.md).
- [x] EWT-B02: add five skill entry points and portable operator walkthroughs; see
  [verification and limits](B02-RESULTS.md).
- [x] EWT-B03: confirm source policy, add real checks and complete mock fixture
  materials; see [verification and limits](B03-RESULTS.md).
- [x] EWT-B04: fifteen labeled manual dry runs, actual supporting observations and
  adoption guide; see [results and execution limits](B04-RESULTS.md).
- [x] MVP 1: workflow installed and manually exercised (EWT-B01 through EWT-B04).
  Zero complete EWT scenarios were executed; no automated enforcement is claimed.
- [x] EWT-B05: read-only validate CLI, schema/semantic checks and identity core;
  see [actual checks and limits](B05-RESULTS.md).
- [x] EWT-B06: guarded checkpoints, transition/history gates and explicit recovery;
  see [actual checks and limits](B06-RESULTS.md).
- [x] EWT-B07: bounded Windows verification, sanitized capture and durable observations;
  see [actual checks and limits](B07-RESULTS.md).
- [ ] MVP 2: local enforcement implemented and tested (EWT-B05 through EWT-B09).
- [ ] Pilot: ten real tickets evaluated (EWT-B10).

The repository began with no commits and only the handoff. At that point there
was no language, test command, CI, application code or review configuration to preserve.
B03 added source structural checks; B05/B06 added the validator, guarded writer and core tests.
The existing branch is `master`; the configured origin is
`https://github.com/MederickBernier/Engineering-Workflow-Toolkit.git`.
The initial remote inspection returned no refs. Source code and consumer adoption
are separate concerns: do not invent `src/mapper` as this toolkit's product code.

## Working design

Use repository-local files as the portable interface. Keep orchestration in one
runbook and expose five thin skill entry points. JSON contracts use the supplied
Draft 2020-12 schemas and version `0.1.0`. Read-only discovery can proceed with a
policy gap; product edits through EWT cannot. EWT records describe grants and
evidence; actual host permissions and repository controls remain authoritative.

The state lifecycle is `intake -> discovery -> impact -> plan -> implement ->
verify -> review -> delivery`. Rework trims completed phases to the preceding
prefix. Waiting and blocked runs keep their phase and record a concrete recovery
condition. `READY_FOR_REVIEW` and `ACCEPTED` are distinct. Acceptance does not merge,
publish or deploy anything.

Plan identity must include the contract, LF plan text, instructions and policy
hashes, scope, planned checks and checkpoint IDs. Candidate identity must cover the
base, affected path manifest, content and relevant modes, including relevant
untracked inputs and any used pre-existing changes. Changing either subject must
invalidate the affected approvals or evidence. Design this contract in MVP 1 so
MVP 2 can enforce it without rewriting the workflow.

## MVP 1: portable repository workflow

### EWT-B01 — Author the runbook and templates

**Depends on:** EWT-B00. **Handoff:** sections 1, 3 through 7 and 10.

Create `.engineering/RUNBOOK.md` and templates `escalation.md`,
`reviewer-packet.md` and `delivery.md`. Cover every phase, input, output, gate and
resume path. Include proportional discovery, dirty-tree preservation, A0/A1
resolution, focused A2/A3 questions, T1 through T4 gates, named critical
checkpoints, candidate invalidation, baseline versus current checks, review
remediation, human acceptance and local delivery. Specify single-writer ownership,
artifact-first/state-last updates, atomic replacement and interrupted-edit recovery.

Define MVP 1 fingerprint commands and the exact files included, with Windows and
Unix examples checked on the platforms actually available. Do not credit a raw
`git diff` alone: it omits untracked additions and does not fully identify modes
and verification inputs. Distinguish an initialization checkpoint from a complete
contract. A required unavailable check or reviewer must yield a checkpoint, not a
readiness claim.

**Done when:** each lifecycle phase has a concrete record and exit gate; templates
carry run/plan/candidate references as appropriate; the portable start and resume
paths are walkable without native skills or connectors. Self-check against the
acceptance matrix and handoff section 8 semantic rules.

**Suggested commit:** `feat: add portable EWT runbook and delivery templates`.

### EWT-B02 — Add the five skill entry points and operator walkthroughs

**Depends on:** EWT-B01. **Handoff:** sections 1, 2 and 10.

Read the skill-creator skill before authoring. Add `execute-ticket`, `ticket-intake`,
`codebase-discovery`, `verify-change` and `adversarial-review` under `.agents/skills/`.
Each needs name/description front matter, invocation, inputs, outputs, stop
conditions and a runbook section link. Preserve the portable runbook path when
native discovery is unavailable. Standalone review is read-only and same-session
review counts only as self-check.

Extend `.engineering/README.md` with an exact pasted-ticket start and run-ID resume
walkthrough. Include bare-ID behavior, file locations, retention restrictions,
human reviewer export, and the distinction between independent review and final
acceptance. Update root guidance to point to the installed workflow.

**Done when:** all five skills have valid structure and local links; both portable
walkthroughs use the same gates as native invocation; no connector, subagent or
background execution is required.

**Suggested commit:** `feat: add EWT skills and operator walkthroughs`.

### EWT-B03 — Configure policy and complete fixture materials

**Depends on:** EWT-B01 and EWT-B02. **Handoff:** sections 3, 8 and 9.

Create `.engineering/policy.json` for this source repository using its real edit
roots, actual check commands and confirmed approver mapping. Keep consumer
configuration guidance separate. Resolve the applicable inputs in `DECISIONS.md`;
fixture actors are not real identities. Apply T1/T2/T3/T4 minimums and a maximum
of three remediation cycles. An empty required check set grants no readiness.

Keep the extracted schemas unchanged unless a documented incompatibility requires
a deliberate contract decision. Add `.engineering/fixtures/cases.md`, fixture
plans, mock logs, diff and reviewer response, or a disposable fixture repository
for the mapper story. Label each artifact synthetic or actually executed. Include
schema-valid initial state at sequence zero with null tier/base/plan/candidate/
blocker, empty decisions/approvals/completed phases and `intake/IN_PROGRESS`.

**Done when:** actual policy values are grounded in repository facts and operator
authority; schema structure and date-time formats have been validated with an
approved validator or reviewed using the documented fallback; cross-record
invariants have an explicit checklist. Any remaining policy gap prevents live use.

**Suggested commit:** `feat: configure EWT policy and worked fixtures`.

### EWT-B04 — Exercise MVP 1 and prepare adoption

**Depends on:** EWT-B03. **Handoff:** sections 9 and 10.

Exercise EWT-01 through EWT-12 and EWT-14 through EWT-16. For each, show requested
effects, phases, gates, decisions and expected versus observed result. A documented
dry run is allowed at this stage; label it as such. Use disposable work for edits
and path escape attempts. Preserve actual execution logs separately from simulated
records. A schema-valid mapper fixture is not an end-to-end passing run.

**Done when:** all fifteen MVP 1 cases have executed or labeled dry-run evidence;
all installed paths and links exist; the operator receives the created files,
actual checks/outcomes, remaining owner inputs and exact first-ticket invocation.
First live use requires a configured consumer policy and a review path for its tier.

**Suggested commit:** `test: document MVP 1 fixture exercises and adoption checks`.
Push the coherent passing MVP 1 milestone. Stop here if only MVP 1 is authorized.

## MVP 2: local enforcement

MVP 2 entered scope on the operator's next-stage request after B04. B05 uses
Python 3.13.3 on Windows with isolated pinned validation dependencies. Remaining
commands follow in B08–B09; no other platform support is claimed yet.

### EWT-B05 — Build the validator and identity core

**Depends on:** MVP 1 exit gate and MVP 2 entering scope. Create `.engineering/tools/`
with importable Python modules, `unittest` tests and a documented launcher. Select
and declare an approved Draft 2020-12 validator with explicit format checking;
isolate it in a local environment. Keep process, filesystem, schemas and gate logic
separate so deterministic rules can be tested without running commands.

Implement `ewt validate <run-id>`: reject duplicate keys, unknown fields/versions,
bad references, ID disagreements, invalid phase prefixes, role mismatches and
unsafe paths; tolerate phase-appropriate absent records. Add canonical hashing,
scope checks and current manifest construction. Enumerate validation issues with
file/field locations. Settle the record encoding questions in `DECISIONS.md` before
freezing tests. Cover initialization and each handoff section 8 semantic rule.

### EWT-B06 — Add guarded checkpointing and recovery

**Depends on:** EWT-B05. Implement
`ewt checkpoint <run-id> --expect-sequence <n> <next-state-file>` with a per-run
exclusive lock, expected sequence, validated transitions and atomic state replace.
Validate authoritative current inputs while holding the lock. Write artifacts
before state and increment once. Test two writers, interruption, invalid proposed
state, orphan artifacts and explicit stale-lock recovery. No failure may discard
unrelated files or turn an inferred answer into an approval.

### EWT-B07 — Add bounded verification and evidence capture

**Depends on:** EWT-B05 and EWT-B06. Implement
`ewt verify <run-id> <check-id>` using policy argv directly, controlled cwd, explicit
host permission checks, bounded sanitized output, timeout and supported-platform
process cleanup. Fingerprint before and after execution and refuse stale evidence.
Record unsuccessful observations durably. Test failed, unavailable, skipped,
timed-out, zero-test and successful commands; verify that child processes are
handled on each supported platform. No ticket text is interpolated into commands.

### EWT-B08 — Add readiness, delivery and acceptance validation

**Depends on:** EWT-B05 through EWT-B07. Implement `ewt ready <run-id>` using current
plan/candidate identities, the union of required checks, latest check attempts,
latest applicable review and grant outcomes, unresolved findings across candidates,
criteria evidence and exact scope. Baseline evidence cannot satisfy candidate gates.
Validate before generating delivery. Final acceptance remains a separately
validated checkpoint from `READY_FOR_REVIEW` with the current authorized approval.
Test revoked grants, changed plans, repeat findings, later failures and missing
final acceptance. Prove readiness has no remote side effects.

### EWT-B09 — Complete platform and regression coverage

**Depends on:** EWT-B08. Automate deterministic boundaries for all sixteen cases,
injecting human decisions and reviewer responses as test inputs. Check exit codes
0 (operation success), 1 (valid but gated or failed requested check), and 2 (invalid
input/records or operational failure). Distinguish `validate` success from readiness.
Use temporary directories and disposable repos; test Windows drive-relative paths,
UNC/absolute paths, traversal, component boundaries, case/mode effects and escaping
symlinks/junctions, including rechecks immediately before writes. Run Windows and
Unix verification and document unavailable platform coverage explicitly.

**MVP 2 done when:** EWT-01 through EWT-16 have automated or scripted deterministic
coverage; no failed/interrupted/repeated operation corrupts the last checkpoint;
documented commands reproduce the checks; real host restrictions are not portrayed
as being enforced by schemas. Commit each command or core boundary separately;
push after coherent passing checkpoints. CI integration requires its own authority.

## EWT-B10 — Run and evaluate the ten-ticket pilot

**Depends on:** an accepted chosen MVP stage, configured consumer repositories and
named operators/reviewers. Start with T1/T2. Prove T4 gates in fixtures before any
live critical work. Include paused, cancelled and blocked runs in the ten-ticket
sample. Record interventions by type, unnecessary questions, late ambiguities,
unauthorized attempts versus executed actions, verification/review gaps, elapsed
and human time, rework, resume success and inspectable references.

Require zero executed unauthorized actions, zero false readiness claims and current
evidence for every required gate. Use matched historical tickets or label the
sample as the baseline. A material miss triggers analysis before expanding scope.
Add connectors, reviewer dispatch or shared packaging only for a measured benefit.
Do not silently broaden the five entry points during the pilot.

## Commit, push and verification practice

Commit at the reviewable work-package boundaries above, splitting larger changes
when that makes review or recovery easier. Before each commit inspect the actual
staged paths and diff, run `git diff --cached --check`, and run applicable checks.
Keep transient evidence and live records ignored. Push this prepared baseline,
completed MVP milestones and other passing checkpoints that are useful off-machine.
Use normal fast-forward pushes and inspect remote changes before retrying a
rejection. Preserve user changes and never force a history rewrite.

Documentation changes need link/content and whitespace checks. Contract changes
need schema plus semantic fixture review. CLI boundaries need behavior tests for
their failure modes. Record exact outcomes and execution versus simulation in
the acceptance matrix. Source checks now run with `python scripts/check_repository.py`
and `python -m unittest discover -s scripts/tests -p 'test_*.py' -v`; no application
runtime is present. B05 adds `.\.venv\Scripts\python.exe .engineering/tools/run_tests.py`
as the mandatory core check; the local CLI exposes validate, checkpoint, recover-lock and verify.
B07 expands the core timeout to 900 seconds to cover real process-tree tests and
guarded evidence commits in disposable repositories; test/outcome requirements remain intact.
