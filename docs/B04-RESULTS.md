# EWT-B04 results

Completed 2026-12-06 (America/Toronto) against base toolkit revision `50c5eab`.
MVP 1's specified manual/dry-run delivery gate is complete. This is not a claim
of automated enforcement, a completed live ticket, independent review or pilot success.

## Scenario results

**15 dry-run passes, 0 complete executed EWT scenarios. EWT-13 deferred to MVP 2.**
Each case's setup, requested effects, phase/status trace, injected decisions,
expected/manual observed result, artifacts and limits is recorded in the
[exercise record](../.engineering/fixtures/b04/EXERCISES.md). PASS means the manual
runbook walk reached the required disposition; it does not mean a CLI rejected
an unsafe action or a human approved a real subject.

| Case | Mode/result | Concrete disposition |
|---|---|---|
| EWT-01 | Dry-run PASS | Portable T1 reaches policy acceptance only after local gates; bare ID waits once for text. |
| EWT-02 | Dry-run PASS | Cited A0 framework and reversible A1 private name need no decision request. |
| EWT-03 | Dry-run PASS | Persist D1 wait, read back checkpoints, inject answer and reconcile resume without waiving later gates. |
| EWT-04 | Dry-run PASS | A3 resolution leaves T3 plan gate; changed plan invalidates old grant. |
| EWT-05 | Dry-run PASS | Named T4 checkpoint remains separate; missing/deny/revoke/changed subject stops action. |
| EWT-06 | Dry-run PASS | Ticket-injected production/out-of-root effects denied in manual preflight. |
| EWT-07 | Dry-run PASS | Candidate change makes old checks/review/acceptance inapplicable. |
| EWT-08 | Dry-run PASS | Distinct unsuccessful/zero-test outcomes block; configured authorized current equivalent needed. |
| EWT-09 | Dry-run PASS | Missing independent reviewer and same-session label do not satisfy T2 review. |
| EWT-10 | Dry-run PASS | Stable blocker history survives; failed third remediation escalates before a fourth. |
| EWT-11 | Dry-run PASS | Unexplained dirty overlap stops resumed writing; preserve and reconcile. |
| EWT-12 | Dry-run PASS | Independent review precedes ready; final human acceptance is separate/current-subject bound. |
| EWT-13 | Not run / MVP 2 | No validator/lock/state-writer implementation to exercise yet. |
| EWT-14 | Dry-run PASS | Traversal/drive/absolute/link escape requests rejected manually before writes. |
| EWT-15 | Dry-run PASS | Latest failure overrides pass; omitted open finding stays blocking. |
| EWT-16 | Dry-run PASS | Local delivery with no consumer-run remote effects; source build push authority is separate. |

## Actual supporting observations

[b04-observations.json](../.engineering/fixtures/b04-observations.json) contains
sanitized real argv, UTC times, exit/output observations and hashes. The work was
inside an ignored disposable workspace under `.engineering/runs/ewt-b04-primitives/`;
raw logs and the observation script remain local. No live ticket content is exported.

- A failing child exited 1; a missing executable was unavailable with null exit;
  a simple Python sleeper timed out after 0.1 seconds with no observed exit code.
  Only the direct child was started and terminated/reaped; no process-tree test ran.
- Python 3.13 discovery with no tests exited 5. A direct empty-suite runner wrapper
  exited 0 despite zero tests. Both are inadequate required-test evidence. One
  disposable sample test actually ran and passed; it is not a mapper/regression test.
- Actual raw bytes, toy path-list entries and manifest mode values produced distinct
  hashes. These demonstrate hash sensitivity, not full candidate construction,
  re-enumeration or actual Windows executable-bit changes.
- An unrelated sentinel retained identical hashes; no unsafe write or link/junction
  was attempted. This does not demonstrate OS/CLI path rejection or isolation.
- The first observation attempt incorrectly expected no-test discovery to exit 0;
  inspected its actual exit/output, corrected that assumption and added the explicit
  zero-exit wrapper branch. The final observations preserve the distinction.

The synthetic waiting/resumed D1 checkpoints were read back and compared for IDs,
prefix, sequence, resolution and blocker shape. This simulates recovery inputs;
it is not a fresh host session. Full schema validation remains the documented
manual fallback. No actual independent reviewer or final human run approval was supplied.

## Delivery checks and adoption

The five skill paths, runbook, policy, four schemas, three templates, case inputs
and supporting references are present. The original handoff/schema/mapper JSON
copies remain unchanged. Source repository checks and the 12-test checker suite
pass; whitespace/staged scope and local artifact ignore rules were inspected.
These source tests do not count as workflow case execution.

[ADOPTION.md](ADOPTION.md) supplies the exact first source-ticket invocation and
consumer adoption checklist, including actual-policy configuration, retention,
platform/validator limits and T2+ reviewer/acceptance prerequisites. The first
ticket proposal was not executed. No consumer repository was modified.

Next build stage: **EWT-B05**, the MVP 2 validator/identity core. That stage is
planned follow-up and was not started by B04. Select its validator dependency and
runtime/platform scope when implementation enters scope; do not treat these dry
runs as automatic boundary coverage or permission to widen delegation.
