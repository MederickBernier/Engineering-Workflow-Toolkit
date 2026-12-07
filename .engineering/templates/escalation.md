# {{run-id}} · {{decision-or-action-id}} · {{A2/A3/gate/prerequisite}}

Template: replace placeholders with observed facts. Follow
[classification](../RUNBOOK.md#3-classification-and-decisions) and
[checkpoint discipline](../RUNBOOK.md#2-records-and-checkpoint-discipline).

Run / ticket: {{IDs}}
Phase / status / sequence: {{current checkpoint}}
Tier / plan digest / candidate: {{known subjects, or explicitly absent}}
Required decision maker: {{identity, role and authorized source for that role}}

## Decision required

{{One focused question. For approval, name the exact action and destination,
reviewed plan/candidate/checkpoint digest, bounds and prerequisites.}}

## Evidence and effect

{{Sources searched and conclusions. For A3 cite both conflicting requirements and
the invariant's owner. Distinguish observed behavior from authorized intent.}}

Blocked work: {{dependent steps and why}}
Independent authorized work: {{what can proceed, or none}}

| Option | Behavior/scope effect | Risk and follow-up gate |
|---|---|---|
| {{option}} | {{consequence}} | {{remaining gate}} |
| {{option}} | {{consequence}} | {{remaining gate}} |

Recommendation, if supported: {{option and evidence-based reason}}

## Persist before asking

{{State/artifact reference: decision ID/category/question/evidence/blocking flag,
null resolution, or exact pending gate. WAITING_FOR_INPUT names the human answer;
BLOCKED names an unavailable prerequisite. Include reason/reference/resume_when.
No dependent edit or execution until its gate passes.}}

## Answer and resumption record

Answer/outcome: {{explicit response, or pending; silence is not approval}}
Actor / role / UTC time / source_ref: {{actual provenance}}
Approved subject / digest / exact bounds: {{if applicable}}
Remaining gates: {{a decision answer does not waive plan/checkpoint/review gates}}
Resume checkpoint: {{sequence and next authorized phase/work}}

Record the answer in state using the supplied decision or approval fields. Keep
this artifact as context; an unfilled template or copied answer is not a grant.
