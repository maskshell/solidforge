# Open-ADR disposition record — 2026-12-27

FP6 (ODP 深研自决) triage of proposed-but-unresolved ADRs and proposal docs across the five ADR logs and `docs/`. Advisory process record; the ADRs and commits it cites are the authority. Auto-follow was OFF (no posture declared) — every open decision was escalated and the maintainer adopted the recommendations.

## Disposition summary

### Closed by annotation (status/header said proposal/pending, later evidence shows landed)

- 19 files annotated in commit `dd9975e` (closure evidence only, annotate-not-rewrite).
- 6 files annotated/updated in commits `91d3e4b` and `6dda698` (ODP-3 + the two adjudications).

### Decisions landed

- **ODP-3 (prompt-content-spec) — partially resolved** (`91d3e4b`): the `code-reviewer` seat gained the §5 L3 core three + adjudication two clauses at the D4 touch-trigger; §6 snapshot counts synced (two-marker union 8-of-23, zero-marker gap 0); spec-version 3. No `disallowedTools` frontmatter — mechanical enforcement stays deferred (subagent-review-plan §B). Remaining wording variants stay grandfathered per D4.
- **PD ADR #89 / CSR ADR #32 / PD ADR #83 / divergence row** (`6dda698`): pd's CODE-shaped adversarial prompt does NOT take a claims block — the asymmetry stays csr-only.
- **CSR ADR #35 / CSR ADR #11** (`6dda698`): the run.json JSON-schema trigger is narrowed to a second PRODUCER; the committed csr readers do not fire it. No schema lands.
- **workspace rule 13 retired into a pointer (PD ADR #84 candidate)** — LANDED 2026-12-27: CLAUDE.md rule 13 now points to the FP4 flow-pattern entry + the psv SKILL.md gate-mode paragraph; reach conditions, skip conditions and gate-mode conduct moved to the psv SKILL.md gate-mode paragraph (the loaded authority); the csr SKILL.md pointer was made self-contained.

### Remaining open items — not adopted (disposition: keep open / deferred)

- **gate-dispatcher-proposal** (`docs/gate-dispatcher-proposal.md`) — OPEN; not adopted. Keep open, no implementation investment: the self-gate inventory is covered by the existing lint/disconnect gates; revisit at the next batch edit of the self-check list.
- **prompt-content-spec ODP-2** — deferred; blocked on a wrapper change touching assembly. [RESOLVED 2026-12-28 — PD ADR #92 + CSR ADR #36: both blockers met (ODP-1 2026-09-14; assembly-touching wrapper change ef97edf 2026-12-04); both wrappers sit in AC-7 arm (a); the gate landed as mutation probes in both owning self-tests (hetero_doc_guards.py check 16; hetero_review_wiring.py check_adversarial_prompt_assert); prompt-content-spec v4.]
- **FP6 never-auto deterministic wrapper check (PD ADR #84)** — deferred; wait for FP6's first dogfood run. [RESOLVED 2026-12-28 — see Addendum: the FP6 dogfood anchor landed; the check is adjudicated NOT built, PD ADR #90.]
- **Other OPEN small gaps** — PD #15(c) sacred-path deny hook, #41(g) per-fingerprint gate-fail, #74(b) NO_PROXY auto-append, #69 dogfood verdict not ledgered; BC #7 deferrals, #17 tiers 2–3; context-governance calibration fact-block and the psv/prior-art/bc site audit; CSR #13 within-round duplicate residual, #14 spawn-selection, #21 residuals, #10 narration residuals, #11 (adjudicated — closed by #35), #32 pd-side (adjudicated — closed by PD #89). All remain recorded in their logs.
- **DEFERRED-TRIGGER items** (PD #39, #40(h), #50(e), #56(c); CSR #14, #22(c)/#31 span-plan v2, #34 orchestrator; BC #22 tier 2; ledger E-d; psv ADR #8 q·C; flow-patterns FP6 anchor) — triggers verified not fired. [2026-12-28: "flow-patterns FP6 anchor" closed — anchor landed; see Addendum.]

## Scope

This record performs no code change. It records the 2026-12-27 triage outcome so future sessions do not re-derive it; the per-item evidence lives in the annotations and ADR entries.

## Addendum — 2026-12-28: FP6 dogfood anchor landed

- This record (the 2026-12-27 FP6 triage of the open-ADR backlog) is the **run-level anchor** for FP6 in the flow-pattern catalog: the catalog FP6 entry's status line now cites this record; the "PROPOSED, unverified — no run-level anchor" limit is closed. Second instance: `docs/branch-disposition-record.md` (2026-12-26).
- Disclosed limit: the run's posture was absent, so auto-follow was OFF and every decision packet was escalated — the anchor validates the triage → evidence-pass → escalate path; the auto-follow node is unexercised.
- The never-auto deterministic wrapper check (PD ADR #84 open candidate) is adjudicated NOT built (PD ADR #90): no auto-follow runtime exists (nothing reads the posture key) and a decision packet carries no machine-readable class tag to bind a refusal to; trigger to revisit = the first opted-in auto-follow use, or a machine-readable decision-packet class tag.
- 2026-12-28: FP1/FP2 run-level exemplars mined from existing runs (catalog FP1/FP2 entries + PD ADR #91): FP1 = the project-root-profile run (research node ABSENT — disclosed); FP2 = the csr-exec-observability run (no committed pd run-record — disclosed). Stale catalog line anchors corrected (USER_GUIDE :73/:93 → :89/:109; terminology footer :111 → :126).
- 2026-12-28: L6/AC-7/ODP-2 reconciled — prompt-content-spec v4; pd wrapper prompt-tail landed arm (a) (PD ADR #92); ODP-2 gate in both self-tests (CSR ADR #36); CLAUDE.md skill enumeration gains prior-art-search.
