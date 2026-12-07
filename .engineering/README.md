# EWT workflow assets

The [portable runbook](RUNBOOK.md), three templates and five repository-local skill
files are implemented. The source policy is configured with confirmed operator
roles and real checks; complete synthetic fixture materials are supplied. The
MVP 1 manual delivery gate is complete via fifteen labeled dry runs, with zero
complete executed EWT scenarios. See [adoption and first-ticket invocation](../docs/ADOPTION.md).
The [local validator, identity core, guarded writer and bounded verification](tools/README.md)
are available (B05–B07). Next is
[EWT-B08](../docs/BUILD-PLAN.md#ewt-b08--add-readiness-delivery-and-acceptance-validation).

| Path | Current content |
|---|---|
| `RUNBOOK.md` | Authoritative lifecycle, authority, fingerprints, phase gates, resume and delivery. |
| `templates/` | Escalation, neutral review packet and local delivery/PR draft templates. |
| `../.agents/skills/` | Five entry points using the same runbook; native discovery depends on the host. |
| `schemas/` | Four exact JSON blocks extracted from handoff section 8; Draft 2020-12, version 0.1.0. |
| `policy.json` | Actual source-repository roots/checks and confirmed repository-operator roles. |
| `fixtures/` | Original mapper blocks, initial state, mock supporting artifacts and case setups. |
| `runs/` | Reserved ignored path for future local run records; no live run has been created. |
| `tools/` | Validate, guarded checkpoint/recovery and Windows verify CLI, pinned dependencies and tests. |

MVP 1 exercises are recorded in [B04 results](../docs/B04-RESULTS.md).
MVP 2 has implemented validate, checkpoint, recover-lock and verify; ready remains future work.
Each adopting repository needs its own valid policy and
real check commands; do not copy this source policy or the mapper fixture blindly.
See [policy adoption](../docs/POLICY-ADOPTION.md) and the
[manual schema review](../docs/SCHEMA-REVIEW.md).

The schemas describe structure. Additional authority, transition, path, candidate,
evidence and review rules are mandatory; see handoff section 8 and the
[acceptance matrix](../docs/ACCEPTANCE-MATRIX.md). Parsing these files successfully
does not validate their JSON Schema semantics or authorize their sample actions.

## Choose an entry point

Use native invocation when the host discovers these files. Otherwise name the
relevant runbook section in plain text; no connector, subagent, hook, background
runner or CLI is required. Discovery is not a permission grant.

| Native entry | Responsibility | Portable instruction |
|---|---|---|
| [$execute-ticket](../.agents/skills/execute-ticket/SKILL.md) | Start/resume, own phase transitions, plan/implement and deliver. | Read .engineering/RUNBOOK.md and execute the supplied ticket, or resume the named run. |
| [$ticket-intake](../.agents/skills/ticket-intake/SKILL.md) | Intent, criteria, risk and decisions. | Follow runbook sections 1–3 for intake and return records to the run writer. |
| [$codebase-discovery](../.agents/skills/codebase-discovery/SKILL.md) | Starting state, behavior, consumers and baseline. | Follow runbook sections 4–5 for discovery and return sources and observations. |
| [$verify-change](../.agents/skills/verify-change/SKILL.md) | Authorized checks and candidate-bound evidence. | Follow runbook sections 5–6 to verify this run's current candidate. |
| [$adversarial-review](../.agents/skills/adversarial-review/SKILL.md) | Read-only run or standalone candidate review. | Follow runbook section 7 and review the supplied ticket and candidate diff. |

Only the orchestrator advances state. Helpers return their observations to the
single writer. Invoking a review skill in the implementer's current context is
self-check, not independent review.

## Start walkthrough with pasted ticket text

This is an illustrative walkthrough of the synthetic mapper story, **not an
executed scenario or live ticket**. Use it after a consuming repository has real
policy, commands and approver identities. A missing policy restricts EWT to permitted
discovery and checkpointing. This source policy is configured; its B04 manual
exercise results do not substitute for real ticket evidence or target setup.

1. In the adopting repository, supply this plain-text instruction, replacing the
   example ticket with the actual request:

   > Read .engineering/RUNBOOK.md and execute the supplied ticket. Ticket ID: 2049.
   > Ticket text: Preserve valid feed quantities when an event also contains a
   > reserved water slot. Keep existing invalid-feed validation. Preserve public
   > payload and persistence contracts.

   Native equivalent: `$execute-ticket 2049` with the same ticket text supplied.
   If only an ID is supplied without authorized retrieval, the assistant asks once
   for text/file. Pasting text does not grant network or remote mutation access.
2. The writer chooses a unique run ID (illustratively `ewt-2049-01`), preserves the
   ticket/reference, initializes state and records applicable instructions/policy.
   Discovery captures the actual base, dirty/index/untracked work, consumers,
   invariants and authorized baseline. Relevant existing work remains intact.
3. In the example, discovery confines the behavior to a mapper and its tests,
   making it T2. Water persistence remains unspecified. Before asking D1, the writer
   checkpoints `impact / WAITING_FOR_INPUT`, completed phases `intake, discovery`,
   the A2 question with null resolution and a blocker naming D1. The question asks
   whether to skip or retain water, with effects and evidence from the
   [escalation template](templates/escalation.md). No dependent mapper edit occurs.
4. An actual answer is required from the designated authority. Independent authorized
   work can continue; silence never supplies the answer. A fresh session can resume
   from the records using the walkthrough below. If there is no blocking ambiguity,
   continue through the runbook's plan and action gates without manufacturing one.

## Resume walkthrough with a decision ID

This continues the illustration above. The fixture's actors, answers and digests
do not authorize an actual run. Supply the real decision and its actor/source.

1. In a fresh session pointed at the same adopting repo, use:

   > Read .engineering/RUNBOOK.md and resume run ewt-2049-01.
   > Decision D1: skip water quantities.

   Native equivalent: `$execute-ticket resume ewt-2049-01` with the same answer.
2. Apply [resume and recovery](RUNBOOK.md#8-resume-and-recovery): read the checkpoint,
   ticket, decisions, applicable policy/instructions and durable artifacts; reconcile
   current base, dirty work, any interrupted batch and snapshot identities. Confirm
   writer ownership and the answer's authority/source. Do not repeat still-valid
   discovery or a resolved question. Preserve unexplained edits and pause overlaps.
3. Record D1's explicit answer, actual actor, UTC time and source, then checkpoint
   `impact / IN_PROGRESS` with null blocker if it was the only blocker. Complete
   impact and the contract, then construct the current plan snapshot. A T2 policy
   may authorize that bounded plan; required human or T4 gates remain separate.
   Retaining water instead, or discovering a shared contract change, requires
   renewed scope/risk/plan review before dependent edits.
4. Implement only authorized batches, fingerprint and verify the candidate using
   actual configured commands. Preserve failures and gaps; never reuse old-candidate
   evidence after a change. Export the neutral packet for independent review.
5. After current checks, criteria, required review and other readiness gates pass,
   write local delivery.md and pr-draft.md and checkpoint READY_FOR_REVIEW at
   delivery. T2 final human acceptance is still pending. Only a current-candidate
   final approval and fresh readiness check permit ACCEPTED. Missing independent
   review blocks at review; missing final acceptance alone does not prevent an
   otherwise valid READY_FOR_REVIEW candidate.

## Local records, retention and sharing

Find ticket, discovery, contract, plan, state, evidence, snapshots, logs and local
delivery under ignored `.engineering/runs/<run-id>/`; see the
[artifact table](RUNBOOK.md#2-records-and-checkpoint-discipline) for exact filenames.
Keep toolkit schemas/templates and synthetic fixtures versioned; keep actual
tickets, decisions, logs and candidate snapshots local by default.

Tell the operator where records are saved. To request restricted retention, supply
the rule and approved snapshot/reference destination before storing the payload.
If even minimal local state is prohibited, return a sanitized checkpoint for the
operator to retain and supply on resume. Do not discard pre-existing records or
export content based on an assumed retention permission.

To request sharing, name the approved recipient/destination and scope of a sanitized
package. Remove secrets and restricted ticket/log/diff content first. Prepare locally;
uploading, sending messages, committing records or creating a PR needs specific
authorization for that effect. This source repo's authorized commits and pushes
do not grant remote actions to a consuming run.

## Human review without a connector

Prepare review-packet.md from the [reviewer template](templates/reviewer-packet.md)
with original ticket, constraints, exact diff/base/candidate, relevant starting
changes, decisions/grants, observed checks and carried-forward findings. Attach or
reference approved snapshots/logs that the reviewer can actually inspect. Do not
substitute illustrative digests, an implementation pitch or private reasoning.

The operator can hand the approved local packet to a separate human or explicitly
authorized fresh assistant context. No automatic dispatch is required. Obtain a
candidate-bound verdict, reviewer/context provenance and stable finding dispositions;
the run writer appends the actual response to evidence. Candidate changes require
fresh verification/review. A reviewer being unavailable yields a saved packet and
BLOCKED when independence is required. Final human acceptance remains a separate
decision after readiness, even when that reviewer also holds the final approver role.

For standalone review, supply original ticket and an existing local diff/base to
the review entry; it does not edit the candidate or require creating a run. Missing
context is reported as a limit or blocker, not filled with an invented pass.

Actual checks and limits are recorded in [B01 results](../docs/B01-RESULTS.md) and
[B02 results](../docs/B02-RESULTS.md) and [B03 results](../docs/B03-RESULTS.md).
These walkthroughs are not complete EWT-01/EWT-03 execution evidence; B03 supplied
inputs and [B04](../docs/B04-RESULTS.md) recorded manual dry runs and their limits.
