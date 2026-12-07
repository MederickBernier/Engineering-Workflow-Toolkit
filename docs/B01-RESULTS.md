# EWT-B01 results

Completed 2026-12-06. Scope: portable runbook, escalation/review/delivery templates
and source-repository navigation. No skills, active policy, CLI or dependencies
were added. This is document implementation and self-check, not independent review
or a completed live EWT ticket. All workflow acceptance cases remain NOT RUN.

## Delivered behavior

[RUNBOOK.md](../.engineering/RUNBOOK.md) owns the eight-phase lifecycle. Every
phase has records and an exit gate; start/resume work without native skills or
connectors. Missing policy permits only authorized discovery and checkpointing.
It covers classification, material decisions, scope/host authority, dirty work,
single-writer checkpoints, fingerprints, evidence freshness, independent review,
bounded remediation, local delivery and separate final acceptance.

The [escalation](../.engineering/templates/escalation.md),
[reviewer packet](../.engineering/templates/reviewer-packet.md) and
[delivery](../.engineering/templates/delivery.md) templates retain the relevant
run, plan, candidate, decision and evidence references without changing JSON schemas.
The delivery template also supplies local PR-draft content.

## Executed checks

Checks ran on Windows using the installed Python 3.13.3, PowerShell and Git.
The canonical Python body was extracted verbatim from the runbook before execution.
Disposable command inputs/output were kept in ignored
`.engineering/runs/ewt-b01-doc-checks/`; they are document-check artifacts, not
schema-valid workflow records or live-ticket evidence.

| Check | Observed result |
|---|---|
| Canonical JSON recipe | PASS: Unicode preserved; object key reorder leaves digest unchanged; array reorder changes it; duplicate keys, floats, NaN and Infinity rejected (7 assertions). |
| Git inventory commands | PASS: all 7 documented inventory commands execute in this checkout. |
| Python command examples | PASS: NUL-delimited untracked inventory produces JSON; working-file and base-blob hashes match independently read bytes. |
| PowerShell hash example | PASS: Get-FileHash agrees with Python's raw-byte SHA-256 for README.md. |
| Sibling replacement example | PASS: os.replace replaces disposable sibling content and consumes the temporary file. This proves the primitive only, not state validation/concurrency enforcement. |
| Contract preservation | PASS: 4 schema and 4 fixture JSON files still match the handoff blocks exactly. |
| Local links and whitespace | PASS: checked local file/directory links and heading anchors; `git diff --check` returned 0. Final staged paths/whitespace checked before commit. |

## Content self-check

This is a manual document review against the handoff, not execution of the cases.

| Requirement or case | Runbook coverage |
|---|---|
| EWT-01, EWT-02 | Sections 1, 3 and 4: portable input, bare-ID behavior, A0/A1, policy T1 acceptance. |
| EWT-03, EWT-11 | Sections 2, 4 and 8: persisted decision, interrupted batch, ownership, prefix/sequence and fresh-session resume. |
| EWT-04, EWT-05 | Sections 3 and 5: A3 versus plan gate, current-plan and named-checkpoint subjects, denial/revocation. |
| EWT-06, EWT-14 | Sections 1 and 10: actual effects, authority intersection, component-aware path and junction checks; production excluded. |
| EWT-07 | Section 5: base/start/manifest identity includes additions, modes and relevant local inputs; re-enumeration and invalidation. |
| EWT-08, EWT-15 | Sections 6 and 7: distinct outcomes, zero-test failure, approved equivalents, latest attempts/verdicts and stable open findings. |
| EWT-09, EWT-10 | Section 7: neutral packet, actual independent context, missing-reviewer block, bounded remediation and escalation. |
| EWT-12, EWT-16 | Section 9: ready versus human-accepted, current candidate, local reports/PR drafts, separate remote grant. |
| EWT-13 | Section 2 documents single-writer/atomic discipline; lock, stale-sequence and concurrency enforcement remain MVP 2 work. |
| Handoff section 8 semantic groups 1–6 | Section 10 explicitly lists policy/checks, scope/approvals, IDs/state, evidence, review/acceptance and recovery/access checks in addition to schema structure. |

## Limits and next work

- No Unix shell/platform checks ran; Unix hash/interpreter examples are labeled pending.
- Manual manifest construction and rechecks are an MVP 1 procedure. Command checks
  do not prove complete manifests, safe path enforcement or real gate enforcement.
- No full JSON Schema validator was installed or run. Manual review fallback and
  required format checking are documented; supplied schema/fixture files are unchanged.
- Approval subject conventions are documented for manual records. Structured
  resolution, launcher configuration and process-tree cleanup remain MVP 2 design work.
- EWT-B03 supplies real policy/approver mapping and complete fixture materials;
  EWT-B04 exercises the fifteen MVP 1 scenarios. Nothing here claims those passes.

Next: **EWT-B02**, the five thin skill entry points and operator walkthroughs.
