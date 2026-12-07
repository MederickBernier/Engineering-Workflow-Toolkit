# EWT-B06 results

Completed 2026-12-06 (America/Toronto). This milestone adds guarded checkpoint
writing and explicit stale-writer recovery to the B05 validator/identity core.

## Delivered behavior

The [local CLI](../.engineering/tools/README.md) now supports:

```powershell
.\.venv\Scripts\python.exe .engineering/tools/ewt.py checkpoint <run-id> --expect-sequence <n> state.next.json
.\.venv\Scripts\python.exe .engineering/tools/ewt.py recover-lock <run-id> --expect-sequence <n> --expect-lock-digest sha256:<hex> sources/recovery.json
```

Checkpoint keeps a per-run kernel lock while validating current artifacts, subject
identities, expected sequence and transitions. It rechecks authoritative inputs
immediately before state replacement, retains journal envelopes first, then
atomically replaces state.json with sequence incremented once. The separate
proposal retains its old sequence/time fields and remains untouched.

Forward phases cannot skip approval, verification or review gates. Final acceptance
requires a ready predecessor and unchanged plan/candidate with a valid final grant.
Waiting decisions need explicit answers. Cancellation and risk downgrades require
source-bound owner control records; no answer or approval is inferred. Prior
checks/reviews/approvals, resolved decisions and immutable referenced sources/logs
are preserved. Blocking review returns count remediation once and obey the limit.

T4 implementation records an approved named pre-batch receipt with current inputs.
The closing checkpoint records intended output changes without rewriting that
subject. Verification requires all declared receipts and still-approved latest
grants. Receipts bind recorded gates; they do not prove actual host action ordering.

Recovery acquires the same kernel lock, checks current sequence and marker digest,
retains an audit copy and explicit scope-owner decision, then clears only the
unclean marker. It cannot clear a live writer. A crash before state replacement
leaves the previous checkpoint; one after replacement has already committed and
cannot replay its old expected sequence. Orphan entries/temporaries and unrelated
files remain available for reconciliation.

Nonzero manual runs need reviewed adoption of the exact valid current artifact
bundle. This anchors future managed writes without asserting prior guarded work.
Once managed, direct state edits and uncommitted artifact drift are reported by
validate. See [record/control formats](../.engineering/tools/RECORDS.md).

## Verification

| Check | Observed result |
|---|---|
| Core suite | 86 discovered tests: 85 passed, 1 host capability skip, no failures/errors; 240.408 seconds, within the configured 300-second bound. Includes 24 writer/recovery tests. |
| Final guard regressions | Risk-tier clearing and indirect review-return bypasses were fixed during review; the two affected tests were rerun after the fixes and passed. |
| Source checker tests | 12 actual tests passed, no skips/failures. |
| Repository checks | Strict JSON, local Markdown links/anchors and whitespace passed; staged scope/whitespace inspected before commit. |
| CLI smoke in a disposable repository | Checkpoint returned 0 and committed sequence 1; stale replay returned 1; traversal proposal returned 2; validate returned 0. No tracebacks or extra sequence increment. |
| Preservation | Original handoff, four schemas and original mapper JSON remain unchanged. |

Writer tests cover invalid JSON/schema/paths, sequence/time ownership, phase skips,
base identity, waiting answers, cancellation, tier downgrade, actor roles, adoption,
append histories, retained logs, ready-to-accepted transitions, authoritative input
races, failed replacement, controlled interruption, orphan reconciliation, journal
edits, plan/check/review gates, remediation counting/limit and T4 batch receipts.
Real child processes test contention and abrupt exits before/after replacement;
recovery is denied for an active writer or mismatched marker digest. All human,
review and check-result records in these tests are explicitly injected.

The capability skip is the existing real Windows symlink-creation test, denied
with WinError 1314. Simulated reparse rejection passes; this does not establish
real junction/symlink escape coverage or Unix support.

## Limits and next work

Tests use disposable Git repositories and injected decisions/reviews/check results.
Actual subprocess contention and abrupt exits execute on Windows/Python 3.13.3;
Unix and power-loss durability are not verified. The journal is a consistency
chain, not an authenticated or tamper-proof authority store. Host permissions,
source authenticity, secrets/retention and arbitrary direct filesystem writes
remain outside the CLI's enforcement boundary.

No verify or ready command, automatic review, remote action or complete pilot
ticket is delivered by B06. The original handoff/schemas/mapper JSON are preserved;
B04's manual dry runs keep their historical status.

Next: **EWT-B07**, bounded verification and durable evidence capture.
