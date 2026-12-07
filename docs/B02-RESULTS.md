# EWT-B02 results

Completed 2026-12-06. Scope: five repository-local skills, portable start/resume
walkthroughs, retention/reviewer guidance and current milestone navigation.

## Delivered

- [execute-ticket](../.agents/skills/execute-ticket/SKILL.md): start/resume routing,
  sole ownership of phase transitions and local delivery.
- [ticket-intake](../.agents/skills/ticket-intake/SKILL.md): intent, criteria, risk,
  decisions and missing facts.
- [codebase-discovery](../.agents/skills/codebase-discovery/SKILL.md): behavior,
  consumers, starting work and authorized baseline observations.
- [verify-change](../.agents/skills/verify-change/SKILL.md): actual check outcomes
  and candidate-bound evidence with explicit limits.
- [adversarial-review](../.agents/skills/adversarial-review/SKILL.md): read-only
  run or standalone review, verdict and stable finding dispositions.

Each skill has name/description frontmatter, invocation, inputs, outputs, stop
conditions and relevant runbook/template links. They do not copy the full lifecycle
or require connectors, subagents, hooks or background execution. Optional UI metadata
and runtime scripts were unnecessary. No personal/global skill directory was changed.

The [operator guide](../.engineering/README.md) now includes pasted-ticket start,
fresh-session resume with a decision ID, bare-ID behavior, record locations,
retention/export restrictions, human packet handoff and separate final acceptance.
Both walkthroughs are illustrations of the mapper story, not executed scenarios.

## Executed checks

Checks ran on Windows with Python 3.13.3 and Git. The skill-creator instructions
were read before authoring. The host required approved writes for the protected
repository-local skill directory; the files were installed at the specified paths.

| Check | Observed result |
|---|---|
| Skill structure | PASS: all five expected folders; exact matching lowercase names, nonempty descriptions within size limits, invocation/inputs/outputs/stops and runbook references. |
| Frontmatter syntax | PASS: every field is a JSON-quoted scalar in a two-key YAML mapping; standard-library checks validate this restricted YAML-compatible form, required keys and uniqueness. This is not a general YAML parser. |
| Bundled quick_validate.py | UNAVAILABLE: attempted on all five skills; each stops on missing PyYAML (`No module named 'yaml'`). The validator itself did not run its checks. No dependency was installed or validator stub substituted. |
| Local Markdown navigation | PASS: local file/directory targets, heading anchors and balanced code fences checked, including all skill links into the runbook/templates. |
| Scope preservation | PASS: original handoff, four schemas and four synthetic mapper records remain unchanged; no active policy, CLI, CI or runtime dependency added. |
| Local artifacts and Git diff | PASS: staging/check artifacts remain under ignored runs; whitespace and staged scope checked before commit. |

## Content self-check

The following are manual routing/content checks, not agent forward-tests or
workflow fixture runs. All sixteen acceptance cases remain NOT RUN.

| Situation | Documented behavior and location |
|---|---|
| Native skills unavailable | Operator guide supplies plain-text entry/phase instructions using the same runbook; discovery is never treated as a grant. |
| Bare ticket ID, no authorized source | Execute/intake and start walkthrough request text/file once; no implicit connector or network use. |
| Missing active policy | Execute/intake/discovery and guide restrict EWT to permitted discovery and blocker checkpointing; no example policy activation. |
| Resume after D1 answer | Execute and resume walkthrough reconcile ownership, current tree and durable subjects; reuse valid discovery and record actual answer provenance without waiving other gates. |
| Changed candidate, latest failing or zero-test check | Verify skill routes to runbook evidence rules; old or inadequate observations cannot satisfy current readiness. |
| Standalone or same-session review | Review skill keeps candidate/state read-only and returns findings; standalone needs no run. Same-session invocation remains self-check. |
| Human review versus acceptance | Packet handoff is manual or separately authorized; actual independent verdict precedes readiness; current-candidate human final acceptance is a separate decision. |
| Remote action or retention restriction | Guide identifies local files, approved references/operator-held fallback and scoped sanitized sharing; examples do not grant external mutations. |

## Limits and next work

Native host discovery/invocation was not exercised. A fresh agent or independent
reviewer was not dispatched, and no live ticket was run. The structure checks do
not establish skill behavior under execution or replace the missing bundled
validator. No Unix platform verification or full JSON Schema validation was added.

Next: **EWT-B03**, configure real policy and complete fixture materials. Resolve
the applicable approver/check inputs in [DECISIONS.md](DECISIONS.md) before policy
activation. EWT-B04 will exercise the fifteen MVP 1 cases.
