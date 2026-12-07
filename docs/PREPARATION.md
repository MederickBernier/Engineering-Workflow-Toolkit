# Preparation report

Prepared 2026-12-06. Scope: build planning and preparation from the supplied local
handoff. MVP 1 workflow and MVP 2 CLI implementation have not started.

## Repository inspection

- Working directory: `F:\AI Tooling\EWT`.
- Initial files: only `EWT-Implementation-Handoff.md`, untracked in an unborn repo.
- No applicable `AGENTS.md` was found at the workspace or its filesystem ancestors.
- No existing runtime, application code, test suite, CI or review tooling was found.
- Initial branch: `master`; preserve it for bootstrap.
- Origin: `https://github.com/MederickBernier/Engineering-Workflow-Toolkit.git`.
- Authorized remote inspection returned no refs. A restricted-shell attempt first
  failed on DNS/network setup; the approved retry succeeded.
- Python 3.13.3 and Git are available. `py` reports no installed Python. Use `python`
  on this machine. No `jsonschema` package is installed; no dependency was installed.

The handoff was committed unchanged as `f1125fa` before preparation changes.
Git author configuration was already present and was preserved.

## Prepared artifacts

- Root README, contributor/agent guidance, ignore rules and text line-ending rules.
- Ordered build plan EWT-B00 through EWT-B10, with scope, dependencies, output,
  milestone gates, verification and commit/push conventions.
- Decisions, deferred owner inputs and contract questions needing design work.
- All sixteen acceptance cases mapped to intended evidence and build items.
- Four exact schema blocks and four exact mapper fixture blocks from the handoff.
- Asset and fixture guidance explaining what is synthetic and what is incomplete.

No active policy, runbook, installed skill, CLI, CI integration or live run is
claimed. Approval/evidence fields in fixtures are examples only. The preparation
request authorizes this repository's commits and sensible pushes, not arbitrary
external actions by future ticket runners.

## Checks and limits

Checks ran on Windows using inline Python standard-library assertions and Git.

| Check | Observed result |
|---|---|
| Exact extraction and strict JSON parsing | PASS: all 8 files match their source blocks; no duplicate keys. |
| Schema identifiers and internal references | PASS: all 4 identify Draft 2020-12 and their internal pointers resolve. |
| Preparation-level fixture consistency | PASS: top-level required/known fields, versions, ticket/run IDs, configured check references, candidate references and check time ordering agree. Synthetic data only. |
| Local Markdown files and anchors | PASS: 10 local links resolve. |
| Plan and acceptance coverage | PASS: B00 through B10 and all 16 acceptance rows are present; workflow cases remain NOT RUN. |
| Ignore rules | PASS: run records, virtual environment and local env files are ignored; fixture and schema paths are trackable. |
| Original handoff preservation | PASS: working-file bytes equal baseline commit `f1125fa`. |
| Staged scope and whitespace | PASS: inspected the 18 preparation paths; `git diff --cached --check` returned 0. |

Full Draft 2020-12 validation with explicit format checking is not executed:
there is no installed validator. Structural/semantic workflow exercise remains
EWT-B03/B04 work. No EWT-01 through EWT-16 workflow case has run. No Unix platform
verification, independent review or live ticket execution is claimed.

## Next implementation invocation

> Read AGENTS.md, EWT-Implementation-Handoff.md, docs/BUILD-PLAN.md and
> docs/DECISIONS.md. Implement EWT-B01: the portable runbook and three templates.
> Keep the lifecycle and gates faithful to handoff sections 1 and 3 through 8.
> Check it against docs/ACCEPTANCE-MATRIX.md, document any unresolved contract
> question, run the applicable checks and commit a focused result. Commits and
> sensible pushes for this repository are authorized. MVP 2 remains future work.

The first live-ticket invocation will be supplied at EWT-B04 after the workflow
exists and the adopting repository's policy is configured. Do not attempt to run
the mapper example as a real ticket in this source repository.
