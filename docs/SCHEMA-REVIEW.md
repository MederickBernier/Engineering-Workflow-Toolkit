# MVP 1 schema and cross-record review

Historical B03 manual review. B05 now runs full validation and format checks on
the original records; see [current results](B05-RESULTS.md). The observations below
describe the earlier manual fallback, not the current validator's availability.

Reviewed 2026-12-06 by the implementing assistant as a manual self-check. This
uses the handoff's MVP 1 fallback: **no full Draft 2020-12 validator was installed
or run**. The repository checker checks JSON syntax only. The observations below
do not establish machine-enforced transitions, authority, reviewer independence,
real fingerprints or workflow acceptance. MVP 2 must add a proper validator with
explicit format checking and semantic enforcement.

## Files and structural review

| Schema / record | Observed structure |
|---|---|
| policy.schema.json / source policy.json | Required/known top-level and nested fields present; version 0.1.0; unique string roots/roles/check IDs; argv nonempty, cwd set, positive integer timeouts, Boolean requires_tests; all four tiers and valid gate/review enums. Roles use confirmed repository-operator mapping, with source in POLICY-ADOPTION.md. |
| policy.schema.json / mapper-policy.json | Same structural review, but mapper paths/actors/commands are synthetic, separate from source authority. |
| contract.schema.json / mapper-contract.json | Complete required/known fields; T2 tier, nonempty scope/criteria; unique AC1/AC2 pattern IDs; criterion/risk check links resolve; additional checks/checkpoints empty as permitted for this T2 story. |
| state.schema.json / mapper-state.json | Correct types/enums/nullable fields and full required field set; IDs/sequence/digest patterns valid; phase delivery with preceding completed prefix; null blocker; decision resolution and plan approval have required fields. Ready state has no final grant. |
| state.schema.json / initial-state.json | All required fields, no unknowns; sequence zero, intake/IN_PROGRESS, empty phase/decision/approval arrays, remediation zero; tier/base/plan/candidate/blocker null. Contract/evidence legitimately absent at initialization. |
| evidence.schema.json / mapper-evidence.json | Required check/criterion/review fields, known enums, unique record IDs; integer counts and exit, observed-shape times, digest patterns and criterion evidence links. All values are injected mock data. |

The four schemas and original four mapper JSON blocks are preserved unchanged
from the handoff. Internal schema references resolve. ISO date-time strings in the
reviewed records parse as UTC timestamps; end is not before start. Mock timeline:
initialization 14:00, D1 answer 14:20, plan grant 14:40, E1 15:00–15:00:02, R1 15:12,
ready checkpoint 15:15 on 2026-01-15. These are fixture dates, not current observations.

## Cross-record checklist (handoff section 8)

| Group | Review result and remaining enforcement |
|---|---|
| 1. Policy and checks | Source/fixture checks are separated. Required sets nonempty, all IDs configured; criterion/risk links resolve in mapper policy. Source T1/T2/T3/T4 meet minimum gates; T4 requires a named checkpoint in any actual contract. Equivalent grants need both check IDs/rationale/current plan and a current pass; none is fabricated. |
| 2. Scope and approval | Source edit roots are real toolkit locations; authority configuration/Git/CI/secrets excluded. Confirmed operator mapping has chat provenance. Mapper grant is mock policy authorization only. Actual normalized/resolved path and host checks remain manual per run, and latest matching deny/revoke overrides approval. |
| 3. Identifiers and state | Mapper ticket/run IDs agree, AC/D/E/R IDs unique where required; completed prefix and blocker/status agree. Initial state is not a completed contract. Append-order histories must be preserved by the actual writer; fixture context references resolve through mapper-worked/layout.json. |
| 4. Evidence | E1 mock command matches its fixture policy; counts 8/0/0 and exit 0 have internally consistent pass shape and link AC1/AC2. No baseline evidence is credited. Live use still needs observed logs, current identities, positive tests when required, latest attempt selection and explicit equivalents for gaps. |
| 5. Review and acceptance | R1 is explicitly an injected independent-response input, not proof of a real review. No open findings or final grant in the supplied scenario. Actual context, latest verdict, carried blockers and fresh candidate-bound acceptance must be checked at execution. |
| 6. Recovery and access | Fixture artifacts stay under versioned synthetic roots; real records stay ignored. Runbook defines ownership, artifact-first/state-last, orphan reconciliation and safe cwd/path resolution. Concurrency, atomic multi-file behavior and escape enforcement are not supplied by this review or the repository checker. |

## Known intentional mismatch with live readiness

The mapper's illustrative base/plan/candidate values cannot be recomputed from a
real repository. Its command log, reviewer and decision are synthetic. Structural
consistency permits fixture preparation; it must not permit a live readiness pass.
The source policy is a real configuration but does not provide human decisions
for future ticket subjects or a pre-arranged independent reviewer.
