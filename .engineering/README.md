# EWT workflow assets

The [portable runbook](RUNBOOK.md) and three templates are implemented. Policy,
skills and fixture exercises remain; the workflow is not ready for live tickets.
The next item is [EWT-B02](../docs/BUILD-PLAN.md#ewt-b02--add-the-five-skill-entry-points-and-operator-walkthroughs).

| Path | Current content |
|---|---|
| `RUNBOOK.md` | Authoritative lifecycle, authority, fingerprints, phase gates, resume and delivery. |
| `templates/` | Escalation, neutral review packet and local delivery/PR draft templates. |
| `schemas/` | Four exact JSON blocks extracted from handoff section 8; Draft 2020-12, version 0.1.0. |
| `fixtures/` | Four exact synthetic mapper JSON blocks from section 9, with fixture cautions. |
| `runs/` | Reserved ignored path for future local run records; no live run has been created. |

MVP 1 will add `policy.json`, fixture exercises and five
skills under `.agents/skills/`. MVP 2 will add `tools/`. Those paths are deliberately
not represented by empty or permissive placeholders. The source repository and
each adopting repository need their own valid policy and real check commands.

The schemas describe structure. Additional authority, transition, path, candidate,
evidence and review rules are mandatory; see handoff section 8 and the
[acceptance matrix](../docs/ACCEPTANCE-MATRIX.md). Parsing these files successfully
does not validate their JSON Schema semantics or authorize their sample actions.

Portable interface examples are in [runbook section 1](RUNBOOK.md#1-entry-and-authority).
Complete operator walkthroughs follow in EWT-B02. Actual commands exercised and
coverage limits are recorded in [B01 results](../docs/B01-RESULTS.md).
