# Pocock dispositions — re-audited action set

> Status: PROPOSAL — under cross-source-review. Run: `workspace/cross-source-review/runs/20260920-152901-pocock-dispositions/` (gitignored). Executing any action is outcome-axis — human.
> Parent artifact: `docs/pocock-leading-word-evaluation.md` (committed b5af767; its own csr record stands — this doc does not reopen it).
> Provenance: the 2026-09-19 conversational recommendation layer ABOVE the parent evaluation carried three misdiagnoses, re-audited 2026-09-20 (§1). This doc supersedes that recommendation set. Its load-bearing facts are orchestrator-verified via grep/git; the raw outputs are vendored at the run's `authority/verification-snapshot.md`.

## 1. Errata — three misdiagnoses in the 2026-09-19 recommendation layer

| ID | Misdiagnosis | Evidence class |
| --- | --- | --- |
| M1 | The drafted rule-10 bullet cited the parent evaluation doc from CLAUDE.md — against the constitution's citation convention (rule 13 cites USER_GUIDE, rules 14/15 cite the spec — living contracts only; rule-10 bullets are self-contained with inline rationale) | conversation-level, no committed trace; corrected draft recorded in §4 |
| M2 | Governance legislation (rule-10 edit + spec edits) was scheduled as an immediately-executable action — violating the backlog's own adoption philosophy: gap-fill "waits for a natural touchpoint, not a dedicated session" (`docs/external-reference-candidates.md:16`); the term-provenance gap is STRUCTURAL (no rule exists — parent evaluation §2.2) and no incident census exists either way (csr r1, F3: the verifiable claim is the census's absence, not an observed zero) | checkable: the Frame line at `:16`; parent §2.2 |
| M3 | Two factual mis-statements: (a) the bad record citations were called "stale" — git birth-paths show the records were NEVER at repo-root `docs/` (wrong from birth: added at their current homes by `29c5e13`, `5d0b493`, `ca9edc5`). The "stale" wording also sits in the FROZEN parent record `:309`/`:378` (csr r2 het-1) — an annotation-layer candidate under §2's FROZEN rationale, not only a superseded conversational statement. (b) the "clean precedent" claim for registration-without-re-csr was asserted with a wrong evidence chain — the precedent itself holds (`127c039` added C9 + the C1 retrofit; `f46a984` added the C6 note; neither touched any csr-record file — executed-verified by the `--name-only` file-set test, csr r2 het-3; the snapshot's earlier `--stat` grep was a guaranteed-green form, replaced) | checkable: git log; the inline §5 commands |

## 2. Action A′ (READY) — wrong-from-birth record-path citations sweep

Facts (general idiom census, counts corrected csr r2 census-1/frozen-3; count unit: distinct citation strings × lines, per class — no grand total, strings recur across files): ALL `docs/…`-rooted citations in the two ADR logs existence-checked. None of the unresolved targets ever existed at repo-root `docs/` in any commit (git full-history proof, extended to the proposal path; orchestrator re-run 2026-09-20, commands inline in §5). This doc's own quotations below are self-excluded. THREE COUNTED CLASSES + one excluded false positive + three named grep-invisible forms (the first two are cosmetic — uncounted, they resolve in their own context; the third IS the counted judgment-class member; delta-r3 het-3):

- EDITABLE, mechanical — **7 strings on 8 lines** (each fix target has a unique unambiguous home):
  - pd `references/design-decisions.md:408` (ADR #55) — `docs/coder-dispatch-formula.convergence-record.json` → home `skills/parallel-development/docs/` (1 string, 1 line).
  - pd `:412` + `:415` (ADR #56 Context/Authority) — `docs/tdd-seam-tracer-bullet.convergence-record.json` → same home (1 string, 2 lines).
  - pd `:370`/`:373` (ADR #50 advisory set) — `docs/fast-gate-format-advisory-design.md` (2 lines), `docs/fast-gate-format-advisory.plan.md` (1), `docs/fast-gate-format-advisory.outer-findings.json` (1) → all at `skills/parallel-development/docs/` (3 strings, 4 lines).
  - bc `docs/design-decisions.md:140` (ADR #19; heading at `:138`) — `docs/seam-upstream-anchor.convergence-record.json` AND `docs/seam-upstream-anchor.proposal.md` → both at `skills/blueprint-crafting/docs/` (2 strings, 1 line).
  - Fix: in-place directory completion on each. No AMENDED clause — a citation correction is not a decision change.
- EDITABLE, judgment needed first — **1 string on 2 lines**. Named grep-invisible forms (r3-same F1/F2, none counted, all resolve in their own context): markdown LINK-LABELS — pd `:280`/`:287`/`:301` carry `[docs/<name>.md](../docs/<name>.md)` whose LABEL reads as a repo-root path while the TARGET resolves relatively from `references/` (cosmetic; delta-r2 het-1); UNBACKTICKED-PLAIN citations — pd `:461` (`docs/sf-project-node-bin-adoption.md`), `:464` (two strings, one line: `docs/sf-project-node-bin-adoption.md` + `docs/sf-project-node-bin-adoption.csr-record.json`), and `:489` (`docs/web-claim-verifier-proposal.csr-record.json`), all four instances EXIST at repo root (cosmetic; delta-r3 F1 + het-5); and the bc `:136` double-quoted occurrence (the judgment-class member above). Census A's backticked regex sees none of these — the completeness sweep needs the extended `\[docs/…\]\(…\)` and unbackticked legs, or a read:
  - bc `:133` (backticked) and `:136` (DOUBLE-QUOTED — invisible to the §5 grep, found by read; csr r2 census-1) — `docs/arch-design.md §5`; home `skills/blueprint-crafting/docs/arch-design.md`. The `:136` occurrence sits INSIDE a rejected alternative's quoted wording — rewriting a rejected option's quoted text is a recording-fidelity question; the fix carries that flag to its moment.
- FROZEN, NOT EDITED — **2 strings on 3 lines**. Membership rule (delta-r1 het-2, precisioned r2-same): a frozen-record occurrence is a MEMBER iff it carries the record's OWN-VOICE claim AND is unresolved from the citation's declared base. Base convention: an own-voice bare `docs/…` citation declares REPO ROOT (the census's convention, per M3a); a QUOTATION inherits the quoted source's declared base. Pure quotations — evidence ABOUT a citation, no own-voice claim — are excluded; a quotation embedded in an own-voice finding that REPORTS the citation as defective passes prong 1 (that is why pocock `:309`/`:378` are members while seam `:591` is not). Non-member exclusions, named and read-classified (r2-same): seam `:591`/`:787` (quotations of bc SKILL.md `:95` — skill-relative, resolve at `skills/blueprint-crafting/docs/arch-design.md`), seam `:1049` (quotation of pd intent-blueprint.md `:7`), seam `:2`/`:955`/`:1317`/`:1562` (suffixes of resolved full paths — the :1562 one is the sweep-regex false positive already named), pocock `:49`/`:73` (suffixes of the resolved `skills/blueprint-crafting/docs/design-decisions.md`; delta-r3 het-4), seam `:211` (own-voice, `docs/odp1-blueprint-collapse-design.md` — EXISTS at repo root, resolved), pocock `:194` (`docs/skills/agents/commands` — a slash-compressed enumeration of four corpus dirs, not a path citation), and both records' remaining candidates that resolve at root (enumerated by census C, classified by read).
  - seam record `:259` — `docs/plan-queues/blueprint-crafting.queue.md` → home `skills/blueprint-crafting/docs/plan-queues/` (csr r1 het-a3).
  - pocock record `:309`/`:378` — the tdd-record string (same string as pd's), quoted by finding text WHILE reporting it (1 string, 2 lines).
  - Rationale: records are never rewritten (the C1-retrofit precedent; record-auditability discipline). Annotation-layer candidates only.
- Sweep-regex FALSE POSITIVE, excluded — seam record `:1562`: the match is a SUBSTRING of the resolved `skills/blueprint-crafting/docs/seam-upstream-anchor.convergence-record.json` path (csr r2 frozen-3); nothing unresolved there. The §5 regex matches path suffixes — noted as its limitation.

Out of scope, named — the volatile-citation class has exactly TWO authority-citation members in the two ADR logs (enumerated under the backticked regex, csr r2 het-2; a THIRD occurrence is excluded as not-a-citation: pd `:448`'s `workspace/cross-source-review/runs/<stamp>-<slug>/progress.jsonl` — a path SPECIFICATION with a placeholder the regex cannot match, not an authority citation; delta-r3 het-1), both unresolved by this action set, each needing its own locate-durable-carrier-or-annotate decision:

- ADR #44 `:330` — `workspace/cross-source-review/convergence-record.json` + `workspace/cross-source-review/langgraph-adoption-analysis.md` (machine-local, mtime 2026-07-12; spec L6 `:150` "never the carrier").
- ADR #56 `:415` — `workspace/csr-seam-tracer-proposal/authority/` (gitignored per `.gitignore:7`; exists machine-local since 2026-08-25) — ON a line A′ edits for its record path; the citation already self-annotates "(gitignored)", so the fix edits the record path and LEAVES the volatile citation with its label, recording it here as the class's second member.

Self-gates before commit: `skills/parallel-development/infra/test/disconnect_check.py` + `skills/blueprint-crafting/infra/test/disconnect_check.py` (rule-1 minimum; ADR prose is outside the loading chain). Commit shape: one commit, two files, message narrative "wrong-from-birth" (per M3a).

## 3. Action B (READY) — C10–C11 + origin P1 registration in the backlog

Targets: `docs/external-reference-candidates.md` (+ its zh twin `docs/external-reference-candidates.zh-CN.md`, derived/non-authoritative, syncs) — the backlog is the designed home for exactly this registration; C9 is the current last ID; value forms per the Frame section. THIRD edit (csr r1 het-b1): E1's origin line claims uniqueness — "the one origin whose attributions rest on the orchestrator's evaluation-time fetches … NOT re-verified by a web seat" (`:6`, same in the zh twin `:8`) — P1 shares that property, so appending P1 falsifies the uniqueness wording in both files in the same commit; reword BOTH twins as part of this action — en: "the one origin" → "the origins whose…"; zh (`:8`): "四个来源中唯一其归属主张依赖编排者评估期抓取的" → a plural formulation, e.g. "其归属主张依赖编排者评估期抓取、未经 web 席位复核的来源" with the E2/E3/E4 clause adjusted to stay true (csr r2 zh-4: the literal English pair has no target string in the zh file — the zh-side wording must be spelled out, not translated on the fly).

Origin entry (FIRST edit — append to Origins):

> - P1 — The Pragmatic Engineer "AI Skills with Matt Pocock" (2026-09-17) + mattpocock/skills: the leading-word method (canonical terms activate the consuming model's priors). Evaluated csr-converged 2026-09-19 — `docs/pocock-leading-word-evaluation.md` (b5af767; 9/9 core-claims coverage). The headliner concepts (tracer bullet, seam) were already mined 2026-08-24 by pd ADR #56 from the same author's repo. (Coverage: P1's external claims rest on the evaluation's vendored snapshots, fetched 2026-09-19, not re-verified by a web seat — the E1 tier.)

Candidate rows (SECOND edit — append after C9):

| ID | Candidate | Source | Value form | One-line contract | Trigger / natural touchpoint |
| --- | --- | --- | --- | --- | --- |
| C10 | Term-provenance (leading word) principle + DDD practice-names | P1 | gap-fill | term CHOICE gains a provenance dimension: prefer a canonical term (classic-SE literature or the house terminology table `docs/terminology.zh-CN.md` — a LANDED decision: single-source via CLAUDE.md's committed Terminology rule, d296fe7; division of labor: C10 governs English term CHOICE, the table governs Chinese RENDERING, its 禁用 column is the Avoid-list idiom in production; delta 2026-09-22) over coining — canonical terms activate the consuming model's priors; coin only when nothing fits, with a per-term Avoid list of near-synonyms it is NOT; vocabulary-level DDD names ride here (anti-corruption layer = the L6 different-family-consumer stance, `prompt-content-spec.md:152`; ubiquitous language = the terminology discipline; bounded context = per-skill self-containment, workspace rule 7 — the parent's Vein-B mapping TRIPLE is complete here: the first draft dropped exactly ONE mapping (bounded context), csr r1 het-b2 caught the drop, this row restores it; the parent's time-bound "live touchpoint" note is dropped as expired — that doc is committed since); a leading-word OUTPUT A/B measurement, if ever wanted, registers INSIDE this row (parent evaluation `:60` — "D1" there is the PARENT's §5 disposition row "Registration: new C-item(s)…", i.e. THIS row, not the backlog's internal-derivation origin D1/C9; the cross-namespace reference disambiguated here after the r1 hetero blocker misread it as C9 — its premise verified false, the ambiguity defect real); never a standalone row; advisory only — rule 4; rationale + record: `docs/pocock-leading-word-evaluation.md` | the next NATURAL workspace-rule-10 / prompt-content-spec touch — never a dedicated session (the Frame rule this row inherits, per M2; §7.3's constitution-guardian pass is the conditional vehicle IF that pending recommendation is adopted) |
| C11 | Deep-module reviewer vocabulary | P1 | gap-fill | reviewer-facing criteria for pd outer-ring / bc plan-reviewer prompts: deep vs shallow modules, the deletion test, "one adapter = hypothetical seam, two = real", depth-as-leverage — the mattpocock-curated version, NOT Ousterhout's lines-ratio original (its own Rejected-framings drops it); WARNING-severity heuristics, never Blocker. Channel note (delta 2026-09-22): the maintainer's operator stance (recorded at `docs/gate-dispatcher-proposal.md:123`, a PENDING proposal — the stance itself is the maintainer's stated position) is that thought-redirect words are NOT encoded into reviewer prompts (unassertable, not regression-testable, deterministic-first hot loop); it does not ban this row's content class — deletion-test-style criteria are ASSERTABLE as findings with evidence — but the prior-activation rationale is dropped for the reviewer-prompt channel; the criteria ride as plain semantic checklists, adoption call stays human | next prompt-content-spec / reviewer-prompt touch (C8's trigger; C8 stays its own four-adoption batch — this row does not ride C8) |

FOURTH edit (csr r3 het-2): appending P1 falsifies FOUR count enumerations beyond the E1 uniqueness sentence — en `:3` "four external evaluations (run 2026-09-14) and one internal derivation" and `:14` "All four external evaluations concluded…"; zh `:5` "条目来自四轮外部评估…与一次内部推导" and `:16` "四轮外部评估的结论相同". Reword all four in the same commit (e.g. "external evaluations (2026-09-14 batch) plus P1 (2026-09-19)" / "the external evaluations concluded…" — zh 镜像同步) — workspace rule 5: update every enumeration.

Governance note: registration without backlog re-csr follows the `127c039` / `f46a984` precedent; the rows' authority is the parent evaluation's own csr record (b5af767). Element map (csr r2 het-5 — the parent D1 row's THREE elements each have a landing spot): i "terminology-provenance principle" → C10; ii "deep-module reviewer vocabulary under C8's trigger" → C11; iii "note the authority-well refill" → the P1 origin entry's "already mined 2026-08-24 by pd ADR #56 from the same author's repo" sentence. Commit shape: one commit.

## 4. Action C (DEFERRED) — governance edits; corrected drafts on file, nothing opens today

Deferral ground: M2 (the Frame rule + no incident census either way — the verifiable form, per M2's own correction). Trigger: the next natural rule-10 or spec touch, or C10's first real invocation — never a dedicated session.

Placement constraint inherited from the parent (`docs/pocock-leading-word-evaluation.md:112`, csr r1 het-2; carried here per csr r2 het-6): L1 is restatement-only — spec `:5` "the CLAUDE.md rule wins on conflict … not a second truth source" — so D2-a MUST land in CLAUDE.md rule 10 FIRST, or the same pass must amend L1's declared scope; D2-b is a restatement of a rule that does not exist until that happens ("the rule-10 bullet, when it lands").

Touchpoint, conditional (delta 2026-09-22, §7.3): IF the self-evolution assessment's pending recommendation of a constitution-guardian pass is adopted (`docs/self-evolution-rule-system-assessment.md` rec #1/#3 — PENDING, no ADR), that pass is the concrete natural vehicle — a bullet appended to an EXISTING rule is compatible with its demote-not-append policy. Until that decision, the trigger stays the generic next-natural-touch formulation; no scheduling on the assumption.

Deferred draft D2-a (CLAUDE.md rule-10 bullet; self-contained, no citation — the M1 correction):

```markdown
- Term provenance: prefer a term already canonical in classic software-engineering literature or
  the broader ecosystem over coining a new word — canonical terms activate the consuming model's
  training priors (the "leading word" effect); coin only when no canonical term fits the concept,
  and attach an Avoid list of near-synonyms the coinage is NOT. Advisory, not deterministically
  checkable (rule 4).
```

Deferred draft D2-b (spec L1 restatement + lesson-source line, the spec's own idiom — L6 `:150` precedent for lesson-source lines):

```markdown
- SHOULD (advisory — workspace rule 10's term-provenance bullet, restated): prefer a canonical
  term (classic-literature or ecosystem-anchored) over coining; coin only when nothing fits, with
  a per-term Avoid list. Not deterministically checkable (rule 4).
- Lesson source (the rule-10 bullet, when it lands): the Pocock leading-word evaluation,
  csr-converged; per-finding record at docs/pocock-leading-word-evaluation.convergence-record.json.
```

Deferred draft D3 (spec L4 anchor; reuses the spec's OWN record-pointer idiom "carried in versioned form by" — `prompt-content-spec.md:150` — NOT the coined "recorded at" this doc's first draft used, csr r2 idiom-2: in a doc about term provenance, a coinage must not be presented as an established idiom):

```markdown
- Anchor: L4 is DRY (Don't Repeat Yourself, Hunt & Thomas 1999) applied to prompt-vs-gate truth
  sources; the workspace's deliberate anti-DRY duplication trade is carried in versioned form
  by `docs/design-pattern-review-value.md` (independent deployability vs DRY).
```

Recorded drop (csr r3 het-3, not silent): the parent D3 row names a SECOND target — anti-corruption-layer naming in `docs/opencode-review-integration-evaluation.md`. Dropped by absorption: C10's contract already carries the ACL mapping (anti-corruption layer = the L6 stance), and a post-convergence annotation edit to that committed, csr+psv-verified doc would add no new carrier — the vocabulary lands at C10's touchpoint instead.

## 5. Claims inventory

Tiers: R = repo-local/git, orchestrator-verified 2026-09-20 (re-derivation commands INLINE below — the run-dir snapshot is a gitignored convenience copy only, never the carrier; csr r1 het-c1); D = draft text recorded in THIS doc (check = read §3/§4).

Re-derivation commands (run from repo root):

```bash
# census A — docs/-rooted citations in the two ADR logs (backticked; the :136 quoted occurrence needs a read)
for f in skills/parallel-development/references/design-decisions.md skills/blueprint-crafting/docs/design-decisions.md; do grep -oE '`docs/[A-Za-z0-9._/-]+`' "$f" | tr -d '`' | sort -u | while read -r p; do [ -e "$p" ] || echo "UNRESOLVED in $f: $p"; done; done
# census B — records side (convergence-record strings; SELF-EXCLUDE this doc's own quotations)
grep -rnoE "docs/[A-Za-z0-9-]+\.convergence-record\.json" --include="*.md" --include="*.py" --include="*.json" . | grep -v "^./workspace/" | grep -v evidence-corpus | grep -v pocock-leading-word-dispositions | sort -u
# census C — records side, UNBACKTICKED idiom, grep -h (no filename prefix). Delta-r1 het blocker: the prior form's multi-file grep emitted filename:match and ${p%%:*} stripped the MATCH, testing the source file's existence — always true, never UNRESOLVED: the THIRD guaranteed-green form in this artifact family, found IN the replacement for the second. The regex ENUMERATES candidates; class assignment (assertion vs quotation, and the citation's own declared base — SKILL.md paths are skill-relative and resolve in context) needs a read.
grep -hoE 'docs/[A-Za-z0-9._/-]+' skills/blueprint-crafting/docs/seam-upstream-anchor.convergence-record.json docs/pocock-leading-word-evaluation.convergence-record.json | sort -u | while read -r p; do [ -e "$p" ] || echo "UNRESOLVED-CANDIDATE: $p"; done
# scope note: the backticked regex returns zero hits on the SEAM record (:259's queue path is unbackticked); the pocock record's backticked citations are enumerated by census C's unbackticked regex — and resolve at root; census B covers only the convergence-record strings among them (delta-r1 het-3 + r2 same re-attribution)
# reads that grep cannot replace: the bc :136 quoted occurrence, the seam record :259 member, and the record-side candidates above (all need a read, not a regex)
# never-at-root proof — the FULL unresolved set (empty output = never existed at root, full history)
git log --all --oneline -- docs/tdd-seam-tracer-bullet.convergence-record.json docs/coder-dispatch-formula.convergence-record.json docs/seam-upstream-anchor.convergence-record.json docs/seam-upstream-anchor.proposal.md docs/fast-gate-format-advisory-design.md docs/fast-gate-format-advisory.plan.md docs/fast-gate-format-advisory.outer-findings.json docs/arch-design.md docs/plan-queues/blueprint-crafting.queue.md
# backlog precedent — FILE-SET test (csr r2 het-3; --name-only, not --stat: the stat grep was guaranteed-green)
git show --name-only --format='' 127c039 | grep -c csr-record   # → 0
git show --name-only --format='' f46a984 | grep -c csr-record   # → 0
git log --oneline --format='%h %ad %s' --date=short -- docs/external-reference-candidates.md
# CC1's Frame-line quote — committed-prose quotes are checked by direct read/grep (csr r3 het-4)
grep -n "natural touchpoint, not a dedicated session" docs/external-reference-candidates.md   # → :16
```

| ID | Claim | Tier | Check |
| --- | --- | --- | --- |
| CC1 | Errata facts: the Frame gap-fill line at `external-reference-candidates.md:16` says "waits for a natural touchpoint, not a dedicated session"; birth commits `29c5e13`/`5d0b493`/`ca9edc5` added the three records at their skills/*/docs/ homes; precedent commits `127c039`/`f46a984` touched the backlog without a backlog re-csr | R | re-run the inline commands above (git log + never-at-root proof) |
| CC2 | The general idiom census, per class: mechanical 7 strings/8 lines, judgment 1 string/2 lines (one grep-invisible quoted occurrence — found by read), frozen 2 strings/3 lines, one regex false positive excluded (`:1562`); actual homes as tabled in §2 | R | ADR-log halves: the general census command inline above (NOTE: backticked only — the `:136` quoted occurrence needs a read) + `ls` the homes; RECORD-side halves (frozen, `:1562`): census C + the §5 read note (r2-same) |
| CC3 | Registration targets are as claimed: C9 is the last ID, the three value forms exist in the Frame section, the zh twin exists; the E1-uniqueness rewording AND the four count-enumeration rewordings (en `:3`/`:14`, zh `:5`/`:16`) are part of the action in BOTH twins (csr r1 het-b1 + r3 het-2) | R | read the backlog `:3`/`:6`/`:14`/`:16` + zh twin `:5`/`:8`/`:16` + `ls docs/external-reference-candidates.zh-CN.md` |
| CC4 | Neither A′ nor B opens any governance file (CLAUDE.md, prompt-content-spec.md) — Action C is the only governance-touching item and is deferred with its trigger stated | D | read §2/§3 targets vs §4 |
| CC5 | The deferred D2-a draft is self-contained: it cites no document; D2-b uses the spec's "Lesson source" idiom (:150); D3 uses the spec's "carried in versioned form by" idiom (:150) — no coined wording presented as idiom (csr r2 idiom-2) | D | read §4 drafts + spec `:150` |

## 6. Review trail

Cross-source-reviewed to substantive convergence (3 rounds, cap 6, 2026-09-20): same-family (fresh-context) + different-family (DeepSeek) legs each round; 29 findings (1 blocker + 28 warning/coverage), 25 fixed / 4 rejected-with-rationale (coverage disclosures), 0 escalations. Terminal: `substantive_converged = true` (core-claims coverage 5/5; no new Blocker rounds 2–3), stalemate false. Durable record: `docs/pocock-leading-word-dispositions.convergence-record.json` (run-dir copies volatile).

| Round | Same-family leg | Different-family leg | New blockers |
| --- | --- | --- | --- |
| 1 | 5 findings (4 warnings + 1 coverage) | 5 (1 blocker + 4 warnings) | 1 — fixed after orchestrator verification falsified the blocker's premise half (the cross-namespace "D1" misresolution); the residual ambiguity defect was real |
| 2 | 5 (4 warnings + 1 coverage) | 6 warnings | 0 |
| 3 | 4 (1 warning + 3 coverage) | 4 warnings | 0 |

Notable: r1 het-a2 (blind adoption would have moved the A/B clause to the wrong backlog row); r1 het-a3 (the sweep class widened from 4 strings to the full 8 — a second bad path on the very line being edited); r2 het-3 and r3 het-1 (two guaranteed-green verification forms found and replaced — the workspace's rule-3 failure mode, caught once in this run's own snapshot); three separate silent-drop catches (r1 het-b2, r2 het-5, r3 het-3) each restored or recorded. Delta run (2026-09-22, run 20260922-001845): a THIRD guaranteed-green found by the hetero leg INSIDE the r3 replacement itself (census C's multi-file grep + `${p%%:*}` tested the source filename, not the match — the prior record's "fixed" disposition for census-c was thereby incomplete; the prior record stays frozen, correction recorded here and in the delta run's record); fixed with `grep -h` + the frozen-membership rule + the seam `:591` quotation exclusion. Round 2 (both legs, 0 new blockers): same-family precisioned the membership rule (base convention stated; pure-quotation vs quoted-while-reporting distinguished; :194 classified; blanket widened to the true classes); hetero added the link-label class (three pd `[docs/…](../docs/…)` labels — cosmetic, targets resolve), fixed a one-term drift ("house glossary" → "house terminology table"), and precisioned the C10/table division (retention overlap stated). Terminal (r3, cap human-extended 2→3 per the maintainer's instruction): r3 same-family named the third grep-invisible idiom (unbackticked-plain; het-5 added a missed fourth instance at pd `:461`) and fixed a taxonomy collision; r3 hetero fixed five precision residues (the volatile census's instrument blindness with pd `:448` classified not-a-citation, a §4 "zero miss incidents" residual contradicting M2's corrected form, a self-contradictory "none counted" parenthetical, pocock `:49`/`:73` suffix exclusions, "HOLDS verbatim" posture notes). Rounds 2–3 both zero-new-blocker → `substantive_converged = true` with the formal 2-clean-round streak; 13/13 core-claims coverage. Durable record: `docs/pocock-leading-word-dispositions.delta-convergence-record.json`.

## 7. Delta re-review (2026-09-22 — premise audit against the moved repo; not a re-convergence)

Four commits landed after this doc's 2026-09-20 convergence (`d296fe7` terminology table, `cc1385c`+`6a1cf7b` gate-dispatcher proposal, `8b447e6` self-evolution assessment); this doc and its record remain uncommitted. **Adoption-status discipline (maintainer, 2026-09-22): of the four, ONLY the terminology table is a landed governance decision (its single-source status rides CLAUDE.md's committed Terminology rule, d296fe7); the self-evolution assessment's recommendations and the gate-dispatcher proposal are outcome-axis PENDING — csr-converged ≠ adopted, no ADR formed (the assessment's own header defers adoption to the human). Nothing below may treat a pending recommendation as a committed plan.** Premise audit, orchestrator-verified 2026-09-22:

| Premise | Status | Delta |
| --- | --- | --- |
| A′ census (8 unresolved strings, homes, frozen set) | HOLDS against the current tree ("verbatim" posture note, delta-r3 het-6: no baseline snapshot exists — delta rounds are repo-carried only — so a third party re-derives against today's tree, not a diff) | census A re-run returns the identical set; no intervening commit touched the two ADR logs' citations |
| B targets (C9 last, E1 uniqueness `:6`, four count enumerations en `:3`/`:14` zh `:5`/`:16`) | HOLDS against the current tree (same posture note) | backlog untouched by the four commits |
| C deferral posture | HOLDS, sharpened ×3 | see the three rows below |

Impacts on C (all folded into the affected rows/§4; the deltas are orchestrator-verified with cited loci):

1. **The house terminology table gained its referent status** — `docs/terminology.zh-CN.md` (d296fe7, csr-converged interaction-layer EN↔中文 standard) + CLAUDE.md's committed Terminology rule. C10's "house terminology table" phrase names it; the division, precisely stated (delta-r2 het-3): the table governs Chinese RENDERING plus an ENGLISH-RETENTION set on named surfaces (English prose keeps the English originals, trigger descriptions are bilingual, tables/criteria keep English, record fields/IDs keep run terms — `terminology.zh-CN.md:13/:17/:26/:32`); C10 adds the CHOICE-provenance dimension (which English term to pick / when coinage is legitimate) — the two overlap on retention, not on coinage. Action B's zh-twin edits are additionally bound by the table's discipline (calqued compounds forbidden). Delta-round evidence posture: this run's run-start declared `authority: repo-local-plus-git` — delta rounds are repo-carried only, no vendored snapshot (delta-r2 het-5).
2. **The maintainer's magic-words stance constrains C11's channel** — an OPERATOR position (the maintainer's own, authoritative as stated position regardless of its carrier's fate), recorded at `docs/gate-dispatcher-proposal.md:123` — a proposal doc PENDING decision: prompt "magic words" (thought-redirect terms) are NOT encoded into any reviewer prompt — unassertable, not regression-testable, conflicts with the deterministic-first hot loop; they remain operator technique. C11's content class differs (deletion-test-style criteria are ASSERTABLE as findings with evidence), so the row survives — but its prior-activation rationale is dropped for the reviewer-prompt channel; the criteria ride as plain semantic checklists, and the adoption call stays human.
3. **D2-a's touchpoint: conditional, not committed** — the self-evolution assessment (`docs/self-evolution-rule-system-assessment.md`, csr-converged, 8b447e6) measured the constitution as ungated and drifted, and RECOMMENDS (pending human adoption, no ADR) a constitution guardian (rec #1) plus a demote-not-append growth policy (rec #3). IF that recommendation is adopted, its pass becomes the concrete natural vehicle for D2-a (a bullet appended to an EXISTING rule is compatible with the policy). Until decided, D2-a's trigger REMAINS the generic "next natural rule-10/spec touch" — nothing here schedules on the assumption the pass happens, and editing rule 10 standalone would still be the dedicated-session pattern M2 rejects.
