# Pocock "leading word" interview — evaluation for SolidForge

> Source: The Pragmatic Engineer episode "AI Skills with Matt Pocock" (host Gergely Orosz; page published 2026-09-17, fetched + vendored 2026-09-19); mattpocock/skills repo (fetched + vendored 2026-09-19).
> Status: PROPOSAL — under cross-source-review. Run: `workspace/cross-source-review/runs/20260919-174837-pocock-leading-word/` (gitignored). Whether to ADOPT any candidate is outcome-axis — human. [ANNOTATED 2026-12-27: CONVERGED — csr record substantive_converged=true; the action set lives in docs/pocock-leading-word-dispositions.md (supersedes this doc's recommendation layer per its header). "under cross-source-review" above is pre-convergence text.]
> Provenance: research session 2026-09-19, materialized as a csr artifact. External evidence is vendored verbatim under the run's `authority/` dir (`index.md` lists per-file provenance); grounding tiers in §3.

## 1. What the material is (decomposition)

Three layers, all fetched 2026-09-19:

### 1.1 The interview (episode page)

- Show/host: The Pragmatic Engineer, Gergely Orosz; guest Matt Pocock. The timestamps list a 50:54 segment named "Leading words".
- Takeaway 6 (verbatim in `authority/episode-verbatim.md`): agents build software layer by layer, causing bugs between layers; the "tracer bullet" from The Pragmatic Programmer; instructing agents to build "tracer bullets" (aka implement a "golden path") improved output; since then Matt reads classic software-engineering books to discover further leading words.
- Takeaway 5 (verbatim): Ousterhout's "tactical programming" vs "strategic programming" — agents are more than capable of tactical; engineers spend more time at the strategic level.
- Takeaway 8 (verbatim, with a quoted Matt passage): "memento-driven development" — optimize the codebase for a colleague who wakes up with no memory every morning; software fundamentals have been trying to do exactly that.
- References list (incl., not exhaustive): The Pragmatic Programmer; A Philosophy of Software Design (book, plus a separate Pragmatic Engineer interview with Ousterhout); Domain-Driven Design (Evans); TDD, AI agents and coding with Kent Beck (bears on §2.1's ADR #56 TDD chain); Uncle Bob Martin on X.
- Absent from the page (CC2): the phrases "deep modules" and "ubiquitous language".
- Timestamp-index entries raised at csr r2 and not decomposed here: "45:02 The wayfinder skill", "1:18:13 TDD and agents" (full 20-entry index in `authority/episode-verbatim.md`; the remaining entries outside the 50:54 segment — e.g. "30:32 Building reusable skills for AI coding agents" — are likewise undecomposed, csr r3 precision). Out of scope because their content was not fetched and the thesis does not rest on them: wayfinder is a skill-name INSTANCE of the naming thesis (a coined leading word for a navigation skill), not a doctrine source; the TDD-and-agents ground is already covered repo-side by the ADR #56 chain (§2.1). Residual, stated: the wayfinder skill itself is unfetched and unassessed.

### 1.2 The repo-level doctrine for HUMAN-facing docs pages (`mattpocock-writing-docs.md`, verbatim snapshot)

Scope: this doctrine governs the published docs page, not SKILL.md — the snapshot itself says "The page is not the skill and not a copy of `SKILL.md`". Its leading-word payoff is READER recall; the model-facing transfer is this evaluation's own re-derivation (the channel difference is §2.4's third bullet).

- Single non-negotiable of docs-page writing: "surface the skill's leading word / defining idea (`tight` feedback loop, `deep module`, throwaway-code-answers-a-question, red-green). It pays off twice: the reader learns what the skill *is*, and learns the word they'll later think with to *reach for* it."
- Convention: "Use the skill's leading words (*seam*, *deep module*, *tracer bullet*) so the page and the skill speak one language."
- AI Coding Dictionary rule: prefer the house dictionary's term (context window, subagent, harness, primary source, agent mode) over an invented synonym; link the first occurrence.
- Done-when checklist includes: "The middle surfaces the leading word."

### 1.3 The operational skills (verbatim snapshots)

- `to-tickets`: decomposition into tracer-bullet tickets — each slice a COMPLETE path through every layer (schema, API, UI, tests); demoable alone; sized to a single fresh context window; blocking edges; work the frontier; wide refactors excepted via expand–contract; tickets avoid file paths (decision-rich prototype snippets excepted).
- `codebase-design`: a deep-module glossary with per-term Avoid lists ("Use these terms exactly: don't substitute…"); the deletion test; "one adapter means a hypothetical seam, two adapters means a real one"; a Rejected-framings section that REJECTS Ousterhout's lines-ratio depth in favor of depth-as-leverage.
- `domain-modeling`: CONTEXT.md glossary ("a glossary and nothing else"); CONTEXT-MAP.md iff the repo has multiple contexts (the skill's own wording — it says "contexts", never the DDD "bounded contexts"); ADR-offering criteria (hard to reverse / surprising without context / real trade-off).

## 2. Verdict

### 2.1 The core concept was already mined — ADR #56 (this interview confirms; it does not introduce)

| mattpocock concept | SolidForge landed form | Anchor |
| --- | --- | --- |
| tracer bullet | wave-1 = thin vertical slice through ALL layers, normalization doctrine | `skills/parallel-development/references/plan-driven-mode.md:64-67,70` (capability 8); `skills/parallel-development/references/feature-dev.md:33`; ADR #56 (`skills/parallel-development/references/design-decisions.md:410`) |
| seam | frozen in the blueprint; spec-side upstream anchor | ADR #56 + its 2026-08-25 amendments (bc ADR #19, ADR #58) |
| slice sized to one fresh context; demoable alone; wide refactor → expand-contract | per-item shape rules + wide-refactor exception | `skills/parallel-development/references/plan-driven-mode.md:64-67,70` |
| blocking edges + work the frontier | `depends_on` + `plan_queue.py next-item` | judged "already covered, stronger" by the 2026-08-24 proposal |

Provenance of that landing: the 卡颂 TDD article + mattpocock/skills were researched 2026-08-24; the proposal (`skills/parallel-development/docs/tdd-seam-tracer-bullet.proposal.md`) was csr-converged (6 rounds, 65 findings, 6 blockers) and implemented same day; authority snapshots at `workspace/csr-seam-tracer-proposal/authority/` (gitignored). The committed in-repo copy of that corpus already carries the leading-word concept in Matt's own words — `docs/papers/evidence-corpus/raw/solidforge-runs/csr-seam-tracer-proposal/authority/mattpocock-changelog-tdd-entry.md:9`: "The red → green → refactor loop is anchored by leading words the model already holds … Introduced **seam** as the leading word for where tests go" — the ADR #56 work vendored the idea but carried forward only its seam/tracer-bullet INSTANCES, not the term-choice doctrine (the gap §2.2 names). Conclusion: for this repo the interview is a refill of the same well it already drank from — the source published an episode — not a new inspiration.

### 2.2 The new delta — the mining METHOD, named: terminology provenance ("leading word")

- Absent from this workspace's GOVERNING content (CC5): any rule that term CHOICE should prefer canonical terms — classic-literature or house-dictionary — because they activate the consuming model's priors. The idea itself passed through the repo's hands once already: the archived ADR #56 corpus quotes Matt's "anchored by leading words" changelog line (2026-08-24; §2.1) without the doctrine being carried into any rule — which sharpens, not weakens, the gap.
- Present rules cover consistency only: one term per concept (prompt-content-spec L1, `:96`), canonical clause wording (L3, `:127`), the NOT-for marker discipline (Terms, `:18`). De-facto, no written rule: bilingual trigger terms on routing surfaces (`skills/cross-source-review/SKILL.md:3` carries both the 同源 and the 异源 pair; `agents/doc-reviewer.agent.md:3` carries the 同源 pair only — csr r2 precision); the nearest WRITTEN bilingual rule is bc's anchor-detection registry (`skills/blueprint-crafting/infra/scripts/constraints.json` anchor_detection, ADR #15) — matching-side, not terminology choice. No rule governs provenance — which term to pick in the first place.
- A different-family angle new to this material: a canonical term is also a shared prior ACROSS model families — a candidate common anchor for different-family reviewers. This is a hypothesis, not a measurement (see 2.4).

### 2.3 Unmined veins + adoption candidates (all advisory; gating below)

- Vein A — deep-module vocabulary (Ousterhout, as curated by mattpocock): reviewer-facing criteria for pd outer-ring / bc plan-reviewer prompts — deep vs shallow modules, the deletion test, depth-as-leverage (NOT the lines-ratio original). Touchpoint, not carrier: C8's trigger ("next prompt-content-spec / reviewer-prompt touch", `external-reference-candidates.md:32`) is the natural moment, but C8's declared content is its own batch of four micro-adoptions — Vein A registers as its OWN new C-item at that touchpoint (csr r2; same discipline as the C3b hedge), matching D1.
- Vein B — DDD names for existing practices (vocabulary-level, no mechanism): anti-corruption layer as the name for L6's different-family-consumer stance (`prompt-content-spec.md:152`) and the wrapper discipline; ubiquitous language as the name for the existing terminology discipline; bounded context for per-skill self-containment (workspace rule 7). Live touchpoint: `docs/opencode-review-integration-evaluation.md` (uncommitted at authoring time).
- Micro: an "L4 is DRY applied to prompt-vs-gate truth sources" anchor line (L4 at `prompt-content-spec.md:131-136`) — consistent with the existing deliberate-trade-off framing at `design-pattern-review-value.md:85`.
- Gating (workspace rule 4 — advisory, never gate-eligible): leading-word effects are model-internal and not deterministically checkable. Every candidate above lands as outer-ring prose with an honest coverage note. The nearest existing behavioral-probe harness is C3b (activation-side trigger probes, `external-reference-candidates.md:27`, itself not yet built); a leading-word OUTPUT A/B is outside C3b's declared contract (csr r1, het-4) — if that measurement is wanted, it registers inside D1's C-item, not by re-labeling C3b. Spec changes go through the spec's own governance (it is bc-converged and csr-reviewed; see its header).

### 2.4 Counterweights (why NOT to blanket-adopt classic terms)

- Coinage stays legitimate where no canonical term fits (same-family / different-family, wave-1). mattpocock's own practice is curate-not-import: per-term Avoid lists (codebase-design explicitly rejects "boundary" as overloaded with DDD's bounded context); a Rejected-framings section that rejected Ousterhout's ratio.
- Canonical terms import canonical priors, sometimes wrong for this context ("blueprint" already carries a waterfall connotation the workspace offsets with spec-driven framing).
- Scenario difference: mattpocock's docs pages serve HUMAN recall ("*you* are the index that has to remember they exist" — writing-docs); this workspace's tier-1 artifacts serve consuming MODELS at decision points (prompt-content-spec §4). The payoff channel differs (L2 routing surface vs human memory) — adoption must be re-derived for the model-facing channel, not copied.
- Convergent validations, no action: mattpocock's ADR criteria ≈ workspace rule 6; "memento-driven development" ≈ rule 8 / L5 placement (fresh-context agents need decision-point docs).

## 3. Claims inventory (grounding tiers + checks)

Tiers: F = fetched external, vendored verbatim under the run's `authority/` dir; R = repo-local, orchestrator-verified 2026-09-19; S = search-snippet only, load-bearing nowhere. Quoted wording is verbatim; emphasis markers are normalized to this doc's markdown (csr r3 note).

| ID | Claim | Tier | Check |
| --- | --- | --- | --- |
| CC1 | Episode facts: show/host/title; 50:54 "Leading words" segment; takeaways 5/6/8 as quoted; references list incl. all three books | F | `authority/pragmatic-engineer-episode.html` + `authority/episode-verbatim.md` |
| CC2 | "deep modules" and "ubiquitous language" appear nowhere in the fetched episode HTML — page text only, NOT a claim about the episode audio (absence checks recorded in `authority/episode-verbatim.md`) | F | `grep -ci` on the HTML: deep module → 0, ubiquitous → 0, bounded context → 0 |
| CC3 | writing-docs.md leading-word doctrine: the quotes in §1.2 | F | `authority/mattpocock-writing-docs.md` |
| CC9 | The three operational-skill snapshots' quoted material in §1.3 (to-tickets, codebase-design, domain-modeling) — sole source of Vein A's substance and §2.4's curate-not-import evidence | F | `authority/mattpocock-to-tickets.md`, `authority/mattpocock-codebase-design.md`, `authority/mattpocock-domain-modeling.md` |
| CC4 | ADR #56 chain: the anchors tabled in §2.1 | R | `skills/parallel-development/references/design-decisions.md:410-415`; `references/plan-driven-mode.md:64-67,70`; `references/feature-dev.md:33`; proposal doc header |
| CC5 | Absence in repo content: `leading word`, `Ousterhout`, `deep module`, `shallow module`, `ubiquitous`, `anti-corruption`, `Chesterton` — zero hits (command below; scope stated). Chesterton('s fence) is a considered-and-dropped leading-word candidate (an annotation-level idea from the research chat that no vein carries); its probe stays in the census for completeness | R | re-run the recorded command |
| CC6 | Spec governs terminology consistency, not provenance: Terms `:8`, L1 `:96`, L2 `:100-111`, L3 `:127`, L4 `:131-136`, L5 `:138-143`, L6 `:152` carry no provenance dimension | R | read `docs/prompt-content-spec.md` §Terms + §5 (Terms + all six layers L1–L6 swept) |
| CC7 | Touchpoints exist: C8 row `:32` (trigger only — its declared content is its own four micro-adoptions), C3b row `:27` (activation probes only); Vein A registers as its own C-item (csr r2) | R | `docs/external-reference-candidates.md` |
| CC8 | The workspace already frames anti-DRY duplication as a deliberate trade-off | R | `docs/design-pattern-review-value.md:85` |

CC5 command (executed 2026-09-19 from repo root; scope = `docs/ skills/ agents/ commands/` + root `*.md`, `*.py`, `*.json` includes; `docs/papers/evidence-corpus/` excluded as external-corpus material; repo-root `hooks/`-class dirs and gitignored `workspace/` are outside the swept globs — stated):

```bash
grep -rniE "ousterhout|ubiquitous|deep module|shallow module|anti-corruption|chesterton|leading word" --include="*.md" --include="*.py" --include="*.json" docs/ skills/ agents/ commands/ *.md | grep -v evidence-corpus
```

Result: 0 hits as recorded 2026-09-19, BEFORE this evaluation doc was written (the census precedes the artifact). SELF-EXCLUSION (csr round 1, finding F1): this doc itself sits inside the swept `docs/` glob and necessarily contains the census terms — a re-run after authoring returns ~20 hits, all in this file. The claim's scope is repo content EXCLUSIVE OF this evaluation doc. `docs/opencode-review-integration-evaluation.md` PRE-dates the census (mtime 2026-09-18), sat inside the swept globs, and returned 0 hits — it gains census terms only if D3 lands (csr r2 correction of an earlier post-date claim). Coverage note: absence under these globs is the claim; the evidence-corpus exclusion removes exactly ONE in-scope line, not a haystack — the archived mattpocock changelog entry at `docs/papers/evidence-corpus/raw/solidforge-runs/csr-seam-tracer-proposal/authority/mattpocock-changelog-tdd-entry.md:9`, which uses "leading words" in Matt's own voice and is now cited in §2.1 (csr r2); the excluded root `hooks/` dir was spot-checked clean at csr r2 review time.

Interpretive mappings in §2.3 (L4 ≈ DRY; L6 ≈ anti-corruption layer; ubiquitous language ≈ the existing terminology discipline; bounded context ≈ per-skill self-containment) are rationale, not claims; process review may contest them as overreach.

## 4. Review trail

Cross-source-reviewed to substantive convergence (3 rounds, cap 6, 2026-09-19): same-family (fresh-context) + different-family (DeepSeek) legs each round; 24 findings total (1 blocker + 23 warning/coverage), 20 fixed / 4 rejected-with-rationale (coverage disclosures + one out-of-artifact route), 0 escalations. Terminal state: `substantive_converged = true` (core-claims coverage 9/9; no new Blocker in rounds 2–3), stalemate false. Durable record: `docs/pocock-leading-word-evaluation.convergence-record.json` (run-dir copies under workspace/ are volatile).

| Round | Same-family leg | Different-family leg | New blockers |
| --- | --- | --- | --- |
| 1 | 4 findings (1 blocker) | 5 warnings | 1 (fixed in-round) |
| 2 | 1 warning + 4 coverage | 6 warnings | 0 |
| 3 | 2 warnings + 2 coverage | 5 warnings | 0 |

Notable round findings: r1 F1 (census self-hit — CC5's "0 hits" predated the artifact itself); r1 het-2 (D2 as first drafted would make restatement-only L1 a second truth source); r2 het (the evidence-corpus exclusion hides exactly one line — the archived mattpocock changelog already using "leading words", now cited in §2.1); r3 same F2 (out-of-artifact: ADR #56's own record citation is stale — routed to a pd maintenance pass, not fixed here).

## 5. Dispositions if adopted

| ID | Candidate | Files touched | Ripple (rule 5) | ADR (rule 6) |
| --- | --- | --- | --- | --- |
| D1 | Registration: new C-item(s) — terminology-provenance principle; deep-module reviewer vocabulary under C8's trigger; note the authority-well refill | `docs/external-reference-candidates.md` | one file + its csr record | none (backlog registration) |
| D2 | Term-provenance rule: a SHOULD bullet (prefer a canonical or house term; coin only when absent; per-term Avoid-list format) | `CLAUDE.md` (rule 10) + `docs/prompt-content-spec.md` (L1 restatement) | placement constraint (csr r1, het-2): L1 is restatement-only — spec `:5` "the CLAUDE.md rule wins on conflict … not a second truth source" — so the rule must land in CLAUDE.md first, or the same pass must amend L1's declared scope; both files' governance passes apply (rule edit + spec bc/csr); rule-5 audit if the rule text enumerates surfaces | ADR if promoted beyond SHOULD, or if a new spec layer is opened instead |
| D3 | Vocabulary annotations: L4↔DRY anchor line; anti-corruption-layer naming in the opencode evaluation doc | `docs/prompt-content-spec.md` L4, `docs/opencode-review-integration-evaluation.md` | two files | none (annotation-level) |

All candidates: advisory-only, no gate changes, no schema changes; committed per repo conventions only when the user asks.
