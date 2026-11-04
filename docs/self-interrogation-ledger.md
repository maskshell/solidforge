# Self-Interrogation Ledger — the standing home for the interrogation discipline

> Status: living ledger (opened 2026-11-04, consolidating the records that had accumulated in `docs/cursor-seat-trigger-design.md`). Single source of truth for: the four-question set, the miss-pattern catalogue, the evolution scoreboard, the audit log. Batch-level interrogation records stay where they were produced (each artifact's review record); this ledger holds the STANDING state. Domain split: A = solidforge self-maintenance; B = consuming-project scenarios.

## The four questions (uniform, both domains)

1. **归属** — which earlier seat/ring/gate touched this defect class and passed it?
2. **机理** — why the miss: anchor-frame / timing-sediment / family-blindness / discipline-filtering (the catalogue below)?
3. **梯级** — C9 placement: fix the instance now; frame-class line if enumerable; census at the second instance; gate descent only when drip-economics clear the ~9-file ripple.
4. **归宿** — where the learning lands: this run's record (B-domain usage classes) / the consumer project / the solidforge repo (machine classes — the feedback channel below).

## Miss-pattern catalogue (with recorded instances)

- **P1 anchor-frame** — the confirming round verifies the fix's PRESENCE, not the premise's truth; the brief's fix-list anchor inherits round-1's premises. Instances: E10-R3-1 (the registration enter-bar that does not exist); the session's own E-a violation (fix-list prompts continued after E-a was recorded).
- **P1′ discipline-filtering** (sharpening, exp-2) — the same-family seat's inherited discipline SUPPRESSES whole finding classes as below-threshold noise, not merely misses them. Instance: L (CC, GLM-5.3) 3 careful findings vs P (pi, same model) 8 raw record-accounting findings.
- **P2 prior-anchoring** — prior-findings injection prevents restatement AND anchors attention away from already-passed/amended regions. Instance: the decision-packet deepseek leg (gap-hunting) missing the lifecycle-staleness class the prior-free cursor arms caught.
- **P3 timing-sediment** — phase-wise amendment (fold → adopt → record) deposits stale framing; same-family rounds run BETWEEN amendments, hetero passes run AFTER. Instances: the cursor trial's staleness ×3; the E10 header rev-staleness; the E11 registration-staleness (three recorded).

## Evolution scoreboard

| ID | Evolution | State |
| --- | --- | --- |
| E-a | confirm-round de-anchoring (re-derive-from-source prompt form) | LANDED as standing form (2026-11-04 audit); first live use at the next confirm round |
| E-b | hetero passes run prior-free | LANDED (bc ADR #23 + C22 + runner default brief) |
| E-c | citation-forensics lint | LANDED v1 (`tools/citation_lint.py`, commit 4098cf0; 225-warning census, session docs fixed in-change) |
| E-d | append-only records with superseded markers | OWED — 3 instances recorded; lands at the next record-schema touch |
| E-e | miss-analysis obligation (see the letter below) | LANDED (bc ADR #23); letter tightened 2026-11-04 |
| F-1 | value-form check frame line (C9 frame) | LANDED (the C23/C25 repeat class; quoted Frame definition + match before row submission) |

**E-e letter (tightened 2026-11-04):** every batch WITH confirmed incremental findings carries a full miss-root-cause entry (Q1–Q4); clean batches record a one-line `no-miss`. Forced essays on nothing-missed produce theater, not evolution.

## Domain B conventions (consuming projects)

- The seat is repo-agnostic: `tools/harness_seat.py --harness cursor|pi` runs on any repo's converged artifacts (C22's consuming-project trigger moment); its record carries the same four questions.
- **Landing-zone rule (Q4):** usage-class findings (wrong ODP classification, missing surface ACs) land in the CONSUMER's run records; machine-class findings (a skill-seat gap — the ADR #21 origin is the precedent) belong to solidforge.
- **Feedback channel:** machine-class findings, with the record's miss-analysis block, go to the public snapshot's issue tracker (maskshell/solidforge) — the record format is self-describing (one copy-paste).

## Rulings (maintainer; audit log below carries the event entries)

- 2026-11-05 — **席位是检查点，不是环（暂定）**（"可以，暂时这么定"）：the hetero-harness seat system does NOT form a cross-harness convergence loop. Three grounds: (1) the warning-drip noise floor never zeroes — on converged artifacts each seat round keeps yielding warning-grade findings (composer rev3→rev4 persistence), so cross-harness "zero findings" is unreachable and a blocker-streak needs no loop machinery; (2) cost asymmetry — a dripping class descends to deterministic checks (the citation_lint precedent), never to more seat rounds; (3) no consumer for a cross-harness convergence certificate — the verdict honesty fields already bound what is claimable. SANCTIONED SHAPE: same-family loop to substantive convergence → dual-pin hetero confirm pass → triage-fold → de-anchored confirm round if the fold was substantive → blocker-class hetero findings RE-OPEN the same-family loop (the loop stays same-family; hetero is a checkpoint). The ONLY legitimate hetero participation in a stop condition is csr's leg form (one loop, diverse legs, shared blocker-streak). Terminology row 席位检查点 added with the「双环」collision ban. PROVISIONAL — re-open if the code-axis experiment or a consumer need surfaces a case the bounded sequence cannot serve.

## Audit log

- 2026-11-04 — first audit (the maintainer's topic check): caught E-e's execution debt (exp-2 batch lacked its entry) and E-a's never-applied form; both closed same-day; this ledger opened as the consolidation.
- 2026-11-04 — maintainer ruling ("proceed per recommendation", at publish close): the ~188 pre-existing citation-lint warnings STAND AS CENSUS — historical docs are never rewritten (the never-relabel precedent binds here too); the lint guards new and amended docs only. Rationale: the census itself is documentation; a bulk historical rewrite is churn without a reader.
- 2026-11-05 — **FIRST CONSUMER FEEDBACK DATUM through the machine-class channel**: a consumer session's seat run returned "auto 别名解析为 Composer 2.5" — the init event disclosed the RESOLVED model, where the maintainer's four auto runs echoed the alias only. Disposition (Q1–Q4): the affected claims were OUR RECORDED STATEMENTS (the alias-only disclosure note in E9/C22; the auto≈grok inference in the exp-1 records) — machine-class (record precision), not usage-class. Q2 mechanism: account-conditional disclosure (per-plan routing), a fifth pattern variant of record non-universality. Q3: instance fixes at the three claim sites (account-conditional wording; inference scoped "on the maintainer's plan"); no frame/gate warranted (single instance). Q4: landed in this repo. The runner needs NO change — its fingerprint records whatever init discloses; a resolved value arriving is better provenance, handled by design. Standing rule confirmed: NEVER build a static alias→model map (auto is per-account routing; a map would encode one account's truth as universal).
- 2026-11-05 — **stc 批次收束的审计断言未经异源复核即提交**（maintainer 提问「是否有必要使用外部 harness 介入审查」触发）。Q1 归属：收束审计（rule-5 枚举镜像、覆盖披露核对）由同一会话自审自著，无席位介入。Q2 机理：P1（自审自著——grep-镜像方法验证「vale 在处 stc 也在」，未从零重推枚举面）+ 新变体：收束者把 dogfood 发现当**边界演示展品**而非评审输入——12 条 findings 展示后零分诊（门的契约是 findings→分诊→折叠）。Q3 阶级：① dogfood 分诊补做（本批）；② 边界裁定入术语行（1.1/1.6 遇既定渲染/引文/标识符让位）；③ 补一轮 composer 单钉审收束面（本批执行）；④ design-pattern-review-value.md 四个标题句号漂移（在途非本批语义、未加说明随批提交）记录为未解释漂移实例。Q4 归宿：本仓。裁定：席位触发条款字面未击发（新能力文档非「收敛后被修改」工件），但收束的**审计断言**类剖面与席位正对口——后续批次收束若含自设审计方法，视同 doc 轴触发对象。
- 2026-11-05 — csr run 20261104-backlog-bookkeeping-c27 (the C12/C18/C27 bookkeeping delta, domain A): the cursor control pass (C22's first doc-axis fire inside a live csr run; auto=Composer 2.5) returned 3 REAL incremental carryover findings (stale csr_progress line-number anchors ×2 + C10's `:60`→`:111`), all adopted as anchor maintenance. Q1 归属: the r1 same-family doc-reviewer (scope-excluded by the orchestrator's Frame delta clause, not by its own failure) and the r1 deepseek leg (fed delta-scoped priors). Q2 机理: P2 family — attention bounded by injected context; here the bound was the orchestrator's SCOPE clause rather than prior findings per se; the prior-free cursor arm (E-b's form) was the only unbounded surface, hence the only one that audited the carryover. Q3 梯级: instance fixes now (3 anchors re-pointed; the line-number citation convention retired for the registry bullet in favor of event-name anchors); no frame/gate — single instance of the scope-boundary shape. Q4 归宿: this run's record + this ledger line; delta-scoped csr runs that add a prior-free control seat should pre-declare carryover handling at Frame (widen or defer), not discover it at triage.
- 2026-11-05 — same run, TERMINAL cursor pass (the second batch): 2 more REAL incremental findings (C24's intentional absence never stated in the backlog itself; the Sept csr-record's future-tense boilerplate stale against the Nov rows) — SECOND recorded instance of the same scope-boundary shape (both sit outside the Frame's five claims; every contract leg passed them). Q1 归属: all six contract legs across r1–r3 (claims-scoped by design). Q2 机理: P2-family scope-boundary, now a RECORDED RECURRENCE — the prior-free arm remains the only full-surface auditor in a delta-scoped run. Q3 梯级: instance fixes folded; the r1-recorded evolution (pre-declare carryover handling at Frame) stands as the frame-class line — no gate (process discipline, not mechanically enumerable). Q4 归宿: this ledger + the run's convergence record (cursor-final dispositions); the C24-note pattern (state intentional ID absences in the ledger itself) is a candidate frame line at the third instance.
