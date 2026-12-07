# {{ticket-id}} — {{title}}

Template: use for local delivery.md and pr-draft.md, replacing every placeholder.
Follow [delivery and acceptance](../RUNBOOK.md#9-delivery-readiness-and-final-acceptance).
Do not claim READY_FOR_REVIEW unless all five readiness predicates pass.

Status / class / run: {{actual state, tier and run-id}}
Base / candidate / plan digest: {{current subjects}}
Snapshot references: {{immutable candidate and plan artifacts}}
Output: {{local report or local PR draft; no remote mutation implied}}

## Summary and scope

Original ticket: {{actual text/reference and intended behavior}}
Resulting behavior: {{concrete change and affected components}}
Scope and starting work: {{paths/effects; relevant pre-existing work preserved or used}}

## Acceptance criteria and evidence

| Criterion | Current result | Check/evidence IDs and candidate | Observation / limitation |
|---|---|---|---|
| {{AC ID and requirement}} | {{satisfied/unsatisfied/unknown}} | {{resolvable references}} | {{actual result}} |

## Verification results

| Check ID | Actual argv / cwd | Stage / snapshot | Result / exit / counts | Evidence / sanitized log |
|---|---|---|---|---|
| {{ID}} | {{executed command, or marked planned only}} | {{baseline/candidate, digest}} | {{observed}} | {{references}} |

Required versus optional checks: {{complete configured set and latest attempts}}
Baseline/pre-existing failures: {{observations and impact; never credited as candidate passes}}
Skipped/unavailable/timeout/zero-test outcomes: {{distinct reasons and readiness effect}}
Approved equivalents: {{original/replacement IDs, rationale, grant and current pass}}

## Review and remediation

Required mode / actual reviewer and context: {{provenance}}
Current verdict / candidate / review reference: {{actual response or blocker}}
Remediation history: {{cycles used/limit and prior candidates}}
Open findings / explicit closures: {{stable IDs and reviewer evidence}}

## Assumptions, limitations and rollback

Decisions and assumptions: {{IDs, answers, sources, remaining impact}}
Risks / coverage limits: {{material limits and optional gaps}}
Rollback or containment: {{safe authorized method; do not discard unrelated work}}
Follow-up: {{bounded work outside this ticket, or none}}

## Acceptance or blocking decision

Readiness evaluation: {{each of the five predicates, current identity and scope check}}
Current status / next required decision: {{precise blocker or final acceptance pending}}
Applicable plan/scope/checkpoint grants: {{subjects, digests, sources and outcomes}}
Final acceptance: {{pending, or actual approver/outcome/time/source bound to candidate}}
Local record locations / retention: {{approved paths or references}}
External actions: {{none, or specifically authorized and actually observed effects}}

READY_FOR_REVIEW already requires policy-required review; final human acceptance
is separate. ACCEPTED never implies a merge, release or deployment. Without a
remote-action grant, finish with local report and PR draft and no external mutation.
