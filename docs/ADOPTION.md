# Adopt the MVP 1 workflow

MVP 1 is the portable runbook/skills/files workflow, with manual gates and
fingerprint/recovery checks. Fifteen labeled dry runs have been completed;
[B04 results](B04-RESULTS.md) describe exactly what was and was not executed.
B05 now supplies a read-only validate CLI. There is no guarded state writer,
automated lock or explicit readiness operation yet; see [local setup](../.engineering/tools/README.md).

## Source repository first ticket

The source policy is configured with the confirmed repository-operator roles and
four configured check commands (including the B05 core suite). Prepare the isolated
environment before a source ticket. The following exact plain-text invocation is a
small first T1 ticket proposal, **not a ticket executed by B04**:

> Read .engineering/RUNBOOK.md and the applicable repository instructions.
> Execute the supplied ticket in this repository. Ticket ID: EWT-PILOT-001.
> Ticket text: Remove trailing whitespace from README.md only, preserving every
> other byte and its final newline. If it is already clean, record a verified no-op.
> Use .engineering/policy.json and all configured checks. Preserve unrelated
> work. Prepare local delivery and a PR draft; this run has no remote-action grant.

Native equivalent, if available: `$execute-ticket EWT-PILOT-001` with the same
ticket text and bounds. The bare ID alone is not a ticket source. Read-only diff/
content inspection should substantiate the criterion and preservation invariant;
do not manufacture a change just to create a patch. T1 policy acceptance applies
only after current checks, self-review, scope and delivery predicates pass.

Resume with the actual emitted run ID, not the ticket ID:

> Read .engineering/RUNBOOK.md and resume run {{actual-run-id}}.

Supply any requested decision ID, explicit answer and actual approver/source.
If later discovery changes risk or scope, use the resulting gates rather than
assuming the first-ticket proposal settles them.

## Adopt in another repository

1. Inspect the target's existing instructions, dirty work, supported platforms,
   build/test/review practices, retention rules and actual owner authority.
   Preserve existing instructions and tools. Setup is an operator-authorized
   configuration change; a ticket cannot grant itself authority to alter policy.
2. Copy the five `.agents/skills/<name>/SKILL.md` directories together with
   `.engineering/RUNBOOK.md`, `README.md`, `schemas/`, `templates/` and synthetic
   `fixtures/`, retaining the specified layout so relative links work. The runbook's
   source-specification links require the handoff at the target root too. Supply
   its referenced documentation or revise source-build/report links to real local
   references; do not leave this source repo's historical results masquerading as
   target-repository results. Check local links after adapting the package.
3. Configure `.engineering/policy.json` from the target's actual edit roots,
   commands, approver mapping and allowed tier gates. Neither the source policy's
   checks nor the mapper policy's synthetic actors/paths apply automatically.
   Required check sets must be nonempty and criterion-appropriate. Configure
   command effects/timeouts/test-result interpretation, and named checkpoints
   for T4 contracts. Missing owner/checks remain blocking gaps.
4. Merge the brief routing guidance into applicable root/nested instructions:
   read the runbook and actual policy before ticket edits, preserve existing work,
   record decisions/checks locally, and require specific grants for external actions.
   Add `/.engineering/runs/` to ignore rules. Do not overwrite a target's AGENTS.md
   with this toolkit source repository's build instructions.
5. Confirm approved local retention (or references/operator-held checkpoint),
   permitted tools/host effects and actual role provenance. T2+ needs a separate
   human or authorized fresh-context reviewer and later human final acceptance.
   There is no automatic reviewer dispatch or remote-action grant.
6. Validate JSON Schema Draft 2020-12 with date-time formats using an approved
   validator when available; otherwise perform and record the runbook's manual
   structure/cross-record checklist for MVP 1. Exercise the fifteen case boundaries
   with the target's setup, labeling actual executions versus dry runs. Do not
   count this source repo's dry-run results as target test passes.
7. Start with a real bounded T1 ticket, using the portable invocation and its actual
   text/file. Use existing test commands and current fingerprints. Report local
   artifacts and exact outcomes. Move to T2 only when its review/acceptance path
   exists. Start the ten-ticket pilot only with the selected scope and owners.

Source-only `scripts/check_repository.py` and its tests support this repository's
maintenance policy. If copying them is appropriate, review their effects and
limitations first; they do not validate run schemas, permissions or readiness.
License/distribution choices remain the owner's input before packaged distribution.

## Operational limits and owner inputs

- Windows/Python 3.13.3 primitive/source checks ran here. Unix shell behavior,
  link/junction escapes, real interrupted-session resume and process-tree handling
  remain unverified; do not claim those from a manual dry-run result.
- Native skill files are advertised by the host, but no native invocation was
  exercised as a complete ticket. Plain-text routing remains the portable interface.
- B05 validates schemas, declared identities and record invariants. Guarded checkpoint
  locks, write enforcement, observed command capture and the explicit readiness
  operation remain MVP 2 work. MVP 1 depends on the
  operator/assistant following the runbook and actual host controls.
- For each target, resolve approvers, check commands, retention and reviewer path.
  The source operator mapping is confirmed only for this source repository.
- Connectors, network, dependencies, CI, PR creation, merges, releases, production
  access and deployments have no blanket authorization from adoption or acceptance.
  The EWT runner keeps production/merge/deploy operations outside its authority.

Record a run's ticket, discovery, contract, plan, state, evidence, logs/snapshots,
review packet and delivery under ignored `.engineering/runs/<run-id>/`, subject
to retention rules. Keep original observations and approval provenance. No copied
mock log, response, digest or `passed` field may satisfy a live gate.
