# Flow-pattern catalog — proposal

Status: SUBSTANTIVELY CONVERGED (2026-12-10): 6 rounds, 45 findings (24 blockers+warnings all fixed; 11 rejected as standing coverage disclosures; incl. the round-3 different-family seat pass — 13 findings, 2 blockers — which re-opened the first convergence; terminal 2-clean-streak at rounds 5–6). Record: [flow-patterns-proposal.convergence-record.json](flow-patterns-proposal.convergence-record.json); run dir `workspace/cross-source-review/runs/20261209-154959-flow-patterns-proposal/` (gitignored). Authored 2026-12-09 from four external research legs + internal practice mining; psv-gate skipped per the ODP-FP6 ruling (ex-ante economics recorded in-packet). ODP-FP1–FP6 rulings recorded 2026-12-09; the landing (catalog doc, command, SKILL.md links, terminology rows, drift lint, ADR) is the next logical change. This doc instances the flow it proposes (research-then-author, §6 FP7).

Audience note: this doc is maintainer-facing, but the thing it proposes ships to END USERS (§7). Where the two audiences diverge, the doc says so.

## 1. Problem

A user prompt like「用合理的 solidforge 流程推进」delegates flow composition to the session agent. Today that agent improvises from three surfaces of uneven reach:

- USER_GUIDE workflows — human-facing recipes; a user session's agent does not load them.
- workspace CLAUDE.md rules (e.g. rule 13's psv insertion policy) — maintainer-side; they ship with the skills workspace repo, not with the plugin; an end-user session never reads them. In the maintainer session this layer is always loaded; in the user session it does not exist.
- skill descriptions — the only dispatch-time surface, but per-skill: each carries its own use/not-for boundary, truncated (the skill-listing truncates description+when_to_use at 1,536 characters — Claude Code skills docs, verified 2026-12-09), and none carries cross-skill composition policy.

Verified loading-chain seam (workspace rule 8 failure form): the psv gate-mode facts — reach conditions (predominantly-external load-bearing citations; long-tier economics) plus the inherited gate-conduct bound (bounded re-gate ≤2) — live in `skills/primary-source-verification/SKILL.md:75`, reachable from `skills/cross-source-review/SKILL.md:86` only AFTER csr is already chosen. The gate/no-gate decision belongs at dispatch time — before any skill is chosen — and at that moment only the description tier is loaded, which carries the gate-mode one-liner without its reach conditions. The composition decision is made precisely where the composition knowledge is absent.

Internal precedent for the failure mode this produces: the ADR #55 dispatch table ((platform, DoD-shape) → subagent_type) drifted while living in an unloaded doc — the recorded root cause (docs/claude-mods-impact-assessment.md). Composition knowledge that is not reachable at the decision point does not just go unused; it drifts.

External evidence that the gap matters and that catalogs are the established answer:

- No major vendor leaves loop topology to model improvisation. Anthropic (five named workflows, each with when-to-use guidance), Microsoft Azure Architecture Center (five agent orchestration patterns, each with when-to-use AND when-to-avoid, plus a complexity-ladder decision table), Google ADK (eight named patterns), Google Cloud Architecture (a pattern-selection doc keyed on four requirement questions), GitHub Spec Kit (a task-shape → process table; 154.7k stars). All fetched 2026-12-09; URLs in §10.
- Routing-miss cost is measured, not hypothetical: replacing oracle toolsets with retrieved ones costs 11.40 points of downstream tool-use pass rate (ToolRet, 7,615 queries / 43,215-tool corpus); SOTA function-calling agents succeed on <50% of multi-turn tasks with pass^8 <25% (tau-bench).
- The mitigation with first-party traction is dispatch-time playbooks read at need (the AGENTS.md format: 60k+ open-source projects; read by the agent at task time, not baked into prompts) plus explicit invocation for consequential flows.

## 2. Proposal

Distill a small, curated catalog of named flow patterns — reusable compositions of the five skills and their additive outcome-axis layers, keyed by task shape — and ship it as plugin content reachable by the end-user agent at dispatch time. Working term: flow pattern (流程模式; the maintainer's coinage 循环收敛模式 is retained as an alias, pending a terminology row — §9 ODP-FP5).

What a flow pattern is NOT: it is not a runtime, not a scheduler, not a new skill. It is a descriptive entry — precise enough that a session model can read from it the topology, the per-step conditions, and who decides at each step — used to raise the prior at the dispatch moment. Routing stays model judgment (advisory; workspace rule 4). The skills' own wrappers, gates, and records remain the only enforcement layer.

Two of the first-batch patterns (§6) come directly from the maintainer's observed practice:

- FP6 ODP deep-research auto-resolve: triage open decision points; AI-decidable ones get an evidence pass then auto-follow; the rest escalate.
- FP7 research-then-author: multi-source research feeding an authored artifact (this doc's own flow).

## 3. Non-goals

Each non-goal cites the precedent that rules it out:

- NOT a new skill. backlog P3 precedent (the argument-red-team row in docs/outcome-axis-skill-backlog.md): a capability that is a prompt/composition mode dissolves into a mode, not a skill. Routing vocabulary is a mode, not a capability.
- NOT auto-routing. The catalog raises the prior; the session model still chooses; explicit invocation stays the reliability path. Precedent: csr and psv Phase-A activation is explicit invocation with auto-routing deferred (skills' SKILL.md descriptions); the cursor-seat trigger design records explicit-only as the family rule (docs/cursor-seat-trigger-design.md).
- NOT an executable graph engine. The rejected direction (self-built LLM orchestration; commercial bot orchestration layers) stands — maintainer ruling, session-borne (2026-11-04; no in-repo record — coverage note; the related remote-control shelving line is closed without merge per main PD ADR #88; main-log PD ADR #78 is the hetero connect-stall breaker, not the shelving — the shelving decision is recorded in PD ADR #88 and the branch disposition record): nothing machine-dispatches the graph. The entry notation stops at "a model can read the topology and conditions"; bounded loops are declared with bounds (≤ N), never interpreted.
- NOT maintainer-side content. Workspace CLAUDE.md gains no flow-pattern rules (rule 13 stays the only flow-composition rule there); the catalog ships inside the plugin (§7). [ANNOTATED 2026-12-27: rule 13 is now a pointer to the catalog's FP4 entry + the psv SKILL.md gate-mode paragraph — CLAUDE.md carries no flow-composition policy text anymore.]
- NOT a restatement of skill mechanics. An entry points to the owning skill's convergence machinery and never re-states it; every statement a deterministic surface already enforces carries an enforcement-locus declaration (workspace rule 14 / prompt-content-spec L4).
- NOT a capability-compensation catalog. A pattern whose existence rationale is "the model is weak at X" is mislocated: X-compensation belongs to the deterministic substrate (wrapper/gate) or is a snapshot parameter. Pattern identity is substrate-anchored only (§4, §8) — this is the maintainer's 2026-12-09 ruling, generalizing the GoF-retrospective lesson correctly: GoF patterns expired because their host language improved uniformly and absorbed its workarounds; the model layer is uneven across families and generations and its structural failure modes (sycophancy, judge bias) do not monotonically disappear, so there is no uniform-absorption expiry mechanism here — but capability-coupled entries WOULD still be the fragile kind.

## 4. Terms (single source for this doc)

| Term | Meaning |
| --- | --- |
| flow pattern | A named, curated composition of skill invocations (plus optional human steps), keyed by a task-shape trigger, carried by one catalog entry. |
| node instance | One occurrence of a skill in a pattern's topology. The unit is the INSTANCE, not the skill: the same skill may appear multiple times with different labels and conditions (in-repo proof: rule 13 runs psv twice — gate before csr, full-M after). |
| instance label | The occurrence's name inside the pattern (e.g. `psv-gate` / `psv-full-M`; `csr-reqs` / `csr-draft`). Two instances of one skill are never the same label. |
| entry condition | The dispatch-time-observable predicate gating when an instance runs (target type, citation density, span, stakes). Conditions reference task shape, not occurrence order. |
| mode binding | Which skill mode an instance uses (e.g. psv in gate mode vs full-M; csr standalone vs the bc-draft pass bc may invoke). |
| convergence policy | The instance's stopping rule — normally a POINTER to the owning skill's machinery (streak ≥2, cap, intake diagnosis), never a restatement. A pattern-level bound is stated only where the pattern itself adds one; bounds inherited from skill machinery are pointed at, never restated (rule 13's bounded re-gate ≤2 is gate conduct — inherited by FP4, not a pattern-level bound). |
| decision-rights map | Per instance: who decides — `gate` (deterministic surface), `research-then-AI` (evidence pass, then the agent proceeds), or `human` (decision packet per bc ADR #22). `gate+AI` (used by §6 topologies) is not a fourth authority: it names `gate` plus the owning skill's deterministic convergence loop — the gates decide entry, the loop machinery decides exit. The map is the pattern's authority profile; FP6's map is its whole point. |
| substrate-anchored (field tag) | Durable by construction: backed by a wrapper, gate, or ADR; changes only by maintainer ruling recorded in an ADR. |
| snapshot (field tag) | Time-stamped and drift-expected: provider economics, model quality observations, measured costs. Expiry of a snapshot field updates the entry; it never retires the pattern. |
| dispatch moment | The point where the session agent chooses a flow — before any skill is activated. The catalog's loading chain must reach this moment (§7). |
| admission evidence | The proof a pattern needs before entering the LANDED catalog: ≥2 observed instances (runs, docs, or recorded maintainer practice) + one worked exemplar anchor. The bar governs LANDING, not candidacy: a PROPOSED entry may ship in a proposal batch below the bar when it is mined from observed practice (never invented-in-anticipation) and its shortfall is disclosed in-entry — candidacy ≠ membership. |
| anti-pattern entry | The per-pattern "when NOT to use" list (Azure's when-to-avoid is the only industry precedent — an intentional differentiator, not an optional garnish). |

## 5. Pattern entry template

Every entry carries all ten fields, each individually durability-tagged (§4) — snapshot: cost notes, provider/model dependencies; substrate-anchored with an existence-recheck clause: worked exemplar (a pointer — the anchor does not drift, but re-verify existence before citing); substrate-anchored: the remaining seven, history included:

- name — evocative English name + 中文 alias (terminology row per alias; §9 ODP-FP5)
- trigger — the task-shape predicate, dispatch-time observable, one sentence
- topology — the ordered node instances, one per line: `label (skill, mode binding) — entry condition — decision-rights`
- convergence policy — pointers to owning-skill machinery; pattern-level bounds where the pattern adds one
- decision-rights map — the authority profile (may live inline in topology; a separate summary when the map is the pattern's point — FP6)
- anti-patterns — when NOT to use, with the failure each row prevents
- worked exemplar — one in-repo anchor (a converged run's doc or record) [substrate-anchored + existence-recheck: a pointer — it does not drift, but re-verify existence before citing]
- cost notes [snapshot]
- provider/model dependencies [snapshot]
- history — landing date, source ADRs, supersession chain [substrate-anchored]

Loop notation: pattern-level loops are written `re-enter X ≤ N (bound source)` — bounded, never open-ended; node-internal loops (pd's convergence loop, csr's leg alternation) are pointed at, never drawn.

## 6. First batch — mined candidates

Admission rule (§4) gates LANDING, not candidacy. The seven below are PROPOSED, subject to the ODP-FP4 ruling (pending — not yet admitted): each is mined from observed practice (none invented-in-anticipation), per-entry instance lines cite what exists today, and entries short of the landing bar carry the deferral as an in-entry disclosure. Membership is ODP-FP4 (§9). Scope note: the batch covers four of the five skills — prior-art-search has no pattern here because no observed composition instance exists yet (admission rule); declaring that exclusion explicitly rather than leaving the §2 "five skills" framing silent.

[ANNOTATED 2026-12-27: the "ODP-FP4 pending" wording above contradicts line 3 ("ODP-FP1–FP6 rulings recorded 2026-12-09") and PD ADR #84 — no separate ODP-FP4 ruling record exists in-repo; disclosed residual debt in the landed catalog: FP1/FP2 run-level exemplars pending mining, FP6 PROPOSED/unverified with no run-level anchor.] [ANNOTATED 2026-12-28: the FP6 residual is closed — run-level anchor landed: docs/open-adr-disposition-record.md; catalog FP6 entry updated; PD ADR #90. FP1/FP2 run-level exemplars remain pending.] [ANNOTATED 2026-12-28: FP1/FP2 run-level exemplars now mined — see the catalog FP1/FP2 entries + PD ADR #91.]

### FP1 full-pipeline-reviewed（全流程·带人审）

- trigger: greenfield feature/task where requirements need surfacing before formalization.
- topology:
  - `research (bc researcher) — researchable open questions exist — research-then-AI`
  - `csr-reqs (csr, standalone) — requirements input is doc-shaped AND stakes ≥ medium — gate+AI`
  - `bc (blueprint-crafting, author spec) — requirements surfaced — gate+AI`
  - `human-review (decision packet) — spec frozen — human (outcome axis)`
  - `pd (parallel-development, rich path) — frozen spec exists — gate+AI`
- convergence policy: pointers to csr/bc/pd machinery; no pattern-level bound.
- anti-patterns: skipping the human-review instance when requirements are fuzzy (bc cannot discover them — USER_GUIDE callout); running csr on a low-stakes one-page input (cost > yield).
- exemplar: USER_GUIDE "Specify, then implement" workflow (instances documented; run-level exemplar to be mined — disclosed). [ANNOTATED 2026-12-28: run-level exemplar MINED — the project-root-profile run (see catalog FP1 entry; PD ADR #91); research node ABSENT — disclosed.]
- instances [snapshot]: USER_GUIDE :73 workflow carrier + this proposal's own staged flow (research → author → csr, 2026-12-09); run-level exemplar deferred — disclosed. [ANNOTATED 2026-12-28: USER_GUIDE line anchor corrected :73 → :89; run-level exemplar = the project-root-profile run.]

### FP2 one-shot-spec-implement（一键直通·跳过人审）

- trigger: known-good requirements context already exists (the context doc carries the real need).
- topology:
  - `bc (author spec) — context doc supplied — gate+AI`
  - `pd (rich path) — frozen spec — gate+AI`
- convergence policy: as FP1 minus the human instance.
- anti-patterns: fuzzy requirements (bc's assumptions ride straight into code — USER_GUIDE documents this tradeoff); high-stakes surface changes without the skipped review's compensations.
- decision-rights note: this pattern's DEFINING property is the removed human instance; the entry must say what the removal costs and when it is tolerable.
- exemplar: USER_GUIDE "One-shot bc → pd" workflow.
- instances [snapshot]: USER_GUIDE :93 workflow carrier; run-level instance not yet mined — disclosed. [ANNOTATED 2026-12-28: USER_GUIDE line anchor corrected :93 → :109; run-level instance = the csr-exec-observability run (PD ADR #91); no committed pd run-record — disclosed.]

### FP3 doc-convergence-standalone（文档实质收敛）

- trigger: any doc-shaped artifact (requirements input, design doc, wiki page) needs adversarial cross-review to substantive convergence, no downstream bc.
- topology:
  - `csr (standalone; intake diagnosis routes granularity + cap per csr ADR #6) — gate+AI`
  - `psv-full-M (full-M run) — citation claims present AND stakes justify — gate+AI` (optional instance)
- convergence policy: csr machinery (streak ≥2, cap from intake diagnosis, cap-hit → split-or-escalate); bounded psv re-gate ≤2 where the gate instance is present.
- anti-patterns: code review shaped as doc review (routes to pd); treating convergence as rightness (outcome axis stays human — every record says so).
- exemplar: terminology.zh-CN.md csr convergence (4 rounds, record on file).
- instances [snapshot]: terminology.zh-CN.md (run 20260921-145951-terminology-table, 4 rounds clean r3+r4) + pocock-leading-word-dispositions (delta-convergence-record on file) + csr-target-granularity-proposal second pass (8 rounds, run 20260919-132441-granularity-proposal-r2, landed as csr ADR #7).

### FP4 high-stakes-cited-doc（rule-13 高引文文档）

- trigger: load-bearing citations against fetchable external sources AND expected csr investment ≥3 rounds (the rule-13 reach conditions; gate pays only there — ODP-5 discriminator).
- topology:
  - `psv-gate (gate mode; load-bearing subset, GO/NO-GO) — rule-13 conditions hold — gate+AI`
  - `csr (core-claims frame seeded from the gate's load-bearing list) — gate passed — gate+AI`
  - `psv-full-M (authoritative coverage record) — csr converged — gate+AI`
- convergence policy: pointers + bounded re-gate ≤2; NO-GO → rework sources before csr investment (the gate's value is a cheap premise check).
- anti-patterns: local-citation docs (csr alone suffices); short docs (gate ≈1.5 rounds cost vs ≤2 rounds max saved — never pays).
- status: this pattern ALREADY EXISTS as rule 13 + USER_GUIDE §Two-axis + psv/csr SKILL.md cross-references; the catalog entry consolidates the four carriers into one named, dispatch-time-readable unit and declares them (enforcement-locus: the SKILL.md pair is the loaded surface; USER_GUIDE the human mirror; workspace rule 13 the maintainer-side restatement — flagged as the known drift surface, see §8).
- exemplar: psv-gate-mode-proposal + its dogfood records.
- instances [snapshot]: psv-gate-mode-proposal (csr-record + run on file) + psv-gate-dogfood.gate-record.json. The terminology table's recorded rule-13 gate-SKIP decision (terminology.zh-CN.md:111 maintenance footer) is FP4's ANTI-PATTERN instance, not a topology instance: it documents skipping the gate for a low-citation doc — the skip half of this pattern, not the gate-runs-first half. [ANNOTATED 2026-12-28: terminology footer line anchor drifted :111 → :126.]

### FP5 implement-from-plan（按既有计划实现）

- trigger: a plan-shaped doc already exists (hand-written, external tool's output, architect's artifact).
- topology:
  - `pd (rich path if bc-origin detected; plain path otherwise) — plan doc supplied — gate+AI`
- convergence policy: pd machinery; queue confirmation before execution.
- anti-patterns: plan docs with unresolved ODPs (route ODPs through FP6 first).
- exemplar: USER_GUIDE "Implement from a plan" + plan_queue aggregate records.
- instances [snapshot]: module-b/j/w/r/dp iteration-plan runs (plan-queue run-records committed beside docs/) + project-root-profile-iteration-plan run + cap-truth-hygiene-iteration-plan run.

### FP6 odp-deep-research-auto-resolve（ODP 深研自决）

- trigger: an artifact carries N open decision points AND the run's posture permits AI-resolved decisions (posture parameter, §7/§9 — NOT model judgment).
- topology:
  - `triage (per ODP: decision-class classification) — posture allows auto-resolve for a class — research-then-AI, bounded by the never-auto list below`
  - `evidence-pass (bc researcher for multi-source; self-authored for codebase-local; spike/experiment for ADR #21 presentation claims) — ODP classified research-backed — research-then-AI`
  - `auto-follow (adopt the packet recommendation, record the disposition with citations) — ODP classified L1/L2 AND all auto-resolve conditions hold — research-then-AI`
  - `escalate (decision packet, recommendation first) — L3/strategy, outcome-axis, or any never-auto attribute — human`
- auto-resolve conditions (ALL must hold): process-axis only (not rightness — the outcome axis is permanently human); reversible (two-way door); no money / credential / auth / external side effect; evidence fetchable or experimentable; bounded cost.
- never-auto list (escalate regardless of classification): strategy/positioning calls (bc ADR #22 L3), outcome-axis rulings, credential/payment/auth actions, external side effects, protected-path writes.
- evidence posture: the four convergent vendor attributes (containment boundary; money/credential/auth; reversibility+blast radius; ambiguity) and MIT CISR's ambiguity × risk quadrants are the external substrate; bc ADR #22's L1/L2/L3 layering is the in-repo substrate — the pattern's delta is the auto-follow tier, which external search found NO prior art for (spec-kit clarify asks the human; no vendor names a research-then-auto-resolve class — coverage disclosed in §10).
- enforcement honesty (workspace rule 3): the triage classification itself is model judgment — advisory, never gate-backed. Only the never-auto list COULD become deterministic (a wrapper check refusing auto-follow for listed classes); landing that check is future work, disclosed as a coverage note, not silently assumed.
- anti-patterns: auto-following in production/irreversible contexts (the maintainer's practice scopes it to MVP harness runs — throwaway context, wrong-call cost is a redo); skipping the disposition record (an auto-follow without a cited disposition is an untracked decision).
- status: PROPOSED, unverified — testimony-only instance, no run-level anchor; no landed catalog entry or code change may cite FP6 as precedent until one dogfood run lands its anchor (round-3 review). [ANNOTATED 2026-12-28: superseded — the run-level anchor landed: docs/open-adr-disposition-record.md (2026-12-27 FP6 triage, posture OFF — escalate path exercised, auto-follow unexercised); catalog FP6 entry updated; PD ADR #90.]
- exemplar: the maintainer's MVP-harness practice (this session's testimony; a run-level anchor to be captured on first dogfood — disclosed). [ANNOTATED 2026-12-28: exemplar anchor = docs/open-adr-disposition-record.md.]
- instances [snapshot]: the maintainer's MVP-harness practice only (testimony, 2026-12-09); second instance + run-level anchor both deferred — disclosed. [ANNOTATED 2026-12-28: second instance + anchor landed — docs/open-adr-disposition-record.md + docs/branch-disposition-record.md.]

### FP7 research-then-author（研究后成文）

- trigger: an upstream artifact needs external multi-source grounding before authoring.
- topology:
  - `research (bc researcher) — decides what to gather (scope judgment: which open questions are researchable) — research-then-AI`
  - `author (bc) — research sub-object passes research_constraints — gate+AI`
- convergence policy: bc machinery; research findings' truth stays human-verified (outcome axis; USER_GUIDE callout: research is an input to authoring, not a truth verdict).
- anti-patterns: treating the research sub-object as converged truth; dispatching the researcher for single-source lookups.
- exemplar: this proposal (four researcher legs → this doc).
- instances [snapshot]: this proposal (research.json sidecar + authored doc) + thinking-modes-research (research.json + model.json feeding the authored evaluation).

## 7. Distribution and loading chain

The catalog must reach the dispatch moment IN THE USER SESSION. Candidate homes, with the recommendation first:

- RECOMMENDED — catalog doc on a PLUGIN-CONSUMER surface + a thin explicit command (reads the catalog, routes, narrates the chosen pattern) + one link from each SKILL.md at its related-skills section (so intra-flow insertions — e.g. csr about to run on a high-citation doc — find FP4 without the command). Deployment constraint (hetero-verified in-run, round 3; attribution split per round 4): `docs/` exports to the public tree as VENDORED AUDIT TRAIL (`tools/release/publish-public.sh:122-123`); the plugin manifest (`.claude-plugin/plugin.json`) describes the consumer bundle as skills + agents + hooks — no docs/ surface; and command paths resolve only via `${CLAUDE_PLUGIN_ROOT}` (carriers: `commands/arm-tools.md:19-24`, `hooks/hooks.json`) — so `docs/` is NOT a consumer surface and the exact catalog home (command-inline table vs a shipped reference under the skill tree) is an ODP-FP1 amendment pending the landing design. Rationale: covers both dispatch shapes (user says「用合理的流程推进」→ command; skill already active → link). Cost: one command + one link per SKILL.md (~5 edits) + catalog maintenance. Rollback: delete command, links degrade to description-tier only.
- alternative — description-tier hints only: rejected as primary (1,536-char listing truncation; five descriptions already near their routing-budget; and description edits change routing behavior for every trigger — highest blast radius).
- alternative — USER_GUIDE-only: rejected (human-readable, agent-unreachable — the exact gap §1 records). Rollback for the human mirror: the USER_GUIDE section is one added block — revert is a single-section deletion in the same change that removes the command; both travel through the same landing review (H12, round 3).
- alternative — workspace CLAUDE.md: rejected (maintainer-side; users never load it — §1).

Loading-chain discipline (workspace rule 8): every pattern must be reachable at the decision point a model reads at the moment of need — the command and the per-skill links are that chain; the ADR #55 drift lesson is the failure this chain exists to prevent.

Trigger-reliability discipline (external, first-party): Claude Code's skills docs require MEASURING trigger reliability (on/off fresh-session baseline; "seeing a skill trigger tells you Claude found it, not that it did what you intended"). The command is explicit invocation (the reliability path); any future description-tier hint lands only with a measured baseline. Advisory note in every entry: routing is the session model's judgment; the catalog raises the prior, it does not guarantee the pick.

Human mirror: USER_GUIDE gains one short section (the task-shape → pattern table) — human users route by reading it; the catalog doc stays the machine surface.

Posture parameter (FP6 dependency): whether auto-follow is permitted is a project/posture setting (like EFFORT_LEVEL), default OFF (decision packets always shown); MVP-harness projects opt in. The pattern entry states the default; the posture mechanism's home is ODP-FP3.

## 8. Maintenance and anti-drift

- Admission: a pattern enters the LANDED catalog only with admission evidence (§4) — ≥2 observed instances + a worked exemplar; PROPOSED entries below the bar are lawful in a proposal batch (mined + disclosed, never invented). Enforcement locus: advisory (outer ring, workspace rule 4) — the ≥2-instance bar is landing-review discipline, not a mechanical assert; an instance-count check in the drift lint is a landing-time candidate.
- Small-N cap: the catalog starts at 7; growth requires retiring or merging (the Workflow Patterns shelfware lesson: large-N formal catalogs become evaluation references, not decision aids).
- Field durability tags: every non-template field is tagged substrate-anchored or snapshot (§4); snapshot drift updates in place, dated; it never retires a pattern.
- Drift check: an advisory lint (mirroring the existing drift_check.py precedent — advisory, never blocker, workspace rule 4) asserting per-entry: exemplar anchor resolves; SKILL.md links present; no entry re-states a gate-enforced constraint without an enforcement-locus declaration.
- Landing checklist: vendor the fetched quotes for the load-bearing external numbers (E11's 1,536-character truncation; E10's 60k+ AGENTS.md count; the surviving E-rows) BESIDE THE CATALOG DOC IN THE TRACKED TREE — the run-dir alternative is gitignored (`workspace/` per .gitignore) and not repo-reader-reachable; a repo reader must be able to re-check without re-fetching (round-2 review disclosure; run-dir gitignore verified round 3). The evidence pack also records the four researcher legs' query lists, so the DISCLOSED-GAP negative claims (E14; the zero-findings note) can be re-run rather than trusted (round-5 disclosure).
- Restatement control: FP4 consolidates four carriers of one policy (rule 13 / USER_GUIDE / two SKILL.mds) — the known duplication surface. The catalog entry is the NAME and the routing unit; the psv/csr SKILL.md pair stays the loaded authority; workspace rule 13 is flagged as the first candidate to RETIRE into a pointer once the catalog lands (a rule-14 application: one truth source, labeled restatements elsewhere). [LANDED 2026-12-27: workspace rule 13 retired into a pointer — CLAUDE.md rule 13 now points to this catalog's FP4 entry + the psv SKILL.md gate-mode paragraph (reach conditions/skip conditions/gate conduct moved there); the csr SKILL.md pointer made self-contained.]
- Terminology: aliases land as terminology rows after the maintainer's ruling (§9 ODP-FP5).
- ADR: the landing decision (and any rejected alternative worth remembering) records in the owning log per the two-log ruling — this proposal's ADR is written at landing, not now.

## 9. Open decision points

Decision packets per bc ADR #22 (recommendation → rationale → alternatives → cost → rollback), compressed; each ends with the decision owner line.

- ODP-FP1 catalog home — recommendation: plugin doc + explicit command + per-skill links (§7). Owner: human.
- ODP-FP2 command identity — recommendation: explicit-only activation, name TBD (candidates: `advance`, `flow`); explicit-only matches the csr/psv Phase-A family rule. Owner: human.
- ODP-FP3 auto-follow posture default — recommendation: OFF by default, per-project opt-in; the MVP-harness pattern (FP6) documents the opted-in posture. Cost of OFF: one extra confirmation per ODP in interactive runs. Rollback: flip the posture. Owner: human.
- ODP-FP4 first-batch membership — recommendation: FP1–FP7 as mined; FP6's run-level exemplar captured on first dogfood; FP1's run-level exemplar mined from an existing full-pipeline run if one exists (census first). Owner: human. [LANDED 2026-12-28: census done; FP1's run-level exemplar mined (project-root-profile run), FP2's run-level instance mined (csr-exec-observability run) — catalog FP1/FP2 entries + PD ADR #91.]
- ODP-FP5 naming language — recommendation: English pattern names + 中文 aliases, aliases into the terminology table (repo convention: docs English, table governs Chinese). Owner: human.
- ODP-FP6 convergence path for THIS doc — recommendation: csr (process axis), psv-gate SKIPPED (honest rule-13 self-application: the surface condition HOLDS — the load-bearing claims are predominantly external and fetchable — but the ODP-5 economics resolve by EXPECTED investment, not a range's upper edge: the EX-ANTE intake estimate was 2 rounds (9 enumerated core claims, one integration surface, mid-length), bounded by declared cap 7, and the gate pays only when the expectation itself is ≥3 rounds — the realized trajectory ran longer (the round-3 different-family seat pass re-opened the converged record; the record's rounds field reflects its emission point), so the packet's economics are the frozen ex-ante basis of the gate-skip ruling, not the realized count; the E-row external claims carry same-day VERIFIED leg fetches (2026-12-09), disclosed as non-authoritative for a mid-stakes doc). Alternatives: full two-axis (gate + full-M) if the maintainer rates this doc's citations stakes-higher than the economics; direct landing without csr (rejected: the doc itself argues every upstream artifact converges before consumption). Owner: human.

## 10. Evidence (load-bearing claims; full per-leg records in the session transcript)

| # | Claim | Source | Tier |
| --- | --- | --- | --- |
| E1 | Anthropic names five workflows (chaining/routing/parallelization/orchestrator-workers/evaluator-optimizer), each with when-to-use guidance; workflows = predefined code paths | anthropic.com/engineering/building-effective-agents (2024-12-19) | VERIFIED |
| E2 | Azure Architecture Center catalogs five agent orchestration patterns, each with when-to-use AND when-to-avoid, plus a complexity-ladder decision table | learn.microsoft.com/…/ai-agent-design-patterns (updated 2026-12-09) | VERIFIED |
| E3 | Google Cloud publishes a pattern-selection doc keyed on four requirement questions (task/latency/cost/human involvement) | docs.cloud.google.com/architecture/choose-design-pattern-agentic-ai-system | VERIFIED |
| E4 | GitHub Spec Kit encodes named process phases + a task-shape → process table | github.github.io/spec-kit (154.7k stars) | VERIFIED |
| E5 | Oracle→retrieved toolset swap costs 11.40 points of tool-use pass rate (ToolRet, 7,615 queries/43,215 tools) | arxiv.org/abs/2503.01763 (2025-03-03) | VERIFIED |
| E6 | SOTA function-calling agents: <50% task success, pass^8 <25% (tau-bench retail) | arxiv.org/abs/2406.12045 (2024-06-17) | VERIFIED |
| E7 | Intrinsic self-correction degrades without external feedback (GPT-4 GSM8K 95.5→91.5→89.0 over two rounds); oracle feedback lifts to 97.5 | arxiv.org/abs/2310.01798 (ICLR 2024) | VERIFIED |
| E8 | Multi-agent debate plateaus above 4 rounds; 3-agent 2-round beats single/reflection/vote | arxiv.org/abs/2305.14325 (2023-05-23) | VERIFIED |
| E9 | Sycophancy is a general behavior across five SOTA assistants | arxiv.org/abs/2310.13548 (Anthropic) | VERIFIED |
| E10 | AGENTS.md: 60k+ projects; dispatch-time file playbooks; stated benefit qualitative | agents.md | VERIFIED |
| E11 | Claude Code: explicit invocation (disable-model-invocation) prescribed for consequential skills; listing truncation at 1,536 chars; trigger reliability must be measured | code.claude.com/docs/en/skills | VERIFIED |
| E12 | Vendor ask-vs-act lines converge on: containment boundary; money/credential/auth never-auto; reversibility/ambiguity (MIT CISR ambiguity × risk); enforcement locus = harness, never the model | code.claude.com/docs/en/permissions; openai.com/index/introducing-operator; docs.devin.ai/cli/reference/permissions; mitsloan.mit.edu (2026-09-22); modelcontextprotocol.io spec 2025-06-18 | VERIFIED |
| E13 | Clarification-seeking scaffold reaches fully-specified baseline on underspecified input (69.4 vs 70.8, vs 61.2 single) — the capability evidence under FP6 | arxiv.org/html/2603.26233v1 (2026-03-27) | VERIFIED |
| E14 | NO fetched source names a research-then-auto-resolve pattern with an explicit never-auto class; spec-kit clarify asks the human — FP6 has no found prior art in scope | search coverage disclosure, four legs 2026-12-09 | DISCLOSED GAP |
| E15 | Used-daily catalogs share: small N, evocative names, trigger-first entry, worked examples, a host making names load-bearing; large-N formal catalogs become evaluation references (Workflow Patterns) | workflowpatterns.com; enterpriseintegrationpatterns.com; docs.spring.io/spring-integration; informit.com GoF retrospective (2009) | VERIFIED (practitioner-usability critique of Workflow Patterns NOT found — open question) |
| E16 | Internal seam: psv gate reach conditions at psv SKILL.md:75, 2-hop from csr SKILL.md:86; absent from the dispatch-time description tier | repo, verified 2026-12-09 | VERIFIED |
| E17 | Google ADK catalogs eight named multi-agent patterns (Sequential Pipeline, Coordinator/Dispatcher, Parallel Fan-Out/Gather, Hierarchical decomposition, Generator and Critic, Iterative Refinement, Human-in-the-loop, Composite), each with alias + pseudocode + when-to-use guidance (source headings lowercase; title-casing here is cosmetic) | developers.googleblog.com/developers-guide-to-multi-agent-patterns-in-adk (2025-12-16; re-fetched in-run 2026-12-09, verbatim quote in the run's evidence/) | VERIFIED |

Coverage notes (rule 3): zero-findings stopping appears in NO fetched source and no sidecar E-row carries a completion-practice claim — the "check-gated or budget-gated completion" practice class is DISCLOSED-GAP tier (like E14: leg C's synthesis-level reading of same-day fetches, not an E-row-backed claim); E14 is a negative finding bounded by four legs' search scope, not a proof of absence. The coding-review noise band has no fetched quantification (nearest proxies are qualitative: LLM-judge agreement levels; tau-bench pass^k) — any cap-calibration ODP routes to a spike, not to a catalog number. REPORTED-only items (Codex policy semantics via community threads; Mariner; LangGraph supervisor benchmark) are excluded from load-bearing use.
