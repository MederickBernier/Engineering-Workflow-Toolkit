# EWT-B05 results

Completed 2026-12-06 (America/Toronto). MVP 2 entered scope on the operator's
next-stage request. This milestone implements the read-only validator and identity
core; it does not implement checkpoint, verify or ready commands.

## Delivered behavior

The [local launcher](../.engineering/tools/README.md) now supports:

```powershell
.\.venv\Scripts\python.exe .engineering/tools/ewt.py validate <run-id>
```

It validates the original four Draft 2020-12 schemas with explicit UTC date-time
checking, rejects duplicate keys/unknown fields or versions, resolves safe local
references, checks phase/status/ID consistency and configured roles, and checks
current declared plan/candidate subjects. Initialization can omit contract/evidence;
a valid waiting run does not become ready merely because validate returns 0.
Invalid records or operational input return 2 with actionable diagnostics.

Ready/accepted records must support their claims with current required evidence,
criteria, plan/final grants as applicable, required-mode review and no carried
blocking findings. Latest attempts/verdicts/denials/revocations govern. The command
does not set those statuses, authenticate sources or prove past action ordering.

The identity modules bind raw file bytes, modes, base, selected/untracked paths,
declared verification inputs and starting provenance. They preserve unchanged
unrelated starting work and reject unexplained drift, partial-stage ambiguity,
mutable run product scope and unsupported symlink/reparse/submodule inputs.
Plan hashing binds LF plan text, contract, instructions, policy and check definitions.

[Machine conventions](../.engineering/tools/RECORDS.md) define auxiliary context,
snapshot shapes and retained JSON approval/review/decision provenance, resolving
the manual subject/details ambiguity without modifying the four record schemas.
Original host decisions/observations still require trusted operator provenance.

## Dependencies and source checks

Installed jsonschema 4.26.0 and rfc3339-validator 0.1.4 in ignored `.venv`, with
resolved versions pinned in requirements.lock. No global packages were installed.
Explicit format checking follows the [upstream validator documentation](https://python-jsonschema.readthedocs.io/en/stable/validate/).
Runtime/platform exercised here: Windows and Python 3.13.3. Unix examples are
documented but have not been verified.

Source policy adds the tools root and mandatory core-tests check (300-second
timeout), alongside the three existing checks. This is source implementation
configuration under the operator's request, not a grant to future run subjects.

## Verification

| Check | Observed result |
|---|---|
| Core suite, `.venv` Python + tools/run_tests.py | 62 discovered tests: 61 passed, 1 capability skip, no failures/errors. Tests use disposable Git repos and explicitly injected decisions/reviews. |
| Source checker suite | 12 actual tests passed, no skips/failures. |
| Repository asset check | Passed strict JSON, Markdown reference/anchor and whitespace checks on current source assets. |
| Dependency health | `pip check` reports no broken requirements in the isolated environment. |
| CLI smoke | An initialized ignored smoke run with absent contract/evidence validates at exit 0 with unchanged run bytes; invalid run ID returns 2 without traceback. System Python without dependencies gives an actionable exit 2. |
| Original schema fixtures | All four original mapper records and sequence-zero initialization pass actual Draft 2020-12/UTC format validation; fixture references/illustrative identities are not promoted to live evidence. |
| Preservation/staging | Original handoff, four schemas and four mapper JSON files remain unchanged; local env/smoke/bytecode data remain ignored; staged scope and whitespace inspected before commit. |

Coverage includes malformed/duplicate/non-finite JSON, date-time formats, safe path
components and JSON pointers, phase prefixes/blockers, IDs and actor roles,
equivalent checks, named checkpoint input identity, denied/revoked grants, later
failed checks/reviews, baseline exclusion, carried findings, canonical Unicode/
array ordering, additions/deletions/modes, dirty ownership and instruction/policy
drift. Current source policy checks do not fetch URLs or contact production.

The skipped test attempted real Windows symlink creation, which the host denied
with WinError 1314. A separate simulated reparse-metadata rejection test passed;
this is not a real junction/symlink escape test. No supported-platform claim is
inferred from that skip. Tests of declared independence use injected provenance,
not actual human reviewers or fresh host sessions.

## Limits and next work

- No run records are written by validate. There is no atomic checkpoint lock,
  expected-sequence update, stale-lock recovery or append-history enforcement yet.
- Validation cannot prove that a command actually ran, that a context is independent
  or that a human source is authentic. Host/operator evidence remains necessary;
  later command capture and readiness operations consume the same record rules.
- Relevant ignored/environment inputs must be declared. The tool cannot infer all
  command dependencies or determine what is secret; host permissions remain in force.
- B04's fifteen dry-run statuses remain historical manual results. B05 unit tests
  do not upgrade complete EWT scenarios or finish concurrency/retry in EWT-13.

Next: **EWT-B06**, guarded checkpoint writing and recovery using these primitives.
