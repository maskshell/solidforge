# Decision Packet at User-Ruling Moments — Proposal (bc ODP presentation discipline)

> Status: **ADOPTED 2026-10-28 (ODP-1 = A bc-only; ODP-2 = SWOT as L3; ODP-3 = qualitative gate). Review: bc ADR #17 bootstrap, 4 rounds (3 same-family + 1 different-family deepseek), 44 findings, 0 blockers standing, all folded — record at docs/decision-packet-proposal.review-record.json + round4-hetero.json (ingested). Landed as bc ADR #22 (SKILL.md packet rule + labeled quotation, plan-reviewer misclassification seat, USER_GUIDE ×2 clause).**
> Scope: bc's user-ruling presentation discipline only — when an ODP (or any bc decision moment) is routed to the user, it arrives as a decision packet. NOT a plan-model schema change, NOT a deterministic gate, NOT a normative re-encoding of the workspace decision-item format or the workspace human-facing output norms (the BINDING masters live at user level outside this repo; see Boundary for the one sanctioned labeled quotation).
> Born from the maintainer's proposal (2026-10-28, in-conversation provenance): at moments solidforge asks the user for an open-ended decision without offering a recommended one, first research the matter, then present a SWOT analysis + recommendation. The maintainer's phrasing named "STE100/STC" norms; the binding instruments are the workspace Human-Facing Output Style rules and their `~/.pi/agent/AGENTS.md` master (see Boundary note on STE100).

## Context — where the user is asked to decide

User-ruling moments in the pipeline, enumerated (only seat 1 is this proposal's target):

1. bc ODPs routed to the user — the outcome-axis-flavored subset of resolve-now ODPs (scope / direction / value tradeoffs). Most resolve-now ODPs are author-resolved inside convergence; the user sees the subset the author explicitly routes out.
2. csr checkpoint split-or-escalate, cap-hit, adversarial-stalemate — "escalate to human, never silent-pick" (csr SKILL.md step 3; §Core Positioning: "cap-hit escalates to the human, never silent-pick").
3. psv gate NO-GO and the bounded re-gate (≤2).
4. Requirement mining — "the right requirement is yours to mine" (USER_GUIDE).
5. pd L1-Constitution blocker returns and convergence-stalemate rulings.

The observed pain: at several of these moments the user received a bare question with options and no recommended decision.

## Gap analysis — what already exists vs. what is missing

- The workspace-level decision-item format ALREADY binds every human-facing option presentation in any session run under the workspace rules: recommendation → rationale → alternatives → cost → rollback; and its escape hatch — when there is no recommendation, state what information is missing. Its binding master lives at user level outside this repo (`~/.pi/agent/AGENTS.md`, named by the CLAUDE.md maintenance note).
- Coverage scope (round-2 r2-novel-1 fix, tightened rounds 3–4): the format-carrying derivative `~/.claude/CLAUDE.md` is the user-global config — it auto-loads in every session under the harnesses that read the user-level config (verified per harness: the Claude Code family loads this derivative; pi loads its master `~/.pi/agent/AGENTS.md` directly, and the master carries the format; other harnesses unverified — disclosed premise). Within the VERIFIED harness set, the uncovered population is only third-party adopters of the public snapshot who lack this user-level config — and for them the entire workspace rules file is absent, not just the decision-item format (a much larger gap this proposal does not claim to close). Sessions under unverified harnesses that do not read the user-level config are a second, disclosed uncovered population; Consequence 1 is conditioned on the verified harness set. Round-1's claim that consumer-project sessions load no copy of the format — phrased differently across revisions, so no single verbatim quote is asserted — was false for this user's sessions and is retracted; the round-1 citations of bc ADR #18's consumer report and bc ADR #21's field report as evidence of uncovered consumer sessions are dropped. The re-scope stands on the user-global auto-load fact alone, not on either cited session's recorded configuration (none exists on disk).
- Consequence 1 (revised): within this user's sessions, seats 2–5 need nothing from this proposal — the format is loaded wherever the pipeline runs. Restating the format per-skill inside solidforge would still create unsynchronized second truth sources that drift; the single sanctioned exception is Boundary's labeled quotation, whose sync status is honestly disclosed (Boundary).
- Consequence 2 (now the primary explanation of the observed pain): the format was loaded when the user received naked decisions — so the observation is the ESCAPE HATCH firing (the agent lacked evidence, stated the lack or merely asked) or plain non-compliance, not missing format coverage. The fix for the escape-hatch branch is not a format; it is the step that EARNS the recommendation: gathering the missing evidence BEFORE asking, when the decision warrants that investment. bc is the seat where that step is native: the researcher agent + research_constraints (sources-cited / provenance / cost-bounded) already exist there (bc ADR #13), and bc is the only phase that sees the whole decision context.

## Proposed design — the decision packet (three layers, one format family)

A bc decision moment routed to the user presents as a decision packet. Layers by decision class:

| Layer | Trigger | Shape |
| --- | --- | --- |
| L1 light (default) | preference / idiom class; no external-evidence dependency | the decision-item format, carried as Boundary's labeled quotation (self-contained for third-party adopters without the workspace config) |
| L2 research-backed | load-bearing AND evidence-dependent (modeled on workspace rule 13's reach-condition shape, but BROADER: rule 13 requires fetchable sources; this gate also admits experimentable — spike-deferrable — evidence per bc ADR #21) | evidence pass FIRST → recommendation → cited claims → options × [evidence fit / cost / reversibility / risk] table → cost → rollback |
| L3 SWOT | strategy / positioning class (adopt / pivot / market / direction) | SWOT table + recommendation, self-contained: the S/W cells carry the rationale and the option set under comparison carries the alternatives, so the full decision-item field set is inherited through the table shape (cost → rollback + the decision line explicit); the workspace output norms apply where loaded, best-effort elsewhere |

Routing rules:

- Precedence (round-1 novel-4): when a decision is both strategy-class and evidence-dependent, class conflict resolves to the HIGHER layer; an L3 packet embeds the L2 evidence table (a SWOT whose cells carry cited claims).
- Evidence-pass routing (round-1 novel-6/novel-7): the evidence pass places its research sub-object into `plan_model["research"]` and passes `research_constraints` like any research (no new field; staging-via-convergence per bc ADR #7, which coins the constraint name — bc ADR #4 carries the staging principle; citation corrected per cursor-auto DP-R5-05); multiple packets in one run coexist under distinct `source_ids`. Dispatch bounds follow bc ADR #13 unchanged: multi-source web gathering dispatches the researcher; single-source or codebase-local evidence is self-authored per bc ADR #3.
- Recommendation-first is mandatory in every layer. The honest fallback ("insufficient basis: <missing information>") is a valid presentation WHEN the missing information cannot be fetched — it must then name the cheapest evidence step. Composition with bc ADR #21: for an experiment-open ODP (no fetchable source), the packet's recommendation IS "run the spike first".
- The decision stays human (outcome axis): every layer ends with a decision line naming the decision owner (L3 inherits it explicitly — round-1 DP-05). The recommendation is process-axis work (research + structured comparison); the choice is not. `rightness` stays `human_confirm_required`.
- The research gate is qualitative (like rule 13), not a quota. Load-bearing: the artifact's convergence or the user's adoption depends on the choice. Evidence-dependent: the discriminating facts are NOT YET ESTABLISHED — external and fetchable-or-experimentable, or codebase-local and not yet read (round-4 het4-a04 — this makes the codebase-local evidence-pass branch reachable instead of dead).
- Misclassification detection (round-1 DP-06, trigger re-pointed round-2 r2-novel-3, qualifier dropped round-4 het4-a06): the plan-reviewer gains a warning-tier advisory check on the OBSERVABLE RESIDUE — a resolve-now ODP whose plan-model entry (resolution text / status) shows no evidence step despite evidence-dependent AND load-bearing subject matter (conjunctive, matching the L2 trigger — round-2 r2-novel-4; fold into gap, no new kind — round-4 het4-a08). The plan-model schema carries no user-routing marker, so the seat covers ALL resolve-now ODPs — author- or user-routed — firing on what is on disk, mirroring the bc ADR #21 seat pattern (a review seat, not a deterministic gate; inside the locked Boundary).
- The packet is a PRESENTATION-layer artifact: main-context narration to the human, optionally a companion doc. The companion doc is an EPHEMERAL narration aid — never frozen, never cited downstream; if ever persisted, it follows bc ADR #18 self-containedness (no skill-internal pointers). The packet never enters: the plan-model schema (closed schema, bc ADR #9's `additionalProperties: false` — the forcing function; bc ADR #19 rejected (a) is the seam-field analogy, not a packet ruling — attribution corrected per cursor-auto DP-R5-03), the rule-15 assembled-prompt state lines (minimal one-line claim-free, model-facing — wording corrected per DP-R5-07), or any deterministic gate (rule 4 — "is this decision load-bearing" is a semantic judgment).
- bc's SKILL.md rule text carries the decision-item format ONLY as Boundary's labeled quotation (round-1 blocker fix) — for third-party adopters without the workspace config (rule 10 glossing; rule 15 different-family-consumer default).

## Composition with landed decisions

- bc ADR #21 (external presentation behavior): the two push against unearned certainty from opposite ends — bc ADR #21 against satisfied assumptions about facts (its wording: "never a satisfied assumption"), this proposal against uninformed asks. bc ADR #21 classifies the FACT (experiment-class); this proposal structures the ASK. An experiment-open ODP routed to the user arrives as an L2 packet whose recommendation is the spike.
- bc ADR #20 (clean-cut discipline): lands in the same SKILL.md step-1 author-discipline seat. The packet rule is the ODP-presentation counterpart — same tier (author rule, not gate, not anchor).
- bc ADR #17's tiered-landing pattern: this proposal is deliberately tier 1 (bc seat only); cross-skill extension is a possible later tier, gated on field evidence (mirroring bc ADR #17's deferred tiers 2–3).

## Enumerations to update (rule 5 — adoption executed 2026-10-28; the list landed)

- bc SKILL.md step 1 (the author-discipline seat): the packet rule + the labeled quotation of the decision-item format.
- agents/plan-reviewer.agent.md: the misclassification advisory check (observable-residue trigger) — added round-3 (R3-03 / r3-novel-1; the seat R5 relies on, without which it silently does not exist).
- bc docs/design-decisions.md: bc ADR #22 (decision, rationale, rejected alternatives).
- USER_GUIDE.md + USER_GUIDE.zh-CN.md, bc row: one clause (packet discipline).
- README.md + README.zh-CN.md + GitHub About: audit targets (advisory tier; the audit may honestly conclude "no change needed" — the list entry is the point) — added round-1 (novel-9).
- docs/terminology.zh-CN.md: candidate row for "decision packet / 决策包" — left to the maintainer's terminology discipline, not landed by this proposal.
- Landing-time note (round-1 DP-07c, corrected through round-4 het4-a01; standing note's durable home = bc ADR #22's Maintenance line, round-4 het4-a07): whenever the output-style master (`~/.pi/agent/AGENTS.md`) changes, the doc-audit grep enumerates the bc SKILL.md labeled quotation — the ONLY format copy outside the master-first flow (that flow's own copies, named by the master itself, are `~/.claude/CLAUDE.md` and `~/.cursor/rules/0005-output-language-and-style.mdc`; the other `.mdc` files are unrelated rule packs) — and updates it in the same change.

## Boundary (locked, not touched)

- The workspace decision-item format and the workspace human-facing output norms: NOT normatively re-encoded inside solidforge. The single sanctioned exception (round-1 blocker fix, novel-1/DP-01): a LABELED VERBATIM QUOTATION of the format's ENGLISH CARRIER `~/.claude/CLAUDE.md` (the flow-managed derivative; the `~/.pi/agent/AGENTS.md` master is Chinese — `决策件格式` — and stays the single source of normativity; the quotation tracks the carrier's wording; attribution corrected per cursor-auto DP-R5-04), marked as quoting it (rule-10 gloss), is not a re-encoding. DRIFT DISCLOSURE (round-2 r2-novel-2, honest degradation per rule 3): the quotation's sync on master change is MAINTAINER DISCIPLINE, not part of the existing master-first maintenance flow — that flow (`~/.claude/CLAUDE.md` maintenance note: "Edit the master first, then sync both derived copies in the same change") covers only the user-level derived copies and does not name any solidforge file. The named detection is the Enumerations landing-time grep; nothing deterministic enforces it. The stronger alternative — amending the maintenance note itself to name the bc gloss as a sync target — is an adoption-time option for the maintainer, not landed by this proposal.
- Naming note (round-1 DP-02/DP-03): the binding masters are the workspace Human-Facing Output Style rules and their `~/.pi/agent/AGENTS.md` master. "STE100" has NO binding instrument in this workspace — the in-repo vendored STC spec (`skills/parallel-development/infra/vendor/stc/规范.md`, spec-gaming campaign fixture, non-binding) itself states it borrows ASD-STE100's method but is not its translation. This doc therefore names norms by their binding instruments only.
- plan-model schema: no new field.
- constraints.json / deterministic gates: no new anchor (decision-weight classification is uncodable — rule 4). Advisory review seats are NOT gates and are inside this Boundary.
- Outcome axis: the packet never decides; the choice stays with the named human decision owner.

## Open decision points (resolved 2026-10-28 — dispositions inline; cursor-auto round-5 finding DP-R5-01/06: the heading's pre-adoption framing survived adoption)

- ODP-1 landing scope. RESOLVED 2026-10-28: (A) bc-only — adopted. RECOMMENDATION (superseded by the resolution): (A) bc-only. Rationale: the research seat and the whole-decision context live in bc; within this user's sessions, seats 2–5 already carry format coverage user-globally (Gap analysis). Alternatives: (B) a workspace-wide rule binding all five seats — its payoff concentrates on third-party adopters of the public snapshot, for whom the entire workspace rules file is absent (a gap broader than this proposal); ~6 files (forward estimate), touches the workspace-constitution surface. (A+) A plus a SWOT quick-reference — would CREATE a decision-guidance locus in USER_GUIDE (none exists today; round-2 R2-02), a larger delta than a clause edit. Cost of A: ~5 files (bc SKILL.md, bc ADR #22, USER_GUIDE ×2, agents/plan-reviewer.agent.md). Rollback: single ADR + doc lines; no schema/gate change. The A-vs-B weighing (how much third-party-adopter coverage matters) is the maintainer's outcome-axis call.
- ODP-2 SWOT as the L3 template. RESOLVED 2026-10-28: include — adopted. RECOMMENDATION (superseded): include. Rationale: the maintainer's asked-for frame, scoped to the strategy class where SWOT's situation-analysis shape fits. Alternative: drop — L2's options table already covers the comparison need; strategy decisions ride L2. Cost: one template clause in the SKILL.md rule. Rollback: drop L3; strategy-class decisions fall to L2.
- ODP-3 research-gate wording. RESOLVED 2026-10-28: qualitative reach-conditions — adopted. RECOMMENDATION (superseded): qualitative reach-conditions (load-bearing AND evidence-dependent). Rationale: mirrors rule 13's precedent; no quantified threshold is honestly enforceable on a semantic classification (rule 4). Alternative: a quantified threshold (e.g., budget-capped research minutes per ODP). Cost: qualitative gates may over/under-fire on edge cases. Re-open: on recorded field misfires, mirroring the psv gate proposal's evidence-gated ODP-5 re-open.

## Risks and mitigations

- R1 — research latency and cost added to bc runs: gated (L2 only) + the researcher's existing cost_ledger bounds (bc ADR #13).
- R2 — packet boilerplate on trivial decisions: L1 IS the existing format — zero added ceremony.
- R3 — recommendation anchoring (the user rubber-stamps the recommendation): rollback is a first-class field in EVERY layer (L3 inherits explicitly) and the decision line names the owner. DISCLOSED LIMIT: format alone cannot eliminate anchoring; the rollback field is the practical counterweight, not a cure.
- R4 — the packet's research shares the researcher's same-family ceiling (blind spots): cited claims + provenance tags let the user spot-check; the different-family review leg remains available for load-bearing packets on request.
- R5 — author misclassifies an evidence-dependent AND load-bearing decision as L1 (the pain silently reproduces): the warning-tier plan-reviewer seat (Routing rules, observable-residue trigger) catches it advisory-tier, same-family ceiling disclosed — it detects earlier, it does not block.

## Review record (bc ADR #17 two-leg bootstrap)

- Per-round findings and dispositions are PERSISTED at [docs/decision-packet-proposal.review-record.json](decision-packet-proposal.review-record.json) (round-2 R2-04: folded history auditable, not in-conversation only).
- Round 1 (2026-10-28): doc-reviewer 7 + plan-reviewer 10 findings; 15 fixed / 2 merged — details in the record file and the previous revision's record section.
- Round 2 (2026-10-28): doc-reviewer 5 (0 blocker) + plan-reviewer 5 (2 blockers) findings; all folded:
  - r2-novel-1 (blocker — round-1 fix mis-scoped coverage): FIXED — user-global auto-load factored in; uncovered population re-scoped to third-party adopters; bc ADR #18/#21 deployment-context citations dropped from the coverage claim; Consequence 2 promoted to the primary explanation.
  - r2-novel-2 (blocker — drift note mechanized by nothing): FIXED — Boundary drift disclosure rewritten as maintainer discipline + landing-time grep; maintenance-note amendment noted as the adoption-time stronger alternative.
  - r2-novel-3 (seat trigger unobservable): FIXED — trigger re-pointed to the plan-model residue (resolution text/status).
  - r2-novel-4 (disjunctive/conjunctive ambiguity): FIXED — conjunctive everywhere, matching the L2 trigger's AND.
  - R2-01 (non-verbatim phrase in quotes): FIXED — own characterization; bc ADR #21's actual wording quoted where quoted.
  - R2-02 (A+ names a non-existent USER_GUIDE section): FIXED — A+ stated as creating the locus.
  - R2-03 (L3 omits rationale/alternatives): FIXED — S/W cells carry rationale, option set carries alternatives; field set inherited through the table shape.
  - R2-04 (no persisted record): FIXED — this record file.
  - R2-05 / r2-cov-1 (coverage): hetero leg still not run — disclosed below; r2-cov-1's session-config question is dissolved by the r2-novel-1 re-scope (the coverage claim no longer depends on any session's configuration).
- Different-family (hetero) leg: RUN 2026-10-28 as round 4 (deepseek; see Round 4 below) — this bullet's pre-round-4 "NOT run" status was superseded and is corrected here (cursor-auto round-5 finding DP-R5-02).
- Round 3 (2026-10-28): doc-reviewer 5 + plan-reviewer 3 findings — ZERO new blockers (first clean round); 5 warnings + 3 coverage folded (revision 4):
  - R3-03 / r3-novel-1 (Enumerations omitted the plan-reviewer agent definition): FIXED — entry added.
  - r3-novel-2 (landing-time grep overclaimed coverage — `~/.claude/CLAUDE.md` is a derived copy covered by the master-first flow, not the grep): FIXED — scoped to "every copy NOT already covered by the master-first flow".
  - R3-01 (retraction quote could not be adjudicated verbatim against the overwritten round-1 text): FIXED — paraphrase, no quote asserted.
  - R3-02 (the doc's own ODP-2/ODP-3 presentations violated the decision-item format it declares binding): FIXED — all three ODPs restructured recommendation-first with rationale/alternatives/cost/rollback.
  - R3-C1 / r3-novel-3 (session-configuration asserted as fact): FIXED — re-scope stated to stand on the auto-load fact alone; no session-config assertion.
  - R3-C2 ("every session" universal quantifier): FIXED — scoped to harnesses verified to read the user-level config; disclosed premise.
- Round 4 (2026-10-28): different-family leg (deepseek, via `hetero_doc_review.py`; run dir `workspace/cross-source-review/runs/decision-packet-bootstrap/`, ingested `round4-hetero.json`) on revision 4 — ZERO blockers, 8 warnings + 1 coverage, all gap-hunting (no restatement of prior); all folded into revision 5:
  - het4-a01 (0005.mdc is flow-covered — the master names BOTH derived copies; grep scope narrowed to the bc quotation alone): FIXED.
  - het4-a02 ("ONLY third-party adopters" excluded unverified-harness sessions): FIXED — verified-harness-set scoping + second disclosed population; Consequence 1 conditioned.
  - het4-a03 (doc said six fixes, record said five — the record was wrong): FIXED — record corrected to six.
  - het4-a04 (codebase-local evidence branch unreachable under the old trigger): FIXED — evidence-dependent = "not yet established", external or codebase-local.
  - het4-a05 (csr standard restated with the coverage-verified conjunct dropped): FIXED — both conjuncts stated; this doc tracks the blocker-streak half.
  - het4-a06 ("user-routed" qualifier circular/unobservable — no schema marker): FIXED — qualifier dropped; seat covers all resolve-now ODPs.
  - het4-a07 (standing drift note had no landing destination — no reader at fire time): FIXED — destination = bc ADR #22's Maintenance line.
  - het4-a08 (misclassification seat named no fold target): FIXED — fold into gap, no new kind.
  - het4-a09 (pi attribution: coverage comes from the master, not the derivative): FIXED — per-harness attribution stated.
- Convergence state: round 3 same-family clean + round 4 different-family clean (zero blockers each; 44 findings total across 4 rounds, all folded). The formal csr standard (core claims coverage-verified AND no new Blocker for ≥2 rounds) — this doc tracks its blocker-streak half — stands at one same-family clean round; a further same-family round remains available on request.
- ADOPTED 2026-10-28 (maintainer, "proceed per recommendations"): ODP-1 = A (bc-only); ODP-2 = include SWOT as L3; ODP-3 = qualitative gate; hetero leg run (round 4 above). Landing executed per Enumerations; README ×2 + GitHub About audited — no change needed (pipeline-granularity descriptions; the packet discipline is below their granularity, as was bc ADR #20's).
