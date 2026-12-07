# EWT-B07 results

Completed 2026-12-07 (America/Toronto). This milestone adds bounded Windows command
execution and durable candidate/baseline observations. It builds on the B06 writer;
no original schema or mapper JSON is changed.

## Delivered behavior

```powershell
.\.venv\Scripts\python.exe .engineering/tools/ewt.py verify <run-id> <check-id> --host-permission sources/<unique-receipt>.json
```

The command requires active managed records, a complete current contract/plan,
a planned policy check and explicit retained permission for actual effects and
record writes. Candidate execution also needs current candidate/plan approval.
Permission is bound to the current state, sequence, snapshot, argv/cwd/timeout,
adapter and capture settings; it cannot be reused after a checkpoint. These JSON
sources record permission; the host/operator must authenticate and enforce it.

Execution uses direct policy argv with no shell or ticket interpolation. Windows
Job Objects contain the trusted helper and descendants; the helper waits for job
assignment before policy launch. Timeout, leftover children, interruption and
abrupt runner death terminate or close the job. Assignment failure does not launch
the command. Implicit batch/script launchers are rejected; executable argv requires
explicit policy/host review. Unix execution reports unavailable.

Capture drains bounded memory and persists sanitized JSON, without a raw output
file. Truncation, nonzero exits, known failure summaries, zero/all-skipped required
tests and insufficient summaries cannot pass. Required tests use an explicit
unittest adapter; other non-test commands use a reviewed exit-code adapter. Logs
redact known sensitive environment values, declared literals and common credential
assignments. Unknown or encoded secrets remain an operator retention concern.

Intent is retained before execution; result/log before evidence and state. Before
and after fingerprints must match, along with authoritative artifacts. Failed,
skipped, unavailable and timed-out attempts remain distinct and durable. Stale or
interrupted observations block progress even after old bytes return; recover and
reconcile explicitly without replaying commands or inferring success. Baseline is
separate. New attempts invalidate affected current assessments, and successful
commands do not automatically satisfy criteria.

See [commands and platform limits](../.engineering/tools/README.md#bounded-verification)
and [receipt/recovery formats](../.engineering/tools/RECORDS.md#verification-permission-and-observation-records).

## Verification

| Check | Observed result |
|---|---|
| Full core suite | 106 discovered tests: 105 passed, 1 host capability skip, no failures/errors; 603.587 seconds. Includes 20 B07 output/process/verification tests. |
| Final review regressions | Pre-launch receipt change prevents execution; targeted permission test passed after the added recheck. Three output-adapter/sanitizer tests passed after final count and C1-control handling changes. |
| Source checker tests | 12 actual tests passed, no skips/failures. |
| Repository asset/whitespace checks | 81 text assets passed strict JSON, local Markdown reference/anchor and whitespace checks; staged scope and whitespace reviewed before commit. |
| CLI smoke in a disposable repo | Missing permission returned 1 without launch; authorized real command returned 0 and appended one check; stale receipt returned 1; invalid check ID returned 2; validate returned 0. No traceback or duplicate attempt. |
| Preservation | Original handoff, four schemas and original mapper JSON unchanged. No new runtime dependency, global install, production or remote action by the verifier. |

Real Windows tests cover timeout and natural-parent-exit descendant cleanup,
controlled interruption, abrupt runner death and denial of job assignment before
policy launch. Verification covers a real unittest run, repeated attempts, baseline
separation, nonzero failure, zero tests, failure summary with exit zero, missing
runner, deliberate skip, timeout, literal shell metacharacters, bounded/redacted
logs, stale candidates, interrupted intent and interrupted evidence/state commit.
Permission and adoption sources are explicitly injected disposable inputs, not
human authorizations for a live ticket. Some adapter failure-summary tests use
synthetic output from actual small processes to exercise interpretation boundaries.

The existing real Windows symlink-creation test was skipped with WinError 1314;
simulated reparse rejection passes. This does not establish real junction/symlink
escape coverage. Source policy retains all required checks and outcome gates;
its core-suite timeout increased from 300 to 900 seconds for the expanded real
process/disposable-repository suite, whose observed runtime exceeds 600 seconds.

## Limits and next work

Tests use disposable repositories and injected permission/owner sources. Real
processes and actual unittest execution exercise deterministic behavior; they are
not live ticket approvals, independent reviews or a complete EWT workflow pilot.
The CLI cannot authenticate an actor or sandbox arbitrary filesystem/network
effects. Argv is retained exactly and must not contain secrets. Redaction is not a
universal secret detector. Observation reconciliation is documented and manual;
there is no automatic interrupted-attempt sealing command.

Windows/Python 3.13.3 is the exercised execution platform. Unix process cleanup,
real symlink/junction escape behavior and power-loss durability remain unverified.
MVP 2 is not complete: **EWT-B08** adds explicit readiness/local delivery, and
**EWT-B09** completes deterministic case/platform coverage.
