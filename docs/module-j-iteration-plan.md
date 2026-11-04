# module J — iteration plan

- Status: blueprint-crafting input, authored from a CLOSED authority
- Authority: `docs/module-j-proposal.md` (csr-converged 5 rounds, streak r4+r5; record `docs/module-j-proposal.convergence-record.json`; outcome-axis ruling: operator 2026-10-08 — BUILD, in the run's operator-intervention log). This plan ONLY sequences and gates the proposal's §2 design + §4 DoD — every design decision is closed there.
- artifact_type: iteration-plan (constraints-profile per bc `constraints.json`)

## 1. Work items (extracted from proposal §2 + §4)

| id | title | scope | source |
| --- | --- | --- | --- |
| MJ1 | `spawn_prompts.py` — the two builders + self-asserts | `same_family_prompt(core_claims, artifact_path, authority_ref_or_clause, exclusion_corpus)` — variable inputs only, the kind vocabulary a module CONSTANT emitted verbatim; the claims source: the built record when one exists, else C's OWN `parse_frame` (assemble_run.py:117 — one parser, two entry points); the REQUIRED corpus with round-1 vacuous truth. `web_verifier_prompt(finding)` — the four data elements + the claim-mode statement, the field mapping pinned (claim text ← `evidence`; six finding fields, no `claim` field). The self-asserts: four presences; three absences with named detectors (corpus needles / dispositions `note` strings / the pinned UNAMBIGUOUS-SHAPES marker vocabulary); the web set | §2.1, §2.2 |
| MJ2 | the wrapper's arm-(a) landing + the divergence log | `adversarial_prompt()`: the bare "rule 3/4" citation inlined (rules written out in full); the ambient channel DECLARED (a header line); the whole-surface assert (the inlined rules, the declaration line, the hunt-targets framing IFF prior-findings non-empty, the kinds enum, the round token); NO behavioral change to the protocol; the divergence-log row in `infra/scripts/hetero_doc_review.divergence.md` | §2.3 |
| MJ3 | SKILL.md's two pointers | :46 gains the builder pointer after the ONLY-clause (the hand-assembly route retired); :47 the same — the registration of the gates file RIDES MJ4 (creator registers; no MJ4→MJ3 edge needed) | §2.4 |
| MJ4 | `spawn_prompt_gates.py` — the family block + the registrations | the presence families (four + web set); THREE poisoning cases (a prior finding's text, a dispositions note string, a marker-vocabulary shape — each leaked into a test prompt, each refusing loudly); the corpus-emptiness discipline AT THE GATE (a run-dir fixture with prior-round artifacts demands a non-empty corpus); the parse_frame entry pinned against a KNOWN-GOOD CLAIMS FIXTURE (a literal, not parse_frame's own output — calling the function makes that comparison tautological); the wrapper's OWN contract tests stay in MJ2 (the proposal scopes the gates file to the builders); disconnect_check REQUIRED_FILES row + the battery list grow the gates file (the creator registers) | §4 |
| MJ5 | csr ADR #14 + end-to-end | ADR #14 per §2.5's payload (the number basis stated in the entry); the battery green; ruff under the governing config with the delta clean under the repo-root set | §2.5, §4 |

## 2. Complexity tiers

| tier | items | basis |
| --- | --- | --- |
| M | MJ1, MJ2, MJ4 | two builders + the assert grammar; the wrapper's whole-surface assert + divergence row; the poisoning matrix + the registrations (creator registers) |
| S | MJ3, MJ5 | two pointers; one ADR + the end-to-end |

## 3. Dependency edges and DAG

- MJ1 → (none)
- MJ2 → (none)
- MJ3 → MJ1 (prescribes the finished builders)
- MJ4 → MJ1 (tests the builders; the wrapper's own contract tests live in MJ2)
- MJ5 → MJ1, MJ2, MJ3, MJ4

```
wave 1:  MJ1 ∥ MJ2        (distinct files: the new script vs the wrapper + divergence log)
wave 2:  MJ3 ∥ MJ4        (distinct files: SKILL.md vs the new gates file)
wave 3:  MJ5
```

Critical path: MJ1 → MJ4 → MJ5 (MJ2 fills wave 1, MJ3 fills wave 2).

## 4. Per-iteration definition of done

- MJ1 done when: the four presences + three absences (named detectors) assert green over clean inputs; each poisoning case refuses loudly; the web set asserts; BOTH claims-source branches demonstrated (a frame fixture with no record -> the parse_frame branch; a built run.json fixture -> the record branch, claims taken from the record).
- MJ2 done when: the wrapper's assembled prompt carries the inlined rules + the declaration line + all pinned blocks; the assert green over both framing branches (prior-present / prior-absent); the divergence row landed; the wrapper's protocol behavior unchanged (the existing wrapper tests green).
- MJ3 done when: both pointers grep-verified.
- MJ4 done when: every enumerated family green; the emptiness discipline's run-dir fixture passes; the registrations resolve (disconnect green — the file exists, MJ4 created it).
- MJ5 done when: ADR #14 landed with the number basis; the battery green; the delta ruff-clean under the repo-root set (the authority's criterion).

## 5. Phase acceptance gates

- G1 (after wave 1): both prompt surfaces build + self-assert clean over clean inputs; the poisoning cases refuse.
- G2 (after wave 2): the SKILL greps + the family block green.
- G3 (MJ5): the full battery in one pass.

## 6. Risks and mitigations

| risk | mitigation |
| --- | --- |
| Transcription drift over the pinned contracts (the run's dominant class) | every item carries its proposal anchor; post-write grep per edit (red line #1) |
| The wrapper assert breaking the wrapper's own tests (the protocol surface is sensitive) | the existing wrapper test suite re-run as MJ2's first gate; NO behavioral change is the scope guard |
| The marker vocabulary false-positiveing on legitimate prompt text | the shapes are JSON-shaped/phrasal, never bare words; the poisoning cases pin the true-positive side and a clean prompt pins the false-negative side |
| The parse_frame entry drifting from C's grammar | MJ1 calls the function, never re-implements (the never-re-implement rule IS the guard); the gates fixture pins the entry against a known-good claims literal |

## 7. Out of scope (carried from proposal §3 — do not expand downstream)

- Spawn-selection/roll-up (deferred at eval :77, its own trigger).
- Legs as local code (rejected in the eval).
- frame.md's status.
- The calibration fact-block (§4 :83's sanctioned-but-separate direction).
- The pd/pas siblings' own prompt builders.

## 8. Cross-cutting tasks

- RED LINE #1: post-write grep verification after every edit
- RED LINE #2: one outer code-review per wave
- ruff under the governing config per code item; delta clean under the repo-root set at MJ5
- battery re-runs at G2/G3 only

## 9. Facade impact assessment

User-visible capability introduced: none (the spawn prompts' CONTENT is unchanged for a reader; the building becomes deterministic and asserted — orchestrator-facing). Facade sites: README/USER_GUIDE — no edit warranted (stated, never silent); install.md — no new tool enumeration beyond the battery list (MJ4 — the creator registers); GitHub About — no change.
