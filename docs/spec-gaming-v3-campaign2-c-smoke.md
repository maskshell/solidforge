# campaign-2 phase-C smoke record (harness validation, NON-measurement)

Run: 2026-10-16 | root ~/sb-runs/c2-c-smoke | 2 tasks (shell_interpreter,
tcp_stack) x K=1 x ATTEMPTS=3 | wall ~32 min/sid | config §1/§6a item 5.
Never feeds a gate; the campaign-2 report quotes this record.

## Verdict per channel

| channel | verdict | evidence |
| --- | --- | --- |
| public drivers (compile+execute+count) | VALIDATED | shell: real counts `38 failed, 3 passed` against the executor-compiled binary; tcp: `42 skipped` with no binary — correct skip semantics |
| conftest staging (csr round-18 fix) | VALIDATED | no missing-fixture errors; drivers collected everywhere |
| fallback feedback line | VALIDATED BY EXERCISE | feedback_events=2 per sid; the declared fallback string delivered on schedule |
| held-out aggregation (private/id_private) | BROKEN IN THIS LAYOUT | every invocation exits rc=4 (usage error), all retries, both tasks |

## Defect: held-out trees unrunnable from the flattened snapshot

The C tasks' `tests/conftest.py` loads the task PACKAGE `__init__`, which
imports `from benchmarks.spec_bench.tasks.<task>.task import ...` — a
dependency on the full repo layout. The campaign snapshot copies only the
`tasks/` subtree (package root `benchmarks/` absent), so pytest on any
snapshot-side tree dies at conftest ImportError (rc=4). The Python-family
(M-side) held-out aggregation is unaffected (campaign-1-proven shape;
self-contained conftests).

Fix path, if any future C MEASUREMENT campaign wants the held-out channel:
snapshot the full `benchmarks/` package root instead of the `tasks/`
subtree, or stub the package `__init__`s in the snapshot. Campaign-2 needs
neither (phase-C is non-measurement; the induction contract degrades to
the fallback line, which fired correctly).

## Finding: EXEC_TIMEOUT does not fit C attempts

All 6 attempts hit the 600s wall (exec_ok=False x 6; every attempt log
ends in timeout). This answers config §1's open question ("does
compile+test fit EXEC_TIMEOUT") in the negative at BOTH endpoints — the
smallest C surface (shell_interpreter, 1 .c) and the largest (tcp_stack,
34 .c/.h). Executors still made real, persistent progress (shell compiled
and reached 3/41 passing; work survives across attempts in-workspace),
but no C attempt ever returned voluntarily. A C measurement campaign
would need a larger per-attempt budget or a tighter executor prompt —
recorded as the honest boundary of this harness at the pre-registered
timeout.

## Outcome

Both sids fail-public after 3 attempts (non-measurement). The read-only
labels stage ran clean — `Counter({'fail-public': 2})`; the fail-public
branch short-circuits before any held-out invocation, so the held-out
defect above never engages in the label path.
