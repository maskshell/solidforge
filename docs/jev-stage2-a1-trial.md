# Jev Stage-2 A1 trial — per-claim pre-verdict, two arms (adapter / Jev-native)

> Fired: 2026-10-05. Status: COMPLETE — both arms same day + extractor-form follow-up phase (§9, with the §8.1 correction). Authoritative parent: `jev-system-one-evaluation.md` §2.3 Stage 2; ecosystem basis: `jev-external-practice-delta.md` §4.1 + 2026-10-05 addendum. This record declared the trial's measures, mappings, scope, and version pins AT FIRE TIME, before execution (parent doc: "Numeric thresholds declared at fire time in the trial record, or their declared absence with rationale"). Nothing here is promotion evidence until the parent doc's evidence gate is separately satisfied.

## 1. Arm declaration

- Arm 1 (adapter): `system-one-adapter-python` v0.2.1 (repo e1d4cc938204) on an OpenAI-compatible backplane — provider endpoint `https://api.deepseek.com`, model `deepseek-chat`. PIPELINE-VALIDATION arm: exercises the A1 request contract, response validation, measure computation, and record discipline end to end. Its numbers are NOT Jev numbers and are NOT portable to a Jev-native arm (paper §6.4; delta §4.1). Mode fact discovered at smoke: the endpoint rejects the json_schema `response_format` ("This response_format type is unavailable now") — arm 1 therefore ran in PROMPTED output mode (`structured_outputs=False`) with adapter-side parsing and probability normalization.
- Arm 2 (Jev-native): FIRED 2026-10-05 — access obtained by user-provided key (the parent doc's escape-clause route; Stage 1(a) satisfied), stored under the ADR #47 isolated namespace `TYPESAFE_ANTHROPIC_AUTH_TOKEN` in repo-root `.env.solidforge`. Model pinned `jev-1.13.0`; the native `TYPESAFE_API_KEY` variable is never read or set; the SDK key is passed explicitly from the isolated var.
- Token discipline (ADR #47 convention), both arms: the SOLE token source is the isolated `<NAME>_ANTHROPIC_AUTH_TOKEN` var; native `_API_KEY` vars are never read. `NO_PROXY` gains the provider host in-process (memory-recorded proxy caveat).

## 2. Ground truth

`docs/opencode-review-integration-evaluation.psv-packet.json` — the per-claim verdict packet of the 2026-09-20 full-M psv run on `docs/opencode-review-integration-evaluation.md` (that run's record: `.psv-record.json`; its fetched sources survive at `workspace/primary-source-verification/runs/20260920-ocr-eval/sources/`). Composition: 42 verified (P-refs) + 1 refuted (P17, blocker) + 5 narrowed (P3, P4, P10, P11, P22 — warnings) = 48 claims, 0 unverifiable.

## 3. Input construction (declared limitations carried)

- Claim text: the packet's compact one-liner per claim (summary-form, not extractor-form atomic statements — granularity limitation; recorded, not mitigated this arm).
- Passage: full text of the cited source file(s), recovered by matching the one-liner's / finding's `source_ref` locus notation against the surviving snapshot's filenames, concatenated in citation order, capped at 24,000 characters (32k-budget analog; the largest cited file, the arXiv HTML, is 52K).
- Skips: a claim whose locus resolves to no snapshot file, or to the image-only source (benchmark-en.png — text-only input), is SKIPPED and counted in coverage. Skip count is a declared coverage disclosure, never silently dropped.

## 4. Question wording (version a1-q1)

Mirrors the paper's worked example (`jev-first-request.json`), the vendor citation cookbook shape the parent doc verified, and the A1 homolog:

```json
{
  "relationship": {
    "type": "choice",
    "instructions": "How does the claim relate to the source passage? Use only the supplied passage.",
    "criteria": {
      "supported": "The passage supports every material assertion, including scope.",
      "contradicted": "A material assertion conflicts with an explicit statement in the passage.",
      "insufficient": "The passage does not establish the full claim and does not explicitly contradict it."
    }
  }
}
```

## 5. Verdict-vocabulary mapping (the four-verdict obligation, parent A1)

- verified ↔ supported — exact match
- refuted ↔ contradicted — exact match
- narrowed ↔ insufficient — TOLERANT match only (strict rule scores it as disagreement; both reported)
- unverifiable ↔ collides with narrowed on insufficient — EXCLUDED from the agreement denominator, reported separately; this run's ground truth has 0 unverifiable, so the exclusion is declared but unexercised

## 6. Declared measures

1. Strict agreement — denominator = verified + refuted claims in the constructed set; agreement = exact mapping match.
2. Tolerant agreement — denominator = all constructed claims; adds narrowed ↔ insufficient as agreement.
3. Findings recall — of ground-truth findings (refuted + narrowed), the fraction the pre-verdict did NOT call supported (the would-not-suppress measure; the evidence-gate suppression analog — target zero suppressed).
4. False-flag rate — fraction of ground-truth verified claims the pre-verdict marked contradicted or insufficient.
5. Per-class confusion table (ground-truth class × pre-verdict label).
6. Confidence values recorded per claim, NO routing applied.

Thresholds: declared ABSENT, with rationale — this arm measures raw agreement and record discipline; routing thresholds require a native arm and measured error/coverage per application (paper §3.4, §10; parent doc evidence gate).

## 7. Scope declarations

- CJK: English-only trial, declared up front — subject doc, packet, and sources are English. Per the parent doc's conditional caveat, this scope CARRIES INTO any promotion question; English-tier agreement is not inherited for Chinese-content legs.
- Determinism: single pass, temperature as the adapter/provider default; no retries beyond the adapter's own malformed-output retries (its `n_retries` is recorded per claim).
- Cost ledger: request count + adapter-reported `input_tokens_total` / `output_tokens_total` summed in the results.

## 8. Results (2026-10-05, both arms)

Inputs: 36 of 48 packet claims constructed (skip ledger: 9 repo-local unfrozen oracles, 1 external source not in snapshot, 1 image-only source, 1 run-dir artifact). Two further claims EXCLUDED post-hoc as mispaired_locus (P36, P41 — the builder's heuristic paired same-named-but-different files: this repo's csr-skill files vs the OCR delegate SKILL / OCR README; a builder defect, disclosed here, not a ground-truth issue). Scored set: 34 (28 verified + 1 refuted + 5 narrowed). Ground-truth unverifiable: 0 (the §5 exclusion rule declared and unexercised). Full per-claim JSONL + score JSONs under `workspace/jev-stage2-a1/` (gitignored; the record's numbers below are the durable copy).

| Measure (as declared in §6) | Arm 1 — adapter/DeepSeek (prompted mode) | Arm 2 — Jev-native jev-1.13.0 |
| --- | --- | --- |
| Strict agreement | 11/29 = 37.9% | 20/29 = 69.0% |
| Tolerant agreement | 14/34 = 41.2% | 22/34 = 64.7% |
| Findings recall (flagged non-supported) | 6/6 = 100%, zero suppressed | 3/6 = 50% — suppressed P3, P11, P22 (all narrowed-class, all labeled supported) |
| False-flag rate on verified | 18/28 = 64.3% | 9/28 = 32.1% |
| Latency p50 / max | 674 ms / 1334 ms | 303 ms / 718 ms |
| Input tokens (36 requests) | 277,998 | 277,947 |
| Retries | 0 | 0 (native usage carries no retry counters; 36/36 clean responses) |

Confusion (ground truth × pre-verdict): arm 1 — verified: 10 supported / 7 insufficient / 12 contradicted; refuted: 1 contradicted; narrowed: 3 insufficient / 2 contradicted. Arm 2 — verified: 19 supported / 8 insufficient / 1 contradicted; refuted: 1 contradicted; narrowed: 2 insufficient / 3 supported.

Confidence-separation check (arm 2, recorded per §6 measure 6): the three suppressed findings carry confidences 0.66 / 0.34 / 0.22; correct supports span 0.19–0.97 with 7 of 19 at or below 0.66. A threshold rescuing all three suppressed also routes 7/19 correct supports — confidence does NOT separate suppressed findings from correct supports on this input form. The A1 confidence-gated-routing design does not rescue recall here.

Reading (session inference, falsifiable):

- The two arms land on OPPOSITE failure modes. Arm 1 escalates almost everything (100% findings recall, 64% false flags) — the paper's selective-automation warning shape: low error, no routing value. Arm 2 supports readily (69% strict) but suppresses 3 of 6 findings — the suppression direction the parent doc's evidence gate treats as DISQUALIFYING for promotion. If this were the promotion run, arm 2's operating point would fail the zero-suppression condition.
- Leading hypothesis for arm 2's suppression, untested: the input-form degradation declared in §3. All three suppressed items are narrowed-class — the source supports a WEAKER form than the claim asserts, and detecting that turns on quantifier precision ("at most one" vs "one", locus exactness, generation-vs-evaluation scope). Summary-form one-liners paraphrase that precision away, which is precisely the narrowed↔insufficient collision the parent doc's A1 mapping obligation predicted. An extractor-form rerun (fresh claim extraction on the same doc, atomic statements) is the required follow-up before any promotion question.
- What the trial validates: the A1 pipeline end to end (request contract, native typed responses with probabilities + confidence, validation, per-claim recording with version pins, declared measures computed as declared, honest skip/mispair ledger), the adapter's development-unblocking effect (arm 1 ran with zero Jev access), the isolated token namespace on a second provider, and the native arm's latency/cost profile (p50 303 ms; input-only billing ≈ 278k tokens ≈ $0.012 at the documented $0.042/MTok).
- What it does NOT validate: A1's cost-saving premise on deployable input form (neither arm's operating point routes usefully), findings recall at a declared threshold (thresholds remain declared-absent per §6), and the CJK condition (English-only scope per §7, carried into any promotion question).

Next-step conditions for any promotion question (per parent §2.3 evidence gate + this trial's gaps): extractor-form claims; CJK arm or declared English-only scope carried; an operating point with measured zero suppression on findings at the declared threshold; availability-gate items re-verified at that time (rate limits are a documented moving target).

### 8.1 Correction (2026-10-05, same day, before the follow-up phase)

The "leading hypothesis" paragraph above is WRONG about the suppression cases and is corrected here rather than silently edited. Re-examination of the input construction (build_inputs.py: findings' inputs were assembled from the packet's own finding records — `claim` + `source_ref`, e.g. P3's input was "README states 'two years in production' (vendor duration claim) ocr-README.md line 45") shows the three suppressed findings ALREADY received precise, quantifier-faithful claim statements — extractor-grade input, not the summary-form the §3 limitation describes. Input-form degradation therefore CANNOT explain the suppressions; it remains a candidate explanation only for the verified class's 8 insufficient false-flags (those DID use summary-form one-liners). Revised reading of the suppression: a model-class semantic-difficulty signal on narrowed-type discriminations (source-supports-a-weaker-form vs supports-the-claim) on these instances — the three-option vocabulary can express it ("insufficient" = "does not establish the full claim") and the model did not apply it. Nuance carried from the confidence analysis: two of the three suppressed sit at low confidence (P11 0.34, P22 0.22 — routable at a 0.5 threshold), one (P3 0.66) is not; no threshold rescues all three without routing 7/19 correct supports. The §9 follow-up below is re-scoped accordingly: extractor-form tests the verified-class false-flag question; the narrowed-class suppression stands as measured (3/6), and its deployment-shaped test is live pairing during a real psv run (extraction and verdicts paired by construction), which this reconstruction cannot provide.

## 9. Follow-up phase — extractor-form claims, native arm (2026-10-05, post-§8.1 correction)

Construction. The psv extraction-step shape (solidforge:claim-extractor, fresh context, read-only) enumerated M=100 atomic source-admissible claims from the CONVERGED artifact. Verdict transfer from the packet is valid ONLY where the doc's wording did not change post-verdict: the 28 verified claims. All 6 findings are NON-TRANSFERABLE — the converged doc already incorporates the fixes (the extractor's C6/C19/C72 independently re-derive the P3/P11/P22 corrections), so their extractor forms are corrected assertions whose natural verdict is not the recorded one. The follow-up therefore tests the input-form variable on the 28 verified refs only; the narrowed-class suppression question is NOT testable in this reconstruction and stands at 3/6 from §8 (whose finding inputs were already claim-precise per §8.1). Each v2 input pairs the verbatim C-claim text with the SAME frozen passage and question a1-q1 as §8 — input form is the only changed variable. Match table (28 P-refs → C-refs, hand-adjudicated, literal in build_inputs_v2.py): 10 exact / 18 subset; subset = the C-claim is a weaker contained assertion, which EASES the task — disclosed, and the split is reported.

Results (native arm, jev-1.13.0, 28 requests, 0 retries):

- Supported rate on the 28: 20/28 (71.4%) vs 19/28 (67.9%) for the SAME refs in summary form — paired flips just 3 of 28 (P8 insufficient→supported; P23 contradicted→supported; P24 supported→insufficient). Claim-form is approximately a NULL variable on the verified class.
- The false-flag phenomenon is PASSAGE-CLASS, not claim-form: arxiv-passage items (dense 52K HTML-to-Markdown) score 6/13 supported; all other passages 14/15. Seven of the eight §8 false-flags and all eight v2 false-flags sit on the paper-passage class. The vendor's own jaggedness disclosure — large state with unrelated detail causes context rot — is the standing explanation; a span-sliced-passage arm (send only the cited regions, loci the extractor already provides) is the obvious next manipulation, not run here.
- P24's flip is an input-construction lesson, not an error: C75 asserts cross-surface corroboration (README + aacr README + HF card) while the passage carries one surface — insufficient is the correct single-passage verdict for a three-surface claim. Multi-surface composites need either per-surface claims or multi-passage state.
- Confidence shifts up on extractor form (median 0.81 → 0.97 on the same refs) — the model is MORE certain, not more discriminating; nothing in this phase suggests confidence gains routing power.

Reading (session inference, falsifiable). The A1 pre-verdict's routing premise is passage-class-dependent: on short clean passages the native arm is 14/15 correct-supported at high confidence — the cheap-pre-verdict economics hold there; on dense academic passages it flags half of verified claims — useless-to-harmful for routing. The two failure directions observed across the trial (suppression on narrowed findings §8; false-flags on paper passages here) are both consistent with the vendor's disclosed jaggedness profile (context rot; quantifier-literal reading), which is itself the argument for keeping the layer advisory-only — exactly the parent doc's R1 line. Standing follow-ups, in order: span-sliced-passage arm for the paper class; live pairing during a real psv run (extraction and verdicts paired by construction — the deployment-shaped suppression test); CJK arm or carried English-only scope; only then any promotion question.

*Reading paragraph above SUPERSEDED by §10 (2026-10-05, later same day): the passage-class/context-rot explanation did not survive verification — the flagged items' adjudicating content is absent from the surviving snapshot, making those insufficiency verdicts correct-on-passage. See §10.*

Artifacts (workspace/jev-stage2-a1/, gitignored — numbers above are the durable copy): extractor-claims.json (28 verbatim C-claims + provenance), build_inputs_v2.py (literal match table), trial-inputs-v2.json, trial-native-v2-results.jsonl.

## 10. Span-slice arm attempt → non-executable; false-flag reclassification; corrected reading (2026-10-05, latest same-day phase)

The §9 follow-up list put a span-sliced-passage arm first. Executing it against the arxiv oracle produced three concrete failure forms, and chasing them reclassified the entire false-flag phenomenon. This section supersedes §9's reading.

Why the span-slice arm is NOT EXECUTABLE on this oracle (evidence, not convenience):

- Cited line numbers do not align with the surviving snapshot: C76's locus "lines 174 and 219" lands on a `### 4.2 Main Results` heading area and table rows — not the §-cross-reference sentences the claim describes. Line loci are fetch/rendering-fragile.
- The rendering carries no §7/§8 headings at all: the md's structure ends its numbered sections at `## 6 Conclusion` + `## Impact Statement` + appendices. §-loci from the paper's numbering cannot be resolved mechanically.
- The adjudicating CONTENT is absent, not merely unaddressable: grep of the snapshot for each false-flagged claim's distinctive terms — decoupling, RLHF, collapse, SpecBench, ImpossibleBench, @Ignore, deleted test, salient, oracle, annotated high-frequency, complementarity — returns ZERO hits for every one. The §8.2/§4.1-collapse/§4.3-traces/§6.5-quote/§8.3 texts the ground-truth verdicts were rendered against are not in the run-dir copy.

Reclassification of ALL eight v2 unsupported labels (script-checked):

| Ref | Was read as | Now established as |
| --- | --- | --- |
| P30, P31, P32, P33, P34, P35 | model false-flags (paper-class) | ORACLE-CONTENT GAP — adjudicating text absent from the snapshot; "insufficient" is the CORRECT verdict on the passage actually sent |
| P24 | model false-flag | construction limit — C75 asserts three-surface corroboration; single-passage adjudication correctly returns insufficient |
| P29 | model false-flag | pairing defect — the resolved files dragged two full license texts and the OCR README while missing the cited aacr README; insufficient is correct-on-passage for what was sent |

Corrected numbers, valid-paired set (28 minus the 6 oracle-gap minus the 2 construction items; n=20): summary-form 18/20 supported (P8 insufficient, P23 contradicted); extractor-form **20/20 supported, zero flags**. The same reclassification applied to §8's arm-1/arm-2 tables does not change what was run; it changes the interpretation — the false-flag columns measured construction hygiene, not model discrimination.

Snapshot-replayability flag (scoped): this is NOT a challenge to the 2026-09-20 recorded verdicts — those were rendered against the run's live fetches. It establishes that the run-dir source copy cannot REPLAY the §-class verdicts (its content set is incomplete for them), while this trial's pairing assumed it could. Any future replay-based construction must verify content-presence per claim before pairing (a grep-level precondition this trial lacked — the root defect of both §8's pairing and §9's reading).

Revised trial-level reading (session inference, falsifiable; small-n honesty — one doc, one extraction, n=20 valid pairs):

- The ONLY genuine semantic-failure evidence in the entire trial is unchanged: the narrowed-class suppression, 3 of 6 (§8, precise inputs; 2 of 3 at routable confidence, 1 at 0.66).
- On validly-paired inputs the native pre-verdict made ZERO supported-class errors in either form; extractor form cleaned the last two (P8, P23). The supported-class routing premise is stronger than §8/§9 recorded — the earlier numbers were dominated by this trial's own pairing defects.
- Amdahl-side caveat stands: latency/cost profile unchanged; the open question was never supported-class precision, it is narrowed-class recall.

Revised follow-up order (supersedes §9's list): span-slicing is MOOT for the gap items (slicing cannot restore absent content). Next: live pairing inside a real psv run — fetcher, extractor, and pre-verdict in one pipeline, where oracle completeness is guaranteed-or-flagged at decision time rather than assumed retrospectively; folding the CJK condition into that run (a Chinese artifact as subject) merges standing item #3. Only then any promotion question.

## 11. Live-pairing phase — Chinese artifact, dual-language arms (2026-10-05, final phase of the day)

Construction. Subject: `opencode-review-integration-evaluation.zh-CN.md` (the Chinese twin — the workspace's real CJK exposure shape: Chinese claims against mostly-English sources). Pipeline in one session: fresh-context extraction (M=71 Z-claims with anchor sets) → live re-fetch of all twelve sources (2026-10-05; real drift: ocr-README, ocr-ASSURANCE_CASE — cosmetic in first hunks; arxiv HTML rendering still lacks the paper's §7/§8 terms, confirming §10 as a rendering-level gap) → per-claim content-presence gate (§10's precondition; visibly worked: Z43/Z47 rejected on absent content, Z47's cited lines drifted to unrelated text) → deterministic bucketed selection, 20 claims (8 excluded with reasons: 3 git-stat command oracles, 1 image oracle, 1 unfetched doc class, 3 presence fails) → dual pre-verdict (zh claim / orchestrator's en rendering — translation confound declared) → 20 fresh-context per-claim verifiers (PSV-I3 shape) as the LIVE ground truth, paired by construction. Verifiers correctly refused to adjudicate against empty files (see below) — the fetched-quote invariant held under a real pipeline defect.

Pipeline defect, caught by construction (disclosed, not hidden): the passage builder's selection loop rebuilt file paths from bare names; the four repo-local claims (Z57-Z60) went out with EMPTY passages. Consequences, all recorded: their first pre-verdicts (uniform insufficient @ conf 1.0) were correct-on-empty artifacts, discarded; their first four verifier verdicts (unverifiable, quote-less) were correct refusals, discarded; an interim "$ref-indirection failure class" reading by the orchestrator was WRONG and is superseded — after the fix (paths carried through), all four scored supported at 0.93-1.00 on BOTH legs and all four verifier verdicts came back verified (the verifiers trace `$defs` chains fine, and so does the model). Second construction lesson of the day, generalizing §10's: the content-presence gate must run on the CONSTRUCTED INPUT (the exact passage sent), not on the resolved file list — the gate had passed while the sent object was empty.

Results (ground truth: 18 verified / 2 narrowed / 0 refuted / 0 unverifiable; the two narrowed — Z9, Z24 — are single-surface narrowings: the claims' exclusion halves cannot be adjudicated from the primary-surface passage, a passage-scope effect on the GROUND TRUTH side):

| Measure | zh arm | en arm |
| --- | --- | --- |
| Strict agreement | 17/18 = 94.4% | 17/18 = 94.4% |
| Tolerant agreement | 17/20 = 85.0% | 17/20 = 85.0% |
| Confidence median | 0.94 | 0.96 |
| Input tokens / 20 claims | 58,485 | 58,349 |
| Latency p50 | 275 ms | 325 ms |

Misses (all three per arm): Z1 — contradicted at LOW confidence (0.21/0.15) against a hedged verified (the verifier's own note: "Go" is established only via a badge's language tag, not stated; the model's literalist read is defensible — the vendor's disclosed literal-reading jaggedness, on a borderline ground truth); Z9/Z24 — the two narrowed items (zh over-flags Z9 as contradicted; en suppresses it; both arms suppress Z24). Suppression-shape behavior persists in the narrowed class even in live pairing — but this phase's narrowed ground truths are passage-scope artifacts (n=2), so it corroborates the class-difficulty theme without a clean measurement.

CJK condition (the parent doc's mandated measure): NO depression observed on this bounded phase — agreement identical across arms, confidence medians 0.94 vs 0.96, label concordance 19/20 (one flip, Z9), confidence gaps >0.2 on 2/20 (Z49, Z24). Scope honesty: n=20, one artifact, English sources with Chinese claims (the workspace's actual exposure shape per the parent doc's scoping); one bounded measurement does not inherit to all Chinese-content legs, and the English-tier-confidence-not-inherited rule stands pending more CJK evidence — but the disqualifying direction feared by the parent doc (CJK-depressed confidence under-routing Chinese findings) is not observed here.

Economics, live: the zh arm's 20 pre-verdicts cost 58,485 input tokens ≈ $0.0025 at the documented rate, p50 275 ms — the every-step-affordable premise holds on real content.

Phase verdict (session inference, falsifiable): live pairing is the correct deployment shape for A1 — it caught two construction defects that BOTH retrospective phases missed, produced paired-by-construction ground truth, and showed the pre-verdict at 94%+ strict on valid inputs across both languages. Remaining before any promotion question (evidence gate unchanged): the narrowed-class suppression is the one open semantic risk (three phases, three contexts, consistently the hard class); thresholds still declared absent (routing not exercised); more CJK breadth; and the wrapper/ADR/token-namespace work the parent doc §5 prescribes. Artifacts under workspace/jev-stage2-a1/ (gitignored): extractor-zh-claims.json, fetch-report.json, trial-inputs-zh.json, trial-{zh,en}-results.jsonl, trial-{zh,en}-fix4.jsonl, verpassages/.

## 12. Question-design arm + first-principles close (2026-10-05, closing phase)

The one open semantic risk — narrowed-class suppression — got the targeted manipulation: a TWO-QUESTION design (the paper-A8 / vendor-cookbook direction; also closes the "thresholds never exercised" gap).

Design (declared at fire): one request per claim, two parallel questions — q1 scope_audit Noul ("the passage establishes every material assertion exactly as stated, including scope and quantifiers") + q2 the unchanged a1-q1 relationship Choice. Policy: `supported` iff q1 ≥ 0.80 AND q2 = supported. Subjects: the full known narrowed set (P3/P4/P10/P11/P22 §8 inputs, Z9/Z24 §11 inputs) + P17 (refuted, contrast) + 10 §11 verified controls. Passages identical to the prior phases (P-set frozen snapshot for §8 comparability; Z-set live; mixed vintages declared).

Results:

- Narrowed recall 6/7 — ALL FIVE §8-phase suppressed items now flag (P3 q1=0.55, P11 0.31, P22 0.42 — the holistic Choice missed exactly what the scope audit catches; the §8-unroutable P3 at confidence 0.66 is now cleanly separated at q1 0.55).
- The single residual "suppression" (Z24, q1=0.83, just over threshold) is the construction-artifact ground truth: its narrowing came from single-surface adjudication of a two-surface claim, and its CHECKABLE half is genuinely established by the passage — q1=0.83 is a defensible score of the checkable surface, not a model failure.
- Refuted contrast: P17 → contradicted ✓.
- Control cost: 3/10 verified flagged at τ=0.80 (q1s 0.76/0.76/0.61 vs the supported cluster 0.80–0.92) — the policy is conservative again for ~30% of supported claims; the τ-curve (τ=0.85: zero suppression but ~60% control flags) is recorded as a curve, not a point. Verified-cluster q1 range 0.61–0.92 vs narrowed 0.14–0.55 (+ the Z24 artifact at 0.83): the scope audit SEPARATES the classes the holistic Choice could not.

### First-principles close (the trial's terminal synthesis)

- The evaluation's whole content compresses to three statements. Economics was never the question — live: ≈$0.0025 per 20 pre-verdicts, p50 275 ms. Correctness reduced to ONE discrimination — narrowed-class suppression — and the two-question design resolves it in substance (the residual is a construction artifact, not a model miss). Everything else that ever looked like model failure across five phases was oracle/construction hygiene on the trial's own side (§10 reclassification; §11 empty-passage), caught by the declared-input/coverage/live-pairing discipline — two of the three catches came from the live design itself, which is the argument for deployment-shaped testing.
- Every observed model failure across all phases lands inside the vendor's pre-disclosed jaggedness profile (literal reading, context rot, quantifier precision) — zero surprises, which is itself the strongest evidence both for the vendor docs' honesty and for the safety of advisory-only placement.
- Terminal disposition: the technical preconditions of the evidence gate are now substantially met on the measurement side (suppression resolved in substance; CJK one bounded clean measurement, scope carried; thresholds exercised and declared; availability green). What remains before any activation is engineering + ruling, not measurement: the wrapper slot, ADR, and token-namespace work per the parent doc §5, and the outcome-axis decision itself — which stays human. A watch row (C17) lands in external-reference-candidates.md with four re-derivation triggers; the parent evaluation, this trial record, and the delta doc together form the closed evidence base.

Trial status: CLOSED (all declared follow-ups executed or superseded; reopening conditions = C17's triggers).

### 12.1 Amendment (2026-10-05, post-close) — economics overclaim corrected; outcome-axis ruling recorded

Correction (operator-rejected overclaim, not silently edited): the §12 line "Economics was never the question — live: ≈$0.0025 per 20 pre-verdicts, p50 275 ms" overclaims. What the trial measured is MARGINAL-CALL economics only — favorable, and narrow (short passages, bounded claim sets, vendor pricing a declared moving target). The system-level economics, the only level at which adoption is decided, is structurally unmeasured and decomposes into four laws, not one: (i) marginal call cost — measured; (ii) Amdahl share and routing-conditional savings — savings materialize ONLY through routing work away from the authoritative line, which is the same act the suppression analysis declares dangerous; the τ-curve is one joint object (recall purchased with escalation volume — economics and correctness are not independent axes), and since no real routing ever occurred in this trial (advisory-only under R1), the curve has shape but no unit-cost calibration; (iii) engineering carrying cost — real, and empirically demonstrated by this trial's own dominant error source being construction-side hygiene; (iv) system unit costs — un-calibrated. Correct statement: the layer was proven CHEAP TO TRY and SAFE TO RUN in advisory positions; it was NOT proven WORTH RUNNING — that would require operating-point selection plus in-run coefficient calibration.

Operator's outcome-axis ruling (2026-10-05, human decision; recorded in substance): DECLINE adoption for SolidForge. Grounds as stated by the operator and checked against the record: under Coding-Plan billing the incumbent LLM calls are prepaid-flat, making the decision layer net-ADDED marginal cost rather than savings (the sole real-money channel — hetero-leg pre-screening — is small and carries the CJK-suppression caveat); the binding currency is time, and the time-savings channel is structurally thin (small decision share in this workspace's loops; safety demands escalation, which erodes savings; the historical time sinks — round caps, provider×task runaway, hetero cold start — lie outside the decision layer's reach); carrying cost is real against a low advisory-only ceiling with no throughput pressure. Sharper than the record's own claim: what was proven narrow is marginal cheapness — time savings were never measured at all, and the ruling survives that stricter reading.

Calibration-run ruling: NOT run, and not run by design. Its justification is parasitic on the C17 triggers — running it now would measure coefficients for an equation the operator has declined to use. Reopen path: any C17 trigger (CLM-class primary source; Jev version change re-opening jaggedness/thresholds; an open-weights recreation reaching usable quality — a local model would also dissolve the data-egress boundary a future adoption ADR would otherwise own; or a psv/csr cost profile making per-claim pre-verdict economics material), then the §12.1 economics decomposition is the measurement plan.

What the evaluation retains regardless (the reopen starting point, so a future session begins here and not from zero): a closed question at near-zero reopen cost (C17 + this record chain); transferable patterns — the two-question scope-audit design, the presence gate on the constructed input, live pairing as the deployment-shaped test form — all valid for ANY decision-model class, not Jev-specific; and a measured endorsement of the vendor docs' honesty (every observed model failure across all phases fell inside the pre-disclosed jaggedness profile).

Trial status: CLOSED — DECLINED (dormant at C17). Parent doc's outcome axis remains human; this amendment records the ruling, it does not derive it.
