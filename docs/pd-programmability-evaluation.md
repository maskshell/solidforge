# parallel-development programmability evaluation — which pipeline slices can move from session orchestration to locally-written deterministic code

> Status: CSR-CONVERGED (2 rounds, both clean; record: pd-programmability-evaluation.convergence-record.json). Whether to BUILD any module is outcome-axis — human. Whether to BUILD any module is outcome-axis — human. Companion to `docs/psv-programmability-evaluation.md` (the frame; read it first). Module-letter mapping (explicit; pd DEVIATES from the shared-letter convention bc/prior-art-search implement — shared letter = shared concept there): pd's I/P/T/H/U/J are pd-local concepts; pd's B, F, G COLLIDE with psv's letters but denote DIFFERENT concepts (pd-B = prompt builders vs psv-B = citation harvest; pd-F = findings persistence vs psv-F = metadata drift; pd-G = test selector vs psv-G = rendering) — collision accepted for readability, mapping recorded here.
> Question evaluated (maintainer, 2026-09-22): can part of `parallel-development` (pd) be implemented as a locally-written application — standalone deterministic code instead of session-orchestrated acts?
> Short answer: pd is the most deterministically-instrumented skill in the family (comparative not independently re-verified — disclosed; the enumerated instrumentation below is verified) — hooks, gates, state machine, queue wiring, and the 异源 wrapper are already local code. Its LLM legs (Coder, Reviewer) are the product and stay. The programmable residue is the ORCHESTRATION MECHANICS the session performs by reading prose: gate sequencing, concurrency scheduling, dispatch row-matching, prompt assembly, and findings persistence. ADR #33 itself names the sanction — "only its deterministic parts (gate→action, breaker counters, parallel scheduling) could be scripted" — and ADR #46 closes the outer boundary (plugin is the only viable product form; no standalone exists).

## 1. What was evaluated (decomposition by implementation nature)

pd's surface is large (the explorer's map said 141 files; a natural count was not reproducible at frame time — disclosed); the decomposition below covers the load-bearing loop only.

| Pipeline stage | Current implementation | Nature |
| --- | --- | --- |
| Scope guard / plan-driven detection | orchestrating session, prose (SKILL.md:46-59) | semantic |
| Pre-flight toolchain detection | orchestrator reading marker tables in prose (SKILL.md:177-224) — the same detection `arm.py` / `find_marker_dirs` already do deterministically at install time | codable, currently prose |
| Plan normalization (Phase −1) | LLM act (graded latch vs semantic-infer) | semantic |
| Queue parse/seed/resume | DETERMINISTIC `plan_queue.py init` | already local |
| Blueprint freeze | Planner (LLM) writes; PreToolUse `blueprint_guard.py` enforces | mixed, guard already local |
| RED / GREEN (TDD churn) | spawned Coder/tester agents under `fast_gate.py` | semantic (the product) |
| Concurrency scheduling | orchestrator executing a markdown pseudo-code block — slot counting + `files_touched` set-intersection (SKILL.md:265-285) | codable set-algebra, currently session-side |
| Coder dispatch (`subagent_type`) | orchestrator row-matching the ADR #55 table (plan-driven-mode.md:161-172) | codable row-match, currently session-side |
| Inner convergence (arch gates + 附加条件) | DETERMINISTIC scripts, each invoked separately by the orchestrator in prose-prescribed order (SKILL.md:151-153) | already local; the SEQUENCING is session-side |
| Outer ring (same-family) | spawned `code-reviewer`; prompt hand-filled from a doc template (convergent-loop.md:187-206) | semantic review + codable prompt assembly |
| Outer ring (异源 additive) | DETERMINISTIC wrapper `hetero_review.py` (committed `adversarial_prompt()` builder, live ~:571 — :432 was the pre-2026-09-23 position) | already local — the positive counter-example |
| Verdict dispatch / rollback DECISION | orchestrator semantic judgment | semantic BY DESIGN (ADR #33) |
| Reverse-prompt ASSEMBLY | hand-assembled from the rollback verdict | codable, currently prose (module B) |
| Lifecycle bookkeeping / breakers / run-record | DETERMINISTIC (`plan_queue.py` ↔ `loop_state.py` wiring, `check-breakers`, `run-record`) | already local |
| Task-boundary belonging check | DETERMINISTIC `scope_check.py` (ADR #15's every-gate-verifies-correctness axis) | already local |

## 2. Verdict

Verified-this-session modules first; the lower tier rides the exploration pass (see §6). (verdict `register` = recorded in THIS doc as a build candidate; when a build is approved, its intake is a blueprint-crafting iteration plan's frozen queue — no such ledger exists today for these candidates; registering commits no code and no schedule; build/no-build stays outcome-axis, human)

| Module | Verdict | Value form | Prereq |
| --- | --- | --- | --- |
| I — inner-convergence gate runner (§3.1) | register, highest value | one-command gate composition; kills sequencing drift | none |
| P — concurrency scheduler (§3.2) | register | ADR #33-named scriptable part; conflict decisions become recorded artifacts | none |
| T — `subagent_type` dispatch resolver (§3.3) | register | closes the ADR #55 drift class permanently | none |
| B — reviewer/coder/reverse prompt builders (§3.4) | register | rule-15 compliance; lands ODP-2's named future gate | none |
| F — same-family findings persistence (§3.5) | register | closes the audit asymmetry vs the 异源 leg | none |
| G — self-run-test selector (§3.6) | register, advisory | mechanical half of a disclosed unenforced step | none |
| H / U / J — lower tier (§3.7) | register, advisory | exploration-pass-sourced | none |

## 3. Per-module value research

### 3.1 I — inner-convergence gate runner

- Today the orchestrator runs each gate separately and in the right order by reading prose: "Scripts: `arch_contract_python.py` / … / `arch_contract_go.py` … Cross-ecosystem sibling gates run alongside: `arch_contract_deps.py` … `arch_contract_tests.py` … `arch_contract_api.py`" plus the 附加条件 prose (SKILL.md:151-153). The sequence fast-gate-clean → arch gates → 附加条件 → snapshot → `set-status inner_converged` is orchestrator-remembered, not machine-enforced.
- The sink: one command composing per-marker-dir gate runs (recursive detection already exists as `find_marker_dirs`), merged 越权日志, then snapshot + status on green. Breaker wiring is part of the sink: each failing gate emits its fingerprint via `gate-fail` BEFORE the command reports, so the thrashing counters stay live — this is what keeps ADR #33's integration-loss clause from biting. ADR #33's full sentence reads: "only its deterministic parts (gate→action, breaker counters, parallel scheduling) could be scripted, and doing so would lose the Intent-Blueprint + breaker integration for no semantic gain" (design-decisions.md:250) — the loss clause does not bite skill-local helpers that KEEP the loop_state/breaker integration (module I's design drives loop_state's own anchors), which is the reconciliation this doc asserts.
- Boundary (load-bearing): the runner must NOT own reviewer dispatch, inner-iteration gating, or verdict semantics — ADR #14 (orchestrator owns the control plane, `:106-112`), ADR #16 (auto-running the outer ring from `mark-converged` rejected — "the orchestrator owns reviewer dispatch"), ADR #33 (verdict dispatch "is a SEMANTIC model judgment … not code routing").

### 3.2 P — concurrency scheduler

- The scheduling loop is a markdown pseudo-code block the session executes: slot counting, priority order, `files_touched` intersection, conflicting tasks scheduled sequentially in the same slot (SKILL.md:283's wording; ADR #14:109 phrases it "occupy the SAME slot serialized") (SKILL.md:265-285, read this session). Pure set-algebra over a task table; the metadata convention (`id`/`files_touched`/`depends_on`) already exists.
- ADR #33 names "parallel scheduling" as a scriptable deterministic part. A `schedule.py` emitting dispatch batches + conflict serializations also PERSISTS what is today unrecorded session state (which tasks conflicted, in what order dispatched).
- The actual Agent-tool spawn stays with the orchestrator (turn-batched execution model — the script plans, the session dispatches).

### 3.3 T — `subagent_type` dispatch resolver

- Dispatch is row-matching over (platform, DoD shape) per the ADR #55 table (plan-driven-mode.md:161-172, read this session), with a precedence doctrine ("the DoD-shape rows win over the platform rows").
- ADR #55's recorded root cause was precisely a dispatch formula living in an unloaded doc drifting. A committed mapping consumed at dispatch time closes the class: the orchestrator queries, never remembers (this doc's proposal: house it in infra/test/platforms.json, the disconnect-checker registry — as a SECOND home beside ADR #55's inline table in plan-driven-mode.md step 4, which that ADR's duplication discipline pins; landing T must state the relation (replace / derive-from / keep-with-sync) and add plan-driven-mode.md step 4 to its rule-5 audit; the recorded formula behind the move is ADR #10's principle — rendered in the arrow form by ADR #15 as "data + automated gate ⇒ a remembered rule becomes an enforced one" (design-decisions.md:122; ADR #10's own wording at :88)).

### 3.4 B — reviewer/coder/reverse prompt builders (+ the ODP-2 gate)

- The outer-ring reviewer prompt is a doc template the orchestrator fills by hand each spawn — including conditional blocks (`<if escalated>` … `</if>`, `<if a frozen DESIGN.md (visual_ref) is anchored>`) that a builder renders (convergent-loop.md:187-206, read this session). Coder dispatch prompts and the rollback reverse-prompt are likewise hand-assembled.
- The positive counter-example is in-repo: the 异源 wrapper builds its prompt with a committed, parameterized function (`adversarial_prompt()`, hetero_review.py — live ~:571 post the 2026-09-23 profile-layer landing; cited by symbol to resist line drift).
- The duty already binds: workspace rule 15 / prompt-content-spec L6 — the assembled prompt needs an assert on its text OR a declared coverage note; BOTH wrappers are grandfathered arm (c) with NO assert (spec §5 L6, `docs/prompt-content-spec.md:149`), and ODP-2 records "a future gate could grep for it" (`:212`). Module B lands that future gate: committed builders + assert-on-assembled-text for the same-family spawns. [ANNOTATED 2026-12-28: BOTH wrappers now assert (AC-7 arm (a)) — csr module J (csr ADR #14, 2026-10-08); pd PD ADR #92 (2026-12-28); ODP-2 gate in both self-tests (csr ADR #36); prompt-content-spec v4.]
- Constraint: builders assemble; they do not invent. The prompt CONTENT contract stays the doc's (rule 14 — no unlabelled duplication).

### 3.5 F — same-family findings persistence

- `record-outer` takes `--findings <int>` — an orchestrator-counted integer (loop_state.py:542, read this session); the loop has NO structured findings carrier (`--notes` is unstructured ad-hoc text), and the count is asserted, not derived. The 异源 leg emits findings JSON and stamps `provider_runs[]` telemetry — an audit asymmetry between the two legs of the same ring.
- Sink: persist reviewer findings to the runs dir and derive the count. Near-zero cost; the run-record stops taking the count on faith.

### 3.6 G — self-run-test selector (advisory)

- SKILL.md:20-26 (read this session) discloses the per-GREEN mapped-test run as "agent self-discipline, not a gate" — a PostToolUse hook was considered and WITHDRAWN.
- The mechanical half is codable without a hook: a helper that reads the blueprint's AC→test mapping (the same map `arch_contract_tests.py` gates on) and prints "run these test names for ACs X/Y" (or a `-k` expression) at GREEN. The run itself stays with the Coder; the selector removes the convention-dependence of WHICH tests — on the DECLARED-mapping branch only (SKILL.md:24); the absent-mapping branch stays convention-dependent per SKILL.md:25's honest degrade.

### 3.7 H / U / J — lower tier (exploration-pass-sourced; anchors not re-read this session)

- H — commit-stratification C-pre helper: the isolation step is admitted heuristic ("model/orchestrator-executed"); the C-pre half is git-mechanical and scriptable. Advisory.
- U — budget auto-stamping: `add-budget` deltas are orchestrator-stamped ad hoc; elapsed time is derivable at every loop_state anchor (tokens stay an estimate, disclosed).
- J — debate-loop termination counter (PARTIAL): the zero-new-findings diff / no-movement fingerprint / cap counters are codable, but the same-family leg is an in-process Agent spawn the wrapper cannot drive — only the counter/reconciler half can sink, not the loop.

## 4. Non-adopt (evaluated and rejected — do not re-derive)

- Scripting the verdict dispatch: ADR #33 — "the loop's verdict dispatch (pass / rewrite / rollback / revision-channel) is a SEMANTIC model judgment … not code routing" (design-decisions.md:250, read this session).
- A runner owning the control plane: ADR #14 (`:106-112`) — orchestrator owns scheduling + dispatch + verdict; direct execution is the exception, not a module.
- Auto-running the outer ring from `mark-converged`: ADR #16 Rejected — "mixes concerns — the orchestrator owns reviewer dispatch".
- Standalone-app / SDK / Managed-Agents extraction: ADR #46 (read this session) — "Plugin is the ONLY viable product form for this workspace … Retire the 'Phase 4 = migrate to SDK / Managed Agents' framing"; even `converge.py` extraction is "a library assuming CC present … not a true standalone".
- Local-LLM legs: same as the psv eval — incoai endpoint is smoke-only class (recorded past observation, not re-measured).
- Inner-iteration gate (exploration-pass-sourced): rejected twice per the ADR log (ADR #16, ADR #39(a)) — do not re-derive without re-reading those entries.

## 5. Landing constraints (if built)

- stdlib-only, self-contained per script (ADR #1; the `find_marker_dirs` per-gate duplication is the rule-7 precedent).
- Every new gate/helper conforms to the 越权日志 schema with `coverage` notes on every degrade; heuristic outputs advisory-only, never Blocker (rule 4).
- Rule-5 enumeration audit per capability: SKILL.md Quick Start; install.md gate table + Self-checks list (install.md:141 — SKILL.md itself carries no Self-Checks section); convergent-loop.md mechanism table; role-agent-mapping.md's trigger rows (module T lands on them); arch-contracts.md + extending.md's per-platform/strength rows (module I lands on them); the facade docs — README / USER_GUIDE / GitHub About (advisory, sync human); an ADR per non-obvious module (B earns one — it lands ODP-2); each module ships with an `infra/test/` entry and a battery line.
- The runners/resolvers must stop at mechanics: no reviewer dispatch, no inner-iteration gating, no verdict semantics (ADR #14/#16/#33 boundary above).

## 6. Coverage notes (not verified — honest disclosure)

- This is a research-session output, NOT csr-converged; building any module is outcome-axis — human.
- Read directly this session: SKILL.md:18-28/46-59/148-154/177-224/265-285 (the pre-flight marker tables at :177-224 verified accurate), design-decisions.md ADR #55's root-cause body (:403-405), design-decisions.md ADR #14/#16/#33/#46 bodies, convergent-loop.md:185-208 (the reviewer prompt template), hetero_review.py (`adversarial_prompt` by symbol; live ~:571), loop_state.py:536-548 (`record-outer` argv), plan-driven-mode.md:158-174 (ADR #55 dispatch table).
- Exploration-pass-sourced (an Explore agent's map over 141 files; anchors NOT re-read): the full hooks inventory, per-language gate internals (rust/java sampled by the explorer), `plan_queue.py` wiring line ranges, commit-stratification.md, maturity.md caveats, the stranded loop-state anecdote, module H/U/J specifics. Treat as leads; the value ranking of §3.7 is design reasoning.
- No live session was observed; "orchestrator-invoked" claims about gate sequencing rest on the prose prescriptions read, not on watching a run.
- No code was written or prototyped this session.
