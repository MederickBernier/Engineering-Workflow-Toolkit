# Decisions and inputs

Prepared 2026-12-06. These are build planning decisions, not EWT run approvals.
The original handoff remains the specification baseline. Its source-conversation
link was not accessed; the local handoff is sufficient for this preparation.

## Adopted preparation defaults

| ID | Decision | Basis and effect |
|---|---|---|
| P01 | Build MVP 1 before the local CLI. | Handoff sections 1 and 10; current work prepares implementation only. |
| P02 | Keep the exact four schemas and mapper records from the handoff. | Avoid speculative contract edits before workflow design; all mapper content remains synthetic. |
| P03 | Propose Python 3 for MVP 2 and `unittest` for its tests. | No existing language or test convention; `python` resolves to 3.13.3. Runtime range and dependencies remain to be established. |
| P04 | Portable Markdown and local files are the primary interface. | No native skill discovery, connector, subagent or hosted service is required. |
| P05 | Keep live run data ignored and normalize source text line endings. | Handoff retention defaults and cross-platform fingerprint stability. |
| P06 | Use focused commits and push useful passing checkpoints. | Explicit authorization in the operator's preparation request. Applies to this repo, not every future EWT run. |
| P07 | Preserve the existing `master` branch for bootstrap. | Repo had no commits and origin returned no refs. Use `codex/` for new branches; no branch rename is needed. |
| P08 | Leave active policy creation to EWT-B03. | Fixture paths, roles and mapper command do not describe this source repository. No live-ticket support is claimed. |

## Inputs needed before the relevant stage

Preparation can finish without these answers. Resolve each before its dependent
action; reuse existing authorized facts and ask only when the missing input matters.

| ID | Input | Needed by | Safe action while unresolved |
|---|---|---|---|
| O01 | Actual decision, plan, checkpoint, scope, verification and final approver identities for this source repo and separately for each consumer. Confirm any role mapping rather than inferring it from Git authorship. | EWT-B03 policy activation and live tickets. | Author workflow, schemas, synthetic fixtures and proposed mappings. |
| O02 | Real edit roots and approved check commands for the adopting repository. Include their effects, working directories, test counts and tool availability. | EWT-B03; first live run. | Inspect and propose checks. Do not copy mapper paths or assume a zero-test pass is sufficient. |
| O03 | Independent reviewer path for T2+, human or separately authorized fresh context. | Review stage of a qualifying live run. | Prepare an exportable packet; fixtures inject clearly labeled reviewer responses. |
| O04 | Approved schema validator/dependency and supported Python/platform range. | MVP 2 dependency declaration and installation; schema automation earlier if desired. | Use the handoff's explicit manual review fallback in MVP 1. Current preparation checks syntax and extraction only. |
| O05 | Consumer retention/export restrictions and approved ticket source when different from pasted text/local files. | First adoption in each consumer. | Default to ignored local records; use approved references or operator-held checkpoints when retention is restricted. |
| O06 | License and intended distribution mechanism. | Sharing a release, installing across organizations or publishing packages. | Keep source development in the existing repo. This request authorizes its Git pushes; no license is invented. |
| O07 | Any CI, connector, PR creation, deployment or release integration. | The specific external integration. | Keep local delivery; use this repo's authorized commits/pushes only. |

## Contract questions to settle during design

1. **Approval subject encoding.** Section 8 requires equivalent-check and scope
   grants to bind structured details, but the approval schema exposes only
   `gate`, `subject`, `digest`, outcome and provenance. Define an unambiguous subject
   and referenced artifact convention, or propose a versioned schema change,
   before implementing the evaluator. Do the same for checkpoint input manifests.
2. **Early-phase contract.** Intake can have a null state tier while the contract
   requires a non-null tier and nonempty scope/criteria. Allow the contract file to
   be absent until complete, as section 8 permits, and keep provisional notes in
   `ticket.md`/`discovery.md`; never write a malformed placeholder contract.
3. **Finding persistence.** Specify how finding history is carried across candidate
   reviews and how explicit resolution/dismissal evidence closes the same ID.
   Absence from a later review cannot silently close it.
4. **Plan/candidate manifests.** Specify manifest paths, modes, relevant local
   verification inputs, handling of dirty starting state, and exclusions for
   mutable run logs/state. Avoid identity changes caused by recording the check
   itself. Pin canonical JSON and LF normalization with golden examples in MVP 2.
5. **Safe command launchers and process cleanup.** Specify explicit configuration
   for repository-required launchers without silently adding unknown policy
   fields. Define Windows and Unix timeout/child-process behavior and test it.
6. **Fixture completeness.** The original mapper records referred to ticket, logs,
   plan and reviewer artifacts not supplied in the handoff. Their illustrative digests
   cannot pass a live readiness check. Complete labeled fixture artifacts or use
   a disposable repo with real observed identities in EWT-B03/B04.
7. **Initial Git history.** Consumer runs need a usable recorded base revision.
   Document an explicit policy for an unborn repository; do not assume `HEAD`
   exists or manufacture a base. This source repository now has a baseline commit.

## B01 design dispositions

The runbook now specifies manual subject conventions in section 5.4; source
references retain the exact grant details without adding state fields. Early-phase
contract absence, stable finding IDs and explicit closure, plan/candidate/start
manifests, mutable-output exclusions and the unborn-base blocker are documented.
These are MVP 1 operating conventions, not completed machine enforcement.

Before MVP 2, formalize artifact resolution and structured grant parsing, pin
canonical/manifest examples and implement platform-specific command cleanup.
Launcher configuration, complete fixture inputs and actual platform coverage remain
open in their planned work items. No supplied schema was changed for B01.

Resolve ordinary internal conventions as recorded A1 choices. Escalate decisions
that alter public formats, authority or behavior with the exact proposed change.

## B03 resolutions for this source repository

- O01: the current operator explicitly confirmed all six roles under
  `repository-operator` and standard tier gates. Exact answer/provenance are in
  [POLICY-ADOPTION.md](POLICY-ADOPTION.md#owner-confirmation). Git authorship was not
  used as evidence of authority. This does not approve future run subjects.
- O02: the concrete policy supplies actual roots and three commands: Git diff
  whitespace, the repository structural check, and its unittest suite. They ran
  successfully on the current Windows environment. New runtime behavior needs
  additional appropriate checks through the owner's process.
- O04: use the handoff's manual schema-review fallback for MVP 1, recorded in
  [SCHEMA-REVIEW.md](SCHEMA-REVIEW.md). No validator/dependency or new supported
  platform range was chosen; proper validation remains MVP 2 work.
- Contract question 6: complete labeled mock context, decision, plan, diff, log,
  review and delivery artifacts now resolve through the fixture layout. Original
  illustrative identities remain unchanged and cannot establish live readiness.

Consumer role/check/retention mappings, actual independent reviewers per T2+ run,
distribution/license and future integrations remain scoped inputs for their stages.

## B05 implementation decisions

- The operator's next-stage request entered MVP 2 scope. O04 is resolved for the
  current implementation with jsonschema 4.26.0 and rfc3339-validator 0.1.4, isolated
  in `.venv`, plus a resolved dependency lock. No global package install or supported
  Unix/runtime-range claim was made. Upstream format requirements were checked in
  the [official documentation](https://python-jsonschema.readthedocs.io/en/stable/validate/).
- The four supplied schemas remain byte-for-byte unchanged. Separate versioned
  context and retained JSON provenance are documented in
  [tools/RECORDS.md](../.engineering/tools/RECORDS.md), resolving the manual approval
  subject/details ambiguity for machine validation without adding record fields.
- Read-only validate checks current declared plan/candidate identities, roles,
  references and ready/accepted record claims. It does not authenticate human/chat
  evidence, execute checks, establish prior action ordering or enforce transitions.
  Original host provenance remains necessary; B06 handles guarded writes/history.
- Starting snapshots retain working and index identities; candidates include planned
  scope and explicit verification inputs, discover untracked additions and preserve
  unchanged unrelated starting work. Unknown ignored/toolchain dependencies must be
  declared; symlink/reparse/submodule identity is conservatively unsupported.
- Source policy now includes tools and a mandatory core-tests check with a 300-second
  timeout. This supports the newly authorized source implementation and strengthens
  its checks; it supplies no automatic grants to future ticket subjects.

## B06 implementation decisions

- The operator's next-stage request authorizes the guarded writer and recovery work.
  Commands retain the original four schemas unchanged; control decisions and the
  commit journal are auxiliary v0.1.0 records described in
  [machine conventions](../.engineering/tools/RECORDS.md#guarded-writer-control-records).
- A persistent run-local lock inode uses a nonblocking OS kernel lock. Controlled
  failures release the marker; abrupt exits require an explicit scope-owner decision
  bound to current state and marker digest. Recovery never deletes a lock or steals
  a live writer. This avoids treating PID reuse, age or marker absence as authority.
- Immutable journal envelopes precede atomic state replacement. State is the commit
  pointer; unreferenced entries and failed temporary files survive for reconciliation.
  The next sequence increments once, and a stale retry cannot replay a committed step.
  This serializes cooperating CLI writers, not arbitrary filesystem actors; no
  cross-file power-loss transaction or tamper-proof authority store is claimed.
- Existing manual nonzero runs need explicit reviewed adoption bound to their valid
  current bundle. Adoption anchors history without claiming earlier guarded actions.
  Logical writer/context and Git base remain fixed; changing either needs a new run.
- Forward transitions enforce plan, verification and review gates; final acceptance
  is only from ready with the same subjects. Cancellation and risk downgrades need
  explicit retained controls. Prior checks/reviews/approvals and resolved decisions
  cannot be rewritten, and immutable referenced local sources/logs are preserved.
- A T4 pre-batch receipt binds the exact approved subject and current inputs. Closing
  the batch may record intended output changes; later gates retain the historical
  input binding and require the latest grant still to approve it. Further batches
  need current subjects/grants. The tool does not authenticate sources or execute
  product effects. B07 will add bounded command execution and evidence capture.

## B07 implementation decisions

- The operator's next-stage request enters bounded verification/evidence capture
  scope. Original schemas and mapper JSON stay unchanged. Host-permission receipts
  and observation records are auxiliary formats in
  [machine conventions](../.engineering/tools/RECORDS.md#verification-permission-and-observation-records).
- Each invocation requires a unique receipt for permission already granted by the
  actual host/operator, bound to state/sequence/plan/snapshot and exact command,
  effects, adapter, output cap and literal redactions. Policy alone does not grant
  execution. Recording actors hold the verification role; JSON is not identity proof
  or a mechanism for enlarging host access. Actual host restrictions still apply.
- Windows uses a kill-on-close Job Object with no breakaway. An isolated trusted
  helper waits for job assignment before launching direct policy argv; its status
  channel is separate from command output. Implicit shell/batch dispatch is unsupported;
  reviewed explicit executable argv stays in policy and the host-permission receipt.
  Windows behavior follows the
  [Microsoft process model](https://learn.microsoft.com/en-us/windows/win32/procthread/job-objects)
  and Python's [batch-file warning](https://docs.python.org/3/library/subprocess.html#security-considerations).
  Unix execution reports unavailable until its process adapter is verified in B09.
- Output is bounded in memory and sanitized before persistence. Unknown/encoded
  secrets still require operator retention review; no universal secret detector is
  claimed. Truncation cannot pass. Explicit unittest and exit-code adapters avoid
  guessing tool semantics; required tests need a positive unittest pass count.
- An intent precedes execution; result/log precede evidence and state. The existing
  owned lock is reused by guarded checkpointing without opening a second writer.
  Interrupted/stale/uncommitted observations block later operations, including after
  byte restoration. Recovery is explicit and never infers success; incomplete
  intents need conservative failed/unknown operator reconciliation. A sealing CLI
  is not added in this milestone.
- New attempts invalidate current assessments using earlier attempts; the command
  does not infer criterion satisfaction. Baseline results retain their own actual
  fingerprint and never satisfy candidate gates. Source core-test timeout grows
  from 300 to 900 seconds for the expanded real-process/disposable-repo suite;
  no tests, required checks or outcome gates are removed or weakened.

## Maintained resume handoff

The operator requested a current-state document that survives cloning and remains
updated whenever the repository changes. CURRENT-STATE.md is the first resume
entry point, linked from AGENTS.md/README. It records the current milestone,
setup, executed versus historical checks, constraints, missing local run data and
next work; the original implementation handoff stays unchanged as the specification.
Source policy includes this exact handoff path as an edit root so authorized source
tickets can include its required maintenance in their reviewed contract scope.

Every change set must review/update that prose and refresh its source acknowledgement
with a meaningful note. The existing required repository check rejects a missing or
stale snapshot of Git-listed source contents. The digest excludes the handoff itself,
ignored local data and Git metadata; UTF-8 text without NUL bytes normalizes line
endings for clone portability, while binary payloads keep exact bytes. A helper
refreshes only the acknowledgement and atomically replaces the reviewed document.
This detects unacknowledged changes, not false prose or new host authority; no
background writer or Git hook is installed. Commit the handoff with its source
changes and recheck before delivery. B08 remains the next implementation milestone.
