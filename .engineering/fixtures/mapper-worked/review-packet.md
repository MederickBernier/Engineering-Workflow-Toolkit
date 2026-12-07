# Synthetic neutral reviewer packet

Run ewt-2049-01; T2. Original ticket: ticket.md. Constraints: mapper-contract.json
and mapper-policy.json in the fixture parent, with source mappings in layout.json.
D1's injected answer skips water. Plan source: plan.md. Exact mock patch:
candidate.diff; source/test context: repository-context.md. Mock evidence: logs/E1.txt.

Base: `0987654321098765432109876543210987654321`.
Plan: `sha256:aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa`.
Candidate: `sha256:bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb`.
All identities are illustrative; this packet cannot establish a live review subject.
Starting work is simulated clean. Scope is mapper/tests only; AC1 and AC2 map to
mapper-tests. No prior findings; remediation cycles zero, limit three.

Inspect acceptance, feed validation regressions, public/storage contracts, authority,
slot edge cases and coverage. Return candidate-bound verdict, actual mode/context
and stable findings. The supplied response is an injected fixture in review-R1.md;
no independent reviewer was dispatched to produce this worked example.
