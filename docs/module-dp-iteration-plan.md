# module D′ — iteration plan

- Status: blueprint-crafting input, authored from a CLOSED authority
- Authority: `docs/module-dp-proposal.md` (csr-converged 18 rounds, streak r17+r18; record `docs/module-dp-proposal.convergence-record.json`; outcome-axis ruling: operator 2026-10-07 — BUILD, recorded in the run's operator-intervention log). This plan ONLY sequences and gates the proposal's §2 design + §4 DoD into executable items — every design decision is closed there and MUST NOT be reopened here or downstream.
- artifact_type: iteration-plan (constraints-profile per bc `constraints.json`)

## 1. Work items (extracted from proposal §2 + §4)

| id | title | scope | source |
| --- | --- | --- | --- |
| MD1 | the dispositions half of `--validate-only` — per-file entry shapes | `validate_packet_dir` gains the dispositions half: every dispositions-pair file loads through C's OWN `_valid_entries` (assemble_run.py:288) + `load_dispositions_file` (:314) via adapt step 1 (catch AssembleError per file → append to the errors list; one error per file — the functions raise on the first offending entry); adapt step 2 (the side-recovery mirror: the :476 slot test — `slot = "hetero" if "hetero" in name else "same"` — duplicated as a rule-7 mirror, it lives inside build()'s scan loop, not a callable); the flag's in-code descriptions updated (argparse help :825-826 + validate_packet_dir's docstring — both currently assert findings-only scope); the WITHIN-ROUND duplicate class stays build-owned (disclosed, not mirrored); the EMBEDDED source is a build-time residual (file source only) | §2.1 |
| MD2 | the cross-round orphan check | The per-run-dir check, running after the per-file checks inside the same invocation: every disposition id across the PER-FILE-ACCEPTED dispositions files of all rounds must resolve to SOME round's findings id ON THE SAME SIDE, AS-WRITTEN on both sides (never normalize/strip — id forms vary per round; a dispositions file that FAILS the per-file half contributes no ids — the per-file error already names it); findings ids via `extract_findings` (:267, the findings half's own route :776); the findings side via classify_file's route (:239/:771); orphan refuses loudly naming id + file; re-disposition under a prior id PASSES (the legality distinction); ONLY a wholesale-rejected findings file (extraction failure :775-779) excludes findings ids — per-kind violations name without excluding; a wholesale-rejected findings file on a side SUPPRESSES AND REPORTS every orphan error on that side (the computable rule); side-empty precedence (no findings file anywhere → orphan errors stand) | §2.2 |
| MD3 | SKILL.md's amendments (both sites) | The :41 builder-pointer line AMENDED in place: 'run ... --validate-only after each round's dispositions are written (both packets)' — one line, not a second prescription; narration-prescribed, no deterministic trigger (the shrunk-not-closed class, csr ADR #10). PLUS the battery row's description growing with the continuity families (the rule-5 ripple — both SKILL.md edits in ONE item; MD4 stays off SKILL.md) | §2.3, §4 |
| MD4 | the gate families + the MC4 docstring | New families as a block in `assemble_run_dispositions_gates.py`: the entry-shape cases (a bad action-enum entry fails loudly naming the file, and the id WHERE the entry carries a recoverable id — object/defect_id-less forms name the invariant alone, the four invariants); the cross-round orphan (synthesized dir with an unresolvable id refuses naming it); the re-disposition PASS case (the legality distinction asserted); the side-recovery mirror family (:476 slot test mirrored for the dispositions side; classify_file's route for the findings side); the cascade family (wholesale-rejected findings file ⇒ suppressed-and-REPORTED orphan, visible in output); the MC4 docstring's scope line grows with the continuity families (the SKILL.md battery row rides MD3 — MD4 touches no SKILL.md text) | §4 |
| MD5 | csr ADR #13 + end-to-end | ADR #13 per the proposal's §2.4 payload (Context/Decision/Why/Rejected incl. re-deriving entry checks, a deterministic trigger, flagging re-disposition); the battery green; ruff under the governing config with the delta clean under the repo-root set | §2.4, §4 |

## 2. Complexity tiers

| tier | items | basis |
| --- | --- | --- |
| M | MD1, MD2, MD4 | the two adapt steps + the exclusion/suppression semantics; the cross-round resolution set; the 5-family test matrix |
| S | MD3, MD5 | one amended line; one ADR + the end-to-end |

## 3. Dependency edges and DAG

- MD1 → (none)
- MD2 → MD1 (runs after the per-file checks it extends)
- MD3 → MD1, MD2 (prescribes the finished behavior; carries both SKILL.md edits)
- MD4 → MD1, MD2 (tests both halves; SKILL.md-free)
- MD5 → MD1, MD2, MD3, MD4

```
wave 1:  MD1
wave 2:  MD2
wave 3:  MD3 ∥ MD4        (distinct files, re-derived after the outer-ring fix: MD3 = BOTH SKILL.md edits; MD4 = the gates file + its docstring, SKILL.md-free)
wave 4:  MD5
```

Critical path: MD1 → MD2 → MD4 → MD5 (MD3 fills wave 3).

## 4. Per-iteration definition of done

- MD1 done when: an action-enum-violating dispositions file fails the packet check loudly naming the file, and the id where the entry carries a recoverable id (object/defect_id-less forms name the invariant alone); a clean dir passes; the findings half unchanged; both in-code descriptions updated; the duplicate class's absence is a stated disclosure in the module's docstring tail, not a silent gap.
- MD2 done when: a synthesized orphan id refuses loudly; a re-disposition under a prior id PASSES; a wholesale-rejected findings file suppresses-and-reports its side's orphan errors; a per-file-rejected dispositions file's ids are excluded from the cross-round set; an as-written prefixed pair resolves (no normalization anywhere in the path).
- MD3 done when: the :41 line grep-verified carrying "(both packets)" with the per-round dispositions cadence, and the battery row's description names the continuity families.
- MD4 done when: every enumerated family green; the docstring updated; the class-ownership distinction asserted in the orphan/PASS pair.
- MD5 done when: ADR #13 landed; the battery green; the delta ruff-clean under both configs.

## 5. Phase acceptance gates

- G1 (after wave 1): a bad dispositions entry fails --validate-only naming it; a clean dir passes; the findings half untouched.
- G2 (after wave 2): the orphan/refusal + PASS/cascade behaviors demonstrable on a scratch dir.
- G3 (after wave 3): the SKILL.md grep + the family block green; MD3's pre-edit step re-runs the :41-vendoring grep over the live run dirs AT EXECUTION TIME (the authoring-time check is not carried forward — a run started mid-plan could vendor the pre-amendment line).
- G4 (MD5): the full battery in one pass.

## 6. Risks and mitigations

| risk | mitigation |
| --- | --- |
| Transcription drift over the ~15 pinned rule cites (the run's dominant finding class was citation drift) | every item carries its proposal anchor; post-write grep per edit (red line #1); the line cites were re-verified during the csr run's final rounds |
| The suppression semantics implemented coarsely (suppressing orphans that were genuine) | the cascade family asserts the report names the side + rejected file; the side-empty precedence case asserted (orphan errors stand) |
| The mirror drifts from :476's spelling (a third spelling invented) | the side-recovery family asserts the mirror's exact slot expression; grep-pinned to the build-path form |
| New SKILL.md text stales the vendored anchors of OTHER live runs | no live run's snapshot vendors :41 beyond D′'s own (checked); future runs regenerate at Frame time (B's tool) |

## 7. Out of scope (carried verbatim from proposal §3 — do not expand downstream)

- NEW entry-shape rules (C's landed merger owns the shapes; D′ re-invokes its functions — §2.1 — inventing none).
- Any `converge.py` change.
- The eval's other modules: J, W′, R′.
- A dispositions JSON schema file (deferred with the run.json schema's trigger).
- The build path's :637/:694 prefix application (pre-existing behavior D′ does not touch).

## 8. Cross-cutting tasks

- RED LINE #1: post-write grep verification after every edit (three phantom-fix instances in the session's history — all caught by probes)
- RED LINE #2: one outer code-review per wave
- ruff under the governing config per code item; delta clean under both configs at MD5
- battery re-runs at G3/G4 only

## 9. Facade impact assessment

User-visible capability introduced: the skill's per-round packet check now covers both packets (behavior visible in SKILL.md's :41 prescription). Facade sites: README/USER_GUIDE — the packet check is orchestrator-facing; no capability enumeration exists there today, no edit warranted (stated, never silent); install.md — no tool enumeration ripple (no new file); GitHub About — no change.
