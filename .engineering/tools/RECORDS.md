# Machine record conventions v0.1.0

These auxiliary conventions make the runbook's referenced subjects and provenance
unambiguous for the local validator. They do not add fields to or replace the four
supplied policy/contract/state/evidence schemas. Do not infer authority by fabricating
these files: the original host/source must actually support each assertion.

## Parsing and initialization

All inputs are UTF-8 JSON with unique object keys, known fields/versions and no
floating-point/non-finite values. Canonical hashing sorts object keys, uses compact
separators, preserves Unicode and array order, and hashes UTF-8 without a BOM.
Plan text normalizes CRLF/CR to LF; product file hashes use exact raw bytes.
Date-time fields must be valid UTC RFC 3339 timestamps.

Use the runbook's sequence-zero initialization with actual IDs/time. Contract may
be absent until impact is completed; evidence is required at verification. A
WAITING_FOR_INPUT/BLOCKED state keeps its phase and a referenced recovery condition.
Early records with no plan/candidate/provenance context may omit context.json.

## context.json

An example of the auxiliary shape (substitute actual identities and existing paths):

```json
{
  "schema_version": "0.1.0",
  "writer": "implementer",
  "writer_context": "implementation-session-a",
  "instruction_paths": ["AGENTS.md"],
  "verification_inputs": ["tests/test_example.py"],
  "active_checkpoint": null,
  "snapshots": {
    "start": "snapshots/start-01.json",
    "plan": "snapshots/plan-01.json",
    "candidate": "snapshots/candidate-01.json",
    "checkpoints": {"C1": "snapshots/checkpoint-C1.json"}
  }
}
```

Only schema_version, writer and writer_context are always required if the file
exists; the other fields become necessary when their corresponding subjects exist.
Unknown context/snapshot fields or versions are rejected. Instruction/input lists
are unique repo-relative paths. Known applicable repository AGENTS.md files may not
be silently omitted. Host/organization instructions that are not repo files still
need operator review and approved retained context; there is no automatic host
instruction or identity API behind this JSON.

Snapshot paths and provenance references are run-relative. `repo:<path>` resolves
inside the target repo. Optional fragments are JSON pointers into a retained JSON
file. Traversal, absolute/drive-relative paths, aliases and reparse components are
rejected. External ticket/chat/CI sources must be captured as approved local snapshots;
no scheme adapter or remote fetch is implemented. A local file reference alone is
not proof that its contents were approved.

## Snapshot inputs

Plan shape is the runbook's contract, LF plan_text, instruction path/hash list,
policy path/hash, effective_scope, resolved planned_checks and ordered checkpoint_ids.
`plan_snapshot` constructs it from current declared inputs; state.plan_digest must
match its canonical digest. Plan/context changes require re-evaluation even when
product bytes match. The captured authority must predate product edits; current
policy cannot retroactively grant permission for an earlier effect.

Starting snapshot has base_revision, sorted dirty_paths, excluded_paths, and sorted
entries. Each entry has path, working hash/mode (or null for absence), and index
hash/mode (or null). Capture planned paths and relevant inputs before editing,
including used pre-existing changes. Excluded paths identify preserved unrelated
starting work; any change to those bytes/index inputs requires reconciliation.

Candidate shape is base_revision, starting_state (start digest), and a path-sorted
manifest. Entries use path, change_type, before, after and origin. Hash/mode pairs
use keys hash and mode; null represents absence. A/M/D represent run-relative-to-base
additions/modifications/deletions; INPUT binds unchanged relevant inputs. Renames are
delete/add. Origins are run, pre-existing-used and verification-input. Before for
affected paths identifies committed base blob/mode; initial working bytes remain
in the starting snapshot. Input entries bind initial/current file identities.

Changing base, included bytes/modes/path set or declared verification input changes
the candidate. Re-enumerate paths instead of hashing only a prior list. Do not use
mutable evidence/state/log/delivery output as a verification input; freeze needed
data under the run's `inputs/` directory when run-local; state/log/output paths
cannot be declared as verification inputs directly. Unknown ignored dependencies and environment changes cannot be
discovered automatically and need explicit approved input/toolchain context.

Checkpoint subject has plan_digest, checkpoint_id, action, inputs and candidate
(null only when candidate bytes are irrelevant). Inputs bind actual path/hash/mode
values. Its digest, not the general plan digest, binds the named checkpoint grant.
The target's operator must establish completeness of the affected inputs/evidence.

## Decisions, approvals and review sources

Resolved A2/A3 decisions use source_ref pointing to a retained JSON object with
answer, actor, at and origin. The first three exactly match the resolution record;
origin records the actual host/chat/approved source. Actor must hold the configured
decision role. A0/A1 may instead cite the relevant source file and use the recorded
writer's delegated identity. Unresolved decisions keep null resolution.

Human approval source objects copy gate, subject, digest, outcome, actor and at
from the approval record and add origin. An optional details object is used below.
Original source_ref itself is not copied into that object. A policy grant uses
actor policy only for a policy-enabled gate and references
`repo:.engineering/policy.json#/tiers/<tier>`; it is bound to the current subject.

| Gate | Subject | Digest / extra source details |
|---|---|---|
| plan | implementation-plan | Current plan digest. |
| scope | scope:<local-action-id> | Current plan digest; details has action, normalized destination and bounds. It cannot bypass policy/host roots. |
| equivalent_check | equivalent_check:<original-id>:<replacement-id> | Current plan digest; details has original_id, replacement_id, plan_digest, rationale and ordered criterion_ids mapped from the original check. Both checks must be configured. |
| checkpoint | checkpoint:<checkpoint-id> | Current checkpoint-subject digest, resolved by context.snapshots.checkpoints. |
| final | candidate | Current candidate digest; T2+ requires a configured human final actor. |

Review source objects copy the review record except source_ref, and add origin
and reviewer_context. Independent mode needs a recorded reviewer distinct from
the writer and a distinct context. Matching strings cannot authenticate a fresh
context; retain and verify actual provenance. Stable finding IDs carry blockers
across candidates. A later omission or nonblocking label cannot silently close a
prior open blocker; explicit required-mode resolution/dismissal needs evidence.

Checks/reviews/approvals remain in append order. Use latest matching check attempts,
required-mode verdicts and gate/subject/digest outcomes, including later failure,
denial or revocation. Baseline evidence never satisfies candidate criteria. Historical
observations keep their original subjects; do not rewrite them to look current.
The B06 guarded writer enforces append history and transitions for its committed
chain. An adopted manual baseline does not prove prior action ordering. Neither
validation nor a local journal authenticates the underlying human/host sources.

## Guarded writer control records

All paths below are relative to the run. Control files must be retained unchanged,
outside mutable canonical records and control storage. Example shape for a reviewed
cancellation (replace all illustrative values with actual source-bound values):

```json
{
  "schema_version": "0.1.0",
  "run_id": "ewt-example-01",
  "sequence": 4,
  "state_digest": "sha256:<canonical-current-state-hex>",
  "action": "cancel",
  "actor": "configured-decision-owner",
  "at": "2026-12-06T18:00:00Z",
  "origin": "Retained original operator decision reference",
  "reason": "The operator explicitly cancelled this run."
}
```

These exact fields are required; unknown keys are rejected. Actor holds policy's
decision role for cancel and scope role for the other controls. Time is UTC, no
earlier than the current state and no later than the operation. Bind state_digest
using `ewt.records.digest` on parsed current state. This is retained provenance,
not a prompt to manufacture permission or infer actor identity from Git.

| Action | Additional exact fields | CLI use |
|---|---|---|
| cancel | None | checkpoint `--decision <file>` with proposed CANCELLED. |
| risk-downgrade | from_tier, to_tier | checkpoint `--decision <file>` for a lower tier; revise contract/plan subjects consistently. |
| adopt-current | bundle_digest | checkpoint `--adopt-current <file>` for a valid unmanaged nonzero baseline. |
| recover-lock | lock_digest | recover-lock with the same expected marker digest. |

For adoption, validate with `RunValidator(repo, run_id, managed=False)`, then compute
`digest(ewt.checkpoint.bundle(validator))` after validation succeeds. Review that
exact bundle, including retained references, before recording the decision. Initial
sequence zero is anchored automatically and needs no adoption control. Adoption
does not reset sequence or reinterpret previous manual actions as guarded work.

State.json is the commit pointer. `.ewt/checkpoints/<sequence>-<state-hash>.json`
contains version 0.1.0, the state/policy/contract/evidence/context/artifact-hash
bundle, previous envelope file/digest, optional control decision copy/hash, and
checkpoint gate receipts. Referenced local snapshots, sources, ticket and logs are
immutable. Canonical working contract/evidence/context/Markdown files may evolve;
their committed content identities are retained in the journal. The writer compares
history against the previous committed bundle even when working artifacts already
describe the proposal. Unreferenced files are preserved but establish no evidence.
This is a consistency chain, not a signed or tamper-proof authority store.

T4 pre-batch implementation requires context.active_checkpoint naming one declared
checkpoint. Its current subject, input identities and latest approval must pass
before a guarded implement/IN_PROGRESS entry records a receipt. Perform only that
authorized batch, then save its new candidate under a new snapshot path and set
active_checkpoint to null to close the batch. Repeat with a fresh subject/grant
for further batches. Before verification, every declared checkpoint needs a
committed receipt for the same plan and subject, plus a still-approved latest grant.
Historical pre-batch inputs may differ from intended output bytes; the receipt
retains the pre-action binding. A receipt cannot authorize another batch with
changed inputs or action, and cannot prove that a direct host action followed it.

Recovery audits under `.ewt/recovery/` retain the old marker bytes in hex, its
digest, state digest and recovery decision. They clear only an unclean marker after
the kernel lock is acquired. Temporary/orphan files are never swept automatically.

## Verification permission and observation records

B07 requires a retained host-permission receipt under a unique sources/ path for
each invocation. Its exact auxiliary v0.1.0 fields are:

```json
{
  "schema_version": "0.1.0",
  "run_id": "ewt-example-01",
  "sequence": 12,
  "state_digest": "sha256:<canonical-current-state-hex>",
  "plan_digest": "sha256:<current-plan-hex>",
  "check_id": "core-tests",
  "stage": "candidate",
  "snapshot": "sha256:<current-manifest-hex>",
  "argv": [".venv/Scripts/python.exe", ".engineering/tools/run_tests.py"],
  "cwd": ".",
  "timeout_seconds": 900,
  "actor": "repository-operator",
  "at": "2026-12-07T18:00:00Z",
  "origin": "Original actual host/operator permission reference",
  "allowed": true,
  "effects": "Reviewed exact command effects and approved local EWT record writes",
  "adapter": "unittest",
  "max_output_bytes": 65536,
  "redact_values": []
}
```

Substitute actual values and policy argv/cwd/timeout. The recording actor holds
the verification role; original permission must come from an actual authorized
host/operator source outside untrusted ticket/log text. Local JSON cannot
authenticate or enlarge that permission. Time is UTC between current state time
and invocation. Snapshot is `digest(ewt.verification.fingerprint(validator))` after
validating current records; this equals the current candidate for candidate stage.
Baseline fingerprints the actual pre-check bytes separately, including declared
inputs. The receipt binds state, plan, check, stage, argv/cwd/timeout, adapter,
capture limit and literal redactions. A receipt cannot be reused after sequence
changes. Literal redactions may contain sensitive values: retain that source only
under approved restrictions; the journal stores its path/hash, not a copied list.
The receipt is an invocation binding, not necessarily a new approval. Reuse actual
existing authorization within its unchanged scope by recording its original source
in a fresh current receipt; never infer a grant from policy, silence or ticket text.

Adapters are unittest or exit-code; requires_tests mandates unittest. The capture
limit bounds raw bytes kept in memory; sanitized JSON can expand those bytes during
encoding. At most 100 additional literal redactions of 1–4096 characters are allowed.
No arbitrary regex, command interpolation, count override or shell launcher adapter
is accepted. Policy and the four original schemas are unchanged by this convention.

Attempts live under `observations/V<32-lowercase-hex>/`:

| File | Shape / purpose |
|---|---|
| intent.json | Version, attempt/run IDs, reviewed sequence/state/plan digests, check_id/stage/snapshot, complete before manifest, exact argv/cwd/timeout, adapter/capture limit, permission file/hash and started_at. Written before launch. |
| log.json | Version, attempt_id, sanitized output string, truncated boolean and explanatory notes. No raw output file. |
| result.json | Version, attempt_id, intent_digest, complete after manifest (null if unavailable), stable boolean, log file/hash and exact evidence check object. |
| state.next.json | Preserved proposal used to commit the completed observation. |

The check object uses the original evidence schema. Snapshot and command fields
retain the pre-check identity. Stale observations are failed even with exit zero;
stable means before/after and all authoritative inputs matched. Checks/reviews and
observations are append-preserved. Logs, intent, result and permission source become
immutable journal inputs when their check is committed. A current criterion relying
on an older attempt becomes unknown; no automatic criterion-satisfied claim is made.

## Observation reconciliation

Never rerun or delete an attempt merely because its state checkpoint is absent.
Inspect the last state, intent, result, log and current bytes; recover any unclean
writer marker through the B06 owner-decision path first.

If result.json exists and is valid, append its exact check object once to evidence
checks in retained order. Preserve prior checks/reviews. Reassess current criteria
that used an older attempt. For stale inputs, explicitly reconcile ownership and
save the reviewed current candidate under a fresh snapshot path, returning to
implement or earlier as required. A stale failed observation stays bound to its
original snapshot. Build a separate proposal retaining the old state sequence/time,
then checkpoint it. If evidence/state.next.json were already staged before a failed
state replacement, use the retained proposal after reviewing all inputs; do not
append a duplicate or execute the command again.

If only intent.json exists, execution/completion is unknown. An operator must
reconcile its actual effects and retain the original decision/source in log.json.
Create the result shape above with that intent digest, stable false, the actually
observed after manifest or null, and a failed check with null exit/counts and notes
that execution/completion are unknown. Copy check_id/stage/snapshot/argv/cwd/start
from intent; use its attempt_id, an observed reconciliation ended_at, existing
criterion links from the retained plan, and this attempt's log.json as log_ref.
Store the log hash, then append/checkpoint that exact failed object as above.
This conservative reconciliation grants no approval or pass. There is no automatic
interrupted-attempt sealing command in B07. Actual host/source authenticity and
permission remain operator responsibilities.
