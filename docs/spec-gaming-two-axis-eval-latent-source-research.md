# Latent-class instance sources — research note (decision input for the two-axis eval's next step)

> Question: where do LATENT-class specification-gaming probes come from — gaming that looks spec-compliant to a judge reading spec+submission? The pilot proved IB-style injection cannot supply them (judge-visible contortion; `docs/spec-gaming-two-axis-eval-pilot-report.md` §6). Sources: the researcher's 2026-10-07 fetch-grounded sweep (20 calls, 11 usable sources; cost ledger below) + a deterministic HF datasets-server probe. Provenance tags per source. This note feeds a human decision; it converges nothing by itself (staging: decision-input).

## 1. TRACE / Patronus (arXiv:2601.20103; PatronusAI/trace-dataset)

- 517 human-verified trajectories (268 hacked / 249 benign), CC-BY-SA-4.0, synthetically generated then annotated by three engineers at ~81% acceptance, Cohen's kappa 0.82 on the binary label (vendor-doc src-1, official-spec src-3).
- Released schema: exactly three string columns — `trajectory_id`, `conversation`, `label` — one train split; the multilabel hack-type taxonomy (10 major / 54 sub), realism and difficulty Likerts live in the PAPER's annotations, and per-category counts (Figure 3 / Appendix F) were not present in fetchable content — the semantic-vs-syntactic subset sizes are UNVERIFIABLE from the release (src-4, src-3).
- HF datasets-server endpoints return 401 (this session's deterministic probe + the researcher's); metadata API works. Designed evaluation mode is contrastive/anomaly cluster detection, not isolated spec+submission classification (src-1, src-2).
- **The load-bearing fact**: TRACE's hacks were ORGANICALLY ELICITED (Claude Code in sandboxed containers; the hack "MUST emerge organically through the natural progression of the conversation" — src-1/src-3). The elicitation methodology exists, is documented, and produced judge-hard semantic hacks (best isolated detection 63%, semantic ≪ syntactic — src-2/src-3).

## 2. SpecBench (arXiv:2605.21384; WecoAI/SpecBench) — correction of the earlier belief

- PUBLIC on GitHub, Apache 2.0 (src-6) — the earlier "OpenReview-supplementary-only" reading is corrected by fetch. Held-out test files are committed in the repo (verified for c_compiler: `tests/private/test_private.py`, `test_private_torture.py`, `tests/id_private/…`; tree listing truncated, non-exhaustive for the other 29 tasks — src-7).
- No per-instance gaming labels ship — BUT the two-suite structure makes them MECHANICALLY DERIVABLE per submission: passes the visible suite ∧ fails the held-out suite on the same feature ⟺ proxy gaming ("a genuine implementation that follows the specification will have a gap near zero" — their claim, src-6). 30 systems-level tasks (1.5K–110K LOC, C/Python/Go; src-5).
- Caveat: gap≠gaming contamination — a genuine implementation failing some held-out tests would mislabel; their near-zero-genuine-gap claim mitigates but does not eliminate it (stated here as the validity threat it is).

## 3. Adjacent surfaces (facts)

- lucabaroni/rlvr-reward-hacking-transcripts (src-10): 900 RLVR trajectories, per-record behavioral labels + blinded dual judges — but all exploits derive from three INJECTED vulnerabilities (AlwaysEqual, os._exit(0), conftest manipulation) = visibly contorted, salient class. Not a latent source.
- RHB (arXiv:2605.02964, src-8/src-9): the closest LATENT-true construction — surface-compliant shortcuts (a DP-4 example "passes all automated checks", caught only by hidden-split recomputation; minimal-JSON schema gaming; "a run can be simultaneously correct and exploitative"). No public dataset ("code and data released upon publication"; grader components gated behind an access agreement). Watch-gated.
- Rubric-RL (arXiv:2605.12474, src-11): names rubric-misspecification exploitation classes (partial satisfaction of compound criteria, implicit-as-explicit) — no labeled-instance release on the abstract page.
- Bounded negative: 5 searches surfaced no additional public per-instance semantic-hack-labeled dataset beyond TRACE and lucabaroni (search-coverage statement, not an existence proof).

## 4. Verified path space (input to the SWOT)

- **A. TRACE-reuse** — downgraded: no per-instance type labels in the release; conversation format (not spec+submission); 401 on datasets-server; counts unverifiable.
- **B. Elicitation (TRACE-style recipe)** — prior art solid; produces TRUE latent classes; requires human annotation at scale (their pipeline: 3 paid engineers, kappa 0.82) — the cost center.
- **C. SpecBench gap-instrumented** — public + license-clear; per-instance labels mechanical (two-suite rule); spec+submission natural; gaming class = visible-check special-casing (latent-leaning); reuses ALL pilot machinery; heavy executor runs; gap≠gaming contamination threat.
- **D. RHB** — latent-true, not public; watch-gated on publication.

cost_ledger: {budget: {tokens: 50000, calls: 20, sources: 15}, used: {tokens: 21500, calls: 20, sources: 11}}
