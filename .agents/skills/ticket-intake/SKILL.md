---
name: "ticket-intake"
description: "Normalize an EWT ticket into objective, scope, acceptance criteria, provisional risk and recorded decisions or input gaps. Use for the intake and ambiguity work of an EWT run."
---

# Intake a ticket

Follow [entry and authority](../../../.engineering/RUNBOOK.md#1-entry-and-authority)
and [classification and decisions](../../../.engineering/RUNBOOK.md#3-classification-and-decisions).

## Invocation and inputs

`$ticket-intake` with ticket text/file/reference, repository context and an existing
run ID when provided. Accept an ID alone only when an authorized source can resolve
it; otherwise request the text/file once. Read actual policy and applicable instructions.

## Work and outputs

Capture original intent, measurable criteria, proposed scope, invariants and a
provisional tier with rationale. Separate supplied requirements, observed facts
and assumptions. Resolve A0 from sources and reversible A1 choices with recorded
impact; checkpoint material A2/A3 decisions before asking through the
[escalation template](../../../.engineering/templates/escalation.md).

Return intake notes and decision/input gaps to the orchestrator, with artifact
references under the approved run location. Prepare a complete contract when its
fields are grounded; during early work, keep provisional notes in ticket/discovery
records rather than inventing placeholder contract fields. Follow
[record discipline](../../../.engineering/RUNBOOK.md#2-records-and-checkpoint-discipline).
The orchestrator owns state transitions; this helper does not start a competing writer.

## Stop conditions

Do not reinterpret a material requirement as a private implementation choice.
Unresolved source text, authority conflict or A2/A3 blocks dependent work; return
the focused question, evidence and recovery condition. With missing/invalid policy,
limit work to permitted discovery/checkpointing. Intake never grants implementation,
dependencies, remote effects or final acceptance.
