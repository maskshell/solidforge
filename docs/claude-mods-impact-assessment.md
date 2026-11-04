# Claude Mods (function hooks) — impact assessment for the solidforge plugin

> Status: CSR-CONVERGED (2 rounds, both clean; record: `claude-mods-impact-assessment.convergence-record.json`; run dir `workspace/cross-source-review/runs/20260924-190140-claude-mods-impact/`, gitignored). Migrate / adopt / build decisions are outcome-axis, human. Intersects the registered build candidates of `docs/pd-programmability-evaluation.md` §2 (module letters I/P/T/B/F/G/H/U/J — the full registered set of build candidates for sinking session-side orchestration mechanics into local deterministic code; G and H/U/J are advisory-tier registrations. The evaluations register value forms and prereqs, NOT languages; the Python-language authority is ADR #1, stdlib-only infra — design-decisions.md).
> Sources: primary = the `anthropics/claude-code` repo `mods/` tree, issue #91870, and docs-site absence checks (through CC 2.1.281), all fetched this session. Secondhand items are flagged inline and carry no load.
> Short answer: a mod IS a plugin — the plugin form (ADR #46: the plugin is the only viable product form; no standalone) is reinforced, not threatened. Function hooks offer solidforge faster glue and one genuinely new capability (UI panes); the load-bearing machinery (deterministic gates, on-disk state, run-records) gains nothing semantic and loses auditability and robustness. Verdict: do not migrate. The hot-loop gates are excluded from migration unless four preconditions land (§5).

## 1. What Claude Mods are (verified 2026-09-24)

Definition (issue #91870 body, "Community Update: Sep 9, 2026" section, verbatim — web-verified this session; author speaks as Anthropic internal, affiliation not badge-confirmed): "A mod is just a plugin that uses function hooks, nothing is changing there."

- A mod is a normal Claude Code plugin (`.claude-plugin/plugin.json`, marketplaces, install flow unchanged) whose behavior lives in a hooks module: one `register(on, options)` entry hooking engine events as functions `($, e, next)`.
- File shape per built-in mod: `.claude-plugin/plugin.json` + `hooks/hooks.json` with a `modules` key (e.g. `"modules": ["./register.ts"]`) + TypeScript under `hooks/` typed against `claude-code` declarations.
- Classic command hooks coexist in ONE unified event pipeline: classic hooks surface as `classic.*` events; no deprecation timeline exists in any official source.
- Event space: ~80+ named events (`session.*`, `turn.*`, `prompt.section`, `prompt.submit`, `skill.prompt`, `tool.register`, `tool.call`, `tool.describe`, `command.run`, `agent.spawn`, `ui.*`, `fs.*`, `process.run`, `store.*`, `model.complete`, `engine.create`, …) plus `on("*")` wildcard. (`tool.describe` attested by sec-default's what-it-hooks list; `fs.*` is the file surface — read and write — per the same list.)
- Middleware semantics: pass (`next(e)`), rewrite, refuse (`{ deny }`), answer (`{ value }`).
- Five tiers, outermost first: `prepend` (admin-managed plugins) > `user` (person-installed — where solidforge seats) > `append` (admin defaults) > `builtin` (bundled) > `core` (engine).
- Runtime: in-process TypeScript on Bun (staff claim: p99 50μs per hook). Module environment has NO Node/DOM/`require`; every side effect goes through `$`, where an outer tier can audit or withhold it.
- Four built-in mods ship inside the CC binary, source published as-is:

| Mod | What it does | Note |
| --- | --- | --- |
| `sec-default` | Keeps an organization's classic hooks, managed prompt content, settings, tool policy out of user-tier plugins' reach; adds no policy of its own | Seated first in prepend tier on managed-settings / Team / Enterprise machines |
| `diff` | `/diff` pane beside the transcript, refreshed on edits / commands / finished turns | The shipped 2.1.260 pane is still the hard-coded built-in; mod version not yet swapped in (Sep 23 staff comment) |
| `telemetry` | Adds the `$.telemetry` noun (`log`, `mark`) via the `engine.create` fold | Sends nothing where CC analytics are off |
| `agents-md` | AGENTS.md support | Added Sep 18; matches CHANGELOG 2.1.277 "Added AGENTS.md support" |

- Maturity: EARLY ACCESS on three axes at once:
  - enable gate: `CLAUDE_CODE_ENABLE_FUNCTION_HOOKS=1` (acknowledged Sep 9); whether third-party modules still need it in 2.1.281 is not stated officially
  - documentation: the docs site has NO mods / function-hooks page (docs map, llms.txt, hooks-guide checked; hooks-guide documents only command / prompt / agent / HTTP hooks)
  - stability: the published declarations state the surface "may change between releases without notice"
- No `claude mod` CLI; no marketplace listing for mods; a third-party mod installs exactly like any plugin, because it is one.
- Timeline: issue #91870 opened 2026-09-03 (proposal); 2026-09-09 named "Claude Mods" + source published; 2026-09-18 `agents-md`; declarations header "Written by Claude Code 2.1.277".

## 2. solidforge surfaces that touch what Mods change

- The plugin layout (`.claude-plugin/plugin.json` + `hooks/hooks.json` classic + 23 agents + 1 command + 5 skills) is unchanged in validity — mods reuse exactly this shape.
- The three hot-loop hooks stay classic command hooks: PreToolUse (`Edit|Write`) → `blueprint_guard.py` + `counters.py` (timeout 5s each); PostToolUse (`Edit|Write`) → `fast_gate.py` (timeout 20s) (read this session).
- `plugin_layout.py:148` reads only `data.get("hooks", {})` — a sibling `modules` key would be IGNORED, not rejected; no self-gate breakage, and no visibility either (read this session).
- Enterprise deployment note (public-snapshot users): on managed-settings / Team / Enterprise machines, org tiers outrank the user tier — solidforge's hooks and its 23 scoped agents (`agent.offer` / `agent.spawn` are hookable) can be shadowed or refused by org policy. That is tier semantics working as designed, not a solidforge bug. Whether such a shadowed/refused hook is OBSERVABLE to the session (does anything report that a gate did not run?) is unverified — §7 carries it as an unclosed rule-3 surface.

## 3. Enhancement inventory (capability × solidforge landing point)

| Function-hook capability | Enhancement for solidforge | Assessment |
| --- | --- | --- |
| In-process execution (p99 50μs claim) | Saves ~3 Python interpreter spawns per Edit/Write | Real but immaterial. Estimate (authoring-session, not benchmarked): 0.1–0.25s saved per edit vs 10s+ LLM turn latency (<3%). The gates' cost is the linter subprocess (ruff etc.), which survives migration — only the glue layer gets faster |
| `agent.spawn` interception | Could enforce the ADR #55 dispatch table at engine level (ADR #55 = the (platform, DoD-shape) → `subagent_type` table in plan-driven-mode.md step 4, whose recorded root cause was a dispatch formula drifting in an unloaded doc) | Capability NOT new: a classic PreToolUse hook with matcher `Task` receives `tool_input` on stdin and can block the call today — via exit code 2 or `hookSpecificOutput.permissionDecision: "deny"` (hooks-guide.md, fetched this session; the top-level `decision: "block"` shape belongs to PostToolUse/Stop, NOT PreToolUse; `subagent_type` is the Task tool's input field per this workspace's own dispatch table). And module T's registered form is deliberately query-not-enforcement ("the orchestrator queries, never remembers") per ADR #14 (orchestrator owns the control plane) — engine-level enforcement would require overturning that ADR first |
| `$.store` persistent KV | Could replace loop_state.py's on-disk JSON | NEGATIVE. State leaving disk makes it unreadable by the Python side (plan_queue.py, loop_state.py's run-record rollup, multi-run views — NOT converge.py, which deliberately reads no loop-state) and by the orchestrating session — exactly the observability and audit surface this state serves: ADR #69 (execution observability, multi-run status view) and ADR #11 (append-only run-record audit, realized in loop_state.py build_run_record) |
| `ui.*` panes (the `diff` mod pattern) | Live pane rendering convergence-loop state; alternative form for the run-progress sidecar | The ONE genuinely new capability classic hooks cannot do. Presentation layer; outcome-axis value; the existing sidecar works |
| `prompt.submit` / `prompt.section` / `skill.prompt` | Engine-internal injection point for runtime-assembled prompts (module B hosting) | No semantic gain beyond module B's own registered landing: the assert branch of rule 15 (text assert on assembled prompts) does not exist today — rule 15 is a disjunction (text assert OR a declared coverage note), and the wrappers sit on its coverage-note branch (grandfathered arm (c)); same-family spawn prompts are hand-assembled — and module B already registers landing the assert branch as local deterministic code (its registered value form, pd-programmability-evaluation.md §2; language pinned by ADR #1 stdlib-only, not by the evaluation); engine-internal hosting adds nothing on top of that landing |
| `model.complete` / `model.classify` interception | — | Narrow, not nil: the different-family leg is itself a Claude Code subprocess (`claude -p` with an injected provider profile — ADR #40(a): the subprocess inherits SKILL.md, hooks, skills, MCP), so the boundary is the injected provider/model and per-process scope, NOT a different harness. Whether function hooks load in that headless subprocess (enable-flag propagation through `--settings`) is unverified (§7); and intercepting the adversarial leg's model stream from inside the plugin would couple the loop to itself — the wrappers' determinism is the point. No adoption value |
| `on("*")` audit / `$.telemetry` | Execution telemetry rows | Duplicates the run-record discipline; adds a layer to the hot loop for no load-bearing output |
| `claude plugin test` / `claude plugin validate` | Behavior-level self-gates on the real engine loading path | Testing kit is module-oriented (tests get `$` and `on`); whether it covers a classic-hooks-only plugin is UNVERIFIED. Candidate only if modules ever land |

Net: the enhancement concentrates in ergonomics (fast, typed, no stdin JSON) plus one real new territory (UI panes). No semantic backbone component — gates, state, records — gets stronger; `$.store` and fail-open make two weaker.

## 4. Migration cost

- Fail-open vs rule 3 (never silently green): unhandled function-hook errors make the engine route AROUND the hook. `fast_gate.py`'s silent-pass-on-missing-tool is a CHOSEN, disclosed degradation (out-of-project-root files are not gated — ADR #59 — and the arm report states which gate tools can actually execute); engine-level fail-open is unchosen — a hung gate equals no gate, which is the fake green rule 3 forbids. No fail-closed option exists or is on any stated roadmap.
- No incremental path: the module environment has no Node / `require`, so a thin TS adapter over the existing Python is impossible — migration means rewriting all three gates plus the `detect_toolchain` / `loop_state` wiring in TS. Calling back into Python via `$.process.run` adds a layer over today's subprocess model (in-process hook → subprocess), strictly worse.
- Early-access triple instability (§1) applied to the product's deterministic backbone: flag-gated for users, zero official docs, no-notice API changes — every CC upgrade could break the gates.
- Discipline conflicts: ADR #1 (stdlib-only Python infra) broken by a node/bun dependency; rule 7 (mirror the closest exemplar) — no TS exemplar exists in the workspace; dual-language hot loop.
- Public-snapshot user burden: on the CC-version/flag axis, the classic command-hook form needs no per-installer compatibility matrix where a mod form adds one (version + enable flag). This is not an "everywhere" claim — org tiers can shadow user-tier hooks on managed machines (§2).

## 5. Verdict

- The registered programmability modules (I/P/T/B/F/G/H/U/J in `docs/pd-programmability-evaluation.md` §2) land as Python — per ADR #1 (stdlib-only Python infra, design-decisions.md), not per the evaluations, which register value forms and prereqs, not languages. Host language is an implementation detail, and function hooks hold no implementation advantage for gates (§3 row 1).
- The one real increment — UI panes: IF run-progress live visualization becomes a product requirement (human decision), build a small standalone observability mod that reads the LIVE surfaces — loop-state `events[]` (ADR #11's append-only event log) or the ADR #61 progress sidecar (`progress.jsonl`) — for the live view, and run-records (terminal aggregates) for the post-hoc view, via the `fs.*` surface (sec-default's pass-through list names `fs.*` as the hookable file surface). No gate logic, no state writes; fail-open is harmless to a read-only display. This is the only recommended shape of adoption. Its feasibility premise — `fs.*` reads available at user tier under the enable flag — is unverified (§7).
- The hot-loop gates (`fast_gate` / `blueprint_guard` / `counters`) are PERMANENTLY excluded from migration unless four preconditions all land:
  - an official docs page for function hooks exists (stabilization signal)
  - a stable-API commitment replaces "may change without notice"
  - default-enabled (the `CLAUDE_CODE_ENABLE_FUNCTION_HOOKS` flag retires)
  - a fail-closed semantics option exists (hard precondition; currently not even roadmap'd)

## 6. Watch triggers (recheck on CC release notes / issue #91870 activity)

- Issue #91870 progression — staff stated intent to migrate further built-in features to mod form.
- A function-hooks page appears on the docs site.
- `CLAUDE_CODE_ENABLE_FUNCTION_HOOKS` retires (modules load by default).
- The `mods/` declarations header drops "may change between releases without notice" (an API-stability statement appears) — §5 precondition 2 made observable.
- Fail-closed semantics appear for hook errors.

## 7. Coverage notes (honest disclosure)

- Timing figures (interpreter-spawn savings, turn-latency share) are authoring-session estimates, not benchmarks.
- `claude plugin test` / `validate` coverage of a classic-hooks-only plugin: unverified.
- Whether third-party modules still require the enable flag in CC 2.1.281: not stated in any official source fetched.
- Secondhand, non-load-bearing: a community catalog (claudemods.ai) and an unfetchable Pluto Research piece on function-hook security risks. None is relied on above. The neurycode naming-date summary was secondhand CORROBORATION only — the naming itself is primary and web-verified this session (issue #91870 body, "Community Update: Sep 9, 2026" section; the verdict packet is carried in this doc's convergence-record).
- Enterprise shadowing observability: whether a user can DETECT that org policy shadowed/refused a solidforge hook (anything reporting "a gate did not run") is unverified — an unclosed rule-3 surface for public-snapshot enterprise users.
- The observability mod's file-read path: `fs.*` existence is attested (sec-default's what-it-hooks list), but its availability at user tier under the enable flag, and the exact read noun, are unverified premises of §5's adoption shape.
- The `$`-noun surface: `$.store` persistence scope/visibility and `$.process.run` existence/shape are externally attested only (mods/ tree, issue #91870); the repo holds no fetched capture — §3's `$.store` verdict and §4's no-incremental-path argument depend on them.
- Function-hook loading in the different-family leg's headless subprocess (`claude -p` + injected `--settings` profile): unverified — the §3 model.* row's boundary statement rests on ADR #40(a)'s substrate record, not on a loading test.
- Local environment checked: CC 2.1.281 (`claude --version`).

## Sources

Primary (fetched this session):

- https://github.com/anthropics/claude-code/issues/91870 — proposal (Sep 3), naming + commitment update (Sep 9), staff comments
- https://github.com/anthropics/claude-code/tree/main/mods — built-in mods source; `mods/README.md`, `mods/sec-default/README.md`, `mods/diff/hooks/hooks.json`
- https://code.claude.com/docs/en/claude_code_docs_map.md and https://code.claude.com/docs/en/llms.txt — mods / function-hooks absence verified
- https://code.claude.com/docs/en/hooks-guide.md — only command / prompt / agent / HTTP hooks documented
- https://code.claude.com/docs/en/changelog.md — verified through 2.1.281; no mods / function-hooks entries
- https://code.claude.com/docs/en/cli-reference.md — no `claude mod` CLI
