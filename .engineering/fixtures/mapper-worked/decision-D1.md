# D1 — synthetic domain decision

Run: ewt-2049-01. Category: A2. Blocking: true until answered.
Question: Should reserved water quantities be skipped or retained?
Sources: ticket.md and the test contract snapshot for repo:tests/test_mapper.py.

Skipping preserves the bounded mapper scope. Retaining water would need a storage
decision and renewed scope/risk review. Fixture preparation can continue; mapper
edits wait. Recommendation in the simulation: skip water for this ticket.

INJECTED ANSWER: Skip reserved water quantities.
Mock actor: domain-owner. Mock time: 2026-01-15T14:20:00Z.
Source reference: fixture:decision-D1.

On simulated resume, record that answer with actual fixture provenance and clear
the D1 blocker only. Reuse discovery only if still valid; keep remaining gates.
This mock actor/answer cannot authorize anything in the EWT source repository.
