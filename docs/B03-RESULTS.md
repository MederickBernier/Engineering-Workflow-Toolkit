# EWT-B03 results

Completed 2026-12-06 (America/Toronto). Scope: confirmed source policy, usable
repository check commands, complete synthetic fixture materials and MVP 1 schema
review. B04 scenario exercises remain pending; no live ticket is accepted here.

## Policy and authority

The operator explicitly confirmed all six roles and standard tier gates against
the concrete proposal. [POLICY-ADOPTION.md](POLICY-ADOPTION.md#owner-confirmation)
records the exact answer and provenance; Git authorship was not used as authority.
The real [policy](../.engineering/policy.json) maps toolkit roots and actual commands,
keeps T2+ independent review/human acceptance, T3/T4 human plans and named T4
checkpoint gates, and limits remediation to three cycles. No future run grant is
fabricated. Consumer repositories still need their own policy and verified roles.

Added `scripts/check_repository.py` as a source maintenance check, with a unittest
suite for malformed JSON, broken/escaping links, fence handling and heading behavior.
It reads local Git-listed text assets and never fetches URLs. It is not the MVP 2
EWT CLI, schema validator, state writer or readiness evaluator. No package dependency,
CI integration, connector, automatic reviewer or supported Unix claim was added.

## Fixture materials

The four original mapper JSON files and four schemas remain exact handoff copies.
Added [initial-state.json](../.engineering/fixtures/initial-state.json), a
[case inventory](../.engineering/fixtures/cases.md) and the complete mapper mock
bundle: ticket, context/discovery, D1, plan, patch, E1 log, neutral reviewer packet,
injected R1 response, delivery and local PR draft. Its layout maps logical run,
fixture and repo references to inspectable mock artifacts without duplicating the
original JSON records.

Every supplied outcome, actor, date and fingerprint in that story is synthetic.
The context snapshot is not an executable mapper repository. Mock E1's eight passes
are not observations from this source repository. No independent reviewer produced
mock R1, and no real final acceptance exists. Illustrative identities must fail
live readiness even though the record shapes and cross-references are consistent.

## Checks and outcomes

| Check | Observed result |
|---|---|
| `python scripts/check_repository.py` | PASS: strict JSON, local Markdown references/anchors, fences and text whitespace on Git-listed assets. External URLs, full schemas and EWT gates are outside this check. |
| `python -m unittest discover -s scripts/tests -p 'test_*.py' -v` | PASS: 12 actual tests, no failures/skips, positive count. These test the source check, not mapper behavior or EWT acceptance. |
| `git diff --check HEAD` and final staged whitespace/scope | PASS. Ignored command artifacts and bytecode caches are not staged. |
| Source-block preservation assertions | PASS: four schemas and four mapper JSON records still match the handoff blocks. |
| Source policy consistency | PASS: confirmed actor mapping, tier minimums, nonempty/configured required sets and actual paths; authority/Git/CI paths excluded from EWT edit roots. |
| Initialization review/assertions | PASS: exact required state field set, zero sequence, intake/IN_PROGRESS, empty arrays, null tier/base/plan/candidate/blocker and valid UTC timestamp/ID. |
| Fixture reference assertions | PASS: 17 mapped run/fixture/repo targets and JSON-pointer/Markdown fragments resolve; original record references are covered; no final approval in ready fixture. |
| `git apply --numstat .../candidate.diff` | PASS: mock patch syntax parses. It was not applied or behavior-tested. |
| Schema and cross-record review | Manual fallback completed in [SCHEMA-REVIEW.md](SCHEMA-REVIEW.md), including date-time formats and the six semantic groups. No full Draft 2020-12 validator was installed or run. |

These checks ran on Windows with Python 3.13.3 and Git. Records from any repeated
source-check invocation describe this implementation work, not an EWT run candidate.
No EWT-01 through EWT-16 execution/dry-run verdict is claimed in this milestone;
their setups are prepared for B04. Native skills are advertised by the host catalog,
but no ticket execution or reviewer dispatch was performed to test them.

## Next

**EWT-B04:** exercise the fifteen MVP 1 cases, distinguish actual execution from
labeled dry runs, report remaining platform/capability limits and supply the exact
first-ticket invocation. Full schema validation, record/lock/path enforcement and
automated EWT-13 coverage remain MVP 2 work.
