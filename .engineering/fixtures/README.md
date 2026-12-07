# Synthetic mapper fixtures

The four `mapper-*.json` files are copied exactly from handoff section 9.
They illustrate ticket 2049 and the desired record shapes; they are not an actual
mapper implementation or evidence that any command, review or approval happened.

- `src/mapper/feed.py` and `tests/test_mapper.py` are hypothetical consumer paths.
- `domain-owner`, `maintainer` and `designated-peer` are fixture actors.
- The base revision and `sha256:aaaa...` / `sha256:bbbb...` digests are illustrative.
- The reported eight passing tests and review verdict are synthetic.
- Referenced ticket, discovery, plan, log and review artifacts are not yet supplied.
- `mapper-state.json` depicts READY_FOR_REVIEW, not final human acceptance.

Do not copy this policy to `.engineering/policy.json` for this source repository.
Do not use fixture approvals or a sample verdict to clear a live gate.

EWT-B03 will add complete labeled dry-run materials or a disposable executable
fixture. EWT-B04 will exercise the MVP 1 cases. EWT-B05 onward adds deterministic
validation and enforcement tests. Until then the workflow cases are **not run**;
see [the matrix](../../docs/ACCEPTANCE-MATRIX.md).
