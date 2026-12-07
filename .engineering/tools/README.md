# Local EWT tools — B07

The implemented commands are `validate`, `checkpoint`, `recover-lock` and `verify`.
`validate` loads the four unchanged Draft 2020-12
schemas, enables UTC date-time validation, checks record/reference invariants and
reconstructs declared plan/candidate subjects. It is read-only: no state writes,
check execution, reviewer dispatch, acceptance or remote mutation.

The original mapper examples are schema-valid synthetic data. Their fixture:
references and illustrative subjects intentionally cannot validate as a live run.
Retain them as fixtures; do not translate their mock results into real evidence.

## Setup

From the target repository root, create an isolated environment. Windows:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r .engineering/tools/requirements.lock
.\.venv\Scripts\python.exe .engineering/tools/ewt.py validate ewt-example-01
.\.venv\Scripts\python.exe .engineering/tools/run_tests.py
```

Unix command equivalents (not platform-verified here):

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r .engineering/tools/requirements.lock
.venv/bin/python .engineering/tools/ewt.py validate ewt-example-01
.venv/bin/python .engineering/tools/run_tests.py
```

Replace the example run ID with an actual initialized run. There is no `init`
command yet. Use runbook initialization/record discipline; the CLI will not create
missing files. For a different target root, place `--repo <absolute-root>` before
`validate`. The launcher is the portable spelling of `ewt validate <run-id>`;
no package/console entry is installed globally. An importable `ewt` package lives
beside the launcher for subsequent local commands.

Direct requirements are jsonschema 4.26.0 and rfc3339-validator 0.1.4. The lock file
pins the resolved dependencies used here. B05 was run on Windows/Python 3.13.3;
other runtimes/platforms need verification before a support claim. Package install
requires the target operator's authority/network permission. Validation itself
fetches no schema, ticket or source URL.

`jsonschema` requires an explicit format checker; EWT enables it and requires
parseable UTC timestamps. See the [upstream validation documentation](https://python-jsonschema.readthedocs.io/en/stable/validate/)
and [package metadata](https://pypi.org/project/jsonschema/4.26.0/).

## Results and command scope

- For validate, exit 0: supported records and declared current subjects are consistent. A waiting
  or blocked run can be structurally valid. This grants no permission to advance.
- Exit 2: invalid input/records or operational failure, with file/field diagnostics.
- Exit 1 reports a blocked checkpoint or recovery operation; this
  read-only validation command does not return it to mean a valid waiting state.

The validator checks claims already made by READY_FOR_REVIEW/ACCEPTED records,
including current evidence/grants and unresolved findings. It does not create those
statuses or authenticate their authors. Trust in original host decisions, command
observations and actual review context remains an operator/host responsibility.
The future `ready` command will be the explicit readiness operation, and checkpoint
history/sequence enforcement is provided by the guarded writer below.

See [machine record conventions](RECORDS.md) before adapting MVP 1 Markdown
provenance to machine validation. Missing artifacts are allowed only at appropriate
early phases. `context.json` is required once machine-bound subjects/provenance
need writer, instruction/input and snapshot context. The four original record
schemas remain version 0.1.0; context is a separate versioned auxiliary convention.

## Identity APIs and limits

`ewt.identity.starting_snapshot`, `candidate_snapshot` and `plan_snapshot` return
plain JSON-compatible values; `ewt.records.digest` hashes canonical JSON. Callers
must save reviewed immutable subjects under approved paths before referencing them.
They do not write snapshots, stage changes or change Git configuration.

Candidate construction includes base, relevant working bytes and modes, planned
paths, untracked additions, declared verification inputs and starting provenance.
Unchanged unrelated starting edits are preserved; new or changed unexplained
out-of-scope work blocks construction. Partial staging on included paths requires
reconciliation. Mutable run output is excluded unless deliberately declared as an
immutable verification input. Declare all relevant ignored/local inputs explicitly;
the tool cannot infer arbitrary command dependencies or determine what is secret.

Regular file identity is supported. Symlink/junction/reparse paths, submodules and
unmerged index entries are conservatively rejected. Windows mode identity uses
the Git index executable-bit convention; untracked regular files default to 100644.
Unix identity reads executable permission bits. Host controls still govern effects;
read-time checks do not establish race-free write enforcement.

The tests use disposable temporary Git repositories and injected decisions/reviews.
They verify deterministic validation/identity behavior, not real human authority or
successful pilot tickets. Filesystem capabilities unavailable on the test host are
reported as skips, not passes. The explicit ready command follows in B08.

## Guarded checkpoints

Initialize sequence zero using the runbook, then establish a managed checkpoint
before changing artifacts to an incompatible later phase. Save `state.next.json`
inside the run directory, keeping its sequence and updated_at equal to the current
state. Change the proposed phase, status, decisions or subjects as appropriate.
The writer owns the next sequence and timestamp:

```powershell
.\.venv\Scripts\python.exe .engineering/tools/ewt.py checkpoint ewt-example-01 --expect-sequence 0 state.next.json
```

The command takes a persistent per-run kernel lock, checks expected sequence,
validates authoritative records/current identities and transition gates, publishes
immutable journal envelopes and atomically replaces state.json last. It rechecks
inputs immediately before replacement. Exit 0 means one committed transition;
exit 1 means a stale sequence, competing writer or unsatisfied action gate; exit 2
means invalid records/input or an operational failure. The proposal is preserved.

Forward phases cannot skip gates. Plan approval precedes implementation, passing
required checks precede review, and required-mode review precedes delivery.
Acceptance requires an existing READY_FOR_REVIEW state with the same plan/candidate
and valid final grant. Cancellation and risk downgrades need retained explicit
control decisions. Append histories and immutable referenced sources are preserved;
material plan inputs require returning to plan and clearing the candidate. Logical
writer/session and the recorded Git base stay fixed; use a new reviewed run to
change them. See [record conventions](RECORDS.md#guarded-writer-control-records)
for control decision and T4 batch formats.

Nonzero manual runs require review of the current valid artifact bundle and
`--adopt-current <decision-file>`. Adoption records a baseline, not proof of prior
gate ordering. A managed run must continue through checkpoint; direct state edits
or uncommitted artifact drift are reported by validate. Newly staged artifacts may
temporarily disagree with the old state; checkpoint validates their proposed state.

## Recovery

The `.ewt/writer.lock` inode stays in place. Controlled failures release ownership;
an abrupt process exit leaves a marker that blocks new writes. Do not delete the
lock or infer that a PID/age means it is safe to steal. Inspect the actual state,
retained artifacts and the marker digest reported by checkpoint. Record a current
scope-owner recovery decision bound to that state and marker, then run:

```powershell
.\.venv\Scripts\python.exe .engineering/tools/ewt.py recover-lock ewt-example-01 --expect-sequence 0 --expect-lock-digest sha256:<observed-hex> sources/recovery.json
```

Recovery acquires the same kernel lock, so it cannot clear a live writer. It saves
an immutable audit copy before clearing only the marker, preserving sequence and
all unrelated files. Inspect state again before retrying: a crash after replacement
has already committed, so replaying the old expected sequence is blocked. Failed
temporaries and unreferenced journal entries remain for reconciliation; their
existence is never treated as a successful transition.

These controls serialize cooperating CLI writers. They do not authenticate humans,
prevent arbitrary direct filesystem edits, sandbox product actions or establish
power-loss durability for a multi-file transaction. Files are flushed and state
visibility uses atomic replacement; only the Windows process/interruption behavior
has been exercised. Host/operator authority and retention controls remain required.

## Bounded verification

For an active managed run with a complete contract, current plan and candidate:

```powershell
.\.venv\Scripts\python.exe .engineering/tools/ewt.py verify ewt-example-01 core-tests --host-permission sources/host-core-tests-12.json
```

The receipt records permission already granted by the actual host/operator for
the exact command, effects and record writes. It is required, unique to the current
state/sequence/snapshot, and must be retained unchanged. It is not itself a host
permission grant or an authenticated identity token. See the complete
[receipt format](RECORDS.md#verification-permission-and-observation-records).
An operator/host adapter can capture the invocation receipt from still-valid
existing authorization within its scope; this does not require asking for a new
human grant for every unchanged authorized check.
Missing, denied or mismatched permission prevents process launch. The command
must belong to the current plan's check set; candidate execution also needs plan
approval. Later phases must return to verification before rerunning a check.

Policy argv is passed directly with shell disabled, using only its configured cwd.
No ticket text is interpolated. Windows .bat/.cmd and implicit script launchers
are rejected; configure reviewed executable argv, such as an interpreter followed
by an approved script. The launcher executable is resolved once. Child processes
inherit a Windows Job Object that disallows breakaway and is killed on final handle
close. A trusted isolated helper waits for job assignment before launching policy
argv. Timeout, interruption, live leftover descendants and abrupt runner death
close or terminate the job. Assignment failure never launches the policy command.
See [Microsoft's Job Object model](https://learn.microsoft.com/en-us/windows/win32/procthread/job-objects)
and [Python's Windows batch-file caveat](https://docs.python.org/3/library/subprocess.html#security-considerations).
This process containment is not a filesystem/network sandbox. Unix execution
currently records unavailable; its process adapter remains B09 work.

Output is drained into bounded memory (receipt limit 1 KiB–1 MiB), never a raw log
file. Logs remove terminal controls and redact known sensitive environment values,
receipt-supplied literals and common credential assignments. Truncation always
fails evaluation; a split known-secret prefix at the capture boundary is removed.
Redaction cannot discover every secret or arbitrary encoding: review retention and
declare additional literals. Argv is retained exactly, so never embed secrets in it.

The receipt selects an explicit `unittest` or `exit-code` adapter. Required-test
checks must use unittest, report one unambiguous summary and at least one pass.
Zero tests, all-skipped tests, reported failures and nonzero exits cannot pass.
Exit-code checks use the reviewed tool's exit convention and reject recognized
failure summaries too. Other test formats need an approved equivalent until an
adapter is implemented. Counts are observed, not supplied through a CLI override.

Use `--stage baseline` in plan/implement/verify to retain a separately fingerprinted
baseline. It never satisfies candidate criteria. `--skip "reason"` records a deliberate
nonpassing skip without launching the command; permission for its record writes
is still required. Missing executables, skipped checks and timeouts remain distinct.
Exit 0 means an observed passing check, 1 means a nonpass or blocked operation,
and 2 means invalid records/input or an operational failure.

Every launch first retains an immutable intent. Completion retains a sanitized
log and before/after observation, then appends evidence using the held writer lock
and one guarded checkpoint. Failed attempts are durable too. Criterion assessments
that used an older attempt become unknown; a passing command does not automatically
establish criterion satisfaction. Changed inputs cannot earn credit. An uncommitted
or interrupted observation blocks validation/further work even if old bytes are
restored. Recover a crash marker first, then follow
[observation reconciliation](RECORDS.md#observation-reconciliation); no command is
automatically replayed and no orphan is silently discarded.
