# Working in the EWT source repository

- Read `EWT-Implementation-Handoff.md`, `docs/BUILD-PLAN.md` and
  `docs/DECISIONS.md` before implementation. Keep work aligned with the current
  milestone; the current next item is EWT-B01, MVP 1 workflow authoring.
- This repository builds the toolkit. A consuming repository's ticket policy must
  be configured separately. The mapper policy and records are synthetic fixtures;
  do not use them to authorize source edits, commands or remote actions.
- Keep the original handoff intact as the baseline. Record interpretations and
  proposed contract changes explicitly; do not silently change its schemas.
- Maintain one authoritative lifecycle in `.engineering/RUNBOOK.md` when it is
  implemented. Skills should point to its relevant sections. Before creating skills,
  read the available skill-creator instructions.
- Preserve unrelated and pre-existing work. Keep live run records and sanitized
  logs in ignored `/.engineering/runs/`; never commit actual tickets or secrets.
- Distinguish actual executions from simulations. A schema-valid fixture does not
  establish readiness, reviewer independence, authority or a passing live check.
- Run the checks relevant to the changed boundary. Record unavailable checks and
  blockers honestly. Never weaken a gate to make an example pass.
- Use focused commits and push coherent verified milestones under the operator's
  authorization for this repository. Recheck the staged diff before committing;
  never force-push. New branches should use `codex/`.
- Do not dispatch subagents or external messages by default. Independent review
  can use a human or a separately authorized fresh session.
