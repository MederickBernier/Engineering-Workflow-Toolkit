---
name: "adversarial-review"
description: "Review an EWT candidate or a supplied local ticket diff for concrete failures, regressions, contract and coverage gaps. Return a candidate-bound verdict and findings while keeping the candidate read-only."
---

# Review a candidate

Follow [review and remediation](../../../.engineering/RUNBOOK.md#7-review-and-remediation).
Use the [reviewer packet](../../../.engineering/templates/reviewer-packet.md) for an
EWT run. Standalone mode accepts an existing local diff and does not require a run.

## Invocation and inputs

`$adversarial-review` with original ticket, candidate/base/diff, constraints and
available evidence. In run mode also read contract, captured instructions/policy,
decisions/grants and unresolved finding history. In standalone mode identify the
supplied diff/base and missing context without inventing authority or a run record.

## Work and outputs

Keep product files, the candidate and execution-run state read-only. Inspect factual
inputs for acceptance failures, regressions, contracts, authorization, edge/error
cases and coverage. Run extra checks only when separately permitted for their
actual effects; report limits rather than changing the candidate to make it testable.

Return the exact candidate, actual review mode/context, reviewer/time/source,
pass or changes_requested verdict and actionable findings with stable IDs,
blocking/nonblocking severity, status, location, evidence and follow-up. Explicitly
disposition carried-forward blockers using their existing IDs and closure evidence;
omission does not resolve them. Return the response to the run's writer for recording,
or directly to the operator in standalone mode. Do not advance state or apply fixes.

## Stop conditions

If candidate identity or essential inputs are insufficient, request them or return
the precise review blocker; do not manufacture a pass. A same-session review is
self-check even when this skill is invoked. Required independent review needs a
separate human or authorized fresh context; lack of one blocks that gate. Do not
dispatch reviewers, create PR comments or send messages externally without authority.
Independent review never supplies the separate human final acceptance by itself.
