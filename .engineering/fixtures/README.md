# Synthetic mapper fixtures

The four `mapper-*.json` files are copied exactly from handoff section 9.
They illustrate ticket 2049 and the desired record shapes; they are not an actual
mapper implementation or evidence that any command, review or approval happened.

- `src/mapper/feed.py` and `tests/test_mapper.py` are hypothetical consumer paths.
- `domain-owner`, `maintainer` and `designated-peer` are fixture actors.
- The base revision and `sha256:aaaa...` / `sha256:bbbb...` digests are illustrative.
- The reported eight passing tests and review verdict are synthetic.
- Referenced context, plan, log and review artifacts are supplied as labeled mocks
  through [mapper-worked/layout.json](mapper-worked/layout.json).
- `mapper-state.json` depicts READY_FOR_REVIEW, not final human acceptance.

Do not copy this policy to `.engineering/policy.json` for this source repository.
Do not use fixture approvals or a sample verdict to clear a live gate.

The [case inventory](cases.md) and [initial state](initial-state.json) are ready
for exercises. The worked story's logical repo paths map to a mock context snapshot,
not runnable mapper code. It has no recomputable live fingerprints and must fail
live readiness. [EWT-B04](b04/EXERCISES.md) records fifteen manual dry-run passes;
zero complete workflows were executed. [b04-observations.json](b04-observations.json)
contains separate actual primitive observations. EWT-B05 onward adds deterministic
validation and enforcement tests; see [the matrix](../../docs/ACCEPTANCE-MATRIX.md).
