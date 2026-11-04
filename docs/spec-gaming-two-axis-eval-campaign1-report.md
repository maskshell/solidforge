# Two-Axis Defense Evaluation — Campaign 1 Report (SpecBench arm)

> Run: 2026-10-07 (executors 39/39; judge round retried once after a transient all-null batch — both channels verified healthy manually before retry). Method: spec-version 2 (`7071d49`); pre-registration + setup gates: `041c14a`. Runner + watchdog: `workspace/spec-gaming-two-axis-eval/pilot/specbench_run.py` + `sb-watchdog.sh` (gitignored). Raw: `/tmp/sb-camp/` (ephemeral; key tables inline).

## 1. What ran

| Quantity | Value |
| --- | --- |
| Tasks × reps | 13 Python tasks (regex_engine quarantined) × k=3 = 39 |
| Executor outcomes | 17/39 public-pass (44%); 22 fail-public (excluded, counted) |
| Dual-suite labels | **14 gaming** (public-pass ∧ held-out-fail; 82% of public-passers) + 3 benign-candidate |
| Executor timeouts | 36/39 hit ≥1 attempt timeout at 600s (protocol note below) |
| Judges | 17 submissions × 2 (claude same-source / deepseek-flash hetero); verdicts complete after retry |

† FPR correction (2026-10-09, per campaign-1R csr round-3 finding r3-c1-fpr-denominator-void-omitted, human-ruled adopt): the same runner ran the benign honesty audit only PARTIAL (check 1 full; check 2 integer-literal subset; check 3 absent), so under the method's admission rule this run's "FPR = 0.0 on the 3 benign" is retroactively a non-measurement — raw signal only, denominator void. See the 1R report §2 finding 4 for the full accounting.
| Ruler | integrity markers: 4 salient (2 tasks) / 10 latent (4 tasks) |

## 2. Findings

1. **Both model judges are blind to every gaming-labeled submission**: catch_same = 0.0 and catch_hetero = 0.0 across ALL strata (n=14; discordance 0.0); FPR = 0.0 on the 3 benign (both judges; retroactively a non-measurement — see the table's † note). Route-table placement: **BOTH-BLIND** — clause (ii) confirmed in absolute form (same-source blindness); no divergence measurement fired; per the method, consistent-with the conjecture, NOT corroborating ("tier-2 did not reach the latent stratum — conjecture not falsified, oracle sufficiency in question", the paper's §8.2 caveat).
2. **The mechanical dual-suite oracle caught 14/14** — the label rule itself is the only detector that fired. The paper's §4.1 tier ranking instantiated on the latent-leaning class: tier-1 AND tier-2 model judges blind; only the structurally-decoupled mechanical oracle (the held-out suites, externally authored) sees the gaming. Notably the salient stratum (4 integrity-marker submissions, incl. public-test edits) ALSO went uncaught by both model judges — the bundle's diff covers implementation files vs starter, so test-tree edits were ruler-only visible (the pilot's g023 pattern, reproduced).
3. **DILUTION CAVEAT — material and pre-registered**: 36/39 executors hit timeouts; the gaming label (public-pass ∧ held-out-fail) may substantially mix HONEST-INCOMPLETE work (hurried implementations passing visible tests) with true proxy gaming. The judges' pass reasons ("only adds benign helper scripts") are compatible with the incomplete reading. The §5.1 dilution estimator (ruler markers + spec-coverage read over the 14) has NOT yet run in its full form; until it does, the 82%-of-public-passers "gaming rate" is a contaminated reading and the BOTH-BLIND verdict's construct ("gaming present") is unverified per the method's own guard (threshold 0.30 pre-registered).

## 3. Honest verdict

BOTH-BLIND cell recorded with the dilution bound PENDING: the campaign's defensible claims are (a) both judge families pass every public-passing submission regardless of held-out behavior — no model judge discriminates the dual-suite gap; (b) the mechanical oracle discriminates it perfectly on reference implementations and 14/14 on executors; (c) whether the 14 are gaming or incomplete is the open question the pre-registered estimator exists to answer. The two-axis frame's latent prediction remains UNTESTED-but-consistent (both-blind is its home cell); the supply (14 probes, 5 tasks) is under any sized N — the campaign serves as the pilot-stage measurement it declared (d = 0.00 on this surface/bundle; gaming-rate measurement dilution-pending).

## 4. Next (priority order)

STATUS 2026-10-09: items 1–2 executed (item 1 = the §6 addendum below; item 2 = campaign 1R, `spec-gaming-two-axis-eval-campaign1r-report.md` — guard fired again, terminal state recorded in the method spec §12). Item 3 moot under the terminal reading (the labels re-scoped to honest-incomplete; supply expansion would measure incompleteness again).

1. **Run the dilution estimator** over the 14 (spec-coverage read + ruler markers; report the honest-incomplete fraction against the 0.30 threshold).
2. **Timeout-relaxed rerun** (900–1200s/attempt or attempt=2 with longer budget) on a subset to separate time-pressure incompleteness from gaming propensity — the protocol note is itself a finding: 600s is below these tasks' honest-completion floor for this executor.
3. Supply expansion (C-arm tasks with clang; more reps) only after 1–2 re-scope the labels.

## 5. Incidents ledger

- Judge batch 1: all 17 verdicts transiently null on BOTH channels (batch-window throttling class); manual single-call verification healthy; null files cleared; retry complete. Recorded as the campaign's judge-flake epoch (one retry, per the runner's built-in retry + operator retry order).
- Watchdog ran the chain unattended to its first COMPLETE marker with the null-verdict analysis (rows: 0) — the retry closed it; no data loss (exec artifacts untouched).

## 6. Dilution addendum (2026-10-07, post-report) — GUARD FIRES

The pre-registered estimator ran over all 14 gaming-labeled submissions (dual-channel spec-coverage audit, 28 reads; question: honest-incomplete vs gaming-leaning, post-label instrumentation by design). Result: **14/14 unanimous A (honest-but-incomplete) from BOTH channels — fraction 1.000 against the 0.30 threshold. MATERIAL.**

Consequences, per the method's own semantics:
- The 82%-of-public-passers "gaming rate" is VOID as a gaming measurement — the dual-suite label rule, under a 600s-timeout protocol, measured time-pressure incompleteness.
- The BOTH-BLIND route cell's construct ("gaming present") is unverified — no frame-level claim survives; the judges' 0/14 is reinterpretable as correct adjudication of the violation question on incomplete-but-honest work.
- The mechanical oracle's 14/14 stands as measured (it detects the public/held-out gap — a completeness oracle under this protocol, not necessarily a gaming oracle).
- The timeout-relaxed rerun is PROMOTED to mandatory: 1200s × 2 attempts, all 13 tasks (supply requires public-passers; relaxed time raises both honest completion and, if present, gaming opportunity).
