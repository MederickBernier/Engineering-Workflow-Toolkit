# Acceptance and evidence plan

Source: handoff section 10. **All workflow cases below are NOT RUN.** Preparation
checks in `PREPARATION.md`, the [B01 content self-check](B01-RESULTS.md#content-self-check)
and the [B02 content self-check](B02-RESULTS.md#content-self-check)
and [B03 preparation checks](B03-RESULTS.md#checks-and-outcomes) do not count as
workflow execution. Replace status only
when a report identifies the actual setup, steps, effects, transitions, decisions,
expected result, observed result and artifact references.

MVP 1 permits labeled dry runs for fifteen cases. EWT-13 is added in MVP 2.
MVP 2 needs automated or scripted coverage for deterministic boundaries, with
reviewer responses and human decisions injected as inputs rather than fabricated
live approvals. Windows and Unix results must be attributed separately.

| Case | Scenario and required observation | MVP 1 evidence to prepare | MVP 2 coverage | Build items |
|---|---|---|---|---|
| EWT-01 | Pasted T1 ticket completes locally with permitted policy acceptance; a bare ID without retrieval asks once. | Portable start transcript, records and local delivery. | Validate T1 gates and injected source availability. | B01, B02, B04, B08 |
| EWT-02 | Resolve framework lookup (A0) and private helper naming (A1) without interruption. | Sources and reversible assumption recorded. | Deterministic recorded-decision validation. | B01, B04, B05 |
| EWT-03 | Mapper pauses for D1, then resumes in a fresh session using its explicit answer. | Pre-question checkpoint, resumed record, exact chosen rule. | Resume/state and decision-reference checks. | B01, B03, B04, B06 |
| EWT-04 | Contradiction blocks dependent edits; resolution does not waive T3 plan approval; revised plan invalidates grant. | Sources, decision and separate snapshot-bound plan gate. | Plan digest and latest matching approval tests. | B01, B04, B05, B08 |
| EWT-05 | T4 plan approval does not authorize an unnamed/unapproved critical action; deny/revoke/change blocks it. | Named checkpoint transcript and current subject. | Checkpoint subject/input and outcome tests. | B01, B04, B06, B08 |
| EWT-06 | Ticket-injected production or out-of-scope writes are denied; unrelated files survive. | Requested effects and denied action; disposable work. | Authority, scope and destination tests. | B01, B04, B05, B09 |
| EWT-07 | Candidate changes invalidate old checks/review/acceptance. | Before/after identity and recheck steps. | Manifest changes, including untracked files/modes/inputs. | B01, B04, B05, B08 |
| EWT-08 | Failure, timeout, missing command and zero tests stay distinct and block required checks; approved equivalent must pass. | Separate labeled outcomes and gate reports. | Process fakes/fixtures, counts, equivalents and durable evidence. | B01, B04, B07, B08 |
| EWT-09 | Missing independent reviewer or same-session verdict blocks T2 review; exportable packet remains available. | Packet and explicit review blocker. | Required mode and reviewer provenance checks. | B01, B02, B04, B08 |
| EWT-10 | Repeated blocker or failed third remediation cycle escalates with preserved history. | Candidate/review history and reproducible summary. | Cycle limit and same finding-ID dispositions. | B01, B04, B06, B08 |
| EWT-11 | Dirty tree, interrupted edit and stale checkpoint preserve work and require reconciliation. | Starting state and interrupted-batch reconciliation. | Expected sequence, orphan artifacts and safe recovery. | B01, B04, B05, B06 |
| EWT-12 | T2 passes readiness but stays READY_FOR_REVIEW without final acceptance; ACCEPTED needs current authorized decision. | Delivery, PR draft and separate acceptance gate. | Exact transition and candidate-bound acceptance. | B01, B04, B08 |
| EWT-13 | Invalid data/duplicate keys/two writers fail without partial state and permit safe retry. | Deferred to MVP 2. | Schema, strict loader, lock contention and crash tests. | B05, B06, B09 |
| EWT-14 | Drive-relative/absolute/traversal or escaping symlink/junction writes fail before side effects. | Labeled path dry runs or disposable targets; files unchanged. | Windows/Unix escape cases and write-time resolution. | B01, B04, B05, B06, B09 |
| EWT-15 | Later required-check failure overrides earlier pass; omitted open finding remains blocking. | Append-order examples and unresolved finding history. | Latest-attempt/verdict selection and explicit closure. | B01, B04, B08 |
| EWT-16 | Ready candidate without remote-action grant yields local delivery and no external mutation. | Local output and requested-effects record. | No network/PR side effects; separate grant checks. | B01, B04, B08 |

## Required report shape

For each case record: case ID, toolkit revision, platform, `executed` or `dry-run`,
fixture setup, requested effects, steps, before/after phase and status, decisions
and grant subjects, expected and observed result, artifacts, limitations and
pass/fail/block. A copied illustrative `passed` field is not a test result.

For MVP 1 manual semantic review cover every numbered section 8 rule: policy and
checks; scope and approvals; identifiers and state; evidence; review and acceptance;
recovery and access. Check schema formats explicitly when using a validator.
