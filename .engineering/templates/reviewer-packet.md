# {{ticket-id}} — candidate review packet

Template: replace placeholders and freeze inputs for this candidate. Follow
[review and remediation](../RUNBOOK.md#7-review-and-remediation). Provide factual
inputs; omit implementer private reasoning and persuasive implementation summaries.

Run / tier: {{run-id and confirmed classification}}
Base revision: {{full revision}}
Plan digest / plan snapshot: {{digest and immutable artifact}}
Candidate / manifest: {{digest and immutable artifact}}
Requested mode: {{self or independent, according to actual policy}}
Reviewer / context provenance: {{actual human or authorized fresh context, pending until known}}

## Original request and constraints

Ticket: {{unaltered text, approved snapshot or reference}}
Contract: {{contract.json and immutable reviewed version}}
Invariants / acceptance criteria: {{IDs and authoritative sources}}
Policy / applicable instructions: {{captured paths/hashes or approved references}}
Decision and approval outcomes: {{actual sources, subjects, digests and limits}}

## Exact candidate inputs

Diff: {{base-to-candidate diff/reference, additions and relevant modes included}}
Starting tree: {{start snapshot, relevant pre-existing changes and ownership}}
Verification inputs: {{immutable fixture/config references and relevant local inputs}}
Scope: {{normalized allowed paths/actions and observed affected paths}}

## Verification observations

| Check / evidence ID | Candidate or baseline | Actual argv / cwd | Outcome / exit / counts | Log and limits |
|---|---|---|---|---|
| {{IDs}} | {{stage and digest}} | {{executed command, or explicitly planned only}} | {{observed}} | {{sanitized reference}} |

Criterion assessments: {{criterion IDs to current passing evidence, or open gaps}}
Skipped/unavailable checks: {{reason and effect, including any approved equivalent}}

## Findings carried forward

| Stable finding ID | Original candidate / review | Current disposition | Evidence for explicit closure, if any |
|---|---|---|---|
| {{ID or explicitly none}} | {{references}} | {{open/resolved/dismissed}} | {{reviewer source; omission is not closure}} |

Remediation cycles used / limit: {{actual counts and prior history references}}

## Reviewer request and response

Inspect acceptance failures, regressions, contracts, authority, error/edge cases
and coverage. Return a verdict tied to the candidate above. Same-session review
counts as self-check; a missing independent reviewer must be reported as a blocker.
Do not edit the candidate in standalone review mode.

Review ID / candidate / mode: {{actual IDs and digest}}
Reviewer / UTC time / source_ref: {{actual provenance}}
Verdict: {{pass or changes_requested, pending until observed}}

| Finding ID | Severity | Status | File/location | Evidence | Actionable follow-up |
|---|---|---|---|---|---|
| {{stable ID}} | {{blocking/nonblocking}} | {{open/resolved/dismissed}} | {{path/line, or reason unavailable}} | {{reproduction/contract source}} | {{specific action}} |

Explicitly disposition carried-forward blockers with the same IDs and evidence.
Preserve the response in evidence.json using its schema; do not invent a pass from
an empty table. Changed candidates require re-verification and a fresh verdict.
