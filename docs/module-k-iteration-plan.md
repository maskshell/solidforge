# module K — iteration plan

- Status: blueprint-crafting input, authored from a CLOSED authority
- Authority: `docs/module-k-proposal.md` (csr-converged 12 rounds, r11+r12 streak; record `docs/module-k-proposal.convergence-record.json`; outcome-axis build ruling: operator, 2026-10-06). This plan ONLY sequences and gates the proposal's §2 designs + nine-point amendments + §4 DoD into executable items — every design decision is closed there and MUST NOT be reopened here or downstream.
- artifact_type: iteration-plan (constraints-profile per bc `constraints.json`)

## 1. Work items (extracted from proposal §2 + §4)

Grouping rule: one writer per file per wave (pd aggregation safety). The proposal's nine amendments fold into eight executable units; each unit's scope names its proposal anchors.

| id | title | scope | source |
| --- | --- | --- | --- |
| K1 | converge.py — the reject branch + the DERIVED collapse | the reject ADDED at the `_reconcile_run` consumption site (intake FIELD-present — `"intake" in run`, not truthy — + guard-fail ⇒ exit non-zero with the pinned message `post-ADR-#6 run.json (intake declared) with absent/invalid cap — the Frame intake diagnosis declares the cap; fix the assembly`); `_resolve_cap`'s guard UNTOUCHED; the intake-note carrier's conditional cap segment collapses to always-`declared <M>` (the DERIVED branch deletes — unreachable); the span-conditional stays exactly as-is (`type(span) is int`) | §2.2 amendment 1, §1.2 |
| K2 | csr_progress.py — the checkpoint subcommand + the tier split | `checkpoint <run-dir>` pure-reader subcommand beside `status` (reads FIRST run-start's cap; round-ends per-round LAST-WINS dedup; run-end TERMINAL-POSITION = no round-end follows it; z/n/streak one deduped set; the pinned output contract: always-print/exit-0, FIRE iff cap-known ∧ non-terminal ∧ rounds 4-5 ∧ p̂₀ < 1/3, CAP iff rounds ≥ cap ∧ non-terminal (co-firing: CAP wins with the EXTENDED text), else-line iff cap-known ∧ non-terminal ∧ CAP-not-firing, terminal blocks print NO prompt line, the five pinned degenerate renders incl. `no progress file at <path>`); VALUE_ENUMS {short,long,narrow,wide} with append-time loud rejection; the optional `note: str` registry line; `status` renders `tier <t> (<note>)` | §2.1, §2.3 |
| K3 | csr_progress_gates.py — the test host | the checkpoint unit-test check: fire window (rounds 4 AND 5), the p̂₀ comparator boundary (exactly 1/3 does not fire — tested at the comparator directly), the CAP line, the no-prompt else (incl. its suppression on terminal), the FOUR degenerate renders, the multi-run-start stream (FIRST-wins), the repeated-round-end stream (LAST-wins), the TERMINAL PAIR (terminal: both lines AND the else silent; run-end-then-round-end: neither suppressed), the CO-FIRING case (exactly one prompt line, the extended CAP text), the NONEXISTENT-PATH render (`no progress file at <path>`, exit 0, nothing else — §2.1's fifth degenerate), always-print/exit-0; the PARITY gate (fixture record round k → one round-end carrying that round's record blockers; for each prong_a-passing fixture assert (streak ≥ 2) == record.substantive_converged); the registry tests (enum rejection naming the enum; note acceptance; the status note-render assertion + note-less shapes unchanged) | §2.1 PARITY + DoD, §2.3, §4 |
| K4 | both harnesses — intake_derived's four-table disposition + the literals | verify.py + convergence_policy_check.py: intake_derived's CASES row deletes (reject paths are not record-emissions), its COUNT_INVARIANTS entry deletes, its whole COVERAGE_CONTAINS row deletes (all four positive substrings), its coverage_not_contains entry moves to a reject-path check (exit non-zero + the message substring — verify.py's malformed-finding prong style); the THREE count literals to their true referents AND the two stale `# the six cap-hygiene fixtures` comments above the CASES tables (verify.py + policy_check.py — post-deletion five remain in CASES) (verify.py's final print: 10 emissions + the reject prong; policy_check's coverage string: CASES count 10; policy_check's module docstring run-sentence: `on the 11 fixtures (10 record-emissions + the reject-path fixture)`) | §2.2 amendments 2+4 |
| K5 | SKILL.md + schema — the four text amendments + the description | SKILL.md:52 gains the enforcement-locus line + the checkpoint-call narration (carrying the block's iff preconditions) + the RECONCILE-at-emit procedure sentence (§2.1: the orchestrator compares the record's rounds against the checkpoint output at emit time — a mismatch is the diagnosis, not a second truth source); :43 gains the tier enum + note field; :64's vocabulary row gains the enum + note; :54's Emit enforcement clause SPLITS (intake-declared + failing cap → REJECTED; intake-absent → derives and discloses); the schema's `size_tier.description` amendment touches BOTH clauses (cap → always-`declared <M>`; span-conditional carried in its true condition: omitted when span is absent or non-integer) | §2.2 amendment 3, §2.1, §2.3 |
| K6 | README + disconnect — the census rows + the registration | converge_fixtures/README.md: intake_derived's fixture-table row + per-round-verdict-table row flip to the reject-path description (census count stays 11); the discipline list's intake-note bullet trigger flips to `when intake is truthy` with the stale conditional-cap phrasing dropped; disconnect_check.py's intake_derived registration description flips to the reject-path description (row stays) | §2.2 amendments 6+7+9 |
| K7 | ADR #10 + the four annotation loci | csr ADR #10 (Context: the eval's three-locus enumeration in full + the census's re-derived SHAPE count at landing instant; Decision: subcommand + scope-limit + tier split + enum ruling; Why: rule 4 codable⇒gate, rule 7 mirror-not-import with the engine-output-pinned parity, strict-vocabulary extended to values with the note channel; Rejected: full retirement / keep-loud / keep-str / enum extension / normalize-to-one-era); the annotations: ADR #9 (the conditional's supersession), ADR #7's landing-debt (BOTH loci closed), the sibling proposal's status header (one line), granularity :114's supersession note (live pins get edits; :110 closed-by-record only); the terminal records (bc plan trio + the landed cap-hygiene record) NAMED in the ADR, no edit | §2.5, §2.2 amendment 8 |
| K8 | End-to-end verification | the full battery (8 commands) green; the FOUR SKILL.md amendments + the RECONCILE-at-emit sentence grep-asserted; the facade advisory review (repo README/USER_GUIDE rows for the `checkpoint` subcommand; install.md's subcommand enumeration gains checkpoint); the five-eval + module-K records byte-unchanged (no retro-edit); ruff under the governing per-skill config with the delta clean under the repo-root set; a landing-time census re-derivation recorded into ADR #10's Context (shape count at its instant) | §4 |

## 2. Complexity tiers

| tier | items | basis |
| --- | --- | --- |
| L | K2, K3 | the subcommand's ~12 pinned behaviors + registry mechanism + render (K2); the ~10-family test matrix + the engine-pinned parity gate (K3) |
| M | K1, K4, K8 | one reject branch + one deletion with a pinned message (K1); four-table × two-harness mirrored disposition + three literals (K4); the full verification matrix (K8) |
| S | K5, K6, K7 | four text amendments + one description (K5); two files' row/description flips (K6); one ADR whose content the proposal enumerates + four annotations (K7) |

## 3. Dependency edges and DAG

Edges (`item → depends_on`):

- K1 → (none)
- K2 → (none)
- K3 → K1, K2 (the tests target the subcommand's behaviors AND the post-reject fixture world)
- K4 → K1 (the harness flips assert the reject behavior; intake_derived only rejects once K1 lands)
- K5 → K1 (the Emit clause and the description name the reject; doc claims true only post-code)
- K6 → K1 (the README/disconnect rows describe the reject path)
- K7 → K1, K2, K3, K4, K5, K6 (records land last)
- K8 → K1, K2, K3, K4, K5, K6, K7

DAG + fan-out:

```
wave 1 (parallel fan-out): K1 ∥ K2
wave 2 (parallel fan-out): K3 ∥ K4 ∥ K5 ∥ K6   (distinct files each)
wave 3:                    K7
wave 4:                    K8
```

Critical path: K1 → K3 → K7 → K8 (K2 fills wave 1 in parallel; K4/K5/K6 ride wave 2).

## 4. Per-iteration definition of done

- K1 done when: an intake-present + guard-failing run.json exits non-zero with the pinned message substring; stalemate.json and cap_boolean.json rows UNCHANGED and green (legacy path intact); no emitted record carries `cap DERIVED` (the segment deleted); ruff clean (per-skill governing config).
- K2 done when: `checkpoint` renders every pinned behavior (the §2.1 contract verbatim); `append` rejects tier=wide-resumed-r11 naming the enum; the note field appends + `status` renders `tier narrow (delta-verification-r1)`; grandfathered old files render unchanged; no new event type; ruff clean.
- K3 done when: every §4 test family AND every §2.1-pinned render (incl. the nonexistent-path render) has its assertion, and the check runs green in csr_progress_gates.py (new check, no new file); the parity gate green over the post-K1 fixture world.
- K4 done when: both harnesses green over the post-reject world (10 emissions + the reject prong); all four tables' intake_derived dispositions landed; the three literals read their true referents and the two stale comments update; the row matrices otherwise symmetric (the mirror contract).
- K5 done when: the four SKILL.md amendments + the RECONCILE-at-emit sentence + the schema description's two clauses grep-verified in place; csr_progress_gates' SKILL.md keys-sync still green.
- K6 done when: the README's three edits + disconnect's description flip grep-verified; disconnect_check green.
- K7 done when: ADR #10 exists with Context/Decision/Why/Rejected per the proposal's §2.5 payload; all four annotation loci landed; the terminal records named, unedited.
- K8 done when: the battery green in one pass; the four-amendment + RECONCILE-sentence grep set green; the facade review dispositioned (edit or no-change-warranted, stated); the records byte-unchanged; the delta ruff-clean under BOTH configs; the census shape count re-derived and written into ADR #10's Context.

## 5. Phase acceptance gates

- G1 (after wave 1): K1's reject witnessed on a scratch run.json (exit + message); K2's checkpoint renders on the module-K run's own progress.jsonl (a real 12-round corpus incl. re-appended rounds — the dedup's live instance; FALLBACK, stated: if that volatile local artifact is absent or lacks re-appended rounds, K3's repeated-round-end synthesized stream is the dedup's assertion of record and the substitution is noted in the run record); no previously-green gate newly red EXCEPT verify.py + convergence_policy_check.py on intake_derived — EXPECTED RED from K1 until K4 lands (the reject makes the fixture exit non-zero against the still-old CASES rows; re-green verified at G2).
- G2 (after wave 2): K3's full matrix green; K4's harnesses green over the post-reject world; K5/K6 greps verified.
- G3 (after wave 3): ADR #10 + four annotations resolve (every cross-reference lands).
- G4 (K8): the full matrix machine-verified in one pass.

## 6. Risks and mitigations

| risk | mitigation |
| --- | --- |
| Same-file collision in wave 2 | the partition gives each item distinct files: csr_progress_gates.py only K3, the harnesses only K4, SKILL.md+schema only K5, README+disconnect only K6 |
| The ~12 pinned behaviors transcribed wrong (this run's recurring blocker class) | each behavior carries its proposal anchor; K3's test families map 1:1 to the pinned list; post-write grep verification is a per-item DoD clause |
| The reject breaks a parallel session's in-flight run.json assembly | fail-fast at build time is the designed behavior; the message names the fix; disclosed in ADR #10 |
| Precondition drift (SKILL.md prose vs the block) | ungated by design (the proposal's disclosed residual); the K5 amendment carries the iff preconditions into the prose, and the K8 grep set asserts the landing |
| scope creep into module C (run.json validation) | §3 boundary carried: ONE reject at the cap guard, not an input contract |

## 7. Out of scope (carried verbatim from proposal §3 — do not expand downstream)

- The eval's other modules: C (run.json builder + leg-packet validation — owns the intake-absent-both-omitted residual), B, J, W′, D′, R′.
- A general run.json schema.
- Retro-editing any landed record or any volatile progress.jsonl.
- The `size_tier` enum/field beyond §2.4's leave-archival ruling.

## 8. Cross-cutting tasks

- post-write grep verification after EVERY item's edit (the phantom-fix discipline — this csr run's ledger carries four repair-introduced blockers; the discipline exists because of them)
- ruff under the governing per-skill config after every code-touching item; the delta clean under the repo-root set at K8
- battery re-runs at G2/G4 only — never ad hoc between gated waves
- git hygiene: the proposal + record + bc artifacts + the K-items batch into ONE logical commit at the end (operator-gated); parallel sessions' uncommitted work (README/USER_GUIDE, pd's stc_adapter/vendor) NEVER staged

## 9. Facade impact assessment

User-visible capability introduced: the sidecar's first decision-firing reader (`checkpoint`) + the new-era cap reject + the tier enum/note. Facade sites:

- repo `README.md` / `USER_GUIDE.md` — carry no intake-note/tier/cap text today (verified by review legs); the `checkpoint` subcommand is a candidate row — K8's facade advisory reviews and dispositions (edit or stated no-change)
- `skills/cross-source-review/references/install.md` — enumerates the sidecar subcommands (:105-:115); MUST gain `checkpoint` (K8)
- GitHub About — dev-facing; no change (advisory)
