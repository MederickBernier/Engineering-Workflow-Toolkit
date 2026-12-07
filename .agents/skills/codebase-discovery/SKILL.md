---
name: "codebase-discovery"
description: "Trace an EWT ticket through code, consumers, contracts, instructions and verification baseline, recording starting state and evidence limits before implementation."
---

# Discover the change surface

Follow [lifecycle discovery and impact](../../../.engineering/RUNBOOK.md#4-lifecycle-and-phase-gates)
and [inventory and fingerprints](../../../.engineering/RUNBOOK.md#5-snapshot-identity-and-fingerprint-procedure).

## Invocation and inputs

`$codebase-discovery` with the ticket/contract, repository, run ID and any existing
discovery records. Read applicable instructions, actual policy and relevant history.

## Work and outputs

Trace entry points, callers/downstream consumers, tests, invariants and authoritative
contracts proportional to the ticket. Distinguish facts, inferences and uncertainties;
current code establishes observed behavior, not by itself intended requirements.
Find actual check entry points and identify risk, reversibility and coverage limits.

Before edits capture base revision, dirty/index/untracked state, ownership and
initial identities for planned paths/verification inputs as the runbook specifies.
Preserve existing work. Record sources, proposed scope, confirmed or increased tier,
useful authorized baseline observations and pre-existing failures in discovery.md
and referenced snapshots. Baseline commands require valid policy/host authorization;
without it, propose them without execution. Return results to the orchestrator
without competing for state ownership or advancing phases independently.

## Stop conditions

Pause overlapping work with unresolved dirty ownership, uncertain path resolution,
unavailable committed base, authority conflicts or material scope/contract ambiguity.
Return the affected dependency and recovery condition; independent permitted reads
can continue. Do not reset the tree, edit product files, install dependencies or
invent baseline successes to complete discovery.
