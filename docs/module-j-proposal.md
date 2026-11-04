# module J — the spawn-prompt builders + assert-on-prompt-text (two PINNED contracts)

- Status: CSR-CONVERGED (5 rounds, 2026-10-08; streak r4+r5; record at `docs/module-j-proposal.convergence-record.json`; rightness stays human_confirm_required). Outcome-axis ruling: operator 2026-10-08 — BUILD (the standing "按此流程推进直至全部完成" instruction; recorded in the run's operator-intervention log). IMPLEMENTED 2026-10-08 (bc plan `docs/module-j-iteration-plan.md`, 5/5 items converged over 3 waves; csr ADR #14 records the landing incl. the phrasal-marker withdrawal and the wrapper's arm-(a) discharge).
- Date: 2026-10-08
- Origin: csr-eval §3.4 (J registered: "rule-15 duty on two PINNED contracts; lands ODP-2's named future gate").
- Scope guard: the TWO spawn prompts' deterministic BUILDING + the assert obligation ONLY, plus ONE registered rider: the csr different-family wrapper's own two debt items (§2.3 — the eval §3.4 registers them as riding this landing; touching the wrapper expires its arm-(c) grandfathering). NOT here: the spawn-SELECTION/roll-up (§4-deferred at eval :77, its own trigger), legs-as-local-code (rejected in the eval), frame.md's status, the calibration fact-block (§4 :83's sanctioned-but-separate direction), the pd/pas siblings' own prompt builders.

## 1. Problems (three, verified 2026-10-08)

### 1.1 The same-family spawn prompt is hand-assembled per round against a PINNED contract

SKILL.md:46 pins the contract: the prompt contains ONLY (a) the artifact path + (b) the authority reference (or the self-contained clause) + (c) the core-claims enumeration + (d) the findings' kind vocabulary (the doc-findings enum, verbatim — the C-content edit; the contract's deterministic building is module J's, untouched) — NEVER prior findings, dispositions, or reconcile rationale (this leg is the override channel). Today the orchestrator assembles it by hand every round: a leaking prompt (a pasted finding, a reconcile aside) contaminates the independence the channel exists for, and NOTHING checks the four presences or the three absences. This is spec L6's assert-or-coverage-note duty (discharged here via arm (a)) and lands a gate of the ODP-2 CLASS (spec :212's "a future gate could grep for it", recorded as ODP-2; the eval §3.4 reframes it as this module's deliverable).

### 1.2 The web-claim-verifier spawn prompt is pinned and hand-assembled the same way

SKILL.md:47 pins the element set: the finding's claim text + its defect_id (passed as the verifier's caller-supplied claim_id; the prompt states `claim` mode explicitly) + the cited URL or named source (+ optional version/scope context) — FOUR data elements plus the mode statement as a carried instruction. The context-governance table records it as "the in-repo exemplar" spawn contract. Hand-assembled per spawn, no assert.

### 1.3 The different-family wrapper's own debt rides the same landing

`adversarial_prompt()` carries two OF THE THREE recorded open items (docs/context-governance-adr.md): the bare "rule 3/4" citation (rules cited by number, not written out — violates L6's assume-a-different-family-consumer bullet) and the undeclared ambient CLAUDE.md channel (`claude -p` auto-loads the cwd project's CLAUDE.md — assumed harness behavior). The third recorded item — the calibration fact-block — is the SANCTIONED fix direction for what the eval §4 (:83) rejects (feeding DISPOSITIONS to legs; the fact-block at the producing site is the recorded direction, never a feed) and stays out of J's rider: it is scheduled separately at the producing site, not part of this landing (a stated exclusion with its basis). Any wrapper change EXPIRES its AC-7 arm-(c) grandfathering; landing J's builders touches the prompt-assembly surface, so the two items must land with it — arm (a) assert or arm (b) coverage note.

## 2. Design

### 2.1 The committed builder: `infra/scripts/spawn_prompts.py`

Two pure functions over persisted state:

- `same_family_prompt(core_claims, artifact_path, authority_ref_or_clause, exclusion_corpus)` — the signature carries the VARIABLE inputs only; the fourth pinned item (the findings' kind vocabulary) is a module CONSTANT emitted verbatim, not a parameter. The REQUIRED exclusion corpus (the run's accumulated findings/dispositions text — required so §2.2's absence asserts cannot silently degrade when a caller omits it; at round 1 no prior artifacts exist and the corpus is legitimately EMPTY — the absence asserts are then vacuously true by construction, disclosed in §5) feeds the absence asserts. THE COMPARISON DIRECTION pinned: the corpus supplies the NEEDLES, the built prompt is the HAYSTACK — the assert fires on any corpus string occurring in the prompt (a prompt-side leak). THE CLAIMS SOURCE, prerequisite stated: a built run.json does not exist before round 1 (assemble_run.py:499-500 refuses empty-rounds builds), so the builder takes `core_claims` as an ARGUMENT whose value comes from the run.json record WHEN ONE EXISTS and otherwise from C's OWN `parse_frame` (assemble_run.py:117 — the same CLAIMS-grammar code path the builder itself uses; ONE parser, two entry points, no new grammar). STATED DECISION, against the in-census practice: four of the five eval runs' own assemble_run.py read `frame.md` directly — at the eval's census time frame.md was referenced nowhere in the SKILL, but module C has since made it the ASSEMBLE_RUN builder's input contract (SKILL.md:43, ADR #11) — so the choice is no longer contract-vs-convention but WHICH entry point supplies the claims: the record when built (the engine-consumed persisted shape), C's parser directly before that (the eval registers this decision-class as "stated here as such").
- `web_verifier_prompt(finding)` — the four data elements from the finding dict (claim text, defect_id, the URL/named source, the optional context slot) plus the `claim`-mode statement as a carried instruction. THE FIELD MAPPING pinned (the finding object carries exactly six fields — defect_id/evidence/kind/location/severity/suggestion, doc-findings.schema.json — NO `claim` field exists): claim text ← the finding's `evidence` string; defect_id ← `defect_id`; the URL/named source ← the URL/source extracted from the evidence string, or caller-supplied via the context slot when the evidence names it without quoting it.

### 2.2 Assert-on-prompt-text (L6 arm (a)) — the builder self-asserts its output

On every build: the four presences asserted (the artifact-path string; the authority ref or the self-contained clause; EVERY core claim, verbatim; the six-kind enum, verbatim) and the three absences asserted, each with its named detector (no prior-findings text — the exclusion corpus as NEEDLES, the prompt as haystack; no dispositions text — the run's dispositions entries' `note` strings as needles (the disposition entry carries exactly defect_id/action/note — no evidence field exists), same direction; no reconcile-rationale markers — a PINNED MARKER VOCABULARY of UNAMBIGUOUS SHAPES as needles — the JSON shapes `"dispositions"`, `"action": "fixed"`, `"action": "rejected"`, and the phrases `reconcile rationale` and `new_blockers` — none of which belongs in a spawn prompt, none a bare word that legitimate prompt text could contain). A violation raises (rule 3, loud). The web prompt: the four data elements asserted present plus the `claim`-mode statement (a carried instruction, asserted as prompt text). The asserts are the builders' own contract tests AND a gate family block (`infra/test/spawn_prompt_gates.py`), landing ODP-2's named gate as grep-able, deterministic.

### 2.3 The wrapper debt lands arm (a) on the same change

`adversarial_prompt()`: the bare "rule 3/4" citation inlined (the rules written out in full — assume-a-different-family-consumer); the ambient channel DECLARED (a header line in the assembled prompt stating that the subprocess's harness auto-loads the cwd CLAUDE.md — declared, not relied on silently); an assert on the assembled prompt text covering the two debt items' text (the inlined rules present, the declaration line present) AND the other pinned blocks the authority's own row records (minimally: the prior-findings-as-hunt-targets framing sentence — asserted present IFF the prior-findings input is non-empty, absent-directed otherwise; the kinds enum; the per-round round token; arm (a) discharged over the wrapper's whole assembled surface, not just the debt items). No behavioral change to the wrapper's protocol. THE DIVERGENCE-LOG STEP rides the change: the inlined-rules + declaration-line divergence from pd's `hetero_review.py` is logged in `infra/scripts/hetero_doc_review.divergence.md` (a new logged-divergence row — the wrapper pair's standing contract, rule 7's lockstep discipline).

### 2.4 SKILL.md:46/:47 amended in place, the hand-assembly route retired

:46 gains the builder pointer after the ONLY-clause ("the prompt is BUILT by `infra/scripts/spawn_prompts.py` — the contract's deterministic building; the hand-assembly route is retired"); :47 the same for its spawn. The pinned contracts themselves stay verbatim (they are the assert targets, not the change).

### 2.5 The ADR

csr ADR #14 (module J) — the number basis stated: csr's own design-decisions.md carries exactly thirteen ADR headings running #1→#13 with no gaps, so #14 is its next free number (the ADR-#69 citations in SKILL.md:46 are pd's number space, cross-log references): Context (the eval's §3.4 + the two PINNED contracts + ODP-2) / Decision (the two builders + the self-asserts + the wrapper's arm-(a) landing + the two SKILL.md pointers) / Why (prose discipline becomes gate-enforceable construction; the override channel's independence gets a mechanical guard) / Rejected (writing a NEW frame parser (C's parse_frame :117 is the one parser — the record when built, C's parser before); arm (b) coverage notes where arm (a) asserts are codable; touching the spawn-selection arithmetic (deferred with its trigger); riding the calibration fact-block (the sanctioned-but-separate direction, §4 :83)).

## 3. Explicitly out of scope (do not re-derive)

- The web-claim-verifier SPAWN SELECTION and roll-up (§4-deferred; trigger: a recorded run shows the ≤2-per-moment cap binding).
- Legs as local code (the eval's rejected route — the legs' value is fresh-context semantic review).
- frame.md's status change (post-#11 it IS the assemble_run builder's input contract, SKILL.md:43 — J changes no status; its spawn builder reads the record when built and C's parser before, the choice stated in §2.1).
- The pd/pas siblings' own prompt builders (their surfaces, their ADRs).
- The calibration fact-block (the sanctioned-but-separate fix direction, §4 :83 — not part of J's registered rider; a stated exclusion with its basis).

## 4. Definition of done

- The builders: every assert family green (four presences; three absences EACH with its own poisoning case — a prior finding's text, a dispositions note string, a marker-vocabulary string, each leaked into a test prompt, each refusing loudly; the four web data elements + the mode statement); the corpus-emptiness discipline asserted AT THE GATE (the gate's fixture passes a run-dir shape with prior-round artifacts and demands a non-empty corpus — the builder itself takes only the corpus, the run dir is the gate's input).
- The wrapper: the inlined rules + the declared channel + the assert, in one change (arm (c) expires, arm (a) lands); the divergence-log row landed in `hetero_doc_review.divergence.md`.
- csr ADR #14 landed per §2.5's payload (the number basis stated in the entry itself).
- SKILL.md's two pointers grep-verified; the gates file registered (disconnect_check + the battery list); the battery green; ruff under the governing config with the delta clean under the repo-root set.

## 5. Coverage notes

- Every anchor is a local file:line read this session; the run's snapshot vendors EIGHT regions (SKILL.md:46-47 + :43; the spec's AC-7 line; the governance wrapper row + its :14 debt passage; the eval §3.4 + its §4 deferral line; design-decisions.md:81's ADR #11 heading). The Status line's outcome-axis premise is locatable in the run's operator-intervention log (`workspace/cross-source-review/runs/20261008-module-j/frame.md`, Run log section). Round 1's absence asserts are vacuously true by construction (no prior artifacts exist — the corpus is legitimately empty; the non-emptiness demand binds from round 2 onward). The in-census frame.md practice (four-of-five builders read it) is the eval's own census reading — a VOLATILE-CLASS figure (machine-local gitignored run dirs, re-derivable on this machine at an instant), not a file:line anchor; the decision against it is registered here with its post-#11 restatement, not re-derived.
