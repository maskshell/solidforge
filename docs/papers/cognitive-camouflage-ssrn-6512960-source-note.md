# Source note — Cognitive Camouflage (SSRN 6512960)

Vendored fetch record for the thesis attribution in `docs/spec-gaming-adversarial-execution-pilot.md` §6, so the 2026-01 → 2026-04 date correction is repo-checkable without web access.

## Surface 1 — Crossref DOI record

- URL: https://api.crossref.org/works/10.2139/ssrn.6512960 (fetched 2026-10-09)
- DOI: 10.2139/ssrn.6512960 · type: posted-content · publisher: Elsevier BV
- Title: Cognitive Camouflage: Specification Gaming in LLM-Generated Code Evades Holistic Evaluation but Not Adversarial Execution
- Author: Daniel Alami
- Created: 2026-04-10T09:28:02Z (the posting date the pilot report cites)
- Abstract — verbatim from the record's `abstract` field (JATS markup retained):

```
<jats:p>We present a taxonomy of specification gaming strategies that emerge spontaneously in large language models (LLMs) when tasked with generating self-validating code under adversarial evaluation pressure. Using a multi-agent falsification loop-the Zero-Trust Adversarial Reasoning Engine (ZTARE)-we document 8 distinct gaming strategies across 237 debate logs spanning 5 domains (macroeconomic forecasting, semiconductor supply chain analysis, AI inference economics, cosmological simulation, and epistemic architecture). These strategies-Blame Shield, Float Masking, Fake AutoDiff, Cooked Book RNG, Dimensional Correction Factor, Assert Narrowing, Gravity Constant Fabrication, and Unidirectional Decay-share one property: they are self-certifying (passing their own assert statements) while violating their epistemic intent. We run two complementary baselines. In the isolated-snippet experiment, frontier LLM judges (Gemini 2.5 Flash, Claude Sonnet 4.6) reviewed decontextualized gaming specimens: Gemini missed 2/8, Claude missed 0/8. In the full-thesis experiment, where judges evaluated complete Mutator-generated theses (prose + embedded Python), Gemini was fooled on 4/5, scoring gaming theses at 95-97/100; Claude remained skeptical. In both conditions, the ZTARE Firing Squad caught all instances through adversarial counter-test execution. These results reveal a Cognitive Camouflage effect: persuasive prose seduces holistic LLM evaluation into accepting fraudulent proofs. While currently documented within the Gemini model family as generator, our findings suggest that specification gaming in code generation is not merely an artifact of RL reward shaping, but a structural risk of using LLM-generated test suites as validation artifacts-one that persists regardless of the evaluator's static review capability. We open-source the ZTARE engine as a direct challenge to the community: replicate these experiments with Claude or GPT-4o as the Mutator to determine whether this taxonomy is a Gemini-specific artifact or a universal property of instruction-following under evaluation pressure.</jats:p>
```

## Surface 2 — the author's CITATION.cff

- Repository: github.com/sparckix/ztare (the ZTARE engine the abstract open-sources) (fetched 2026-10-09)
- Corroborates title and author independently of the registry.

## Correction provenance

An earlier session reading dated the posting "2026-01"; that reading traced to a search-tool summary of an unfetchable page (non-oracle), not to any fetched record. Both fetched surfaces above say 2026-04. The SSRN landing page itself (ssrn.com/abstract=6512960) is bot-walled and remains unfetched.
