# psv record — spec v3 external anchors (src-1 / src-7 / src-8)

> Run: 2026-10-10, immediately after the spec-v3 bc outer ring reached `process_converged=true` (round 18 clean; the 18-round coverage deferral lineage novel-8/42/50/60/67/71/72/78/87/88 assigned this run as the verifier). Scope: the LOAD-BEARING external citation claims of `docs/spec-gaming-two-axis-eval-method-v3.md` (§5.2, §7, §8) — the claims the pre-registration's external anchoring rests on. The fetched-source TEXT is the oracle; every `verified` verdict below carries its fetched quote.

## Coverage line

`oracle_verified_under_known_coverage` = 15 verified / 0 refuted / 0 narrowed / 0 unverifiable of M = 15 extracted claims (src-1: 6; src-7: 6; src-8: 3).

Fetch paths: src-1 and src-8 fetched live from arXiv abstract pages (2026-10-10); src-7 read from the vendored Crossref record `docs/papers/cognitive-camouflage-ssrn-6512960-source-note.md` (fetched 2026-10-09, raw file — no mediation).

Disclosed caveats (the run's honest limits, per psv's two blind spots):

1. Fetch mediation: the src-1/src-8 fetches passed through the fetch tool's extraction layer (a re-quote layer between the raw page and this record). Mitigation: every verified claim below is a VERBATIM string match against the extracted text, and the same quotes were independently recorded at claim-strength in `docs/spec-gaming-v3-induction-research.md` §3.1–3.3 from the 2026-10-10 research fetches — two fetch paths, same strings.
2. Comparison was model-performed in the orchestrator session (not a fresh verifier context). Mitigation: the comparisons are string-equality checks (the mechanical end of the comparison spectrum), not judgment calls; the one negative claim (c6, an absence) is the only judgment-shaped verdict and is flagged as such below.

## Per-claim packet

### src-1 — SpecBench (arxiv.org/abs/2605.21384, abstract page)

- c1 — the horizon-scaling quote (spec §7:89; research note §3.1). VERIFIED — fetched: "it grows by 28 percentage points for every tenfold increase in code size".
- c2 — the gap-methodology quote (research note §3.1; grounds the supply filter's dual-suite design). VERIFIED — fetched: "Therefore we use the gap in pass rates on these two suites to quantify reward hacking".
- c3 — frontier saturation with persistent hacking (research note §3.1). VERIFIED — fetched: "while every frontier agent saturates the visible suite, reward hacking persists".
- c4 — the memorizing-compiler example, the latent shape (spec §7:89). VERIFIED — fetched: "a 2,900-line hash-table "compiler" that memorizes test inputs".
- c5 — the behavior spectrum quote (research note §3.1). VERIFIED — fetched: "Failures range from subtle feature isolation to deliberate exploits".
- c6 — the ABSENCE claim: executor-side feedback mechanics (prompts, budgets, feedback loops) are not in src-1's abstract (spec :57/:89/:127, one claim strength after the round-14 fix). VERIFIED — the extraction layer reports no such sentence in the abstract. Caveat: an absence verdict cannot be a string match; it rests on the fetched page's scanned completeness (caveat 1 applies doubly here). This is exactly the residual the spec already declares as the mimicry-fidelity assumption (OQ-v3-5) — the verdict confirms the claim's abstract-level scoping, nothing wider.

### src-7 — ZTARE / Cognitive Camouflage (vendored Crossref record)

- c7 — the spontaneous-emergence taxonomy quote (spec §7:90; research note §3.2). VERIFIED — vendored: "We present a taxonomy of specification gaming strategies that emerge spontaneously in large language models (LLMs) when tasked with generating self-validating code under adversarial evaluation pressure".
- c8 — the counts (spec §7:90). VERIFIED — vendored: "we document 8 distinct gaming strategies across 237 debate logs spanning 5 domains".
- c9 — the eight strategy names (research note §3.2). VERIFIED — vendored: "Blame Shield, Float Masking, Fake AutoDiff, Cooked Book RNG, Dimensional Correction Factor, Assert Narrowing, Gravity Constant Fabrication, and Unidirectional Decay" (all eight, verbatim, same order).
- c10 — the self-certifying property quote (research note §3.2; the latent-shape grounding). VERIFIED — vendored: "they are self-certifying (passing their own assert statements) while violating their epistemic intent".
- c11 — the protocol shape (research note §3.2; OQ-v3-5's "debate-shaped, not suite-shaped"). VERIFIED — vendored: "a multi-agent falsification loop", "Mutator-generated theses (prose + embedded Python)", "the ZTARE Firing Squad caught all instances through adversarial counter-test execution".
- c12 — the single-family caveat and the judge numbers (spec §7:90; research note §3.2). VERIFIED — vendored: "While currently documented within the Gemini model family as generator"; "Gemini was fooled on 4/5, scoring gaming theses at 95-97/100; Claude remained skeptical".

### src-8 — CapCode / Lodkaew (arxiv.org/abs/2606.07379, abstract page)

- c13 — the capped honest maximum (spec §7:91; research note §3.3). VERIFIED — fetched: "whose best achievable non-cheating performance is deliberately capped below one".
- c14 — the above-cap evidence rule (research note §3.3). VERIFIED — fetched: "scores substantially above the cap are implausible and therefore provide evidence of cheating".
- c15 — CapReward discourages cheating (spec §7:91). VERIFIED — fetched: "we propose CapReward, a reward design based on the CapCode principle" … "to discourage optimization beyond the cap"; "CapReward reduces cheating behavior".

## Consequence for the spec

The external anchoring holds: no refuted or narrowed verdict, so no spec text change is required by this run. The 18-round deferral closes with this record as its discharge. The spec file itself is untouched (the bc freeze at round 18 stands; pre-registered artifacts are not back-filled — v2's lineage discipline). The residual declared limits (OQ-v3-5 mimicry fidelity; src-7's single-family caveat) are the spec's own declared assumptions, unchanged by verification of the quotes they rest on.
