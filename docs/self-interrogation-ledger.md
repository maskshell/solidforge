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

## Audit log

- 2026-11-04 — first audit (the maintainer's topic check): caught E-e's execution debt (exp-2 batch lacked its entry) and E-a's never-applied form; both closed same-day; this ledger opened as the consolidation.
- 2026-11-04 — maintainer ruling ("proceed per recommendation", at publish close): the ~188 pre-existing citation-lint warnings STAND AS CENSUS — historical docs are never rewritten (the never-relabel precedent binds here too); the lint guards new and amended docs only. Rationale: the census itself is documentation; a bulk historical rewrite is churn without a reader.
- 2026-11-05 — **FIRST CONSUMER FEEDBACK DATUM through the machine-class channel**: a consumer session's seat run returned "auto 别名解析为 Composer 2.5" — the init event disclosed the RESOLVED model, where the maintainer's four auto runs echoed the alias only. Disposition (Q1–Q4): the affected claims were OUR RECORDED STATEMENTS (the alias-only disclosure note in E9/C22; the auto≈grok inference in the exp-1 records) — machine-class (record precision), not usage-class. Q2 mechanism: account-conditional disclosure (per-plan routing), a fifth pattern variant of record non-universality. Q3: instance fixes at the three claim sites (account-conditional wording; inference scoped "on the maintainer's plan"); no frame/gate warranted (single instance). Q4: landed in this repo. The runner needs NO change — its fingerprint records whatever init discloses; a resolved value arriving is better provenance, handled by design. Standing rule confirmed: NEVER build a static alias→model map (auto is per-account routing; a map would encode one account's truth as universal).
