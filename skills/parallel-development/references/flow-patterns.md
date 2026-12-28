# Flow patterns — composing the SolidForge skills by task shape

Landed 2026-12-16 from the converged proposal (docs/flow-patterns-proposal.md; substantive convergence 6 rounds, 45 findings; record beside it). Design record + open decision points live THERE; this file is the operational surface the session model reads at the dispatch moment. Home: parallel-development references (the orchestration-knowledge charter home — plan-driven-mode.md precedent); recorded in pd design-decisions ADR #84.

## What this is

- A catalog of seven named flow patterns (FP1–FP7): reusable compositions of the five skills keyed by task shape. When a prompt delegates the flow (「用合理的 solidforge 流程推进」), read this catalog, pick the pattern whose trigger matches, narrate the choice, then follow it.
- Routing is ADVISORY (workspace rule 4): the catalog raises the prior; the session model still chooses; a mismatched pick is a narrated judgment, never a violation. Explicit invocation stays the reliability path (`/solidforge:advance` reads this catalog; a skill already active finds this file through its SKILL.md link).
- NOT a skill, NOT auto-routing, NOT an executable engine (proposal §3 non-goals; the precedents cited there stand). Node-internal loops (pd's convergence loop, csr's leg alternation) are pointed at, never restated here (workspace rule 14 — every enforcement statement below carries its locus).

## How to read an entry

- topology — ordered NODE INSTANCES, one per line: `label (skill, mode binding) — entry condition — decision-rights`. The unit is the instance: one skill may appear multiple times with different labels and conditions.
- decision-rights — who decides: `gate` (deterministic surface), `research-then-AI` (evidence pass, then the agent proceeds), `human` (decision packet per bc ADR #22), or `gate+AI` (a gate decides entry + the owning skill's deterministic convergence loop decides exit — a composite, not a fourth authority).
- durability tags — `snapshot` fields (cost notes, provider/model dependencies) are time-stamped and drift-expected; everything else is substrate-anchored (changes only by maintainer ruling recorded in an ADR). A snapshot field's expiry updates the entry; it never retires the pattern.
- convergence policy — a POINTER to the owning skill's machinery (streak ≥2, cap, intake diagnosis), never a restatement; bounds inherited from skill machinery are pointed at (the psv SKILL.md gate-mode paragraph's bounded re-gate ≤2 is gate conduct, inherited by FP4 — not pattern-level). A pattern-level bound appears only where the pattern itself adds one.

## Task-shape selection table

| Task shape | Pattern | First move |
| --- | --- | --- |
| Greenfield feature, requirements need surfacing | FP1 全流程·带人审 | mine requirements, then research → csr → bc → human review → pd |
| Known-good requirements context exists | FP2 一键直通 | bc spec → pd rich path, human review skipped |
| A doc needs adversarial cross-review, no downstream bc | FP3 文档实质收敛 | csr standalone (+ psv full-M when citations carry stakes) |
| High-stakes doc, load-bearing EXTERNAL citations, ≥3-round expectation | FP4 高引文文档双轴 | psv-gate first, then csr, then full-M psv |
| A plan-shaped doc already exists | FP5 按既有计划实现 | pd on the plan (rich path if bc-origin) |
| An artifact carries open decision points in an automatable run | FP6 ODP 深研自决 | triage → evidence pass → auto-follow or escalate |
| An upstream artifact needs external grounding before authoring | FP7 研究后成文 | bc researcher → bc author |

## FP1 全流程·带人审 — full pipeline with human review

- trigger: greenfield feature/task where requirements need surfacing before formalization.
- topology:
  - `research (bc researcher) — researchable open questions exist — research-then-AI`
  - `csr-reqs (csr, standalone) — requirements input is doc-shaped AND stakes ≥ medium — gate+AI`
  - `bc (blueprint-crafting, author spec) — requirements surfaced — gate+AI`
  - `human-review (decision packet) — spec frozen — human (outcome axis)`
  - `pd (parallel-development, rich path) — frozen spec exists — gate+AI`
- convergence policy: each instance runs its owning skill's machinery (enforced there); no pattern-level bound.
- anti-patterns: skipping the human-review instance when requirements are fuzzy (bc formalizes, it does not discover — USER_GUIDE callout); running csr-reqs on a low-stakes one-page input (cost > yield).
- exemplar: run-level exemplar = the project-root-profile run (human-review-included full pipeline; research node ABSENT — disclosed): csr-converged proposal docs/project-root-profile-proposal.md (5 rounds, r4+r5 clean; record docs/project-root-profile-proposal.convergence-record.json); human-review = maintainer ruling 2026-09-23, commit 24fc19c (outcome-axis confirmed); bc plan docs/project-root-profile-iteration-plan.md + frozen queue (9 items, producer blueprint-crafting, frozen_at 2026-09-23) + run-record process_converged=true (commit bbe4b90); pd rich-path landing 867b4c6. Carrier doc: USER_GUIDE "Specify, then implement" workflow.
- instances [snapshot]: USER_GUIDE :89 carrier + the project-root-profile run (run-level exemplar, above) + the proposal's own staged flow (research → author → csr, 2026-12-09).

## FP2 一键直通 — one-shot spec → implement, human review skipped

- trigger: known-good requirements context already exists (the context doc carries the real need).
- topology:
  - `bc (blueprint-crafting, author spec) — context doc supplied — gate+AI`
  - `pd (parallel-development, rich path) — frozen spec — gate+AI`
- convergence policy: bc/pd machinery (enforced there).
- anti-patterns: fuzzy requirements (bc's assumptions ride straight into code); high-stakes surface changes without the skipped review's compensations.
- decision-rights note: this pattern's DEFINING property is the removed human instance — the entry says what the removal costs and when it is tolerable.
- exemplar: run-level instance = the csr-exec-observability run (bc → pd rich path, human review skipped — the skipped node is the pattern's defining property): frozen blueprint docs/intent-blueprints/csr-exec-observability-v1.blueprint.md (2026-09-16); frozen queue docs/plan-queues/csr-exec-observability.queue.md (8 items, producer blueprint-crafting); pd landing 4c1fcca (2026-09-16). Disclosed limits: the bc run-record (workspace/blueprint-crafting/csr-exec-observability/product-spec.run-record.json) and the pd run-record live in gitignored workspace/ (volatile, not repo-reader-reachable); no committed pd run-record. Carrier doc: USER_GUIDE "One-shot bc → pd" workflow.
- instances [snapshot]: USER_GUIDE :109 carrier + the csr-exec-observability run (run-level instance, above).

## FP3 文档实质收敛 — standalone doc convergence

- trigger: any doc-shaped artifact (requirements input, design doc, wiki page) needs adversarial cross-review to substantive convergence, no downstream bc.
- topology:
  - `csr (standalone; intake diagnosis routes granularity + cap, csr ADR #6) — gate+AI`
  - `psv-full-M (full-M run) — citation claims present AND stakes justify — gate+AI` (optional instance)
- convergence policy: csr machinery (streak ≥2, cap from intake diagnosis, cap-hit → split-or-escalate; enforced by csr); bounded psv re-gate ≤2 where the gate instance is present (gate conduct, psv SKILL.md).
- anti-patterns: code review shaped as doc review (routes to pd); treating convergence as rightness (outcome axis stays human — every record says so).
- exemplar: docs/terminology.zh-CN.md csr convergence (4 rounds clean r3+r4, run 20260921-145951-terminology-table).
- instances [snapshot]: docs/terminology.zh-CN.md + pocock-leading-word-dispositions (delta-convergence-record) + csr-target-granularity-proposal second pass (8 rounds, run 20260919-132441-granularity-proposal-r2, csr ADR #7).

## FP4 高引文文档双轴 — the high-citation flow (formerly the rule-13 flow)

- trigger: load-bearing citations against fetchable EXTERNAL sources AND expected csr investment ≥3 rounds (the ODP-5 discriminator — gate conduct per the psv SKILL.md gate-mode paragraph; economics there).
- topology:
  - `psv-gate (gate mode; load-bearing subset, GO/NO-GO) — psv reach conditions hold — gate+AI`
  - `csr (core-claims frame seeded from the gate's load-bearing list) — gate passed — gate+AI`
  - `psv-full-M (authoritative coverage record) — csr converged — gate+AI`
- convergence policy: csr machinery + bounded re-gate ≤2 (gate conduct, psv SKILL.md; enforced there); NO-GO → rework sources before csr investment.
- anti-patterns: local-citation docs (csr alone suffices); short docs (gate conduct economics per psv SKILL.md: ≈1.5 rounds cost vs ≤2 rounds max saved — never pays).
- carriers of record: psv SKILL.md gate-mode paragraph (the loaded authority — reach conditions + gate conduct), csr SKILL.md coordination line, USER_GUIDE two-axis section (human mirror), workspace rule 13 (pointer only since 2026-12-27 — retired into this entry + psv SKILL.md per rule 14 single-home) — this entry NAMES them; the psv/csr SKILL.md pair stays the loaded authority (enforcement-locus declaration per workspace rule 14).
- exemplar: docs/psv-gate-mode-proposal.md + docs/psv-gate-dogfood.gate-record.json.
- instances [snapshot]: docs/psv-gate-mode-proposal.md (csr-record + run beside it) + docs/psv-gate-dogfood.gate-record.json. The terminology table's recorded rule-13 gate-SKIP decision (docs/terminology.zh-CN.md:126 footer) is this pattern's ANTI-PATTERN instance (the skip half, low-citation docs), not a topology instance.

## FP5 按既有计划实现 — implement from an existing plan

- trigger: a plan-shaped doc already exists (hand-written, external tool's output, architect's artifact).
- topology:
  - `pd (rich path if bc-origin detected; plain path otherwise) — plan doc supplied — gate+AI`
- convergence policy: pd machinery; queue confirmation before execution (enforced by pd).
- anti-patterns: plan docs with unresolved open decision points (route them through FP6 first).
- exemplar: USER_GUIDE "Implement from a plan" + plan_queue aggregate records.
- instances [snapshot]: module-b/j/w/r/dp iteration-plan runs + project-root-profile-iteration-plan + cap-truth-hygiene-iteration-plan (run-records committed beside docs/).

## FP6 ODP 深研自决 — deep-research auto-resolve for open decision points

- status: ANCHORED 2026-12-28 — run-level anchor landed: docs/open-adr-disposition-record.md (2026-12-27 FP6 open-ADR triage: triage → evidence pass → escalate; posture OFF — auto-follow did not fire). Disclosed limit: the auto-follow node is unexercised (no opted-in posture run exists). The prior "PROPOSED, unverified — testimony-only instance, no run-level anchor" status is superseded; the landed-catalog flip is left to the outer-ring/human call (admission bar §4 met on paper: ≥2 instances + a worked exemplar).
- trigger: an artifact carries N open decision points AND the run's posture permits AI-resolved decisions (see Posture below — a project setting, NOT model judgment).
- topology:
  - `triage (per ODP: decision-class classification) — posture allows auto-resolve for a class — research-then-AI, bounded by the never-auto list`
  - `evidence-pass (bc researcher for multi-source; self-authored for codebase-local; spike/experiment for presentation claims per bc ADR #21) — ODP classified research-backed — research-then-AI`
  - `auto-follow (adopt the packet recommendation; record the disposition with citations) — class is L1/L2 AND all auto-resolve conditions hold — research-then-AI`
  - `escalate (decision packet, recommendation first) — L3/strategy, outcome-axis, or any never-auto attribute — human`
- auto-resolve conditions (ALL must hold): process-axis only (not rightness — the outcome axis is permanently human); reversible (two-way door); no money / credential / auth / external side effect; evidence fetchable or experimentable; bounded cost.
- never-auto list (escalate regardless of classification): strategy/positioning calls (bc ADR #22 L3); outcome-axis rulings; credential/payment/auth actions; external side effects; protected-path writes.
- enforcement honesty: the triage classification is model judgment — advisory, never gate-backed (workspace rule 4, declared). Only the never-auto list could become deterministic (a wrapper check refusing auto-follow for listed classes); landing that check is future work, disclosed. [ADJUDICATED 2026-12-28, PD ADR #90: the never-auto wrapper check is NOT built — no auto-follow runtime exists (nothing reads FLOW_PATTERN_AUTO_FOLLOW; both FP6 instances are posture-OFF escalate-path runs) and a decision packet carries no machine-readable class tag to bind a refusal to; trigger to revisit = the first opted-in auto-follow use or a machine-readable decision-packet class tag.]
- substrate: bc ADR #22's L1/L2/L3 decision-packet layering (bc SKILL.md); external substrate recorded in the proposal §10 (E12–E14).
- anti-patterns: auto-following in production/irreversible contexts (the practice scope is MVP/throwaway harness runs — a wrong L1/L2 call costs a redo, not a ship); auto-follow without a cited disposition record.
- exemplar + instances [snapshot]: exemplar anchor = docs/open-adr-disposition-record.md (2026-12-27 open-ADR triage run); instances = the maintainer's MVP-harness practice (testimony, 2026-12-09) + docs/open-adr-disposition-record.md + docs/branch-disposition-record.md (2026-12-26) — all posture-OFF escalate-path instances; the auto-follow node is unexercised (disclosed).

## FP7 研究后成文 — research, then author

- trigger: an upstream artifact needs external multi-source grounding before authoring.
- topology:
  - `research (bc researcher) — decides what to gather (scope judgment: which open questions are researchable) — research-then-AI`
  - `author (bc) — research sub-object passes research_constraints — gate+AI`
- convergence policy: bc machinery (enforced there); research findings' truth stays human-verified (outcome axis).
- anti-patterns: treating the research sub-object as converged truth; dispatching the researcher for single-source lookups.
- exemplar: the flow-patterns proposal itself (four researcher legs → authored doc; convergence record beside it).
- instances [snapshot]: the proposal (docs/flow-patterns-proposal.research.json sidecar + authored doc) + thinking-modes-research run (research + model sidecars feeding the authored evaluation; run-dir, gitignored).

## Posture (FP6 dependency)

- Auto-follow is OFF by default: decision packets always reach the human. A project opts in by declaring the posture in its project config (project CLAUDE.md or project env, e.g. `FLOW_PATTERN_AUTO_FOLLOW=1`) — the declaring surface is the enforcement locus, and it is ADVISORY (workspace rule 4, declared): nothing deterministic reads the key today; the catalog treats an absent declaration as OFF.
- The MVP-harness practice that motivated FP6 runs opted-in postures in throwaway contexts. A wrong L1/L2 auto-follow in an opted-in run costs a redo; in a non-opted-in run it is a discipline violation, not a judgment call.

## Scope note

The catalog covers four of the five skills — prior-art-search has no pattern because no observed composition instance exists yet (admission rule: ≥2 observed instances + a worked exemplar before an entry enters the landed catalog; PROPOSED entries below the bar are lawful when mined from observed practice and disclosed). Admission enforcement locus: advisory (outer ring, workspace rule 4 — landing-review discipline, declared).

## Maintenance

- Drift lint: `infra/test/flow_pattern_lint.py` (pd) — ADVISORY (workspace rule 4; always exits 0): asserts per entry that the exemplar anchor resolves, that the five SKILL.md files carry the catalog link, and flags entry lines that name gate-enforced constraints without an enforcement-locus declaration (heuristic surface — registry-of-one today; the catalog file itself is the checked surface).
- Evidence pack: [flow-patterns-evidence.json](flow-patterns-evidence.json) — the external numbers' fetch basis (quotes as recorded 2026-12-09 by the four researcher legs + the in-run verifier packet pointer) and the legs' query-scope lists, vendored in the tracked tree per the proposal §8 landing checklist.
- Snapshot fields drift → update in place, dated; never retire a pattern (proposal §8).
