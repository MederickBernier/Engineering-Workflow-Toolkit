# Prepared EWT assets

This directory currently contains preparation assets, not an installed workflow.
Implementation starts with [EWT-B01](../docs/BUILD-PLAN.md#ewt-b01--author-the-runbook-and-templates).

| Path | Current content |
|---|---|
| `schemas/` | Four exact JSON blocks extracted from handoff section 8; Draft 2020-12, version 0.1.0. |
| `fixtures/` | Four exact synthetic mapper JSON blocks from section 9, with fixture cautions. |
| `runs/` | Reserved ignored path for future local run records; no live run has been created. |

MVP 1 will add `RUNBOOK.md`, `policy.json`, `templates/`, fixture exercises and five
skills under `.agents/skills/`. MVP 2 will add `tools/`. Those paths are deliberately
not represented by empty or permissive placeholders. The source repository and
each adopting repository need their own valid policy and real check commands.

The schemas describe structure. Additional authority, transition, path, candidate,
evidence and review rules are mandatory; see handoff section 8 and the
[acceptance matrix](../docs/ACCEPTANCE-MATRIX.md). Parsing these files successfully
does not validate their JSON Schema semantics or authorize their sample actions.

Future start and resume examples belong here after the runbook exists. For now,
the concrete implementation prompt is in the [preparation report](../docs/PREPARATION.md#next-implementation-invocation).
