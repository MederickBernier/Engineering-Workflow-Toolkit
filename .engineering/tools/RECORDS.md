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
