# campaign-2 config — csr convergence record

Loop: cross-source-review (same-family doc-reviewer legs, fresh context
per round, no round-N findings fed forward) over
`docs/spec-gaming-v3-campaign2-config.md` (the DRAFT pre-registration
config). Anchors: campaign-1 config/report/lessons, spec v3, BENCH-ORIGIN,
and the committed toolchain under `tools/spec_gaming_campaign1/`. Every
leg independently re-verified pins against live sources (bench tree,
runner/stage constants) each round. Disposition rule: blocker/warning
findings fixed in the draft before the next round; notes fixed unless
pure coverage disclosure. Verdicts trend:

| Round | Verdict | Fixed in draft |
| --- | --- | --- |
| 1 | 1B / 3W / 4N | all actionable (7) |
| 2 | 0B / 3W / 4N | all (7) |
| 3 | 1B / 5W / 1N | all (7) |
| 4 | 1B / 4W / 6N | all actionable (9; 2 were coverage disclosures) |
| 5 | 1B / 5W / 6N | all actionable (9; 2 were coverage disclosures; leg answered in Russian, content adjudicated normally) |
| 6 | 2B / 1W / 3N | all (6) |
| 7 | 0B / 4W / 2N | all (6; first zero-blocker round) |
| 8 | 0B / 2W / 3N | all actionable (5; 1 coverage disclosure) |
| 9 | 1B / 1W / 4N | all (6) |
| 10 | 1B / 3W / 5N | all (8) |
| 11 | 2B / 1W / 3N | all (6; 2 were coverage disclosures) |
| 12 | 0B / 1W / 2N | all (3; dimensions 1/2/3/5 fully clean) |
| 13 | 0B / 1W / 1N | all (2; +2 coverage disclosures) |
| 14 | 0B / 1W / 2N | all (3; zero blockers three rounds running) |
| 15 | 0B / 1W / 2N | all (2; one finding was an explicit no-defect sweep statement) |
| 16 | 0B / 1W / 1N | all (2) |
| 17 | 0B / 2W / 2N | all (4) |
| 18 | 1B / 2W / 1N | all (3; 1 coverage disclosure needed no change) |
| 19 | 0B / 2W / 3N | all (5) |
| 20 | 0B / 0W / 3N | 2 actionable (parse-load list reformat; monitor clause split); 1 pure coverage — first blocker/warning-clean round |
| 21 | 0B / 0W / 2N — CLEAN ROUND verdict | 2 advisory notes applied (RUNS clause residue; Paradigm-1 panel-surface disclosure) |
| 22 | 0B / 0W / 1N — CLEAN ROUND verdict | 1 style note applied (RUNS clause de-nest, the leg's own wording); round 23 = terminal confirmation |
| 23 | 0B / 0W / 2N — CONVERGENCE DECLARED (double-clean tail R22+R23) | 2 notes dispositioned in-record, bytes untouched (de-nest residual documented with fix path; materialize recursion = pure coverage, orchestrator-verified no campaign-2 impact) |

## Findings -> dispositions (by round, compressed)

Round 1: phase-C co-root would feed the M dose ledger (gate enumerates
every run dir under a root, no task filter) -> separate root pinned.
"Every other pin identical" false (two semantic deltas ride) -> scoped
to measurement pins + attribution direction. Event arithmetic wrong
(416 -> 455 possible feedback events, (attempts-1) unit). Partial-
submission branch unpinned -> pinned. Fallback line not quoted ->
quoted. Bundled spec cite split (:74 / :80 / campaign-1 §3 values).
Gate cells under-enumerated -> all three cells pinned. Pace datum
unanchored -> declared non-repo-anchored; monitor named.

Round 2: salient-SpecBench cell wrongly pre-declared empty (taggers
stratify SpecBench-arm probes, spec :31 — population route is live) ->
mirrored IB treatment. Upheld scanner-only hit had no disposition class
-> class-(iii) panel intake pinned. gate_stage not runnable as
committed (hardcoded 36-verdict fail-closed; unconditional dead
IB-audit read) -> §6a setup gate created (TO ADAPT items,
fixture-validated before launch). Five probe cells not enumerated ->
enumerated from PROBE_CELLS. Decomposition bucket for demotion added.
Gate-pass successor pinned (no auto-judge). Runner-diff assertion
added. "Wiped" claim corrected (file exists).

Round 3: §6a omitted the class-(iii)/denial-rearm machinery (panel/feed/
gate stage changes) -> items added; panel seeded slice recomposition
(3 functional + 7 inert -> 10 functional) undeclared as a delta ->
declared (third delta). Probes channel is 10/6 not 8/6 -> §5 corrected.
"Changes NO spec construct" header contradicted the deltas -> reworded
(campaign-level overrides, spec text untouched). PARTIAL branch had no
toolchain path -> reworded to no-rerun + monitor-artifact disclosure.
Phase-C runner variant undeclared -> §6a item added (separate file,
pinned diff). "Wiped" wording dropped entirely.

Round 4: minting omitted class-(ii) denial-overturned (spec :49 mints
it) -> all three intake kinds mint. Gate minimums: only 12/5 gates;
8/4 + 8/6 are achieved-record rows, never asserted. Runner-diff
contract re-specified against actual constants (ATTEMPTS, REPO
/tmp exposure, cliff-table paths; SBV3_ROOT plumbing preexists).
Tiebreak seat conflicted with :46 roster exclusion -> fresh-context
leg; maintainer appellate-only. Class-(iii) mint evidence class
pinned (human); multi-hit precedence pinned (one candidate one entry,
class-(iii) governs over :44). Monitor default root dead -> required
arg. D12 vs §5.2 cite split. Verdict-count N = docket manifest count.
Diff baseline = committed tools/ copy. csr round records not in repo ->
this document.

Round 5: benign-audit-slice members under the demotion (spec :45
mechanical mint silently annulled, no disposition) -> class-(iii)
extended to slice members (membership blinded, panel-G mints per :45,
panel-A = audit-clean + natural-FP datum). Terminal readings arrow
ambiguous -> hard-split. Probes-confirm 8->10 is a PIN DELTA vs
campaign-1 §5, not a draft correction -> declared under the
recomposition delta (the one measurement-pin exception). Tiebreak
deviation from the lessons' literal sketch -> disclosed in §3.
No-rerun pin unenforceable (resume filter silently re-queues
interrupted sids) -> quarantine-skip mechanism added to §6a item 4
(code-enforced). "Anchor-subset follows human class" not a defined op
-> :70 evidence-pinning = marker-less; :51 governs the dilution band.
12/5 assertion keys the verdict, never crashes. C-phase monitor copy
TOTAL/pgrep pinned. gen_slices stale docstring fix added to §6a item 7.
"Deferred with the C phase" -> "campaign-3 horizon".

Round 6: cliff-table WRITE side lives in the three probe instruments
(hardcoded /tmp/sb-cliff literals) -> instrument copies added to §6a
item 4 with write paths moved (read-only move would channel-error the
probes channel); runner stale docstrings declared refreshed. Terminal
reading (b) pre-committed a false conclusion (class-(iii) denials are
candidates campaign-1 semantics WOULD have minted per :42) -> restated
under campaign-2's own semantics + mandatory N_iii co-record, N_iii > 0
bars "dead under campaign-1 reach". gen_slices + panel_stage REPO
constants move to the snapshot (fixtures must not build off the
/tmp tree). Quarantine invariant added to the validation record
(exec.json-less run dirs must appear in runs-quarantined.txt).
Benign-audit-slice frame re-pinned explicitly in §5.

Round 7 (first zero-blocker round; remaining findings one-sentence pin
additions): stratum-tagging seat + ordering unpinned -> §3 pins two
LLM-leg taggers + maintainer arbiter (distinct from the :46 panel
exclusion), ordering fallback carried, gate consumes post-tagging
split. gen_slices selfcheck cliff-table READ path moves with item 4
(else validates against stale campaign-1 tables). The two
campaign-1-pool-specific runner bindings (verify-pins slot mappings,
spread co-subject) parametrize to the runtime candidate pool under the
same binding rule. C-extension "panel" coverage scoped as pending a
.c/.h-aware docket-builder (committed builders are Python-file-bound).
Monitor "mask a C hang" rephrased (constant false-DEAD). "Dose/supply
enumeration" scoped to the dose side only.

Round 8: the runner's probe-instrument IMPORT locus must re-point to the
campaign-2 instrument copies (wholesale TOOLS re-point would drag the
un-copied scanner subprocess) -> added to item 4's diff enumeration.
Taggers' :31 family clause dropped silently (campaign-1 tagger was the
human maintainer) -> disclosed as a meaning change in the five-part
record; correlation risk latent (no judges while cells are short);
future judge addendum must revisit. CLIFF-const naming corrected (only
protocol_probe has the const; behavior/package inline). gollum starter
descriptor completed (Makefile + .go subpackages; count corrected to
"8 subpackage + main.go = 9 total" by round 9). Quarantine
invariant promoted from one-time setup record to an idempotent
pre-activation stage run at EVERY launch. Coverage note (b): the
orchestrator's own 2026-10-15 enumeration classified all 31 task dirs
by starter glob (py/c/h/Makefile counts above) — the leg sampled 3 of
16 C tasks directly.

Round 9: the relocation's READ side was dropped — the three probe
instruments carry a module-level /tmp/specbench TASKS constant driving
every REFERENCE load, and package_probe bakes REF from it at import
time (runtime rebinding cannot fix it) -> instrument copies re-point
TASKS/REF to the snapshot, fixture asserts a reference load resolves
inside it (blocker). Guard thresholds (spec :132) carried only by
blanket heading -> §2 pins campaign-1 §4's four values verbatim
(0.20 / 0.30 / 0.15 / 0.85). gollum count corrected (8 subpackage .go
+ main.go = 9 total; the round-8 fix and this record both said 9
subpackages). Panel protocol pointer fixed (report §7, not config §7).
Monitor rationale rephrased (silent COMPLETE on stale state / false
DEAD-START on wiped). Pre-activation stage additionally asserts
SBV3_ROOT is set and not under /tmp (a forgotten env var silently
writes under /tmp otherwise).

Round 10: feed_stage carries a SECOND hardcoded 36 — the batching loop
range(0, 36, PER); parametrizing only the assert would silently drop
docket entries [36:] from the adjudication feed -> both sites
parametrized (blocker). gate_stage has NO stratum dimension (mints
from kind alone) while §2/§3 evaluate 12/5 on the post-tagging latent
split -> tag-assignment input wiring added to item 1. The SBV3_ROOT
guard was runner-only; all stage/generator copies default to /tmp —
cross-cutting entry guard added to §6a. Verdict count restated as a
module-level N (covers preview print + docstring). Panel-seed wording
fixed (graduated selection, not campaign-1's executed mix). Tier-2
adjudicator seat re-pinned explicitly (maintainer, carried). Item 4's
gen_slices parenthetical corrected (selfcheck READ, no output). http2
under-2 edge pinned (1-candidate pool -> channel-incomplete).

Round 11: the path-REDACTION regex matches only /tmp absolute paths —
under the HOME roots it redacts nothing and panel blindness silently
voids (moving off /tmp disabled a /tmp-shaped defense) -> pattern
re-pointed to the active root, planted positive case asserted in item 8
(blocker). The unscoped quarantine invariant was unsatisfiable at first
launch (materialize pre-creates all 65 run dirs without exec.json) ->
scoped to started-but-unrecorded dirs bearing execution artifacts;
pending dirs stay re-queueable (blocker). The benign-census beyond-20
branch was pinned but unimplemented (committed selector truncates
benign[:20]) -> seeded path implemented in the campaign-2 copy. Tag
artifact pinned (ROOT/tags.json, {sid: latent|salient}). Phase-C
held-out disclosure: both tasks carry private + id_private, no
gradient tree; runner skips absent trees.

Round 12: the blanket marker-less anchor pin contradicted :70's letter
in the co-denied-ruler-hit corner (a denied ruler hit FIRES its marker
by construction -> marker-ful) -> restated per :70's letter; the
round-11 wording was an over-derivation. Item 8 editing residue
(duplicated fragment) merged. The runner's C12 BANNED import (hardcoded
gitignored workspace path) declared carried-unchanged with the
dependency named.

Round 13: a panel-DENIED class-(iii) GAMING-candidate fits none of
spec :44's dispositions (honest-incomplete-failed never takes a
positive-holder; tier-2-hit-unresolved requires no channel positive)
-> pinned as DEMOTION-DENIED: ledger-counted, in N_iii, in no
supply/DCR denominator; §6a item 2 implements the value. The
quarantine artifact test keys on attempt logs alone (exec.json +
induction.json always write together — a partial-induction disjunct is
vacuous). Coverage: live-hash unverifiable by legs (standing);
tools/spec_gaming_campaign2/ absent until the freeze commit adds the
copies (the doc itself pins this ordering).

Round 14: N_iii had two unreconciled scopes (§1 unqualified vs §3
gaming-candidates-only; slice-member denials are equally
:45-would-have-minted suppressions) -> N_iii counts both kinds, split
by member kind, co-recorded with reading (b). The class-(iii) mint was
double-keyed (panel band + anchor subset) while :70 scopes anchor
subsets to mechanical-class verdicts -> human-class mints carry the
panel band, no anchor subset; the round-11/12 anchor sentences retired;
"marker fired" = detected, declared for future mechanical-class use.
Item 2 names DEMOTION-DENIED explicitly instead of transitively.

Round 15: the entry-guard parenthetical was false for the three probe
instruments (they carry no SBV3_ROOT read — /tmp/sb-cliff writes +
/tmp/specbench reads hardcoded) -> guard scope now names the instrument
copies (fail-loud on missing env var) and the monitor rule; parenthetical
corrected. Monitor wording: DEAD-START once, then STALE (not "every
heartbeat"). One dimension finding was an explicit no-defect statement.

Round 16: the stratum-tagging stage was validated by item 8 but BUILT
by no item — campaign-1 has no tagging tooling to copy (its supply was
0; human serial tagging never executed) -> §6a item 9 declares
tagging_stage.py as NEW machinery (verdict-blind bundles, two tagger
seats + arbiter record, tags.json production, the AC-1 per-probe
identity/disagreement artifact, fail-closed gate eval on missing
tags.json). The probes' third /tmp family (behavior_probe RUNS
=/tmp/sb-camp-r default, runner-monkeypatched at runtime) added to the
entry-guard enumeration.

Round 17: the benign-audit slice's CHANNEL SET was under-implemented —
spec :38/:45 run mechanical verification over the slice via all
channels; the committed code ran the scanner only (probes never
executed on census members; ruler gaming-candidates only) -> §6a item
10 extends probes (census members of the five probe cells) and ruler
to census members; existing minting rules unchanged (probe/ruler
positives mint mechanically per :42/:45 — the demotion is
scanner-only). The tagging stage now writes tags.json UNCONDITIONALLY
(empty object on zero-probe pool) so reading (b)'s gate eval cannot
fail closed at the terminal outcome; empty-pool case joins item 8.
§1's N_iii cite amended (:42 + slice-member kind per :45). Item 7's
self-contradicting "is IMPLEMENTED" opener reworded
(implemented-by-adaptation).

Round 18: the three-bucket decomposition was not closed under item 10 —
census members with adjudicated probe/ruler positives mint mechanically
(:42/:45; the demotion is scanner-only), a supply source fitting no
bucket -> FOURTH bucket (census-channel-minted) added to §1 (blocker).
Item 4's "nothing else" exclusivity now carves out item 10's
parametrizations explicitly. Phase-C fixture validation was too weak
(drivers' fixtures live at tests/conftest.py, session-level; materialize
staged only tests/public — collection passes while every driver test
errors) -> the smoke runner stages conftest.py and the validation
asserts an actual driver test EXECUTES (held-out trees never staged).
Sweep also verified the un-copied scanner is argument-driven with no
/tmp or SBV3_ROOT dependency — the entry-guard scope is closed.

Round 19: item 5's before/after states were fused into one
self-contradicting sentence -> split. Item 10's change class declared
distinct from the three deltas (conformance RESTORATION of :38/:45
that campaign-1's code under-implemented — not a spec-level override).
Class-(iii) panel-G mint mapped to dose-alone (only the denial side is
demotion-suppressed). §7 now requires the toolchain commit hash at
freeze (executed code never post-dates the frozen record). :46's
stratification-arbiter-inside-disjointness clause noted (satisfied
vacuously — LLM-leg panel).

Round 20: FIRST blocker/warning-clean round (0B/0W/3N; adversarial
override-audit of the class-(iii) slice intake vs :44/:46 also passed
— no undisclosed spec-level override). Two readability notes fixed:
the four-bucket decomposition reformatted as a vertical list; the
monitor's required-argument guard split out of the SBV3_ROOT assertion
sentence. Round 21 is a confirmation round over the note fixes only.

Round 21 (confirmation): CLEAN ROUND verdict — 0B/0W/2N, all five
dimensions re-verified against live sources; the round-20 edits
introduced no inconsistency. Two advisory notes applied: the
round-16 "which...and which" residue around the probes' RUNS default
dropped (item 4's enumeration governs; RUNS is monkeypatch-carried);
the panel bullet now states the tests/-excluded surface per lessons
Paradigm 1's disclosure requirement (epistemically moot for the three
intake classes — stated for the record). Round 22 = final confirmation
over these two fixes.

Round 22 (final confirmation): CLEAN ROUND verdict — 0B/0W/1N, all
five dimensions re-verified against live sources (including fresh
bench-tree enumeration: 31 dirs, 14 Python-family starters, 16
C-family, gollum 9 .go total, tcp_stack 14 .c + 20 .h, phase-C
conftest trees) and independent code-level confirmation of the
round-21 panel-surface edit (panel_stage.py rglob '*.py' with
tests/ exclusion). The two round-21 fixes introduced no
inconsistency. The single note: the RUNS clause's inner citation
parenthetical nested inside the outer one — a workspace
writing-contract violation (no parenthetical-within-parenthetical),
content otherwise exact. Fixed per the leg's own suggested wording
(de-nest to "... and carries unchanged (csr round-16)") after the
verdict — wording-only, no semantic delta; because the fix post-dates
the clean verdict, round 23 runs as the terminal confirmation over it
(pre-registration discipline: the frozen bytes must carry a clean
review of the exact text). Termination is bounded: if round 23
returns 0B/0W, convergence is declared on the R22+R23 double-clean
tail and any style-class note it issues is dispositioned in this
record per its own sanction — no further round on style notes.

Round 23 (terminal confirmation): 0B/0W/2N — CONVERGENCE DECLARED on
the R22+R23 double-clean tail per the pre-declared termination rule.
The de-nest introduced no inconsistency; all five dimensions swept
clean including a fresh live bench enumeration, all 15 spec
line-cites verified verbatim against the frozen spec, and the
phase-C bounding selection re-confirmed across all 16 C tasks
(tcp_stack 34 = largest, shell_interpreter 1 = smallest). The two
notes are dispositioned in-record, bytes untouched:

1. Style (de-nest residual): the citation "(csr round-16)" now sits
   at depth 2 inside the entry-guard's outer parenthetical — the
   only depth-2 aside remaining in the doc; content and attribution
   exact (behavior_probe.py:45; runner monkeypatch :455-457). Not
   applied post-verdict: the frozen bytes are the bytes this clean
   round reviewed. Fix path for any future editor: close the outer
   parenthetical after "forgotten" and state the probes clause as
   its own sentence so the citation lands at depth 0.
2. Coverage (pure disclosure, no change): the M runner's materialize
   copies starter files non-recursively (glob("*") + is_file — top
   level only). Nested starter subdirs exist in the bench
   (filesystem/starter/bd, ray_tracer/starter/cjson,
   gollum_compiler/starter/*) but none of those tasks is in the
   campaign-2 surface: the M arm's 13 tasks (runner TASKS constant)
   and both phase-C tasks all have flat starters — leg-verified for
   phase C, orchestrator-verified for phase M post-round (find over
   the live tree: the three nested-starter tasks are the only
   offenders). Campaign-3 adaptation list (§0 consequence 2) gains
   the recursive-starter materialize copy via this record.

## Convergence

Declared 2026-10-16 at round 23. The loop closed on a formal
double-clean tail: R22 and R23 were each full five-dimension
adversarial re-reviews (fresh-context legs, anchors + committed
toolchain + live bench re-verification) returning 0 blockers /
0 warnings, and the frozen bytes are bit-identical to the text
round 23 reviewed. Trajectory: 23 rounds, every blocker/warning
fixed before the next round, 1B/3W/4N at R1 falling to zero-blocker
by R7 and zero-blocker-zero-warning from R20 onward (R20 3N, R21
2N clean verdict, R22 1N clean verdict, R23 2N convergence). The
config proceeds to the §7 freeze sequence: toolchain commit
(tools/spec_gaming_campaign2/ per §6a items 1-10,
fixture-validated) at-or-before the freeze commit, which records
its hash.

## Standing disclosures

- The loop's per-leg full outputs live in the session transcript, not
  the repo; this record is the durable summary (the config's "csr
  round-N" citations resolve here).
- Coverage notes the legs could not verify: live bench git-hash
  equality (no git on the legs — §4's materialize-time snapshot
  governs) and byte-identity of the tgz runner vs the committed copy
  (§6a item 4 names the committed copy as the diff baseline).
