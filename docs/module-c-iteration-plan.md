# module C — iteration plan

- Status: blueprint-crafting input, authored from a CLOSED authority
- Authority: `docs/module-c-proposal.md` (csr-converged 26 rounds, r25+r26 streak; record `docs/module-c-proposal.convergence-record.json`; outcome-axis ruling: operator 2026-10-06 — BUILD, minimal-surface form). This plan ONLY sequences and gates the proposal's §2 design + §4 DoD into executable items — every design decision is closed there and MUST NOT be reopened here or downstream.
- artifact_type: iteration-plan (constraints-profile per bc `constraints.json`)

## 1. Work items (extracted from proposal §2 + §4)

Grouping rules: one writer per file per wave; the TEST MATRIX is first-class — its ~30 families split across TWO dedicated test files (two parallel-safe items), each family enumerated as its own DoD line. The proposal's components fold into eight items.

| id | title | scope | source |
| --- | --- | --- | --- |
| MC1 | assemble_run.py — the builder core | frame.md input (FOUR grammars: PATH incl. absent-Authority→empty-string + the fixpoint tolerance set; CAP literal-prefix; SPAN; CLAIMS with `lstrip("- ")` tag-retained extraction + either-heading-absent refuse); the ONE scan predicate (4 routes in order: sidecar-suffix→ignore; dispositions-name→merger; leg-token→route-or-loud regardless of prefix; no-token→ignore; unparseable→loud); the dispositions rules (merge design-only / lift array-key list / the refuse forms: non-list map, per-finding fields, no-source, orphan, entry-key-less, action-enum, within-round duplicates / resolve-then-dedupe / union-with-absence conflict / the merger contract mirroring the envelope); era validation (post-#6-without-cap, class/section/frame-absent, out-of-enum, four named non-conforming layouts, legacy emits size_tier+cap omits intake/span, Classification-authoritative with compound + absent-sidecar skips); the engine's own output keyset (every per-round key explicit incl. hetero_degraded_subtype; rounds integer-key ordered; whole-round-gap refuse; NO run-level coverage channel); the id namespace (same-family verbatim; het- prefixed paired; both cross-round collisions loud); CLI --out/--cap (honored on any build) | §2.1 |
| MC2 | assemble_run.py — the `--validate-only` packet mode | the per-round packet check: every findings file validated against doc-findings `$defs/finding` — pointer at `_validate_findings` (import or subprocess dry-run; the FUNCTION is the target) or rule-7 duplicate, one locus; the kind-enum half DUPLICATE-pinned (hand-rolled membership test, stdlib-armed, never graceful-skips); a bad packet fails the round loudly naming the finding and the enum; THE NEGATIVE FIXTURE — `--validate-only` over the staged module-K copy (read-only; the real dir untouched) runs RED naming the six out-of-enum kinds | §2.2, §4 |
| MC3 | assemble_run_gates.py — the frame/classifier/envelope test file | the FIRST half of the test matrix, as enumerated check functions: PATH grammar (prefix match; the fixpoint tolerance over the attested `).' ` shapes; absent-Authority accepted→empty string; malformed/absent-Artifact refuses); CAP grammar (literal prefix; the 6/6/7 prose-tail conformers; the four refusing layouts incl. project-root-profile's bold-wrapped shape); SPAN parse (`across` integer, `~` tolerated); CLAIMS grammar (bullet extraction tag-retained; zero-bullets refuse; either-heading-absent refuse; prefix heading matching — the suffixed-Intake/unsuffixed-Core-claims split); the scan predicate's 4 routes (sidecar-suffix ignored incl. r<k>-hetero-full.json despite the hetero token; pair-named routed; leg-token accepted spellings pass — six same-family + four hetero; loud-unknown outside-the-six, unlisted hetero, s<k> seam, and node-bin's unprefixed escape; no-token ignored incl. round<k>-prior.json and *-full.json); the merger contract (bare array accepted; dispositions-bearing wrapper accepted; findings-shaped and garbage under a pair name refuse); the envelope extraction (any dict with a findings key — module-K same-side and hetero AT-LEAST shapes, knight-creds' shape — or a bare array); the hetero_degraded/_subtype MAPPING family (true from the field; false when omitted; subtype first-non-null with a null-subtype entry); ABSOLUTE-PATH enforcement (the emitted run.json's artifact/authority_ref are absolute; the absent-Authority case emits the empty string); unparseable-packet refuse | §2.1, §4 |
| MC4 | assemble_run_dispositions_gates.py — the dispositions/era/attestation/fixture test file | the SECOND half of the matrix: merge (one file merges; findings-absent side written-empty; the psv FILE-SHAPE witness with a synthesized covered.json); lift (synthesized array-key {defect_id, action, note} list lifts); the refuse forms (non-list string-map — thinking-modes the live witness; per-finding fields — granularity r1/r4; no-source; orphan — granularity-r1-shaped synthesized; entry-key-less list; action-enum/note-violation — thinking-modes' coverage-note entries; within-round duplicate-defect_id); conflict (union comparison; absence-as-difference; agreeing-either); resolve-then-dedupe precedence; era validation (post-#6-without-cap; legacy passes emitting size_tier+cap omitting intake/span; section-without-class; section-absent; frame-absent; out-of-enum class; zero-round-files; sidecar-tier disagreement; compound skip; absent sidecar builds with disclosed skip); covered.json (identity-pinned entries; absent-at-terminal refuses; mid-round tolerates with the stated note; the writer's terminal-predicate trigger); the id namespace (same-family ids VERBATIM; het- prefixing paired with dispositions; both cross-round collisions loud — all four sub-cases); the round-gap refuse ([1,2,4] names the gap); --out byte-identical; --cap honored on any build; the module-K LIVE fixture (staged scratch copy + synthesized covered.json + --cap 12; the dir read-only; the het- id set regenerated) | §2.1, §4 |
| MC5 | SKILL.md — the six edits across four locations | :46 the ONLY-clause's fourth item (the kind enum verbatim, six values; the C-content vs J-building boundary stated); :41 the assembly sentence's post-edit state (the builder pointer replaces the hand-assembled route — both never documented at once); :43 the step-1 input-contract line (paths, class, cap, span, the `- C` bullets — every grammared input named); :54 the Emit pointer + the covered.json writer (terminal-predicate trigger) + the OMIT-size_tier scoping to intake-DECLARED records | §2.3, §2.4 |
| MC6 | disconnect_check.py + the SKILL.md battery list — the registrations | REQUIRED_FILES rows for the three new files (assemble_run.py + both test files), row-per-file convention; AND the SKILL.md Self-Checks battery list re-enumerated (8 → 10 commands — the new gate files join the skill's documented DoD; csr_progress_gates' enumeration sync expects it; NOT one of the six closed MC5 edits) | rule 5 / the module-K precedent |
| MC7 | csr ADR #11 — the landing record | per the proposal's §2.5 payload: Context (the census + the module-K live instances + K's named residual); Decision (builder + packet check + namespace rule + era validation + cap-source rule + upstream pin + the Emit pointer + the step-1 line + the covered.json writer + the schema-deferred ruling + the ADR #9(b) narrowing + the C/D′ split); Why; Rejected (a run.json JSON-schema NOW; hand assembly forever; engine-side general validation; changing the legs' emit; the withdrawn rulings' ledger — the lift-token grammar, the near-copy clustering mis-import, the four precision counts) | §2.5 |
| MC8 | End-to-end verification | the full battery (8 commands + verify.py + the two new gate files — the count re-enumerated) green in one pass; the SIX SKILL.md edits grep-verified; the facade advisory dispositioned (repo README/USER_GUIDE reviewed for builder-facing text — edit or stated no-change); the landed records byte-unchanged; ruff under the governing per-skill config with the delta clean under the repo-root set | §4 |

## 2. Complexity tiers

| tier | items | basis |
| --- | --- | --- |
| L | MC1, MC3, MC4 | the builder carries four grammars + a scan predicate + the dispositions state machine + the output contract (~15 pinned rule families); each test file carries ~15 enumerated families mapping 1:1 to pinned clauses |
| M | MC2, MC8 | one validation mode at one locus; the full verification matrix |
| S | MC5, MC6, MC7 | six enumerated text edits; three registry rows; one record whose content the proposal carries |

## 3. Dependency edges and DAG

Edges (`item → depends_on`):

- MC1 → (none)
- MC2 → MC1 (a mode of the same file; sequential waves, no same-file collision)
- MC3 → MC1, MC2 (the tests exercise the builder AND the packet mode)
- MC4 → MC1, MC2 (same)
- MC5 → MC1 (the SKILL text names the builder; doc claims true only post-code)
- MC6 → MC3, MC4 (rows register the test files once they exist; the battery-list edit is independent of the rows but shares the item — one wave, two files, no collision)
- MC7 → MC1, MC2, MC3, MC4, MC5 (records land last)
- MC8 → MC1, MC2, MC3, MC4, MC5, MC6, MC7

DAG + fan-out:

```
wave 1:                    MC1
wave 2 (parallel fan-out): MC2 ∥ MC5        (distinct files: assemble_run.py vs SKILL.md)
wave 3 (parallel fan-out): MC3 ∥ MC4        (the two test files — the matrix's parallel split)
wave 4:                    MC6 ∥ MC7        (distinct files: disconnect_check.py vs design-decisions.md)
wave 5:                    MC8
```

Critical path: MC1 → MC2 → MC3 → MC6 → MC8 (MC4 fills wave 3; MC5 wave 2; MC7 wave 4).

## 4. Per-iteration definition of done

- MC1 done when: every §2.1 clause has its code path (the four grammars incl. the fixpoint tolerance; the 4-route predicate; the dispositions state machine incl. all seven refuse forms + resolve-then-dedupe + the union conflict; the era matrix incl. the two skips; the explicit keyset; the namespace rule; the three CLI flags); a scratch dir builds end-to-end; ruff clean under the governing config.
- MC2 done when: `--validate-only` over a synthesized bad-kind packet fails loudly naming the finding and the enum; over a clean packet passes; over the staged module-K copy runs RED naming the six out-of-enum kinds; the kind-enum half never imports jsonschema; one validation locus total.
- MC3 done when: every enumerated family has its check function and the file runs green over the post-MC1/MC2 world; a family skipped is a DoD miss (the 1:1 mapping is the item's own risk row).
- MC4 done when: every enumerated family (incl. the module-K staged-copy fixture and the psv file-shape witness) has its check function and runs green.
- MC5 done when: the six edits grep-verified at their four locations; csr_progress_gates' SKILL.md checks still green.
- MC6 done when: three rows landed; disconnect_check green with the files present; the SKILL.md Self-Checks list reads ten commands and csr_progress_gates' sync stays green.
- MC7 done when: ADR #11 exists with Context/Decision/Why/Rejected per §2.5; every cross-reference resolves.
- MC8 done when: the battery green in one pass (the new files included in the enumeration); the greps green; the facade disposition stated; the records byte-unchanged; the delta ruff-clean under both configs.

## 5. Phase acceptance gates

- G1 (after wave 1): a scratch module-K-shaped dir builds via the builder (--out scratch-side; the source untouched; the SHAPE stated: module-K's files MINUS the sidecar — no progress.jsonl ⇒ non-terminal ⇒ covered.json tolerated; the sidecar-bearing terminal fixture is MC4's), the four refusing frame layouts each refuse loudly; no previously-green gate newly red.
- G2 (after wave 2): MC2's negative + positive packets verified; MC5's six greps green.
- G3 (after wave 3): both test files green over the full matrix (~30 families; the count asserted in the files' own summaries).
- G4 (after wave 4): registration + ADR resolve.
- G5 (MC8): the full matrix machine-verified in one pass.

## 6. Risks and mitigations

| risk | mitigation |
| --- | --- |
| Transcription drift between the proposal's ~30 pinned clauses and the code/tests (the csr run's dominant blocker class — 33 blockers, over half propagation residue) | every item carries its proposal anchors; the test families map 1:1; post-write grep verification is a per-item DoD clause (red line #1) |
| The builder's state-machine corners (resolve-then-dedupe; union-absence; the two skips) implemented in the wrong order | the orderings are pinned in the proposal; MC4 asserts each corner with its own family |
| Same-file collision (MC1→MC2 on assemble_run.py) | sequential waves (1 then 2); never parallel on one file |
| covered.json is a brand-new obligation — first real use is the implementation itself | the staged-copy fixture IS the first use; its wrinkles surface at G3, not in a live run |
| Deep-session self-inflicted defects (the module-K pd lesson; the module-C csr ledger's two phantom fixes) | red line #1 (write-then-verify per edit) + red line #2 (one outer review per wave) are cross-cutting clauses below |

## 7. Out of scope (carried verbatim from proposal §3 — do not expand downstream)

- The eval's other modules: B (snapshot harvest — advisory next), D′ (mid-run dispositions CALL semantics — C owns entry shapes only), J, W′, R′.
- A run.json JSON-schema file (deferred with its trigger: a second consumer).
- Any `converge.py` change (the engine keeps policy; C is assembly-side).
- Retro-editing landed records or volatile run dirs (the module-K dir is a fixture by reference — the staged copy preserves it).

## 8. Cross-cutting tasks

- RED LINE #1: post-write grep verification after EVERY item's edit (a script's "applied" print is not tree evidence — the module-C csr run caught two phantom fixes this way)
- RED LINE #2: one outer code-review per wave (the module-K/C outer rings caught the majority of real defects)
- ruff under the governing per-skill config after every code-touching item; the delta clean under the repo-root set at MC8
- battery re-runs at G2/G3/G5 only — never ad hoc between gated waves
- git hygiene: parallel sessions' uncommitted files never staged; the module-C series (proposal + record + this plan + the implementation) batches into ONE logical commit at the end, operator-gated

## 9. Facade impact assessment

User-visible capability introduced: a committed per-round run.json builder + packet gate (the hand-assembled route retired). Facade sites:

- repo `README.md` / `USER_GUIDE.md` — reviewed at MC8; the builder is orchestrator-facing infra, a candidate one-line mention at most; disposition stated, never silent
- `skills/cross-source-review/references/install.md` — carries provisioning/observability prose (scripts named in sections), NOT a test enumeration; no ripple owed beyond MC8's review; the REAL battery-list ripple is SKILL.md's Self-Checks list (MC6 owns it)
- GitHub About — no change (advisory)
