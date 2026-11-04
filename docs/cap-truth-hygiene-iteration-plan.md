# cap truth hygiene — iteration plan

- Status: blueprint-crafting input, authored from a CLOSED authority
- Authority: `docs/cap-truth-hygiene-proposal.md` (csr-converged 11 rounds, r10+r11 clean streak; record `docs/cap-truth-hygiene-proposal.convergence-record.json`; per-batch operator ratifications 2026-09-24 → 2026-09-30 recorded in the run's disposition files). This plan ONLY sequences and gates the proposal's §1.3 twelve-item completion set and §4 DoD into executable items — every design decision is closed there and MUST NOT be reopened here or downstream.
- artifact_type: iteration-plan (constraints-profile per bc `constraints.json`)

## 1. Work items (extracted from proposal §1.3 + §4)

Grouping rule: one writer per file per wave (pd aggregation safety) — the proposal's twelve items fold into nine executable units; each unit's scope names the proposal item numbers it carries.

| id | title | scope | source |
| --- | --- | --- | --- |
| C1 | converge.py — guard tightening + the three notes + the carrier | `type(cap) is int and cap >= 0` at the :253 guard (bools join the fail set; `>= 0` retained); the cap-provenance note (the §2.1 pinned string EMBEDDING `cap derived from the legacy size-tier default`) appended when the guard fails; the intake-note carrier reading `intake`/`span` from run.json inside `_reconcile_run` with the CONDITIONAL cap segment (`declared <M>` / `DERIVED`) and the span-omitted rendering; the `span not declared` note; ≈20–30 lines with comments (§4 budget) | §1.3 items 1+2, §2.1, §2.2 |
| C2 | fixtures — six new run inputs | `cap_declared.json` (explicit cap, NO size_tier, note ABSENT); `cap_boolean.json` (cap: true, tier LONG — note PRESENT, derived 7, record-cap schema-valid); `intake_present.json` (intake+span+explicit cap → intake-note `declared` segment); `intake_derived.json` (intake+span, NO cap, tier SHORT — cap-note fires AND `DERIVED` segment); `intake_no_span.json` (intake+explicit cap, span ABSENT → span-note PRESENT, cap-note ABSENT); `intake_absent.json` (explicit cap, no intake/span → intake-note ABSENT); every fixture's findings satisfy $defs/finding (prong-3). CANONICAL BODY (spec-derived, not build-derived): all six reuse `converged.json`'s shape — 2 rounds, zero findings, `conv=true`/`stale=false`, verdicts pass/pass — with ONLY the pinned tier/cap/intake/span fields varying; the CASES/COUNT_INVARIANTS values in C3/C4 are therefore read off the spec, never derived from what was built | §1.3 items 7+8, §2.1 |
| C3 | policy_check.py — three tables created + docstring + literals | CREATE `COUNT_INVARIANTS` and `COVERAGE_CONTAINS` MIRRORING verify.py's post-C4 ELEVEN-row state (the five existing fixtures' rows duplicated per policy_check.py:25-27's own docstring contract + the six new fixtures' rows per §4's matrix); CREATE `coverage_not_contains` carrying the NEW-SET rows only (the five existing fixtures are all cap-less → post-C1 they all FIRE the cap-provenance note, so no negative rows exist for them); the docstring's duplicated-table sentence typo-fixed and EXTENDED to name all FOUR tables; the "5 fixtures" literals at `:6`/`:118` → 11 | §1.3 items 3+4 + 9(policy half) + 10(literals), §4 |
| C4 | verify.py — six-fixture rows + the negative table + literal | CASES / COUNT_INVARIANTS / COVERAGE_CONTAINS gain ALL SIX fixtures' rows (per §4's matrix, incl. the four cap-note-ABSENT rows); CREATE `coverage_not_contains` beside COVERAGE_CONTAINS; the `:233` "5 fixtures" literal → 11; the landed stalemate COVERAGE_CONTAINS row becomes RATIFIED (unchanged, now true in-tree) | §1.3 item 9(verify half) + 10(literal), §4 |
| C5 | doc tier — the two-axis amendments + producer instruction | SKILL.md:54's landed sentence AMENDED (not appended) to the span-inclusive format with the conditional cap segment; the schema's `size_tier.description` AMENDED to the same two-axis form; SKILL.md's Emit step gains the PRODUCER instruction (run.json `intake`/`span` fields — the §2.2 assembler side) | §1.3 items 5+6+12, §2.2 |
| C6 | converge_fixtures/README.md — census + discipline list | both fixture tables → the count of 11 (five existing + six new); the coverage-notes discipline list (:52-58) gains the three new note forms AND names the TWO engine families its 'Every emitted record' head implies (the SKIP_FINDINGS_VALIDATION_NOTE + the evidence-gate notes); the cap= line stays the existing third bullet (NOT duplicated) | §1.3 item 10 remainder |
| C7 | disconnect_check.py — REQUIRED_FILES rows | six new rows, one per fixture, matching the :80-88 row-per-fixture convention | §1.3 item 11 |
| C8 | csr ADR #9 — the landing record | ratify-and-complete over revert (the rejected alternative recorded); the guard-tightening behavior change (the bool corner's armed-build severity, per §2.1); the three-note design + the carrier; the module-K deferred boundary restated; the four applied-uncommitted parallel-session edits RATIFIED (SKILL.md:54, schema description, ADR #7 annotation, verify.py's landed row) | rule 6, §1.3, §3 |
| C9 | End-to-end verification | the full csr battery (8 commands, SKILL.md:97-104) green; the five-eval convergence records byte-unchanged (no retro-edit); ruff green under BOTH configs (repo-root + csr per-skill); the fixture gate's red→green cycle witnessed (red documented pre-run in the proposal §1.3 + record; green at G1) | §4 |

## 2. Complexity tiers

| tier | items | basis |
| --- | --- | --- |
| M | C1, C2, C3, C4, C9 | behavior change + pinned strings under a stated line budget (C1); six fixtures with per-note pinned expectations (C2); three tables × per-fixture per-note rows (C3); four tables + the new negative table (C4); the full 8-command matrix + invariants (C9) |
| S | C5, C6, C7, C8 | two sentence amendments + one instruction (C5); one README's census + list (C6); six registry rows (C7); one record whose content the proposal enumerates (C8) |

No L/No XL: the eleven-round csr convergence removed the design uncertainty that would justify either.

## 3. Dependency edges and DAG

Edges (`item → depends_on`):

- C1 → (none)
- C2 → (none)
- C3 → C1, C2 (the tables' rows reference the fixtures AND assert C1's note strings; `cap_boolean`'s record is schema-invalid pre-C1 — the tightened guard is what makes its cap emit schema-valid)
- C4 → C1, C2 (same rationale — the mirrored tables assert the same strings)
- C5 → C1 (the amended sentence describes the carrier's note format — doc claims true only post-code; the batch lands together but waves order code first)
- C6 → C1, C2 (the README documents the notes and the fixtures)
- C7 → C2 (the rows register the fixtures)
- C8 → C1, C2, C3, C4, C5, C6, C7 (records land last, including the ratifications)
- C9 → C1, C2, C3, C4, C5, C6, C7, C8

DAG + parallel fan-out:

```
wave 1 (parallel fan-out): C1 ∥ C2
wave 2 (parallel fan-out): C3 ∥ C4 ∥ C5 ∥ C6 ∥ C7   (each a DISTINCT file — one writer per file)
wave 3:                    C8 (after all of waves 1-2)
wave 4:                    C9 (after C8)
```

Critical path: C1 → C5 → C8 → C9 (C2 fills wave 1 in parallel; C3/C4/C7 ride wave 2 off C2).

## 4. Per-iteration definition of done

- C1 done when: `stalemate.json`'s build emits the cap-provenance note (verify.py's landed COVERAGE_CONTAINS row passes — the tree's present 1-failure red turns green); a `cap: true` input derives 7 and emits the note (the tightened guard) — asserted later by `cap_boolean.json`'s rows; the intake-note + span-note render per §2.2's pinned formats; semantics UNCHANGED for absent/non-int/negative inputs (disclosure-only); the ≈20–30-line budget held; ruff green under both configs.
- C2 done when: all six fixture files exist under `converge_fixtures/`, each carrying the CANONICAL body (converged.json's shape — 2 rounds, zero findings, conv=true/stale=false) with only its pinned tier/cap/intake/span state varying, exactly per §1.3 item-7/8 (`findings_shape_check.py` prong-3 green over the enlarged directory; the schema-validity prong verified under a jsonschema-present interpreter — a graceful-skip on it is NOT a pass, rule 3); each fixture's pinned state verified by post-write grep (the phantom-fix discipline, see §8).
- C3 done when: policy_check.py defines FOUR tables (CASES + the three created); COUNT_INVARIANTS and COVERAGE_CONTAINS MIRROR verify.py's post-C4 eleven-row state (five existing rows + six new, per the :25-27 duplication contract); coverage_not_contains carries the new-set per-note rows per §4's matrix (per-NOTE, never an ambiguous "the note"); the docstring names all four, typo fixed; both literals read 11; the battery command green.
- C4 done when: verify.py's three existing tables carry the six fixtures' rows and its new `coverage_not_contains` carries §4's negative rows (cap-note absent on ALL FOUR explicit-cap fixtures; intake-note `declared` on intake_present AND intake_no_span, `DERIVED` on intake_derived, absent on intake_absent; span-note present on intake_no_span, absent on intake_present AND intake_derived); the `:233` literal reads 11; the command green.
- C5 done when: SKILL.md:54 carries the SPAN-INCLUSIVE conditional format (replacing, not appending beside, the landed span-less sentence) and the Emit step's producer instruction names the run.json `intake`/`span` fields; the schema's `size_tier.description` carries the same two-axis form (replacing the landed sentence); `csr_progress_gates.py`'s SKILL.md enumeration-sync still green (no unintended drift).
- C6 done when: both README tables count 11 with the six new names; the discipline list carries the three note forms + names BOTH engine families; the cap= line appears exactly once.
- C7 done when: `disconnect_check.py` REQUIRED_FILES carries six new rows and the command green with each fixture present (a registered-but-missing file reds — the row-per-fixture convention).
- C8 done when: csr ADR #9 exists in `skills/cross-source-review/docs/design-decisions.md` with Context/Decision/Why/Rejected per rule 6; it records the ratify-and-complete decision, the bool-corner semantics change, the module-K boundary, and ratifies the four parallel-session edits; ADR #7's :55 annotation is TRUE in-tree (the note fires — verified at C9).
- C9 done when: all eight battery commands green in one pass, RUN UNDER A JSONSCHEMA-PRESENT INTERPRETER (`import jsonschema` succeeds — this session's python3 qualifies; the cap-hygiene record build validated armed under it; a schema-prong graceful-skip is NOT a pass, rule 3); `git diff` shows the five eval convergence records (`docs/{psv,bc,csr,pd,prior-art-search}-programmability-evaluation.convergence-record.json`) UNTOUCHED; ruff green under both configs; the red→green witnessing recorded in the run record.

## 5. Phase acceptance gates

- G1 (after wave 1): verify.py GREEN (the red→green witness — the stalemate cap-provenance row, red since the parallel session landed its assertion, passes under C1); findings_shape_check green over the six new fixtures; no previously-green gate newly red (policy_check and disconnect_check iterate their own tables — the unregistered fixtures are silently unenumerated until C3/C7, the gap item 11 closes).
- G2 (after wave 2): C3+C4 harnesses green over 11 fixtures including every per-note negative row; C5's amendments grep-verified in place (belt-and-braces: spot-read `csr_progress_gates.py`'s SKILL.md enumeration-sync check — the outer ring took its behavior on file existence, not audit); C6's census + discipline list verified; C7's rows registered (disconnect_check green over the enumerated six).
- G3 (after wave 3): ADR #9 landed and its cross-references resolve (the proposal, the record, ADR #7).
- G4 (C9): the full matrix — 8-command battery + no-retro-edit invariant + ruff both configs — machine-verified in one pass.

## 6. Risks and mitigations

| risk | mitigation |
| --- | --- |
| Same-file collision between parallel agents (waves 2) | the wave partition gives each item a DISTINCT file: policy_check.py only C3, verify.py only C4, SKILL.md+schema only C5, README only C6, disconnect_check.py only C7 |
| The pinned note string drifts from the landed assertion | the note EMBEDS the asserted substring (§2.1); verify.py's landed row + cap_boolean/intake_derived rows pin the full semantics |
| A fixture's pinned state mismatches its specification (phantom fix — materialized TWICE in the csr run this plan implements) | post-write grep verification is a per-item DoD clause (§4) — a script's "applied" print is not tree evidence |
| Mid-batch green misread (a gate expected red between waves) | §5 defines each gate's expected state; the only red→green transition is G1's witness; no gate is expected red at G2+ |
| The bool-corner tightening misread as a schema-validation change | §2.1's closed adjudication: the corner's severity is an armed-build crash, not a silent-invalid emit; the fixture asserts the POST-tightening world (derived 7, note, schema-valid record) |
| A schema-prong graceful-skip counted as a pass (jsonschema-absent interpreter) | C2/C9 pin the interpreter requirement: jsonschema-present, or the run record shows NO skip on the schema-validation prongs (rule 3 — never silently green) |
| Fixture expected-values derived from what was built (self-consistent by construction) | the canonical-body pin (§1 C2): all six fixtures reuse converged.json's shape; C3/C4's CASES/COUNT_INVARIANTS values are spec-derived |
| scope creep into module K (enum / retirement / sidecar registry) | §7 carries the proposal's §3 boundary verbatim; C8 restates it |

## 7. Out of scope

Carried verbatim from proposal §3 + non-goals (do not expand downstream):

- the `size_tier` enum question (extend to [narrow, wide] / retire the field / leave archival) — module K's landing ADR
- `_resolve_cap`'s retirement or scope-limiting to provenance-marked legacy records — module K
- the sidecar registry's `tier: str` freedom (the eight-shape census) — module K
- the `cap_derived_tier_absent.json` extension fixture (the third derivation state stays DISCLOSED-unexercised; the named extension if its coverage is later wanted)
- retro-editing the five-eval convergence records (ADR #3: landed records immutable)

## 8. Cross-cutting tasks

- post-write grep verification after EVERY item's edit (the phantom-fix discipline — twice-materialized in the csr run; the disposition annotations and the record's coverage notes carry the ledger)
- ruff under BOTH configs (repo-root `pyproject.toml` set + csr's per-skill override) after every code-touching item
- battery re-runs at G1/G2/G4 only — never ad hoc between gated waves
- git hygiene: the proposal + record + the four parallel-session applied-uncommitted files ride the implementation commit; the two untracked `qwen-incoai-splash.json` fixtures stay untracked (P9 residue, deliberately out of scope here)

## 9. Facade impact assessment

User-visible capability introduced: convergence records now DISCLOSE cap provenance (declared vs derived) and intake diagnostics (class, span, span-not-declared). Facade sites:

- `converge_fixtures/README.md` — the in-repo reader surface for the fixture census + note discipline; covered by C6
- `USER_GUIDE.md` / README — describe the two-axis convergence contract at a level above record note inventory; no edit warranted (advisory per workspace rule 5: the capability is internal observability, not a new user-facing workflow)
- GitHub About — no change (content advisory: revisit only if the About ever enumerates record coverage-note forms)
