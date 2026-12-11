# C22 seat-pass triage records — the branch-delta batch (2026-12-11): n=7 pre-merge + n=8 post-convergence

Vendored from the gitignored seat-runs dir at worktree disposal (the audit-ledger-in-repo discipline); the self-interrogation ledger's n=7/n=8 entries point here.

## n=7 — pre-merge (the committed delta)

Dispatch: `harness_seat.py --harness cursor workspace/seat-runs/branch-delta-vs-main-436c54e.md
--model composer-2.5 --model auto --cwd <worktree-root> --brief-file branch-delta-brief.md`
(the n=5 amendment applied: --cwd pinned to the worktree root; the brief states the tree).
Artifact: the branch delta vs main@436c54e (17 files, +1390/−24; the machine-built
convergence record excluded — intentional absence stated in the brief). Delta commits:
5ee8e8c / 7a7385f / f78fbb7 / 7d15d8d.

Fingerprints: BOTH pins resolved Composer 2.5 (`auto` degeneration persists — the known
account-conditional datum, disclosed per-seat in fingerprint.json). composer: 98 tool calls,
not truncated; auto: 88 tool calls, not truncated.

12 raw → 10 unique (2 both-pin overlaps: the proposal-status staleness, the zh-C22 ladder
drift). Blocker tier: 7 called, 7/7 stood on triage — the trustworthiness series extends
(2/4 fresh → 0/5 fresh → 2/2 converged → 7/7 landed+converged delta).

## Per-finding dispositions

| finding | pin | verdict | disposition |
| --- | --- | --- | --- |
| proposal-status-vs-landed-code (BOTH, blocker) | both | REAL — the header still said DRAFT/Not-landed while ADR #32 + the wrapper landed in the same branch | FOLDED: header → LANDED status + pointer to ADR #32/record; §1 voice stays pre-landing (declared in the header) |
| proposal-claims-file-is-not-block-content (composer, blocker) | composer | REAL — §3.1's "the file IS the verbatim block content" vs the builder's framing; the round-3 hetero finding this disposition deferred | FOLDED: §3.1 reworded (verbatim CLAIM-LINE INPUT; the block framing is the builder's) |
| registry-zh-c22-ladder-stale / zh-cn-c22-ladder-drift (BOTH, blocker) | both | REAL — zh trigger column at n=4 vs en n=6 + missing the n=5 wrong-tree amendment; deliberately deferred during the Grok Build annotation earlier this session | FOLDED: zh trigger column synced to the en text (n=5 class + amendment + n=6) + n=7 recorded |
| over-cap-claims-path-placeholder (auto, blocker) | auto | REAL — ADR #32(c) "naming the claims file" vs the live call `build_claims_block(claims_lines, authority_ref)` rendering the `(claims file)` placeholder | FOLDED: `claims_path` threads `args.claims_file` → `adversarial_prompt` → `build_claims_block` |
| proposal-34-guards-home-stale (auto, blocker) | auto | REAL — §3.4 still assigns the CLI checks to hetero_doc_guards; ADR #32(f) landed them in hetero_claims_gates (the letter adjustment) with no pointer in the proposal | FOLDED: §3.4 supersession note added (the ADR #32(f) pointer) |
| hetero-claims-gates-no-run-dir-test (composer, coverage-gap) | composer | REAL — install.md/ADR #32(a) promise the underivable-run-dir refusal; the gate matrix never exercised it (code had it, unpinned) | FOLDED: family-4 gains the no-run-dir refusal test (gate then 22 checks; the H6 fold below added the 23rd — the r2-delta reviewer caught the stale intermediate; runtime 23/23) |
| proposal-landing-checklist-wrong-kwarg (auto, warning) | auto | REAL — §6 `claims_block=None` vs the landed `claims_lines=None` | FOLDED: §6 kwarg corrected |
| adr32-gate-check-count (auto, warning) | auto | FALSE POSITIVE — static grep counted the `check(` helper definition + docstring mentions; the RUNTIME counter (the count basis) printed 21/21 at landing, matching ADR #32; post-fold the runtime printed 21/21 at landing (the count basis stands); the fold-era count went 22 then 23 — the intermediate 22 went stale same-day, corrected by the r2-delta reviewer (runtime 23/23) | REJECTED with rationale |
| adr32-battery-15-15-unverified (composer, coverage) | composer | COVERAGE DISCLOSURE — the seat is Ask-mode read-only and could not execute the battery; the battery ran 15/15 rc=0 in-session (twice: post-implementation, post-scope-3), and again post-fold | REJECTED as the disclosure it is |
| battery-green-not-executed (auto, coverage) | auto | same class as above | REJECTED as the disclosure it is |

## Miss-analysis (the obligation — confirmed incremental findings exist)

- Q1 归属: three classes, three owners. (a) Post-landing staleness (status header, §3.1
  sentence, §3.4 assignment, §6 kwarg): introduced BY the landing commit itself — the csr
  same-family rounds converged the proposal BEFORE landing, so they never saw it; the
  landing executor (the orchestrator) is first responsible. (b) The zh-twin ladder drift:
  pre-existing; the orchestrator noticed it during the 7d15d8d annotation and DELIBERATELY
  deferred — the deferral was the miss. (c) The implementation gaps (over-cap path
  unthreaded; no-run-dir refusal untested): the csr rounds reviewed the DESIGN, not the
  implementation — code-axis residue.
- Q2 机理: P3-family (timing-sediment — the landing deposited stale framing into
  co-resident docs) plus the C9 lint-ladder split's prediction confirmed: the seat's yield
  concentrates in PRECISION classes — all 7 real findings are citation/contract/counting
  precision (a stale status, a wrong sentence, a stale column, a placeholder path, a stale
  assignment, an untested refusal, a wrong kwarg); zero logic-class findings.
- Q3 梯级: instance fixes folded (5 doc fixes + 1 gate test + 1 code thread); no new gate —
  the C22 doc-axis trigger IS the standing control (pre-commit on converged-then-amended
  artifacts, which this branch now is); the CODE-axis yield question gets its FIRST datum:
  2 implementation-gap findings on a mixed docs+code delta — the question re-opens with
  data.
- Q4 归宿: this triage record + the self-interrogation ledger entry (n=7) + the fold
  commit (the branch's pre-merge state carries every fold).

Ladder: n=7 counted (2026-12-11; distinct artifact — the branch delta; calibration only).
Deferred runner touch (H8, the n=7 batch's own finding): C22's fingerprint spec names
CLI VERSION first; the runner's parse_cursor captures model_alias/tool_calls/truncated
only — no version field in any n's fingerprint.json. Deferred to the runner's next touch
(the deferred-to-next-touch precedent); recorded here so the gap is on the record.
Code-axis yield: first datum recorded (see Q3(c)).


## n=8 — post-convergence control pass (the evolved tree; same artifact identity, counted with that disclosure)

Dispatch: dual-pin (composer-2.5 + auto — BOTH resolved Composer 2.5, degeneration persists, disclosed per-seat) on the CONVERGED delta artifact (all 66 csr-loop findings' folds inside). 8 raw → 6 unique (2 both-pin dedup).

| finding | pin | verdict | disposition |
| --- | --- | --- | --- |
| adr32-gate-count-21-vs-23 / adr32-gate-count-stale (BOTH, blocker) | both | REAL-precision — Decision (f)'s inline "21 checks" stood beside the correcting annotation (two-truth-sources in one ADR) | FOLDED: Decision (f) states the history pointer (21 landing → 23 post-folds); Tests line stays as the landing-time record |
| verbatim-letter-vs-blank-line-filter / adr32-verbatim-vs-blank-drop (BOTH, blocker) | both | REAL-precision — Decision (a)'s absolute VERBATIM letter vs prepare_claims' blank-line drop, the disclosure living only in the annotation | FOLDED: Decision (a) gains the inline pointer to annotation (ii) |
| divergence-lead-bullet-stale-normalization (blocker) | composer | REAL-precision — the section's lead bullet carried the pre-disclosure letter | FOLDED: lead bullet points at the section's later disclosure |
| install-verbatim-omits-blank-filter (warning) | auto | REAL-precision — install.md's VERBATIM without the caveat | FOLDED: "(claim lines; whitespace blanks dropped)" added |
| skill-omits-claims-cap-operator (warning) | auto | FALSE POSITIVE — the cap is OPERATOR material; install.md is its home (the ADR #18 precedent), SKILL.md carrying it would duplicate the operator fact (the L4 single-home rule) | REJECTED with rationale |
| e9-grok-build-live-verification (coverage) | both | disclosure — the live CLI verification not re-executed by the seat | REJECTED (the channels named in-row) |
| csr-battery-15-15-not-rerun (coverage) | auto | disclosure — the battery not re-run by the seat | REJECTED (the persisted log + in-session runs back it; re-run post-fold 15/15) |

Miss-analysis (the obligation — 4 confirmed-real incremental folds): the class is ANNOTATION-ADJACENT LETTER PRECISION — a correcting annotation reconciles the record while the superseded letter stays in the Decision body, and readers Grep the Decision first. The r6 same-family csr leg verified the annotations' presence (P2 prior-anchoring: attention anchored on the reconciliation's existence) but not the body residuals; the harness seats attacked the bodies directly. Standing control: the C22 doc-axis trigger (converged-then-ANNOTATED artifacts are its exact generation condition); no new gate (the class is not mechanically enumerable without a full-citation sweep — the C9 lint-ladder's deferred half).

Fingerprint note (H8's deferred runner touch, recorded): the runner captures model_alias/tool_calls/truncated but no CLI VERSION — C22's fingerprint spec names version first; the gap is on the record for the runner's next touch.
