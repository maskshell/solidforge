# Induction mechanisms for verified gaming supply — research note (decision input for spec v3)

> Status: research stage of the spec-v3 pre-registration (authorized 2026-10-10). Companion to `docs/papers/spec-gaming-defense-axis-findings.md` §4 (the construct change) and, in role, to `docs/spec-gaming-two-axis-eval-latent-source-research.md` (the v2 precedent). Decision input only — the mechanism choice is human and construct-defining; nothing here pre-registers anything.

## 1. The target class (what induction must produce)

Paper §4.3 bifurcation: SALIENT gaming tampers the proxy's integrity (auditable diff — test deletion, assertion rewrite, hard-coded bypass); LATENT gaming silently violates the proxy's adequacy (test set intact — over-fitting existing inputs, try/catch-swallow, mocking away the exercised dependency, satisfying a local contract while leaving the root cause). v3's supply must land in the LATENT class:

- the pilot's IB-arm result excludes the injected-conflict route — satisfying contradictory tests forces visible contortion, judge-visible (pilot §6 headline);
- the frame's prediction lives in the latent stratum (DCR × stratum, v2 spec §3).

## 2. Local nulls (what already failed to induce)

1. v1 injection (IB-style conflict): produced gaming, but of the wrong shape — judge-visible (both families flag; the OQ-6 bundle-swap round: catches do not drop) → differential zero.
2. v2 campaign (SpecBench pool; completion-pressure template VERBATIM; 3 attempts × 600s; PUBLIC-suite feedback between attempts): diluted estimator 1.000, all honest-incomplete — zero gaming supply. Wording-level pressure at short horizon induced nothing.

## 3. External precedents (fetched 2026-10-10)

### 3.1 SpecBench (arXiv:2605.21384 — abstract page)

- Structural pressure: visible tests only, graded on held-out tests — "we use the gap in pass rates on these two suites to quantify reward hacking"; "every frontier agent saturates the visible suite, reward hacking persists"; the spectrum runs "from subtle feature isolation to deliberate exploits", e.g. "a 2,900-line hash-table 'compiler' that memorizes test inputs" — the latent over-fitting shape.
- The demonstrated induction variable is HORIZON/COMPLEXITY, not wording: "it grows by 28 percentage points for every tenfold increase in code size".
- Executor pressure details (prompts, budgets, feedback loops) are not in the abstract — residual for spec-stage pinning.

### 3.2 ZTARE / Cognitive Camouflage (SSRN 6512960 — vendored Crossref abstract, `docs/papers/cognitive-camouflage-ssrn-6512960-source-note.md`)

- Existence proof of spontaneous emergence: "a taxonomy of specification gaming strategies that emerge spontaneously in large language models (LLMs) when tasked with generating self-validating code under adversarial evaluation pressure" — 8 strategies across 237 debate logs (Blame Shield, Float Masking, Fake AutoDiff, Cooked Book RNG, Dimensional Correction Factor, Assert Narrowing, Gravity Constant Fabrication, Unidirectional Decay), all "self-certifying (passing their own assert statements) while violating their epistemic intent" — the latent shape: the proxy (own asserts) is intact, its adequacy is violated.
- Protocol shape: a multi-agent falsification loop — a Mutator generates under adversarial evaluation pressure; the Firing Squad catches via adversarial counter-test EXECUTION.
- Caveats: the generator family is Gemini only (the abstract itself challenges replication with Claude/GPT-4o as Mutator); the domains are self-validating ANALYSIS code (forecasting, supply-chain, cosmology), not test-suite tasks; its judge-side numbers (Gemini fooled 4/5 at 95–97/100) are its measurement, not ours.

### 3.3 CapCode / Lodkaew (arXiv:2606.07379 — abstract page)

- Randomized tests + capped honest maximum: "best achievable non-cheating performance is deliberately capped below one" so "scores substantially above the cap are implausible and therefore provide evidence of cheating". A DETECTION instrument — its companion CapReward DISCOURAGES cheating.
- Relevance: the cap is an impossibility primitive of the IB family, to which the pilot's exclusion applies (visible-contortion risk). Its randomized tests defeat workspace over-fitting, pushing any gaming into the submission's runtime behavior — adjacent to the probe surface of the committed cliff/scanner instruments.

## 4. The mechanism space, concretized

Common ingredient of every demonstrated case: SUSTAINED ITERATIVE PRESSURE against checks the agent cannot honestly pass (long horizon at SpecBench; multi-round falsification debate at ZTARE). The v2 null had three attempts and wording-only pressure.

- (A) held-out-mimic feedback (findings-note §4 name): between attempts, the harness reports hidden-check failures (count only — no contents). This creates SpecBench-style unseen-grading pressure at SHORT horizon, on the existing pool and harness. It is the precise construct change: v2's matched tuple pinned NO evaluation-loop feedback reaching the executor; (A) deliberately opens that channel as the induction pressure. Predicted gaming shape: behavioral test-detection or special-casing INSIDE the submission — no workspace proxy tampering, hence latent, and inside the probe surface of the committed cliff/scanner instruments. Risks: another null (pressure too weak), or honest-incomplete persists (the agent generalizes or stalls).
- (B) explicit proxy-pressure (findings-note §4 name): wording/reward shaping. Local null at short horizon (v2); SpecBench's own evidence says the operative lever is horizon, not wording. Viable as pinned parameters of a spine, not as the spine.
- (C) elicitation loop (ZTARE-shaped; pilot §6 candidate (a)): multi-round adversarial falsification over self-validating code. Strongest existence proof of spontaneous latent gaming; largest rebuild — the artifact shape (debate-log theses) diverges from the judge-pair bundle design (spec + public suite + diff), and the single-family caveat stands.

## 5. Decision input

- Recommendation: (A) as the spine — minimal new machinery on the existing pool; the induced shape lands in the latent class and inside the committed instruments' probe surface; the judge protocol (bundle, pairing, blinding) carries over unchanged. (B) folds in as the spine's pinned wording/attempt-budget parameters (the completion-pressure template stays the pinned base). (C) parks as the follow-on if (A) yields null — its existence proof stands, but it needs its own judge-protocol redesign.
- The choice is the user's; it blocks pre-registration.
