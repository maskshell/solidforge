# module R′ — iteration plan

- Status: blueprint-crafting input, authored from a CLOSED authority
- Authority: `docs/module-r-proposal.md` (csr-converged 4 rounds, streak r3+r4; record `docs/module-r-proposal.convergence-record.json`; outcome-axis BUILD, in the run's operator-intervention log). This plan ONLY sequences and gates §2 + §4 (+ §5's :54 anchor for the Emit-pointer wiring).
- artifact_type: iteration-plan (constraints-profile per bc `constraints.json`)

## 1. Work items

| id | title | scope | source |
| --- | --- | --- | --- |
| MR1 | `durable_record.py` — the committed run-end | derives the stem per B's convention (no-stem/wrong-stem refusals); invokes assemble_run FIRST when run.json is absent (a failed build refuses loudly); build-record as the library call; appends the shaped provenance notes (the operator log via the prefix-matched bullet grammar to heading-or-EOF; the cap clause discriminated by marker-or-exceeding; the leg counts, absent-sidecar skip-disclosed; the UNCONDITIONAL transcription note); re-validates with the jsonschema-absent degrade disclosed (a PRESENT-but-stale run.json is used-as-is and coverage-disclosed — single-session dirs never hit it; the multi-session case stated); the failed-build refusal; the OVERWRITE GUARD (a differing existing target refuses; identical content proceeds idempotently); writes `docs/<stem>.convergence-record.json` | §2.1 |
| MR2 | SKILL.md's Emit pointer + the disconnect registration | :54's clause naming the committed run-end (the hand-typed route retired; the era-marker reject locus RETAINED, grep-verified); disconnect_check's row for durable_record.py (MR2's own-artifact registration — the gates battery row rides MR3, the creator, sequenced FIRST) | §2.1 (+ §5's :54 anchor) |
| MR3 | `durable_record_gates.py` — the family block + the battery registration | the happy path over THIS session's own run dir (stem-derived name, notes present, schema-valid); the no-stem + wrong-stem refusals; the absent-sidecar skip-disclosure; the jsonschema-absent degrade fixture; the failed-build refusal family; the OVERWRITE-GUARD family (a differing target refuses; identical content proceeds); the prefix-match grammar (a suffixed Run-log heading extracts its bullets; a bare heading never expected); the bullet-extraction boundary (heading-or-EOF); the gates file's battery-list registration (the creator registers — the battery's file home is csr's SKILL.md) | §4 |
| MR4 | csr ADR #16 + end-to-end | ADR #16 per §2.2's payload (the number basis with the heading-scan verification); the battery green; ruff the repo-root set | §2.2, §4 |

## 2. Complexity tiers

| tier | items | basis |
| --- | --- | --- |
| M | MR1, MR3 | the grammar + the note shapes + the refusals; the family matrix |
| S | MR2, MR4 | one clause + registrations; one ADR + end-to-end |

## 3. Dependency edges and DAG

- MR1 → (none)
- MR3 → MR1 (the gates; registers its own battery row — the creator)
- MR2 → MR1, MR3 (the :54 clause + MR1's disconnect row; AFTER the creator)
- MR4 → MR1, MR2, MR3

```
wave 1:  MR1
wave 2:  MR3 → MR2     (both touch SKILL.md's disjoint regions (:54's clause vs the battery row) — serialized, creator first; the r1-blocker's inverted edge corrected)
wave 3:  MR4
```

## 4. Per-iteration definition of done

- MR1 done when: the own-run emission produces the stem-named, schema-valid-or-skip-disclosed record with every note class whose discriminator the own run exercises (the rest via MR3's crafted fixtures); each refusal demonstrable.
- MR2 done when: the :54 clause grep-verified (the committed run-end named; the era-marker reject locus retained); MR2's own disconnect row resolves.
- MR3 done when: every family green (the own-run fixture read-only; the unexercised discriminators via crafted fixtures); the battery row resolves (the file exists, MR3 created it).
- MR4 done when: ADR #16 landed with the number basis; the battery green; the delta ruff-clean under the repo-root set.

## 5. Phase acceptance gates

- G1 (after wave 1): the own-run emission + refusals demonstrable.
- G2 (after wave 2): the SKILL grep + families green.
- G3 (MR4): the full battery in one pass.

## 6. Risks and mitigations

| risk | mitigation |
| --- | --- |
| The Run-log grammar drifting on heading variants | the prefix-match family pins the attested suffixed form; a bare-heading never-expected assert |
| Emitting from a stale run.json | assemble_run invoked first when absent; a failed build refuses loudly |
| Overwriting an existing record silently | the overwrite guard is MR1-scope'd (a DIFFERING existing target refuses — the identical-content re-run proceeds idempotently) with an MR3 family |

## 7. Out of scope (carried from proposal §3)

- The record schema; build-record's behavior; auto-commit policy; the landed modules.

## 8. Cross-cutting tasks

- RED LINE #1: post-write grep verification after every edit
- RED LINE #2: one outer code-review per wave
- ruff under the governing config per code item; the delta clean under the repo-root set at MR4

## 9. Facade impact assessment

User-visible capability introduced: none (the record's name and shape unchanged; the emission becomes deterministic). Facade sites: README/USER_GUIDE — no edit warranted (stated); install.md — no enumeration beyond the battery list (MR3 — the creator; the battery row's file home is csr's SKILL.md, the single enumerable battery list, stated once here); GitHub About — no change.
