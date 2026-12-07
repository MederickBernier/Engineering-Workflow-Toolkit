# Source repository policy adoption

This configures the EWT source repository only. Consumer repositories must supply
their own paths, commands and real authority mapping. The mapper policy is synthetic.

The [policy](../.engineering/policy.json) uses the operator-confirmed role mapping
and standard tier gates below. It is configured for this source repository;
B04's manual/dry-run MVP 1 gate is complete; [its limits](B04-RESULTS.md) remain
explicit. Do not infer an approver identity from a Git author or a fixture actor.

## Owner confirmation

The current operator confirmed all six approver roles under the
local identity `repository-operator`, meaning the user directing this source
repository in the authenticated host conversation. Retain the actual conversation
as provenance for future grants; the identity string alone proves nothing.

Decision, plan, checkpoint, scope, verification and final arrays use that identity.
The configuration permits policy plan/final acceptance for T1 and policy plan
authorization for T2, as in the handoff defaults. It keeps T2+ final acceptance
human, T2+ review independent, T3/T4 plan approval human, and T4 named checkpoint
approval mandatory. No grant to a specific future plan/candidate is fabricated.

The initial proposal had empty approver lists and human gates throughout, so it
could not authorize ticket implementation before confirmation. The operator then
answered the policy question in this authenticated chat with:

> Confirm my roles and use standard tier gates (Recommended)

Recorded at `2026-12-07T01:13:14Z` (observation time, December 6 in America/Toronto).
Source: explicit answer to the B03 policy question in this chat, question item
`request_user_input_async/call_42800979b97645f48fc08bf7463da40f/0`.
This confirms configuration only; future human grants require their actual
subject, snapshot, answer and provenance. A different operator or consumer needs
its own verified authority mapping.

## Scope and actual commands

Edit roots cover toolkit docs, scripts, skills, contracts/templates/fixtures and
local run records. AGENTS.md, this policy file, Git configuration, CI and credential
paths are not EWT edit roots. Changes to authority/configuration use the owner's
direct repository process, not a ticket's attempt to change its own permissions.
Public contract changes still require T3+ review/approval; root membership alone
does not grant the action. Ignored run outputs do not belong in candidate identity.

| Check | Command from repository root | Effects and limits |
|---|---|---|
| diff-check | `git diff --check HEAD` | Read-only whitespace check of tracked changes; additions also need the repository check and full candidate inspection. |
| repository-check | `python scripts/check_repository.py` | Reads Git-listed tracked/untracked text assets; validates strict JSON syntax, local Markdown targets/anchors and whitespace. Does not fetch external URLs or evaluate EWT records/gates. |
| repository-check-tests | `python -m unittest discover -s scripts/tests -p 'test_*.py' -v` | Runs the structural check's failure-mode tests in disposable system temp folders; Python may create ignored bytecode caches. Require positive executed/pass counts and no failures. |
| core-tests | `.\.venv\Scripts\python.exe .engineering/tools/run_tests.py` | B05 validator/identity tests use disposable Git repos and injected decisions/reviews. Requires the isolated locked environment; positive counts/no failures, with capability skips exposed. Timeout 300 seconds. |

All tiers require all four checks; remediation is limited to three cycles. These
checks suit the present file-based toolkit. A later runtime/behavior ticket needs
appropriate criterion-specific checks configured through the owner's process.
No network, dependency installation, PR mutation, production operation or CI edit
is authorized by these argv entries. Commit/push authority for source development
already exists in the operator's original request and remains separate.

## Validation and platform

Use installed `python` (3.13.3) on the inspected Windows machine; its `py` launcher
does not find an installation. B05 adds an isolated locked validator environment and
the tools edit root/core check; [setup instructions](../.engineering/tools/README.md)
describe it. Full Draft 2020-12/UTC format validation now runs in that environment.
For MVP 1-only adoption without the local CLI, the fallback remains the explicit
[manual checklist](../.engineering/RUNBOOK.md#10-manual-validation-checklist) plus
strict JSON/reference checks. Record validation does not enforce actual actions or authenticate grants.
Unix adoption must configure its interpreter and verify platform behavior first.

Independent reviewers remain a per-run prerequisite for T2+. They can be a separate
human or authorized fresh context; this proposal does not authorize automatic
reviewer dispatch. Each consumer must resolve retention and approver rules before use.
