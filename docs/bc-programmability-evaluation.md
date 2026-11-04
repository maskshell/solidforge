# blueprint-crafting programmability evaluation — which pipeline slices can move from session orchestration to locally-written deterministic code

> Status: CSR-CONVERGED (8 rounds, r7+r8 clean; record: bc-programmability-evaluation.convergence-record.json). Whether to BUILD any module is outcome-axis — human. Whether to BUILD any module is outcome-axis — human. Companion to `docs/psv-programmability-evaluation.md` (the frame; read it first) and `docs/prior-art-search-programmability-evaluation.md` (module-letter convention: shared letter = shared concept). Prime rule: `A′` reuses psv-A's letter with a bc-specific sense (run-input staging is the psv A/D ANALOG, not psv-A itself — §3.6) — the only primed id in this doc.
> Question evaluated (maintainer, 2026-09-22): can part of `blueprint-crafting` (bc) be implemented as a locally-written application — standalone deterministic code instead of session-orchestrated acts?
> Short answer: bc's single-command core is strong (`produce.py` chains inner ring → verdict → freeze; exit code = process_converged — verified against source; the family-comparative half — this doc's §1 stage decomposition vs the sibling frames' — is evaluation-flavored, not cross-audited (each sibling claims its own superlative under its own metric)). The programmable residue is NOT composition — it is (a) the pre-freeze self-check that exists only as prose, (b) two input-validation holes that let PARSEABLE-BUT-SCHEMA-INVALID input reach `process_converged=true` silently (a syntactically unparseable file crashes loudly at json.load — the silent path is shape-invalid: non-dict findings count as zero blockers), and (c) a live agent-output/schema drift. Two of these are silent-green-class holes (rule 3), which is why they outrank convenience modules here.

## 1. What was evaluated (decomposition by implementation nature)

| Pipeline stage | Current implementation | Nature |
| --- | --- | --- |
| Activation / Scope Guard | consuming model; surface statically validated by trigger_check (exploration-sourced row — see §6) | semantic routing |
| Author artifact + plan-model + anchors | orchestrating session following prose (SKILL.md:53-55) | semantic authoring + a codable normalization step |
| Pre-freeze cross-section self-review | orchestrating session, BY HAND — "grep every cross-section storyline in all its word forms, across every file it touches" (SKILL.md:53) | codable sweep executed as prose |
| Research sourcing | spawned `solidforge:researcher` agent; "the loop places it into `plan_model[\"research\"]`" — placement is a manual act (SKILL.md:73) | semantic + a codable placement/validation step |
| Inner ring → verdict → freeze | DETERMINISTIC — `produce.py` (chains constraints_check / research_constraints → verdict.emit → freeze as library calls) | already local deterministic code |
| Outer ring | spawned `solidforge:plan-reviewer`; session saves findings.json, re-runs `produce.py --outer` (SKILL.md:59) | semantic review + a codable input-validation step |
| Spec re-open (pd-side wrong-seam escalation — its blueprint-defect flag or pre-freeze refusal report names the spec AC, per SKILL.md:125-126) | orchestrator-adjudicated trigger; re-open mechanics = prose conventions (SKILL.md:125-128) | mixed; mechanical halves PARTLY carried — the fenced-block parse exists (plan_model.parse_queue_items, five live call sites); the structural DIFF and spec-version parse/bump are absent (§3.8) |

Existing ring (verified this session): `constraints_check.py` (anchor completeness with the provenance branch — heuristic miss → coverage note, author-supplied gap → Blocker, `:62-92`; authority-chain membership, `:95-108`; resolve-now ODP resolution check, `:110-128`), `verdict.py` (two-field verdict, `rightness` constant; the blocker-count definition `_blockers` at `:28-33`, called in emit), `freeze.py` (writes the queue, the run-record, plus research when the plan-model carries a research sub-object — two-plus-one-conditional, `:102-147`), `produce.py` one-command composition, `normalizer.py` (CLI is "for inspection" only, `:15-17`).

## 2. Verdict

Eight programmable modules, ranked by value (verdict `register` = recorded in THIS doc as a build candidate; when a build is approved, its intake is a blueprint-crafting iteration plan's frozen queue — no such ledger exists today for these candidates; registering commits no code and no schedule; build/no-build stays outcome-axis, human).

| Module | Verdict | Value form | Prereq |
| --- | --- | --- | --- |
| S — cross-section desync checker (§3.1) | register, highest value | the ADR #20-reserved FUTURE inner-ring; the dominant late-round csr defect class | none |
| V — outer-findings validation at verdict.py's findings intake (§3.2) | register | closes a silent `process_converged=true` hole for BOTH produce-path and direct-emit callers (rule 3) | none |
| M — runtime plan-model schema validation (§3.3) | register | cheap enabler; makes R's drift visible | none |
| R — researcher placement adapter (§3.4) | register | closes a LIVE agent-output/schema drift | M |
| L — authority-chain existence check (§3.5) | register | dead `dod_ref` doc detection | none |
| A′ — run-input staging (§3.6) | register | psv A/D analog; re-auditable runs | none |
| N — normalize materialization subcommand (§3.7) | register | removes the last hand-shaped step | none |
| O — re-open mechanics (§3.8) | register | `spec-version` parse/bump + structural-identity diff | none |

## 3. Per-module value research

### 3.1 S — cross-section desync checker (the ADR-reserved landing)

- Today the pre-freeze self-check is prose: "grep every cross-section storyline in all its word forms, across every file it touches — restated enumerations and term variants are the findings this check exists to prevent" (SKILL.md:53).
- The skill's own ADR reserves exactly this landing: Rejected (a) of the clean-cut ADR — "duplicate-enumeration and terms-section checks are greppable candidates, but landing a checker without its test gate would fake green; listed as FUTURE inner-ring (outer-ring checklist item until a checker + test exist)" (design-decisions.md §20 Rejected (a)).
- Value basis (the ADR's own Context at design-decisions.md:147): "the dominant late-round defect class is cross-section desync" (the ADR's Context itself attributes the class to csr's 26-run corpus study; SKILL.md:53 restates it with the qualifier) — the checker attacks the defect class at authoring time, before csr pays per-round for it.
- Landing condition is the ADR's own: a checker + test PAIR, else it is the fake-green the ADR rejects. Heuristic output is advisory (rule 4).

### 3.2 V — outer-findings validation at verdict.py's findings intake

- The hole: `verdict.py` counts `severity=="blocker"` dicts and nothing else — no schema validation, no `outcome_axis_respected` check (file read in full — it runs to :101; the counter at :28-33, emit at :36-77, main's own bare json.load at :83-84); `produce.py` `json.load`s the findings file bare (`:81-88`). A parseable-but-out-of-contract findings file yields `process_converged=true` silently (unparseable files crash loudly at produce.py:84-86's bare json.load; the silent case is shape-invalid input — non-dict entries count as zero blockers).
- The fix: validate the outer findings against the committed review-findings schema and gate on `outcome_axis_respected` BEFORE verdict computation. ENFORCEMENT LOCUS: verdict.py's FINDINGS INTAKE — a shared validator called by `emit` itself, so DIRECT-emit callers (end_to_end.py:76, run_record.py:91 — they call verdict.emit directly and never enter the produce pipeline) are covered; produce.py remains the CLI entry, not the gate's home. A schema-invalid findings file must fail loud (refuse, exit non-zero), not converge. LANDING SCOPE carries the existing-corpus repair: produce_goldens.py:170-173 feeds an inline minimal outer-findings fixture (severity+kind only, no outcome_axis_respected) and asserts exit-0 — the very shape V rejects; V's landing scope follows a SWEEP RULE: every emit caller's outer fixture must gain the schema-required keys — the affected set spans both shape classes (severity+kind-only: produce_goldens.py:170-173, end_to_end.py:51-55, run_record.py:42-44/:87-88; findings-empty: produce_goldens.py:203-208, run_record.py:66/:108/:144 — check_field_isolation's green/red DoD rides :108) AND two further repairs: the root `coverage` key — carried by five of the eight fixtures (end_to_end.py:54; run_record.py:44/:66/:89/:144; the other three carry no such key) — must go (or the schema gains it): the closed shape rejects unknown keys — NOTE the fixture key is the EMPTY literal in all five carriers (real findings files carry no root-coverage at all), so the deletion breaks nothing live; the durable carrier for a disclosed-gap channel is the root-coverage STRING ARRAY (schema-gains form) — severity=coverage findings are ALREADY uncarried by any outer surface today (the inner side's analogue is §6's dropped-warnings seam); and the OUTER-NOT-RUN shape (run_record.py:130's `outer={}`; freeze.py:121's `outer or {}` routes it through every produce-path run) is EXEMPT — verdict.py:44's `outer_ran` treats findings-less outer as not-run and the test's DoD asserts exactly that, so the validator must exempt it, not reject it. Named here so the rule-1 consequence is not discovered at battery time.
- This is the same silent-green class rule 3 exists for — the deterministic core trusts an unvalidated LLM-shaped input on the path to its top-line signal.

### 3.3 M — runtime plan-model schema validation

- `produce.py:81-88` `json.load`s the plan-model without validation; the stdlib validator (`infra/test/plan_model_schema.py`) runs only in tests; SKILL.md:55 enforces by prose ("author against the schema directly").
- Locus, mirroring V's intake reasoning: validation inside freeze.freeze() — the TRUE shared seam (both produce.produce(), which receives the already-loaded dict and passes it through, and freeze's own CLI at freeze.py:163-165 enter there). The freeze-CLI residual is named explicitly: that path passes outer=None so it cannot reach process_converged=true — the headline hole-closing claim survives either way. The validator's HOME must move (or be rule-7 duplicated) into infra/scripts/ — no deployable-layer validator exists today (the stdlib one lives in infra/test/, which §5's scripts-layer location cannot import) — then one call at the seam. Cheap, and it is the visibility precondition for R (the drift below is invisible today precisely because nothing validates at runtime). Failure semantics, same fail-loud rule as V's — AND the same corpus-repair duty: at least one in-repo plan-model artifact fails the schema today, so M's landing scope carries the repair (or states the artifact's grandfathering), mirroring V's sweep — constraints_check.py:52-57 confirms today's silent pass (no artifact_type → coverage note, `passed` stays True), and the hole only closes if M refuses.

### 3.4 R — researcher placement adapter (live drift, bug-class)

- The researcher agent's prescribed output emits source entries with `url` and `title` (agents/researcher.agent.md:38-44).
- The plan-model schema's `research_source` REQUIRES `ref` and sets `additionalProperties: false` (plan-model.schema.json:140-150).
- Therefore verbatim placement of the agent's output into `plan_model["research"]` — the prescribed manual act (SKILL.md:73) — is schema-INVALID today, and invisible because produce.py does not validate (§3.3) and research_constraints does not read `ref`.
- Fix options (decision needed): a ~20-line placement adapter (url→ref, drop title), or fixing the agent's output contract to emit `ref`. EITHER option silently strips source titles downstream: freeze.py:129-146 re-emits the research payload as <name>.research.json for pd's Coder, and the schema's research_source (closed shape, :140-150) carries no title — the fix's scope should state that cost (or extend the emitted-payload shape). Either way the drift itself should be recorded — it is a live doc/schema contradiction, not hypothetical.

### 3.5 L — authority-chain existence check

- `constraints_check.py:95-108` verifies each `dod_ref` doc-prefix is DECLARED in `authority_chain` — membership only. Nothing checks the declared doc EXISTS on disk (a dead `docs/spec.md` passes the inner ring).
- A stat/existence pre-check (plus anchor-section reachability where the ref names a section) is codable pre-freeze — determinism holds only once the RESOLUTION BASE is fixed (plan-model dir vs repo root) and the path-form policy stated (absolute/~ / URL refs), both landing decisions; with those fixed, existence is deterministic (not a heuristic), so Blocker is defensible — and the in-repo corpus already carries refs a repo-relative base would miss, so the base decision is load-bearing; the ADR belongs at landing.

### 3.6 A′ — run-input staging

- `freeze.py` writes the queue, the run-record, plus research when the plan-model carries one — three artifacts, the research one conditional (`:122-146`); `plan-model.json` and `findings.json` are run INPUTS from arbitrary paths, never staged into `--out-dir`; the normalizer's `coverage` half is instructed AWAY ("keep the `plan_model` half", SKILL.md:55) and lands nowhere.
- Copying inputs (+ the discarded coverage half) into `--out-dir` makes runs re-auditable up to the REGISTRY: the verdict also depends on constraints.json read at run time (constraints_check.py:18/:40) — A-prime stages the registry snapshot alongside the inputs, making the derivation complete. The hash-into-run-record VARIANT carries a closed-schema cost (SKILL.md:127's own rule) — it routes through an existing string array (coverage/caveats) or names the schema change explicitly; the staged-file form has no such cost. The psv A/D analog.

### 3.7 N — normalize materialization subcommand

- The normalizer CLI prints the wrapper "for inspection" only (normalizer.py:15-17); nothing in the produce path persists the normalized plan-model or the coverage half — SKILL.md:55 prescribes calling `normalizer.normalize(...)` (or constructing directly) and instructs "keep the `plan_model` half", which then lands nowhere a script writes. A `produce.py normalize <src> --out plan-model.json` (also persisting coverage.json) removes that hand-shaped last step.

### 3.8 O — re-open mechanics

- The spec re-open lifecycle rides two prose conventions with no script carrier (SKILL.md:125-128): the `spec-version:` line (grep-verified this session: no bc infra script parses it) and the structural-identity invariant ("the re-frozen `.queue.md` must be structurally identical" — the DIFF half is grep-verified absent; the fenced-block READ half exists as plan_model.parse_queue_items with five live call sites — an earlier draft's blanket "none reads it" was false, corrected in review).
- Codable halves that are ACTUALLY missing: a `spec-version` bump helper (the CONSUMER of the line is the pd re-latch agent per SKILL.md:127 — bc-side code never parses it, grep-verified; O's helper serves the session-driven bump, not a bc-side reader) and a structural-identity JSON-diff of the two fenced ```json blocks in old/new queue.md. The fenced-block PARSE half already exists — `plan_model.parse_queue_items` (plan_model.py:50-51) reads the item list from a .queue.md, with live callers in plan_model.py:153, round_trip.py:58/137/157, freeze_goldens.py:53 — so O's diff reuses it; the read side is NOT uncarried. The TRIGGER (pd wrong-seam escalation) stays semantic.

## 4. Non-adopt (evaluated and rejected — do not re-derive)

- Researcher / plan-reviewer as local code: the researcher is intrinsically web-semantic; the outer ring "is an LLM eval" (freeze.py docstring, read this session). Local code cannot own either seat.
- Local-LLM legs: same as the psv eval — this machine's incoai endpoint is smoke-only class (recorded past observation, not re-measured).
- Out-of-repo standalone application: breaks the disconnect_check loading-chain convention every skill here carries; the deterministic ring is already one command (`produce.py`) — nothing further to extract OUT OF THE SKILL into a standalone form (the doc's registered modules are intra-ring gaps, not extraction candidates).

## 5. Landing constraints (if built)

- Location: extend `skills/blueprint-crafting/infra/scripts/`; stdlib-only; registry-driven where a registry exists (constraints.json precedent, rule 2).
- S lands as the checker+test pair ADR #20 demands (landing FULFILLS the ADR's reservation — no new ADR needed for the reservation itself, but the checker's severity posture gets one). V tightens `process_converged` semantics (invalid findings → refuse) — an ADR-class change to the emit contract. R needs the side-decision (adapter vs agent-contract fix) recorded.
- Rule-5 enumeration audit per capability: SKILL.md Quick Start + Self-Checks, arch-design §3 where shapes change, iteration-plan, plus README / USER_GUIDE / GitHub About where a module changes the user-visible convergence surface (V's refusal semantics would); a battery line per new test.
- Severity: S is advisory-output (rule 4 — heuristic detection of desync); M, V and L gate on deterministic facts (schema-invalid plan-model; shape-invalid findings; missing file) and may Block.

## 6. Coverage notes (not verified — honest disclosure)

- This is a research-session output, NOT csr-converged; building any module is outcome-axis — human.
- Read directly this session: design-decisions.md §20 + the landing-debt vicinity, verdict.py in full (to :101), produce.py:75-95, researcher.agent.md:36-52, plan-model.schema.json:135-152, SKILL.md:51-60/71-75/124-129, normalizer.py:12-20, freeze.py:102-147, constraints_check.py in FULL (runs to :147; no os.path.exists/stat anywhere — grounding SS3.5's negative), the committed review-findings schema (review-findings.schema.json — V's validation target; it requires outcome_axis_respected at :7/:10-13), research_constraints.py in full (reads source_id/source_refs/fetched/provenance/staging/cost_ledger — never ref/url/title), plan_model.py:35-74 and :153 (the reader + its in-file caller), the four test-side call sites (round_trip.py:58/137/157 plus freeze_goldens.py:53 — grep-verified this session, distinct from the Explore-agent map), plus the negative greps (spec-version absent; the queue.md structural-DIFF absent — the read negative was false and is corrected above).
- Exploration-pass-sourced (an Explore agent's map, anchors NOT re-read by the orchestrator): the trigger_check/activation.json surface, plan_model.py round-trip internals, plan_reviewer_precision fixture-only wiring, the case-ios-reader run artifacts, ADR #13's shape-list omission. Treat those as leads, not verified claims.
- No code was written or prototyped; S's greppable-desync detection robustness (word-form variants, bilingual storylines) is design reasoning from the ADR's own "greppable candidates" admission, unmeasured.
- Module independence: only M→(R visibility) ordering matters; everything else lands alone.
- IDENTIFIED-BUT-UNREGISTERED seam (r2 hetero finding, disclosed rather than mid-run registered): the OUTPUT side of the same validation seam — research_constraints' warnings are declared (`"warnings": []`, research_constraints.py:32) but not carried into the verdict (constraints_check declares none; the run-record schema is closed and carries no warnings field) — a dropped-warnings shape distinct from V/M's input side. A future module candidate; registering it is a fresh decision, not folded into this doc's eight registered modules.
