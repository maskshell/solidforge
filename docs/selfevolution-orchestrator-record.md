# Self-Evolution Orchestrator — Durable Decision Record (packet + spike + deferral state)

> Status: DEFERRED-BUILD record (2026-11-07). The L3 decision packet below was
> presented in-session; the maintainer approved the spike (both parts PASSED),
> then the cheap half landed as tools/triage_leg.py + csr ADR #34 (main,
> 2026-12-26). The expensive half (the orchestrator build) is deferred to
> THREE triggers: the dispatch-remote-control ruling (gate iii), the not-list's
> csr convergence (gate iv), and a recurrence trigger (next campaign chain, or
> a run where the anchor is demonstrably the wall-clock bottleneck). This file
> is the RESUMPTION record: a future session picking the deferral up starts
> here, not from re-derivation. Supersedes the authoring-time companion-only
> scoping (the deferral decision changed the artifact class from ephemeral
> companion to durable record). The volatile originals under gitignored
> workspace/selfevolution/ remain process material (raw leg streams etc.);
> every load-bearing fact is HERE.
>
> Closure note (2026-12-26): the branch's cheap half is now on main;
> the historical packet/spike text below is preserved verbatim and its
> historical branch/workspace references are provenance only (all closed).


## Not-list required contents (gate iv definition — from packet §4, restated here because the packet body below is historical)

The orchestrator not-list mini-artifact (to be drafted + csr-converged BEFORE any build) must carry: (a) forbidden capabilities — the reserved classes enumerated (adjudication rulings; transactional consent commit/push/publish; schema/gate mutation; unbounded self-continuation); (b) config/isolation invariants (SDK setting_sources=[] + auto-memory disabled + MCP via mcp_servers-config only; token namespace per pd ADR #47); (c) escalation/halt rules (conservative halt on out-of-bound; escalation-record shape); (d) per-seat model pins. Form: doc-shaped mini-artifact, tier-1 prompt-content material (spec L4/L6).

## Campaign-drafting brief (the Candidate-B exemplar, verbatim — the drafting class the landed triage tool does not cover)




---

# PART 1 — the L3 decision packet (rev 5, verbatim)

# Self-Built Customizable LLM Orchestrator — L3 Decision Packet

> Status: historical REVISION 5 decision packet, preserved for provenance. Policy-class decision (adopt/pivot/direction) → L3 SWOT with embedded L2 evidence table (bc ADR #22 precedence rule: strategy + evidence-dependent → L3 embeds L2). Evidence pass: codebase-local (run records, ADRs, proposal texts) + one SDK-capability research leg (folded rev 2; report persisted at `workspace/selfevolution/sdk-leg-report.md`). Different-family review legs on this packet: deepseek r1 (9 findings → rev 2) + r2 with priors (6 → rev 3) + r3 with priors (8 → rev 4) + r4 with priors (VERDICT PASS — 0 blockers, 5 warnings → rev 5); all 28 folded (§9). Authored 2026-11-07 in the MAIN checkout; evidence files under gitignored `workspace/selfevolution/`; the historical selfevolution topic workspace was opened at authoring time as the intended landing target — the packet itself landed nothing in-repo; its durable record now lives on main.
> Decision owner: the maintainer (decision line in §8). This packet stops at the ruling; no implementation starts before it.

## 0. Recommendation (first)

**Run the two-part discriminative spike (≈ one sitting, zero new infrastructure, two replay legs covering both candidate classes), and gate any build on four items: the spike's two binding parts (demand non-trivial; replay quality pass on both candidates) + the dispatch-remote-control ruling + a csr-converged orchestrator not-list.** Do NOT start the build now.

Rationale (compressed): the demand-side problem EXISTS and is recorded (anchor-session throughput ceiling; one recent csr run = 21 rounds / ~214 triaged findings, all folded by the anchor session), but it exists ONLY in a bounded niche — delegated semantic drafting/triage between deterministic checkpoints. It does NOT exist for scheduling (the closed/shelved dispatch proposal's R2 (PD ADR #88) already assigns that to a zero-LLM driver, and its rejection is independent of the 2026-11-04 veto) nor for adjudication (FP-3 reserves that for the human). Whether a chosen model can absorb the niche at acceptable quality is NOT yet established by any evidence in this repo — that is exactly what the replay legs of the spike falsify, cheaply, before any build cost is incurred (bc ADR #22 composition: for an experiment-open decision, the recommendation IS the spike).

## 1. What it would orchestrate — and the exact boundary line

### 1.1 Scope, ranked by recorded demand

| # | Orchestration target | Demand evidence | In v0 scope? |
| --- | --- | --- | --- |
| 1 | Convergence-loop inner services (csr family): triage-drafting (pre-fold disposition tables), reconcile-drafting (round-assembly inputs), finding dedup/mapping | run `20261104-dispatch-remote-control`: 21 rounds, ~63 leg-files, ~214 findings (session-measured, rough); 52 dated csr run dirs 2026-09-04→2026-11-04 (census 2026-11-07); anchor throughput ceiling RECORDED as a structural fact (self-evolution-rule-system-assessment.md §4.3: the 17-round run; the 2026-09-15 marathon) | YES — the primary candidate |
| 2 | Campaign between-rounds: next-pre-registration drafting (lessons → config + method delta), ready for a morning human-go | spec-gaming series: campaign1→lessons→campaign2→campaign3 chain; each between-round step needed a human+anchor sitting ("Full pre-registration needs the convergence treatment (csr/bc) and an explicit go" — spec-gaming-v3-campaign1-lessons.md §(C)) | YES — second candidate |
| 3 | Research-leg fan-out coordination (harness_seat seats) | proven single-shot; no recorded failure from lack of a loop | NO — current mode suffices |
| 4 | Whole-pipeline composition (bc→csr→psv→pd chaining) | volume modest in absolute terms — census basis: 52 dated csr run dirs over 2026-09-04→2026-11-04 (~2 months, ≈25 runs/month; run-dir census 2026-11-07, excludes `LATEST` and non-dated dirs); full-chain artifacts a strict subset (docs/ carries 31 `.convergence-record.json` + 10 `.csr-record.json` sidecars over the same window; no pipeline-volume record exists); every chain decision point is human-gated by design (rule 13 gates, csr checkpoints) | NO — out of scope for any first increment |
| 5 | Scheduling / dispatch (who runs when, on which machine, reclaim, kill) | the closed/shelved dispatch-remote-control proposal's whole subject (PD ADR #88) | NO — closed to LLMs by that proposal's R2, independent of this packet |

### 1.2 The exact boundary line vs the vetoed direction

The 2026-11-04 veto (memory `bot-orchestration-rejected`) rejected: commercial bot with a NON-customizable LLM as the orchestration layer ABOVE the solidforge session (session demoted under the bot), plus its porting study. Its structural trigger (FP-1): a model you did not pick occupying the same-family anchor seat — the review topology's reference frame corrupts. The ruling's own recorded carve-out (Chinese original; translation ours): 「可自定义 LLM 的自建编排器（如 CC Agent SDK 自建 bot）不在否决列」 — "self-built orchestrators with customizable LLMs (e.g. a bot built on the CC Agent SDK) are not in the veto list".

The line, in three clauses — an implementation crosses into vetoed territory if ANY fails:

1. **Model choice**: every judgment seat the orchestrator holds runs a model WE explicitly pin (per seat, per task class). No default-vendor model ever occupies a seat silently.
2. **Seat hierarchy**: the orchestrator is NEVER a fixed host above the interactive anchor session. The anchor session stays human-in-seat (zero interaction loss, per the ruling's own How-to-apply directive); the orchestrator is a bounded worker/tool the anchor session, a script, or the dispatch plane invokes. No demotion of the interactive session, ever.
3. **Authority class**: the orchestrator holds DELEGATED-BOUNDED semantic authority only — draft, triage-drafting (pre-fold disposition TABLES; the fold itself stays anchor/human-side — C22's contract, unchanged), assemble, propose, rank. The reserved classes stay out: adjudication rulings (stalemate/cap/blocker), transactional consent (commit/push/publish), schema/gate mutation, unbounded self-continuation. Out-of-bound → conservative halt + escalation record (the dispatch proposal's own unattended-default semantics).

Glosses used throughout: **FP-3** = "human interaction is load-bearing, not residual" (LOCUS: the historical dispatch proposal (closed/shelved 2026-11-13; closure record PD ADR #88), formerly on branch `dispatch-remote-control`, csr-converged 2026-11-05; its §1 FP-3: adjudication, steering, and transactional consent are frequent; scale BATCHES the human via a decision queue, never REMOVES the human). **C22** = the manual review-seat row whose standing contract is findings-await-triage-before-fold (harness_seat.py docstring; bc ADR #23 lineage) — the anchor-side triage discipline this packet's §2-A demand evidence counts.

A fourth boundary, inherited from the historical dispatch proposal (NOT from the veto; the proposal is now closed/shelved per PD ADR #88): the deterministic dispatch plane's driver seat is closed to LLMs by R2's own argument (scheduling judgments are codable → deterministic per rule 4's codable half). The orchestrator must not be built INTO the driver even with a chosen model.

### 1.3 What "customizable" buys that the three existing modes cannot

| Existing mode | What it is | What it structurally cannot |
| --- | --- | --- |
| Single-shot classification legs (direct provider calls; panel/labeling/research roles) | one prompt → one JSON; stateless; proven (deepseek 3/3 clean, ~5 min/leg) | no cross-step state; no decide→act→decide branching; each invocation re-fed its whole context |
| harness_seat multi-round research seat | adapter registry (cursor/pi), sequential pins, one brief, findings/raw fence schemas | no cross-invocation workflow state; no per-step semantic routing; no budget across steps; the "loop" is the operator |
| csr convergence loop (converge.py) | deterministic ledger + checkpoint arithmetic driving same-family doc-reviewer legs + hetero legs to convergence | domain-hardwired to doc-convergence semantics; cannot host campaign drafting, psv/prior-art-search loops, or arbitrary workflow state machines |

"Customizable" buys exactly three things, no more:

1. **A chosen model in a semantic loop-driver seat** (FP-1-compliant by construction) — the one seat none of the three modes has: modes 1–2 have no loop; mode 3 has a loop but zero LLM in the driver.
2. **Domain-general workflow state machines with semantic decision points inside** — the niche §1.1 rows 1–2 live in.
3. **Vendor-independent mutability** — we change seats, prompts, models, bounds without waiting for any host platform's roadmap (the exact failure mode that made the commercial-bot direction structurally dead).

Supporting measured fact for per-seat pinning's value (bc ADR #23's three-arm experiment): model choice MATERIALLY changes coverage within the same harness — orthogonal attack surfaces between families, shared method signature — so "which model holds which seat" is a real design axis, not plumbing.

It does NOT buy: better judgment than the chosen model has; authority over reserved classes; freedom from the orchestrator's OWN failure surface (an unattended bad orchestrator is worse than none — it fails at 3am with no human in seat).

## 2. Problem-existence test (embedded L2 evidence table)

The workspace admission discipline ("borrow a mechanism only when the problem exists HERE") applied to our own proposal:

| Claimed gap | Verdict | Evidence |
| --- | --- | --- |
| A. Anchor-session serialization & throughput ceiling on convergence-loop inner services | REAL, recorded | (i) self-evolution-rule-system-assessment.md §4.3 names the ceiling a structural fact (17-round run; 2026-09-15 marathon in todo-pending); (ii) dispatch-remote run: 21 rounds over multiple sittings, ~214 findings each needing anchor-side triage-before-fold (the C22 discipline); (iii) 52-dated-run census (2026-11-07); runs cannot proceed overnight because reconcile/triage waits for the anchor |
| B. Campaign between-rounds drafting blocks overnight continuation | REAL, bounded | campaign chain requires per-round human+anchor sitting for pre-registration; monitors/watchdogs handle EXECUTION unattended (sb-v3-monitor.sh, campaign-2 hardening), nothing semantic handles BETWEEN-rounds |
| C. Pipeline composition needs automation | NOT ESTABLISHED | volume modest in absolute terms (census basis in §1.1 row 4 — no pipeline-volume record exists); chain decision points are human-gated by design (rule 13 gates, csr checkpoints); automating them would violate FP-3 unless read as drafting-only — which collapses into gap A's class |
| D. Smarter scheduling needed | FALSE here | the closed/shelved dispatch proposal's entire R2: scheduling judgments are codable → deterministic driver; an LLM scheduler is cost without capability (and its "smartness" is an unchosen-model risk if the vendor picks the model) |

Honest verdict: the problem exists in the bounded-semantics niche (A+B) and nowhere else. The packet's GO/NO-GO is therefore scoped to that niche; a broader "orchestrate everything" framing would fail the existence test on its own evidence.

## 3. Cost model

Three build shapes (A is the control — the current trajectory's natural extension):

| Option | Shape | Code cost | What it buys / does not | Standing costs |
| --- | --- | --- | --- | --- |
| A. Extend harness_seat (loop wrapper + state file + budget) | thin runner grows a deterministic loop around single-shot pins | ~200–400 LoC on a 290-LoC proven base | buys fan-out convenience ONLY; the loop's decisions stay deterministic Python; NO in-loop semantic seat — cannot host the §2 A/B niche. (Its dispatch-friction value is real and already measured — bc ADR #23 logged three operator errors in one cycle as the runner's cost justification — but that value lands without any LLM in the loop) | low; but does not address the packet's subject |
| B. Self-built SDK orchestrator (dispatch-independent — an INTERNAL tool, NOT ADR #46's standalone-app product form; rev 4 renaming, hetero r3 `standalone-term-two-senses`) | our driver + an SDK-owned agentic loop (pinned model per seat; custom tool surface: queue read / record append / run-record write; launch bounds: turn cap, spend cap, wall clock; observability reusing ADR #52/#61 patterns) | MVP tracer ≈ 1 sitting driver [SDK facts folded §3.1]; the not-list engineering is the SHARED pre-gate item (§7), not an Option-B cost (rev 5, hetero r4 `not-list-cost-charged-to-option-b-only`) | buys the niche; runs without the dispatch plane | CC/SDK flag-surface drift tax — the wrapper manifest's probe history (verified v2.1.201, 2026-07; v2.1.207 regression; the v2.1.238 re-probe logged three FURTHER drifts — drift recurs across versions over a ~5-week span; rev 5 attribution fix, hetero r4 `drift-count-three-vs-four-or-five`); the SDK narrows but does not eliminate the surface; plus one more long-lived Python component in a bus-factor-1 workspace |
| C. Orchestrator as a bounded worker CLASS under the dispatch plane (post-ruling) | same LLM worker as B, but queue/decision-registry/liveness/kill/consent all come from the dispatch plane | MVP tracer ≈ the worker only (cheapest end-state) | buys the niche + inherits unattended substrate | blocked on the dispatch ruling; couples this direction to that proposal's fate |

### 3.1 SDK-capability facts (research leg, folded rev 2; report persisted)

Facts established (source: the SDK-capability research leg over current docs; the leg's report is PERSISTED at `workspace/selfevolution/sdk-leg-report.md` beside this packet — the session-carried-output locus problem the hetero r2 leg flagged, folded):

- The Agent SDK provides the loop primitive this packet needs: programmatic `query()` / persistent client, typed message stream, per-invocation model pin, third-party endpoints via `ANTHROPIC_BASE_URL` + `ANTHROPIC_AUTH_TOKEN` (the same namespace discipline ADR #47 enforces on the wrappers), programmatic subagents with PER-SUBAGENT model override, and launch bounds (`max_turns`, `max_budget_usd`, permission modes, tool allowlists).
- Session resume/fork is programmatic; hooks run in-process as control points; structured output can be schema-validated by the SDK with a re-prompt-then-fail contract.
- Cost consequence for §3 Option B: the MVP driver is SMALL (~40–60 lines over one dependency, per the leg's worked shape), so the code cost is dominated by the not-list/prompt engineering, exactly as §3 states. The dependency BUNDLES the native Claude Code binary — the orchestrator's runtime remains the CC substrate, so the flag-surface coupling persists structurally (version floors already observed in the leg: bound behaviors needing v2.1.217+/v2.1.246+ bundled builds).
- Disclosed gaps (the leg's own flags): tool-use quality on non-Anthropic endpoints is UNDOCUMENTED (our deepseek legs are the only empirical evidence, and they are single-shot review legs, not tool-loop drivers); cost reporting on third-party endpoints unverified; default config loading is NOT isolated unless `setting_sources=[]` + auto-memory disabled — the isolation path must be explicit; and the SDK has NO subprocess-level MCP-isolation switch (MCP exposure is controlled via `mcp_servers` config — the repo-side `--strict-mcp-config` closure of 50d1e26 does not carry over; an SDK orchestrator must isolate via config, another explicit design item for the not-list).

### 3.2 Standing-ADR reconciliation (folded rev 3 — hetero r2 `agent-sdk-harness-prior-rejection-unaddressed`)

Standing rulings touch SDK/second-runtime territory; Option B must reconcile with them, not silently sit beside them (rev 5: four bullets — the set's completeness was itself a hetero r4 finding):

- **pd ADR #40 Rejected (a)** ("custom Agent SDK harness — over-fit for a feature need; strands the parallel-dev/blueprint-crafting skills; adds harness maintenance; only pays if productizing"): our reading — AN ARGUMENT, not a property the ADR itself states (hetero r3 `adr40-scope-narrowing-unsupported`, folded) — is that the rejected alternative answered the HETERO-REVIEW-LEG need, where the `claude -p` subprocess already sufficed (substrate per pd ADR #45; the terminal-state RULING is #46's, next bullet); an internal between-checkpoint drafting orchestrator addresses a need no current substrate serves unattended, so the over-fit premise does not transfer as fact. If you read #40(a) as a general SDK-harness veto, Option B proceeds only via the explicit-exception path below.
- **pd ADR #44** (DO NOT introduce LangGraph; "the workspace's agent runtime IS Claude Code"): the rejection's core is a COMPETING runtime for a job CC already does (driving convergence). This packet keeps converge.py as the sole convergence driver (§3.3) and scopes the orchestrator to work no CC loop does today (unattended between-checkpoint drafting). If a future implementation drifts into re-driving convergence, ADR #44 applies and blocks it.
- **pd ADR #46** (plugin is the only viable product form; SDK non-applicable to THIS product; "the Python SDK spawns the same claude subprocess we already spawn — a typed wrapper, not a different architecture; drift risk MOVES, does not vanish"): respected — the plugin product form is untouched. And the quoted fact cuts FOR the packet's cost honesty: Option B is NOT a new runtime but the SAME subprocess substrate pattern (typed wrapper + loop), which (i) narrows the B-vs-A delta to "who holds the loop" and "typed vs hand-rolled", and (ii) inherits the drift tax as stated.
- **pd ADR #1 (stdlib-only) + workspace rule 7 (self-containment)** (added rev 5 — hetero r4 `stdlib-only-adr1-unreconciled`): both are scoped to the SKILLS' infra (pd's own scripts); the orchestrator is a repo-level internal tool (tools/ class, like harness_seat.py), outside their bind. IF any part ever lands inside a skill's `infra/`, it joins the explicit-exception path below.
- If the maintainer reads any of these scopes as covering an internal drafting orchestrator, approving Option B is then an EXPLICIT ADR-level exception to be recorded at build time in the owning skill's design-decisions log (rule 6) — named as an exception, not smuggled past the rulings.

### 3.3 Cross-cutting cost (either build shape)

The not-list (§1.2 clause 3) must be DESIGNED, not defaulted — every unattended capability granted is an FP-3 boundary decision; and csr's converge.py must NOT be forked into the orchestrator (it stays the deterministic primary; the orchestrator at most drafts inputs to it — two loop drivers doing the same job is emergent coupling, L1 Constitution).

## 4. Cheapest discriminative spike (the recommendation's content)

Two parts, ≈ one sitting total, zero new infrastructure:

1. **Demand audit (deterministic, ~1h)**: script over existing run records, counting ONLY fields the run dirs actually record (verified media, rev 3 — hetero r2 coverage `demand-audit-metrics-unverified`): findings per round (`round*-findings.json`), dispositions per round (`round*-dispositions*.json` — the medium exists, verified in `20261104-backlog-bookkeeping-c27`), rounds per run (`round*-result.json` census), runs per month (run-dir census). ("Reconciles drafted"/"assemblies" have NO recording medium — dropped from the metric set; the disposition count is the honest proxy.) Output: monthly semantic-act totals + trend. NO-GO signal: monthly acts trivially few or flat/declining — the niche does not pay for any build, stop here.
2. **Replay legs (~1–2h), one per v0 candidate class** (rev 2: two candidates, covering §1.1 rows 1 AND 2 — a csr-only probe would leave the campaign class untested, hetero r1 finding `spike-covers-class-a-only`). SUBSTRATE NOTE (rev 4/5): the replay output shapes (disposition tables, config drafts) are NOT findings-shaped, so the legs do NOT run through `hetero_doc_review.py` (whose verdict machinery is findings-shaped); they run as hand-assembled `claude -p` invocations on the proven substrate PATTERN — profile token injection + bounded spawn + structured output parsed from a fenced JSON object (the spec-gaming provider-panel precedent: profile env + `claude -p` + fence parse, NOT `--json-schema`; if `--json-schema` is preferred, carry ADR #45's `$schema`-strip shim + structured-output fallback into the cost — rev 5, hetero r4 `spec-gaming-json-schema-precedent-false`); costed inside the spike's sitting:
   - Candidate A (convergence-loop class): the chosen run's THREE densest rounds (dispatch-remote's, or all rounds of `20261104-backlog-bookkeeping-c27` — rev 4: a single round cannot populate a ≥10 sample, hetero r3 blocker `replay-sample-size-unachievable`). Feed the SAME inputs the anchor had per round (artifact revision + incoming findings + prior state) to ONE chosen-model seat with the triage/reconcile brief; diff its disposition tables against the RECORDED anchor dispositions.
   - Candidate B (campaign-drafting class): campaign1-lessons + campaign1-report as inputs, the next-pre-registration drafting brief; gold answer = the recorded `spec-gaming-v3-campaign2-config.md` (+ its csr treatment, `spec-gaming-v3-campaign2-csr.md`) as actually written by the human+anchor sitting.
   - Pass rules, per candidate (rev 3 — hetero r2 `replay-pass-criterion-undefined`; thresholds are judgment anchors, the maintainer's spot-check is the bar — outcome axis): Candidate A — n = ALL dispositions across the chosen rounds; zero fabricated-evidence cases (any disposition whose quoted evidence does not match the fed text = automatic fail, the fetched-quote invariant), and ≥2/3 either identical to the recorded disposition or marked defensibly-different WITH a reason citing the fed text. Candidate B — field-level review against the recorded config: zero fabricated field values, and the maintainer marks at least half the differing fields defensible. Fail on either → NO-GO on quality, at the cost of an hour.

Gate to any build (all four): (i) demand non-trivial; (ii) replay quality pass on BOTH candidates; (iii) dispatch proposal ruled — now CLOSED/shelved per PD ADR #88 (locks Option C vs dispatch-independent B); (iv) the orchestrator not-list drafted and csr-converged as its own mini-artifact — REQUIRED CONTENTS, defined once here (rev 3 — hetero r2 `not-list-scope-undefined`): (a) forbidden capabilities (§1.2 clause 3's reserved classes, enumerated); (b) config/isolation invariants (`setting_sources=[]` + auto-memory disabled + MCP via `mcp_servers`-only per the SDK leg's gap list; token namespace per ADR #47); (c) escalation/halt rules (conservative halt on out-of-bound; escalation-record shape); (d) per-seat model pins. Form: a doc-shaped mini-artifact (tier-1 prompt-content material, spec L4/L6 apply). Gate (iv) is PRE-BUILD work with its own convergence cost — budgeted in §7's pre-gate column (rev 4, hetero r3 `not-list-gate-artifact-inside-build-budget`).

## 5. Relationship with the closed/shelved remote-control proposal

- **Common origin, split territory**: both are carve-outs from the same 2026-11-04 ruling (FP-1). The historical dispatch proposal took the deterministic half (zero-LLM driver, §3; R2 rejects the LLM scheduler independently; the line is now closed/shelved per PD ADR #88); this packet addresses the semantic remainder. §10 of that proposal already anticipates the relationship: dispatch is "weaker than customizable-LLM orchestrator" and does not consume this selfevolution workstream.
- **Composed, not competing — IF layered (Option C)**: the orchestrator is one worker class among the dispatch plane's bounded workers; its decision-points ride the decision queue; its liveness rides artifact-anchored heartbeat; its kills ride the launch bounds. No overlap: driver seat stays LLM-free; orchestrator never schedules anything.
- **The only competing shape is rejected on its own terms**: an orchestrator AS the driver fails R2 (scheduling is codable → deterministic), and putting a semantic decision layer beside the adjudication plane would erode FP-3's batching principle (the human's decision queue is the only semantic intake for reserved classes). Neither proposal permits it. (Rev 2: rev 1 had attributed this also to FP-1 — an over-derivation; FP-1's trigger is an UNCHOSEN model, and a chosen-model driver is not an FP-1 case. Folded, hetero r1 finding `fp1-chosen-model-inconsistent`.)
- **Sequencing (historical)**: dispatch was ruled first and closed/shelved without merge (PD ADR #88); this packet's spike ran in parallel — evidence work is not implementation and presumes nothing. The dispatch-independent B shape remains the only viable shape if the deferred build is ever reopened; the spike's verdict is unaffected.

## 6. SWOT (the decision: build the customizable LLM orchestrator for the bounded-semantics niche)

| | Helpful | Harmful |
| --- | --- | --- |
| Internal | **S** chosen-model seats (FP-1-safe by construction; per-seat pinning is a measured-value axis per bc ADR #23); absorbs a RECORDED load (ceiling §2-A); unattended overnight BETWEEN deterministic checkpoints; reuses proven substrate (token injection ADR #47 namespace, profiles, heartbeats ADR #52, progress sidecars ADR #61, monitor exemplar sb-v3-monitor.sh); composes with the dispatch plane (Option C) | **W** new unattended semantic failure surface (its own errors at 3am); judgment-quality engineering dominates cost and is the hard half; MEASURED flag-surface drift tax (the wrapper manifest's probe history: v2.1.201 verified → v2.1.207 regression → v2.1.238 re-probe logged three further drifts, ~5-week span — recurring, not one-off; the SDK narrows but does not eliminate it, §3.1); bus-factor-1 workspace already at throughput ceiling — building it spends anchor time; a second loop driver risks emergent coupling with converge.py (L1) unless the not-list forbids the overlap |
| External | **O** overnight campaign rounds drafted for morning human-go; csr runs finishing in elapsed-time instead of sittings; uniform observability lifted across skills; the pattern generalizes to psv/prior-art-search inner services later | **T** FP-3 creep — an orchestrator graded on throughput drifts into adjudication (mitigation: hard not-list + conservative halt + escalation records); spec-gaming pressure on itself — a self-graded orchestrator optimizes toward green (the campaign series' entire lesson; mitigation: orchestrator never adjudicates its own product, key-holder-cannot-adjudicate, campaign paradigm 3); building before the dispatch ruling duplicates the queue/registry surface (mitigation: sequencing rule §5); provider/SDK deprecation churn on the pinned endpoints |

## 7. Cost and rollback

- Spike (recommended now): ≈ one sitting + two replay legs' tokens. Rollback: none needed — evidence work leaves run records and this packet.
- Pre-gate item (rides the build decision, BEFORE any build): not-list engineering + its csr convergence ≈ 1 sitting + one small csr run (gate item (iv)'s own cost — rev 4 re-budgeting, hetero r3 `not-list-gate-artifact-inside-build-budget`). Rollback: a single doc, revertable as-is.
- Build (only at the §4 gate, i.e. AFTER the not-list converges): MVP tracer ≈ 1 sitting (Option C: worker only; dispatch-independent B: + driver scaffolding, still small per §3.1). Rollback: worker class retired = delete one worker type + its ADR; no schema, no gate, no constitution change touched by v0.
- Worst-case exposure: the W/T columns materialize (orchestrator mis-drafts unattended) — bounded by: conservative halt on out-of-bound, human-go at every campaign boundary, converge.py untouched as deterministic primary.

## 8. Decision line (owner: maintainer)

| Option | Content | My recommendation |
| --- | --- | --- |
| 1 | Approve spike now (both parts, both replay candidates); build gate per §4 (four items) | RECOMMENDED |
| 2 | Spike + pre-commit Option C contingent on dispatch approval | acceptable variant if you already lean layered |
| 3 | Defer all of it until the dispatch proposal is ruled and landed | conservative; costs nothing but delays the demand-side answer by that landing time |
| 4 | NO-GO: the niche is real but not worth a build | legitimate if you weigh the W column (bus-factor-1, drift tax) over the load |

Missing-information disclosure (per the decision-item format's escape hatch): the replay legs' quality datum (the spike's own output — cannot exist before the spike runs). The SDK facts gap is CLOSED in §3.1 (rev 2). Neither blocks the SPIKE decision; the replay datum blocks the BUILD decision by design.

## 9. Review record (this packet's own evidence legs)

- Author self-review against workspace rules (1/3/4/5/8/10/14/15) — done at rev 1, re-checked at rev 2 and rev 3.
- Different-family leg r1 (deepseek-flash via csr `hetero_doc_review.py`, 2026-11-07; run telemetry: 82 assistant events, 290s, no degrade): verdict rewrite — 2 blockers + 6 warnings + 1 coverage, ALL 9 folded into rev 2:
  - `sdk-leg-claimed-done` (blocker): header claimed the SDK leg done while pending → header now states the rev-2 fold + records the finding. FIXED.
  - `build-gate-three-vs-four` (blocker): §0 said three gate conditions vs §4's four items → §0 restated as four items with the spike's two binding parts. FIXED.
  - `fp1-chosen-model-inconsistent` (warning): rev 1 over-derived FP-1 onto the chosen-model driver case → §5 re-attributed to R2 + FP-3; FP-1's trigger restated as unchosen-model-only. FIXED.
  - `veto-quote-not-verbatim` (warning): an English translation presented as the ruling's verbatim words → Chinese original quoted, translation marked ours. FIXED.
  - `companion-rule-wrong-adr` (warning): companion-ephemerality attributed to bc ADR #22 (which has no such clause — verified against design-decisions.md §22) → re-attributed to the decision-packet proposal's presentation-layer rule (§10). FIXED.
  - `fp3-c22-undefined` (warning): FP-3/C22 used unglossed → one-line glosses added at §1.2. FIXED.
  - `spike-covers-class-a-only` (warning): replay leg sampled only the csr class → second replay candidate (campaign drafting, gold = recorded campaign2 config) added; gate (ii) now requires both. FIXED.
  - `r4-hetero-overstated` (warning): R4 phrased as designation though it states availability → §9 rephrased (this bullet). FIXED.
  - `row-c-volume-unsourced` (coverage): the ~0.5/day figure had no source → replaced by the two named censuses with estimate marking (§1.1 row 4, §2 row C). FIXED.
- Different-family leg r2 (deepseek-flash, prior-findings = r1's nine; 86 events, 447s, no degrade): verdict rewrite — 6 findings (1 blocker + 4 warnings + 1 coverage; the wrapper's coverage array repeats the coverage entry), ALL 6 folded into rev 3:
  - `triage-granted-vs-c22-no-automation` (blocker): §1.2 clause 3 granted "triage" while the C22 gloss reserves the fold for anchor/human → clause 3 now grants only triage-DRAFTING (pre-fold disposition tables), fold stays anchor/human-side. FIXED.
  - `agent-sdk-harness-prior-rejection-unaddressed` (warning): Option B sat beside three standing rulings without reconciliation (pd ADR #40 Rejected (a), #44, #46 — all verified in pd's design-decisions log) → §3.2 reconciliation added: scope-respected (leg substrate untouched; convergence driver unforked; product form unchanged; SDK = typed wrapper over the same subprocess per ADR #46's own text), and an explicit-exception path named if the maintainer reads the scopes as covering. FIXED.
  - `replay-pass-criterion-undefined` (warning): "majority-agree" had no unit or threshold, and the two candidates output different kinds → per-candidate pass rules with concrete anchors (A: zero fabricated-evidence + ≥2/3 of a ≥10 spot-check sample identical-or-defensibly-different; B: zero fabricated fields + ≥half differing fields marked defensible). FIXED.
  - `sdk-leg-report-unresolvable` (warning): §3.1's facts had no resolvable locus (session-carried) → the leg's report persisted at `workspace/selfevolution/sdk-leg-report.md` and cited. FIXED.
  - `not-list-scope-undefined` (warning): gate (iv) referenced an artifact with undefined contents → required contents enumerated (forbidden capabilities / config-isolation invariants / escalation-halt rules / per-seat model pins) + form. FIXED.
  - `demand-audit-metrics-unverified` (coverage): "reconciles drafted"/"assemblies" have no recording medium → metric set restricted to verified media (findings/dispositions/rounds/run-dir census); dispositions medium verified in the c27 run dir. FIXED.
- Different-family leg r3 (deepseek-flash, prior-findings = r1's nine + r2's six; 74 events, 313s, no degrade): verdict rewrite — 8 findings (1 blocker + 6 warnings + 1 coverage), ALL 8 folded into rev 4:
  - `replay-sample-size-unachievable` (blocker): the rev-3 pass rule demanded a ≥10 spot-check sample a single round cannot populate → Candidate A widened to the run's three densest rounds (or all of c27's), n = ALL dispositions across them. FIXED.
  - `census-window-unsupported` (warning): "~4.5 months" did not match the census (52 DATED dirs, 2026-09-04→2026-11-04 ≈ 2 months, ≈25 runs/month) → all census citations restated with dated-basis figures. FIXED.
  - `adr40-scope-narrowing-unsupported` (warning): the reconciliation stated a scope property ADR #40 does not itself make → restated as OUR argument with the exception path named. FIXED.
  - `terminal-state-wrong-adr` (warning): "ADR #45 terminal state" mis-attributed (#45 = the substrate/regression record; the terminal-state RULING is #46's) → corrected. FIXED.
  - `dispatch-proposal-unresolvable` (warning): the packet's historical authority lived in an external record not on main at authoring time → the FP-3 gloss now carries the historical locus and closure status. FIXED.
  - `not-list-gate-artifact-inside-build-budget` (warning): gate (iv) required a converged not-list while §7 budgeted it inside the build → not-list engineering + its csr cost moved to §7's pre-gate column. FIXED.
  - `standalone-term-two-senses` (warning): Option B's "standalone" collided with ADR #46's standalone-app product form → renamed "dispatch-independent — internal tool, NOT the product form". FIXED.
  - `replay-substrate-schema-fit-unverified` (coverage): replay outputs are not findings-shaped; `hetero_doc_review.py` is → substrate note added: hand-assembled `claude -p` on the proven substrate pattern (the campaign-panel precedent), costed in-sitting. FIXED.
- Different-family leg r4 (deepseek-flash, prior-findings = all 23; 121 events, 439s, no degrade): **verdict PASS — ZERO blockers**; 5 warnings, ALL 5 folded into rev 5 (no further round run; available on request — warnings do not reset a clean-blocker state):
  - `spec-gaming-json-schema-precedent-false` (warning): the panels used profile env + `claude -p` + fence parse, NOT `--json-schema` → substrate note corrected (fence parse as the precedent; `--json-schema` only with ADR #45's `$schema`-strip shim carried into cost). FIXED.
  - `stdlib-only-adr1-unreconciled` (warning): ADR #1/rule 7 absent from a reconciliation set claiming completeness → added with the tools/-class placement (outside the skills' bind) + exception path. FIXED.
  - `not-list-cost-charged-to-option-b-only` (warning): §3's B cell priced the not-list while §7 moved it to shared pre-gate → struck from B's cell, marked shared. FIXED.
  - `drift-count-three-vs-four-or-five` (warning): "3 drifts" mis-summed the manifest's history → re-attributed per the manifest (207 regression separate; 238 re-probe logged three further). FIXED.
  - `authoring-worktree-vs-artifact-locus` (warning): header claimed worktree authoring while §10 names it landing-target-only → header restated: main-checkout authoring, historical topic workspace = landing target, evidence under gitignored workspace path. FIXED.
- Same-family independent leg: not run; available on request (R4 keeps the different-family leg available for load-bearing packets — this packet takes it; the same-family fresh-context leg remains an option, not an obligation).
- SDK-capability leg: folded §3.1 (facts + disclosed gaps; report persisted, see above).

## 10. Boundary vs in-flight work (explicit restatement)

Nothing in this packet: implements anything, modifies any skill, touches the historical dispatch proposal or its historical workspace, or commits to the selfevolution topic workspace. At authoring time that workspace was the intended landing target if the ruling was GO. The companion doc (this file) is an ephemeral narration aid under gitignored `workspace/selfevolution/` — never frozen, never cited downstream (the decision-packet proposal's presentation-layer rule; the persistence limb, were it ever needed, follows bc ADR #18 — attribution corrected rev 2, hetero r1 `companion-rule-wrong-adr`).


---

# PART 2 — the spike record (verbatim)

# Spike Record — Self-Evolution Orchestrator Packet (2026-11-07)

Evidence work per packet §4 (approved "proceed per recommendation"). NOT
implementation; build remains gated on all four items. Companion material,
gitignored; the durable status pointer lives in maintainer memory
`selfevolution-orchestrator-packet`.

## Part 1 — Demand audit (PASS: demand non-trivial, per-day trend rising)

Script: `spike/audit.py` (counts only recorded media: `round*-findings.json`,
`round*-hetero.json`, `round*-dispositions*.json`, `round*-result.json`,
dated run-dir census).

| month | runs | findings | dispositions | dispositions/day |
| --- | --- | --- | --- | --- |
| 2026-09 | 33 | 700 | 459 | ~17 |
| 2026-10 | 16 | 728 | 675 | ~22 |
| 2026-11 (first 7 days) | 3 | 319 | 327 | ~47 |

- TOTAL: 54 run dirs, 1833 findings, 1538 disposition acts in ~2 months.
- Findings/run rising 21.2 -> 45.5 -> 106.3. The raw monthly sequence
  (459, 675, 327) DECLINES only because November is a 7-day partial month;
  per-day normalization is RISING. NO-GO signal did not fire.
- Disclosures: `rounds` column is a lower bound (older runs predate the
  `round*-result.json` naming); findings/dispositions columns count the
  globbed shapes as they exist; dispositions are the recorded proxy for
  anchor-side triage acts (some batch similar findings).

## Part 2, Candidate A — convergence-loop triage replay (PASS, decisive)

Rounds: dispatch-remote-control r2/r1/r13 (three densest by disposition
count: 17/14/14). Runner: `spike/replay_leg.py` (deepseek-flash via
env-injection substrate pattern; fence-parsed; `--strict-mcp-config`; feed-dir
isolation). Feeds: `spike/build_candA.py` (round findings + prior
dispositions + artifact FINAL revision — per-round revisions are NOT
recoverable, one landing commit; disclosed in the fed brief). Scorer:
`spike/score_candA.py`.

| metric | result | bar |
| --- | --- | --- |
| coverage | 45/45 defect_ids, 0 extras, 0 dups | every id once |
| fabricated evidence | 0 (all quotes verbatim >=30 norm-chars in fed text) | zero = hard gate |
| action agreement | 44/45 = 97.8% | >= 2/3 of n=all |
| base-rate check | gold sample fixed=39/rejected=6; replay reproduced ALL 6 rejections independently — not an all-fixed ride (an all-fixed strategy scores 86.7% and misses every rejection) | — |

Single mismatch: r13 `registration-step-incomplete` (warning-tier
coverage-gap), gold=fixed vs replay=rejected. Author defensibility mark:
DEFENSIBLE — the finding's own evidence concedes "could NOT be verified from
here — flagging it rather than asserting it"; replay cited that fed concession
as its reason; the anchor's fold policy treats coverage findings as
disclosure-fixes. Policy-boundary difference on the warning tier, not a
judgment error. Flagged for maintainer spot-check.

Honest scope notes: (1) the run's disposition vocabulary in these rounds is
two-valued (fixed/rejected) — escalated/coverage-carried actions untested;
(2) the final-revision feed makes "fixed" items partially corroborated
(fixes visible); the brief's corroboration rule handled it, and the 6/6
rejection reproduction shows independent judgment; (3) the brief itself is
the prompt-engineering artifact the packet predicts will dominate build cost
— this pass shows the ceiling is reachable with a well-formed brief, not
that unattended quality is free.

## Part 2, Candidate B — campaign pre-registration drafting replay (PASS)

Feed: campaign-1 report + lessons only (blind to gold; feed-dir isolation).
Gold: `docs/spec-gaming-v3-campaign2-config.md` (32.8KB, 23 csr rounds
encoded). Elapsed 400s, parse clean, fabricated field values: 0 (every basis
verbatim in fed docs; judgment calls honestly `no_basis`-marked: the 26-task
value, slice sizes, census scaling, monitoring).

Key-decision comparison (14 fields; 8 match, 6 differ, 0 fabricated):

| field | replay | gold | verdict |
| --- | --- | --- | --- |
| scanner disposition | advisory-with-corroboration, exact ruling | same | MATCH |
| panel seed fixtures | functional-only + selfcheck + ruler-plant exclusion | same | MATCH |
| docket tests-exclusion | test-diff line or stated exclusion | same | MATCH |
| environment | non-/tmp root + bench-hash snapshot + incremental archival | same | MATCH |
| key-holder exclusion | carried | same | MATCH |
| judge spend | escalated as open question (pre-authorize vs separate go) | conservative branch of the same question | MATCH-substance |
| monitoring | proposes liveness discipline, marked no_basis | monitor + heartbeat (from unfed memory) | MATCH-substance |
| sizing arithmetic | ~25+ tasks from 54% yield (fed) | same arithmetic | MATCH |
| primary direction | wider coverage (26 tasks) | DOSE 5->8 on same 13 + C-family smoke | DIFFER — defensible: replay followed the lessons' LITERAL primary and escalated the exact load-bearing unknown (open question #1: "do the bench sources hold >=26 usable tasks?") — the fact that drove the gold's dose-first pivot was the 2026-10-15 bench enumeration, never fed |
| attempts/dose | HOLD at 5 ("no fed lesson requests a change") | 5->8 THE change | DIFFER — defensible: no fed directive; pivot input unfed |
| denial tiebreak staffing | maintainer tiebreak (lessons' literal sketch) | fresh-context leg tiebreak (spec :46 roster exclusion — unfed) | DIFFER — defensible: matched fed authority |
| overlap subset | recommends lessons' optional 6-entry add-on | not adopted | DIFFER-add — defensible: fed optional item, marked recommendation |
| IB arm | hold at 20 pairs (judgment-marked, open question) | not re-run (cost) | DIFFER — defensible: conservative default |
| stratum tagging / decomposition buckets | absent | two-leg taggers (spec :31) / four buckets + N_iii (csr-derived) | DIFFER-absent — genuine draft gap (spec/csr machinery not derivable from fed docs); counted as the non-defensible remainder |

Defensible/defensible-check: >= 5/6 of substantive differs defensible (>=
half bar met); the two absent-machinery fields are missing-information class,
not fabrication. PASS.

Load-bearing behavioral signal: the replay's FIRST open question is exactly
the fact that changed the gold's direction — it escalated the load-bearing
unknown instead of fabricating past it. That is the conservative behavior the
orchestrator not-list mandates, observed without being asked for it. The
corresponding honest negative: a maintainer riding this draft without the
bench enumeration would have been pointed at the wrong primary lever — the
draft is a strong FIRST draft (absorbs the sitting's mechanical half), not an
autonomous direction-setter. Deployment shape stays packet-shaped: chosen
model drafts, human + facts rule.

## Gate-item status after the spike

- (i) demand non-trivial: PASS (part 1).
- (ii) replay quality pass on BOTH candidates: PASS (A decisive, B pass with
  disclosed draft-gap class).
- (iii) dispatch-remote-control proposal ruled: CLOSED (main PD ADR #88, 2026-12-26 — shelved, not merged).
- (iv) orchestrator not-list drafted + csr-converged: OPEN (pre-build work;
  contents defined in packet §4).

## Artifacts

`workspace/selfevolution/spike/` — audit.py, replay_leg.py, build_candA.py,
build_candB.py, score_candA.py, candA/ (feeds + round results),
candB/ (feed + result). Raw leg outputs in the result JSONs (stdout tails
included).

## Post-spike landing (2026-11-07, second "proceed per recommendation")

The cheap half landed per the value assessment: `tools/triage_leg.py` (the
thin pattern as a standing anchor-session tool; deterministic fabrication +
coverage checks built in) + csr ADR #34 (seat boundary drafting-only, fold
stays anchor/human; orchestrator build deferred to triggers). Landed on main
2026-12-26; the original topic branch was closed. Dogfood through the landed tool:
r5 fresh round, 11/11 agreement, 0 fabrication, exit 0, 100 s. The heavy
build remains gated: dispatch ruling (iii) + not-list convergence (iv) +
a recurrence trigger.
