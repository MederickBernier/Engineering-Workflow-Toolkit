---
name: "execute-ticket"
description: "Execute or resume an EWT ticket run using repository-local records, scope and approval gates, verification, review, and local delivery. Use when the operator requests the EWT ticket workflow."
---

# Execute a ticket

Use the repository's [runbook](../../../.engineering/RUNBOOK.md) as the lifecycle
authority. Read applicable repository instructions and actual policy before edits.
This entry owns phase transitions; using a helper skill does not authorize a gate.

## Invocation and inputs

Start: `$execute-ticket 2049` with ticket text/file or an already authorized source.
Resume: `$execute-ticket resume ewt-2049-01` with any explicit decision ID and answer.
Use the working repository unless the operator identifies another repository.
A bare ID with no authorized retrieval needs one request for text/file.

## Work and outputs

- Start using [entry and records](../../../.engineering/RUNBOOK.md#1-entry-and-authority);
  initialize the ignored run checkpoint and capture the ticket or approved reference.
- Route intake, discovery, verification and review to their named skills when
  available, or follow the same runbook sections directly. Plan, implement and
  advance phases only through [lifecycle gates](../../../.engineering/RUNBOOK.md#4-lifecycle-and-phase-gates).
- For resume, apply [recovery checks](../../../.engineering/RUNBOOK.md#8-resume-and-recovery)
  before accepting stored completion, grants or a new answer. Preserve ownership
  and unexplained edits; reuse still-valid decisions/discovery.
- Produce a current contract, plan, state and observed evidence in the approved
  run location. Prepare [local delivery](../../../.engineering/RUNBOOK.md#9-delivery-readiness-and-final-acceptance)
  and PR draft tied to the actual candidate, or a checkpoint naming the blocker.

## Stop conditions

Missing/invalid policy permits only allowed discovery and blocker checkpointing.
Pause dependent work for material decisions, scope drift, stale subjects, required
unavailable checks/reviewers, or missing action/plan/T4 grants. Record WAITING_FOR_INPUT
or BLOCKED with a precise recovery condition using the runbook. Do not infer consent
or turn a ready T2+ candidate into ACCEPTED without current human final acceptance.
Remote actions require their specific authorization; reviewer dispatch is optional
and needs authorization. Keep merges, deployments and production access outside this run.
