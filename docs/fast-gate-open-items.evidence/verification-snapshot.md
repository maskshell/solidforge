# Verification snapshot — artifact-open-items

Vendored verbatim from the working tree by the committed tool.
Regenerate: python3 skills/cross-source-review/infra/scripts/authority_snapshot.py /Users/solosus/dev/ws-ai/solidforge/workspace/cross-source-review/runs/20261203-openitems-fastgate

## landed ADR #75 — Rejected (d) anchor for C3 (in this worktree, fast-gate-anchor lineage)
### /Users/solosus/dev/ws-ai/solidforge-wt-fast-gate-landing/skills/parallel-development/references/design-decisions.md:554-564
```
## 76. Fast-gate lint verdicts anchor in the PROJECT's expressed standard — explicit skill-minimum select on config-less files; no version pins anywhere (the 114-phantom incident's root repair)

- Context: 2026-12-02/03, a parallel-development convergence loop (task T4) in an ARMED consumer project (`/opt/searxng/kindly-web-search-mcp-server` — `.importlinter.ini` present, arm's L1 Constitution + Gate Toolchain note in its CLAUDE.md, full `.claude/parallel-dev/` machinery) produced phantom lint blocks: the fast-gate hook resolved ruff from the machine PATH (homebrew 0.17.6) while the project's own toolchain ran the uv-pinned 0.15.20, and the project is CONFIG-LESS for ruff (dev dep installed, no `[tool.ruff]`, no ruff.toml). Config-less, both binaries rule by their own zero-config default sets — and ruff 0.16.0 changed those wholesale — "Ruff now enables a much larger set of rules by default (413, up from 59)", ruff's own BREAKING_CHANGES.md, 0.16.0 "New default rules" heading (web-claim-verifier F6-ruff-016-defaults, fetched 2026-12-03, verdict verified; the Astral announcement dated 2026-07-23; membership grounding + caveat in Verification; verified empirically alongside: a bare pyproject is transparent, the expanded defaults fire — I001 among them — and ruff keeps climbing past it to any ancestor ruff.toml). Measured on the incident tree: hook argv on `src/` = 114 findings (65x BLE001, 13x I001, 11x S110, UP/RUF...) vs the project gate's 2; the hook's exact argv on solidforge itself is clean (solidforge is fully config'd — root pyproject selects E/F/W/I/UP/B/SIM, the skill zone's ruff.toml selects E4/E7/E9/F), which is why the incident could only manifest in a config-less consumer project. Artifact-level confirmations: the loop-state fingerprint log carries BOTH the format fingerprint (`tests/harness/anti_flake.py:ruff format`) and the F401 transient (`tests/test_parent_death.py:ruff check: f401 'select' imported`); the plan-driven trio sits untracked in `.system_design/steps/`; the reformat commit ("Reformat the four leftover-issue files to the toolchain style") matches the report's format-half account. An earlier repair attempt — a user-set `SF_<TOOL>_BIN` pin preceding PATH — was REVERTED before commit after review: it fails the zero-user-burden requirement (per-machine shell config), is globally scoped (cross-project contamination), and its `--isolated` supporting argument was partially circular (it proves the binary's defaults contain those rules, not that the real hook runs config-less).
- Root cause, stated as a contract: extending.md (lint_self section) had ALWAYS documented the fast-gate's config-less behavior as "E4/E7/E9/F — what check_python applies to a project with no ruff config". The CODE never implemented that EXPLICITLY — it passed no select, so the verdict standard was "whatever binary the invoking machine happens to hold" (pre-0.16.0 binaries matched the documented set only via their own coincidental defaults — ruff documents [\"E4\",\"E7\",\"E9\",\"F\"] as the revert), and ruff 0.16.0's default-set change turned that latent gap into a 57x divergence. The incident is the always-latent contract-vs-code gap made visible by upstream default changes.
- Decision (v3, after three design rounds with the maintainer — pin/env and arm-scaffold variants rejected en route): (a) `check_python` now passes `--select E4,E7,E9,F` EXPLICITLY when `ruff_config_anchors(file_path)` is false — the predicate walks the ancestor chain for a LINT-BEARING table — ruff.toml/.ruff.toml with `[lint`, a pyproject with `[tool.ruff.lint`, or a `[tool.ruff]` section carrying dotted lint.select/ignore keys (bare AND format-only pyprojects are transparent, mirroring and deliberately extending ruff's verified climb — csr round-1 F1: a format-only config anchors ruff itself, whose lint set would then be the binary's defaults); the select equals the skill's own `ruff.toml` philosophy (real-bug-catchers, no style churn) that `lint_self.py` already holds the skill to — dogfood-consistent, and it restores the documented contract with an explicit flag upstream defaults can never drift again. (b) A config'd file keeps today's behavior — ruff discovers the project's config, mirroring project intent (the `check_web` eslint precedent: config presence gates enforcement). (c) Format keeps its block EVERYWHERE (config-less included): format has a canonical answer and the incident tree shows projects acting on it (the reformat commit); its remediation text now says to run the PROJECT's pinned formatter (`uv run ruff format`), not the PATH binary. (d) Nothing is version-pinned anywhere: PATH binaries float at the machine's will, project locks upgrade at the project's will, and the one anchored thing — the minimum select — ships with the skill and changes only via skill releases. A project wanting stricter lint writes its own config; the hook automatically mirrors it.
- Why this shape: the hook's authority must be borrowed from a standard the project actually expressed or actually received — a machine-accidental default set is neither, so ruling by it violates rule 4 (heuristics are advisory, never Blocker — "a Blocker must be a real violation, not a guess") in both the severity and block dimensions (L1's machinery returns such work for rewrite). The minimal select (E4/E7/E9/F) is the narrow band where enforcement needs no project opt-in (F821 undefined names / F401 unused imports are near-universal defects, not opinions); everything opinion-flavored (BLE/S/UP/I/RUF — 112 of the incident's 114 findings) leaves the config-less verdict entirely. The anchoring principle generalizes the two standing scope-reduction precedents to the standard dimension: ADR #59 (scratch-file findings fed the breaker; the fix was scope reduction, not agreement machinery — the spatial dimension) and ADR #54 (the rust edition must be DERIVED from the file's nearest manifest — a hardcoded edition was a systematic false-positive generator — "gate truthfulness cuts BOTH ways (a phantom Blocker is as contract-breaking as a fake green)", ADR #54's own heading wording — the identical anchoring shape in the version dimension).
- Verification (all recorded 2026-12-03): V1 acceptance — hook argv + explicit select (0.17.6) vs project gate (0.15.20) on the incident `src/`: 2 == 2, IDENTICAL rule codes (F401, E731); the phantom class is gone and the survivors are version-stable. V2 — bare pyproject: expanded defaults fire on it AND ruff climbs past it to an ancestor ruff.toml (both verified in temp fixtures); the predicate mirrors exactly these semantics. V2-addendum (found during incident-tree regression): ruff 0.17.6 ALSO falls back to the CWD's discovered config for anchorless files — the same consumer file scores 14 findings from a neutral cwd (pure defaults) vs 10 from a solidforge cwd (solidforge's root pyproject: line-length 100 + SIM leak in). The explicit select neutralizes this too: a CLI select overrides any cwd-fallback config, so the config-less verdict is the skill minimum regardless of where the hook process happens to run from; the predicate deliberately ignores the cwd (a stray config from outside the project must not become the project's standard — the gate is an intent detector for the PROJECT, not a ruff-discovery replica). V4 — explicit-select cross-version: 0.17.6 vs 0.15.20 identical findings on the incident tree. V4b (residual, quantified) — `ruff format --check` cross-version: 25 vs 1 files tree-wide; accepted because format findings are self-healing, at most one per file, and the remediation now names the pinned formatter; a version-skewed reformat can churn but cannot spiral into adjudication. The operator's session report (chat-only, uncommitted) contributed the per-file 32 count — not re-verifiable and non-load-bearing (the mechanism is reproduced and bounded independently at tree scale). The 0.16.0 facts ARE now primary-sourced (web-claim-verifier, fetched 2026-12-03): BREAKING_CHANGES.md "413, up from 59"; announcement dated 2026-07-23 (https://astral.sh/blog/ruff-v0.16.0); BLE001/S110/I001 zero-config membership grounded in the official Default Rules page (https://docs.astral.sh/ruff/default-rules/ — LIVE page, not version-pinned: the pinned path 404s; supporting chain = the 0.16.0 entry designates that page as the change's full listing and the old set provably excluded all three codes). Corroborating design datum from the same fetch: ruff itself documents the old defaults as revertable via ["E4","E7","E9","F"] — exactly this ADR's minimum select.
- Rejected: (a) user-set binary pins / env overrides (`SF_<TOOL>_BIN` first, arm-written manifests later) — user-maintained environment violates the zero-burden requirement; manifests add a committed-vector hole (a hostile repo pre-committing the manifest re-opens the 2026-09-03 execute-repo-committed-binaries class) needing an untracked-guard, and any pin/manifest goes stale (an UNRECORDED in-session maintainer directive, 2026-12-03 — no committed doc carries the ruling; the nearest standing record BY STRUCTURE is ADR #64's supersession of the pinned-version local-first preference by the opt-in contract — a different tool domain (tsc/vitest), the same supersession shape; cursor-seat triage n=5 sharpened this attribution); (b) arm scaffolding a `[tool.ruff]` standard into projects — a new staleness/shadowing point (never-clobber freezes it; pyproject is project-owned skin), superseded by keeping the standard in the skill where it upgrades with releases; (c) flipping opt-in precedence / hook runs `uv run ruff` — re-opens the repo-trust vector the 2026-09-03 fix closed; (d) demoting the fast-gate lint half to advisory wholesale — abandons the ANCHORED teeth that survive this fix; (e) machine-default enforcement (status quo ante) — the incident itself.
- Residuals, honestly: (1) F401 mid-edit transients remain in the ANCHORED modes (PostToolUse sees the import land before its use) — constructively unavoidable at per-edit granularity; the live fingerprint evidence sits in the incident loop-state. Open policy item for the maintainer: keep as-is, or move lint to a non-blocking PostToolUse context channel (feasibility on the pinned CC hook surface unverified — V3), or HEAD-diff verification (rejected for per-edit cost). Lint keeps block semantics in THIS change. (2) Format cross-version style drift (25-vs-1 measured on the incident tree) — documented, remediation guidance mitigates. (3) `check_web`'s eslint config check is project-root-level only (not ancestor-walking) — pre-existing coarseness, noted not fixed here.
- Ripple (rule 5): `fast_gate.py` (`ruff_config_anchors`, `RUFF_MINIMUM_SELECT`, check_python branch, ANCHORING docstring section, format remediation text); `smoke_gates.py` (`smoke_fast_gate_anchor` — four probes: config-less opinion passes, real bug blocks, config mirror blocks, format-only config does not anchor (csr round-1 F1)); `extending.md` lint_self section (the stale "ruff's default rule set" premise replaced by the explicit-select contract — the sentence this ADR proves was always the intent) AND the sibling echo in the skill's own `ruff.toml` header comment (same premise, csr round-1 F3) AND the file's dispatch-trap premise (implicit else-to-check_web description vs the landed explicit-elif + safe-else shape — PRE-EXISTING drift, fixed in passing, csr round-4 F3; the facade-ripple-gap class); `hooks-reference.md` fast_gate row; install.md fast-gate description; facade audit: README/USER_GUIDE (+ zh twins) — advisory. Tests: smoke_gates ALL PASS incl. the new anchor probe; full rule-1 battery green on the branch.
- Sibling history: an earlier `SF_<TOOL>_BIN` ADR entry under this number was drafted on main and REVERTED uncommitted before landing (2026-12-03, maintainer ruling: solve by mechanism, not user-maintained environment) — this entry supersedes it; no committed record of the pin design remains, and its critique is preserved in Rejected (a).
```

## fast_gate.py with the anchored select (C1's implementation context)
### /Users/solosus/dev/ws-ai/solidforge-wt-fast-gate-landing/skills/parallel-development/infra/hooks/fast_gate.py:46-60
```


RUFF_MINIMUM_SELECT = "E4,E7,E9,F"

# Breaker-feed exemption (ruling 1 of docs/fast-gate-open-items-decision.md,
# ADOPTED 2026-12-04; ADR #76 provisional): the F family's UNUSED-BINDING
# rules are exactly these four (43-code F-family enumeration, fetched
# 2026-12-03, vendored at docs/fast-gate-open-items.evidence/
# R5-F-family-sweep.json). Each flags a symbol that is merely not-yet-used or
# not-yet-removed in a mid-sequence state and self-heals when the multi-edit
# sequence completes — the finding still BLOCKS its edit (the model
# self-corrects immediately; teeth intact), but its fingerprint no longer
# feeds the thrashing breaker. Accepted cost, disclosed in the ruling: the
# rule-code predicate cannot observe sequence completion, so a GENUINELY dead
# binding of these codes also stops accumulating breaker signal — the block
```

## frozen-queue contract — plan-driven-mode.md (C4 authority structure)
### /Users/solosus/dev/ws-ai/solidforge-wt-fast-gate-landing/skills/parallel-development/references/plan-driven-mode.md:36-40
```
Two artifacts, cleanly separated:

- **Frozen structure** = the markdown queue file (`docs/plan-queues/<name>.queue.md`), read-only guarded (revision channel only). Holds the immutable plan interpretation.
- **Mutable status** = `<project>/.claude/parallel-dev/plan-queue-state.json`, owned by `plan_queue.py`. Holds per-item progress + breaker counters only — never duplicates structure.

```

## arm GITIGNORE_ENTRIES — runtime state only (C6)
### /Users/solosus/dev/ws-ai/solidforge-wt-fast-gate-landing/skills/parallel-development/infra/install/arm.py:393-403
```
GITIGNORE_ENTRIES = [
    ".claude/parallel-dev/loop-state.json",
    ".claude/parallel-dev/runs/",
    # different-family secrets: .env (the user's app env) + .env.solidforge (the Solid Forge
    # secrets file) hold provider tokens, never committed. The negations below
    # un-ignore the committed placeholders (no real tokens) — defensive against
    # projects whose own .gitignore uses `.env.*` (which would match .env.example
    # + .env.solidforge.example).
    ".env",
    ".env.solidforge",
    "!.env.example",
```

## workspace rule 4 — heuristics advisory (C1/C8 principle)
### /Users/solosus/dev/ws-ai/solidforge-wt-fast-gate-landing/CLAUDE.md:46-46
```
## 4. Deterministic inner ring; heuristics are advisory, not Blocker
```

## vendored CC-hooks research record (C2/C7 mechanism of record)
### /Users/solosus/dev/ws-ai/solidforge/workspace/cross-source-review/runs/20261203-openitems-fastgate/authority/cc-hooks-research-record.json:1-16
```
{
 "source": "claude-code-guide subagent, fetched 2026-12-03 from code.claude.com/docs (hooks.md, hooks-guide.md, settings.md, settings-reference.md, plugins/components.md, plugins/loading.md)",
 "Q1_additionalContext": {
  "answer": "PostToolUse supports non-blocking advisory context: exit 0 + hookSpecificOutput.additionalContext (10k-char cap per field; over-cap -> session-dir file path + 2k preview, no raise knob); reaches the model as a system reminder next to the tool result; REPLAYED on --continue/--resume rather than re-run (staleness caveat); plain-text stdout on PostToolUse exit 0 does NOT reach the model.",
  "quote": "\"hookSpecificOutput\": { \"hookEventName\": \"PostToolUse\", \"additionalContext\": \"...\" } (verbatim shape, hooks reference)",
  "exit2": "PostToolUse exit 2: 'Can block? No \u2014 Shows stderr to Claude; the tool already ran.'",
  "exit0_stderr": "'Claude never sees stderr from a hook that exits 0.'"
 },
 "Q2_hook_disable": {
  "answer": "NO per-hook disable: doc-quoted 'There is no way to disable an individual hook while keeping it in the configuration.' Coarse levers only: disableAllHooks (all-or-nothing; also kills statusline + @ command), enabledPlugins per-plugin false (kills the plugin whole), managed-scope switches. The only in-repo lever is plugin-author-built conditional execution (env-var guard inside the hook command; or an `if` field authored inside the plugin's own hooks.json).",
  "quote": "'There is no way to disable an individual hook while keeping it in the configuration.'"
 },
 "Q3_bounds": {
  "answer": "PostToolUse command-hook timeout default 600s (per-handler `timeout` field overrides; no documented max; timed-out hook canceled, output discarded). JSON fields capped at 10k chars each. Exit-0 stderr reaches neither model nor transcript (debug log only).",
  "quote": "'A timed-out hook is canceled and its output discarded'"
 }
```
