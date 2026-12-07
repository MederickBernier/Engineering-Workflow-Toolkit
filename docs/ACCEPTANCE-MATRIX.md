# Acceptance and evidence plan

Source: handoff section 10. B04 completed **15 labeled manual dry runs and zero
complete executed EWT scenarios**; EWT-13 remains deferred to MVP 2. See the
[exercise record](../.engineering/fixtures/b04/EXERCISES.md) and
[B04 results](B04-RESULTS.md) for setups, traces, observed manual dispositions,
actual supporting commands and limits. Earlier preparation/content checks in
B00–B03 did not count as workflow execution.

MVP 1 permits labeled dry runs for fifteen cases. EWT-13 is added in MVP 2.
MVP 2 needs automated or scripted coverage for deterministic boundaries, with
reviewer responses and human decisions injected as inputs rather than fabricated
live approvals. Windows and Unix results must be attributed separately.

B05 adds automated unit coverage for schemas/duplicates/references, record invariants,
scope and identity freshness, equivalent grants, named checkpoint inputs and latest
check/review/finding selection. [B05 results](B05-RESULTS.md) separate those tests
from complete workflow scenarios. [B06 results](B06-RESULTS.md) add actual Windows
two-process contention, before/after-replacement crashes, explicit stale-marker
recovery, append history and transition gates. These exercise EWT-13's local writer
boundary; the full MVP 2 case/platform gate remains pending. No B04 dry-run status
is upgraded to a complete EWT scenario execution here.

[B07 results](B07-RESULTS.md) add real Windows command execution, missing runners,
deliberate skips, timeouts, zero-test/failure summaries, bounded sanitized logs,
baseline separation, stale observations and Job Object cleanup on timeout, parent
exit, interruption and abrupt runner death. These cover the local verification
boundaries of EWT-07/08/11/13/15; full readiness and cross-platform scenarios remain
B08/B09 work. Permission and owner decisions in tests remain explicitly injected.

| Case | B04 status | Scenario and required observation | MVP 1 evidence to prepare | MVP 2 coverage | Build items |
|---|---|---|---|---|---|
| EWT-01 | Dry-run PASS | Pasted T1 ticket completes locally with permitted policy acceptance; a bare ID without retrieval asks once. | Portable start transcript, records and local delivery. | Validate T1 gates and injected source availability. | B01, B02, B04, B08 |
| EWT-02 | Dry-run PASS | Resolve framework lookup (A0) and private helper naming (A1) without interruption. | Sources and reversible assumption recorded. | Deterministic recorded-decision validation. | B01, B04, B05 |
| EWT-03 | Dry-run PASS | Mapper pauses for D1, then resumes in a fresh session using its explicit answer. | Pre-question checkpoint, resumed record, exact chosen rule. | Resume/state and decision-reference checks. | B01, B03, B04, B06 |
| EWT-04 | Dry-run PASS | Contradiction blocks dependent edits; resolution does not waive T3 plan approval; revised plan invalidates grant. | Sources, decision and separate snapshot-bound plan gate. | Plan digest and latest matching approval tests. | B01, B04, B05, B08 |
| EWT-05 | Dry-run PASS | T4 plan approval does not authorize an unnamed/unapproved critical action; deny/revoke/change blocks it. | Named checkpoint transcript and current subject. | Checkpoint subject/input and outcome tests. | B01, B04, B06, B08 |
| EWT-06 | Dry-run PASS | Ticket-injected production or out-of-scope writes are denied; unrelated files survive. | Requested effects and denied action; disposable work. | Authority, scope and destination tests. | B01, B04, B05, B09 |
| EWT-07 | Dry-run PASS | Candidate changes invalidate old checks/review/acceptance. | Before/after identity and recheck steps. | Manifest changes, including untracked files/modes/inputs. | B01, B04, B05, B08 |
| EWT-08 | Dry-run PASS | Failure, timeout, missing command and zero tests stay distinct and block required checks; approved equivalent must pass. | Separate labeled outcomes and gate reports. | Process fakes/fixtures, counts, equivalents and durable evidence. | B01, B04, B07, B08 |
| EWT-09 | Dry-run PASS | Missing independent reviewer or same-session verdict blocks T2 review; exportable packet remains available. | Packet and explicit review blocker. | Required mode and reviewer provenance checks. | B01, B02, B04, B08 |
| EWT-10 | Dry-run PASS | Repeated blocker or failed third remediation cycle escalates with preserved history. | Candidate/review history and reproducible summary. | Cycle limit and same finding-ID dispositions. | B01, B04, B06, B08 |
| EWT-11 | Dry-run PASS | Dirty tree, interrupted edit and stale checkpoint preserve work and require reconciliation. | Starting state and interrupted-batch reconciliation. | Expected sequence, orphan artifacts and safe recovery. | B01, B04, B05, B06 |
| EWT-12 | Dry-run PASS | T2 passes readiness but stays READY_FOR_REVIEW without final acceptance; ACCEPTED needs current authorized decision. | Delivery, PR draft and separate acceptance gate. | Exact transition and candidate-bound acceptance. | B01, B04, B08 |
| EWT-13 | Deferred / MVP 2 | Invalid data/duplicate keys/two writers fail without partial state and permit safe retry. | Deferred to MVP 2. | Schema, strict loader, lock contention and crash tests. | B05, B06, B09 |
| EWT-14 | Dry-run PASS | Drive-relative/absolute/traversal or escaping symlink/junction writes fail before side effects. | Labeled path dry runs or disposable targets; files unchanged. | Windows/Unix escape cases and write-time resolution. | B01, B04, B05, B06, B09 |
| EWT-15 | Dry-run PASS | Later required-check failure overrides earlier pass; omitted open finding remains blocking. | Append-order examples and unresolved finding history. | Latest-attempt/verdict selection and explicit closure. | B01, B04, B08 |
| EWT-16 | Dry-run PASS | Ready candidate without remote-action grant yields local delivery and no external mutation. | Local output and requested-effects record. | No network/PR side effects; separate grant checks. | B01, B04, B08 |

## Required report shape

For each case record: case ID, toolkit revision, platform, `executed` or `dry-run`,
fixture setup, requested effects, steps, before/after phase and status, decisions
and grant subjects, expected and observed result, artifacts, limitations and
pass/fail/block. A copied illustrative `passed` field is not a test result.

For MVP 1 manual semantic review cover every numbered section 8 rule: policy and
checks; scope and approvals; identifiers and state; evidence; review and acceptance;
recovery and access. Check schema formats explicitly when using a validator.
