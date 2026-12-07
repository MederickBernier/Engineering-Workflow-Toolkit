---
name: "verify-change"
description: "Run authorized checks for an EWT candidate and record candidate-bound outcomes, criterion evidence and verification gaps. Use for verification within an EWT run."
---

# Verify a candidate

Follow [verification and evidence](../../../.engineering/RUNBOOK.md#6-verification-and-evidence)
and [snapshot identity](../../../.engineering/RUNBOOK.md#5-snapshot-identity-and-fingerprint-procedure).

## Invocation and inputs

`$verify-change` with run ID, current contract/plan/candidate, policy checks and
existing evidence. Confirm actual command effects, permissions, cwd and input identity.

## Work and outputs

Resolve the required check set from tier, contract additions and criterion links;
identify missing configured commands before execution. Execute approved argv with
appropriate bounded output/timeout handling; never interpolate ticket text.
Recompute candidate identity before and after, including new paths and local inputs.

Append actual observations using evidence.json's schema: command, stage/snapshot,
times, outcome, exit, observed counts, sanitized log and criterion links. Preserve
failed and stale observations. Return current criterion assessments, exact check
results and blockers to the single writer; the orchestrator owns phase/status updates.
Baseline results do not satisfy candidate gates, and a latest failure overrides an
earlier pass for the same required check/candidate.

## Stop conditions

Missing/invalid policy or command authorization prevents execution. Changed inputs
prevent crediting a result to the current candidate. Failed, timed-out, unavailable,
skipped or required zero-test checks cannot clear readiness. Report missing prerequisites
or request an authorized configured equivalent through the orchestrator; do not
weaken checks or install missing tools implicitly. Verification does not substitute
for independent review or final acceptance.
