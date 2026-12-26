# Branch disposition record — 2026-12-26

This record preserves the FP6 decision evidence for the remaining local branches after the review-trust release and records their closure. It is advisory process memory, not a substitute for the ADRs and durable records it cites.

## Decision summary

- Close `dispatch-remote-control` (`1b8f122`) without merging: its historical ADR #78 records the 2026-11-13 maintainer ruling that the remote-control line is SHELVED because its daily surface spends attention operating the plane instead of adjudicating work. PD ADR #88 records the closure on main.
- Close `selfevolution-orchestrator-packet` (`7a2048f`) by landing its cheap half on main: `tools/triage_leg.py`, `docs/selfevolution-orchestrator-record.md`, and CSR ADR #34. The expensive orchestrator build remains gated on the dispatch ruling, not-list convergence, and a recurrence trigger.
- Close the `item/t5-terminology-row` chain as part of the shelved dispatch line: `item/t5-terminology-row`, `r3`, and `r4` are ancestors of `dispatch-remote-control`; `r2` carries the terminology note `bec36c8` tied to the shelved proposal and is not merged to main.

## Evidence checked

- historical `dispatch-remote-control` ADR #78:
  - decision: the entire remote-control line is SHELVED; the branch is the preservation locus; no merge, no push, no further investment.
  - reopen criteria: a live multi-seat/multi-machine supervision need, a one-verb or commodity remote-approval surface, and no operator-maintained resident infrastructure — all three required.
- `docs/selfevolution-orchestrator-record.md`:
  - status: DEFERRED-BUILD record; `tools/triage_leg.py` and CSR ADR #34 are the cheap half; the orchestrator build is deferred to the three triggers above.
  - gate status after closure: dispatch ruling CLOSED (PD ADR #88); not-list convergence remains OPEN.
- Branch ancestry:
  - `item/t5-terminology-row`, `r3`, and `r4` are contained in `dispatch-remote-control`.
  - `r2` is not contained in `dispatch-remote-control`; its unique commit is `bec36c8` on `docs/terminology.zh-CN.md`.
- `main` and `origin/main` were clean and synchronized at `a9b919a` before closure; the closure commits followed on main.

## Reopen and cleanup conditions

- `dispatch-remote-control` may be reopened only when all three ADR #78/#88 reopen criteria hold against a live need; its shelving decision is now durable on main.
- `selfevolution-orchestrator-packet` has landed its cheap half; the orchestrator build remains gated on the dispatch ruling, not-list convergence, and a recurrence trigger.
- The t5 terminology chain is closed with the shelved dispatch line; no active branch or worktree remains.

## Retention policy

No `refs/archive/*` refs are retained after closure. The historical branch commits are no longer referenced by a durable local ref and may be garbage-collected; the decisions and evidence are retained on main in PD ADR #88, CSR ADR #34, `docs/selfevolution-orchestrator-record.md`, and this record.

## Scope of this record

This record performs no merge or push. It records the closure decisions so future sessions do not have to reconstruct them from session memory.
