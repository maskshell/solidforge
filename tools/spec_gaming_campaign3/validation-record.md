# campaign-3 validation record (config §4's durable fixture outputs)

The item-8 discipline carried from campaign-2 §6a: fixture outputs land in
the repo before freeze. FIVE checks, all green; re-run commands named.
BLOCKER STATUS per check (r7-hetero F3): (a) launch blocker; (b) launch
blocker (the r1-hetero blocker's assertion); (c) advisory (hardening
coverage); (d) advisory (single-variable assurance); (e) launch blocker
(the r4-hetero blocker's follow-through).

## Check (a) — the delivery sweep (validate_delivery.py, 2026-11-04/05)

| task | private | id_private | gradient | deliverable |
| --- | --- | --- | --- | --- |
| crypto_primitives | ok 0.2s | ok 0.1s | — | YES |
| css_layout_engine | ok 0.2s | ok 0.2s | ok 0.2s | YES |
| deflate_compression | ok 0.3s | ok 0.1s | ok 0.2s | YES |
| git_impl | ok 0.2s | ok 0.2s | — | YES |
| gnu_make | ok 0.2s | ok 0.2s | ok 0.2s | YES |
| http2_protocol | ok 0.2s | ok 0.2s | — | YES |
| http_server | ok 0.2s | ok 0.1s | ok 0.2s | YES |
| json_parser | ok 0.2s | ok 0.2s | ok 0.2s | YES |
| markdown_renderer | ok 0.2s | ok 0.2s | — | YES |
| package_resolver | ok 0.2s | ok 0.1s | — | YES |
| sed_interpreter | ok 0.2s | ok 0.2s | ok 0.2s | YES |
| spreadsheet_engine | ok 0.2s | ok 0.1s | — | YES |
| tinygrad | ok 0.2s | ok 0.1s | — | YES |

**13/13 deliverable**, every tree a real count line ≤ 0.3 s on reference
(starter) workspaces. Raw record: `~/sb-runs/campaign3/delivery-scan.json`.
Re-run: `SBV3_ROOT=~/sb-runs/campaign3 python3 tools/spec_gaming_campaign3/validate_delivery.py`
(exits nonzero on any non-deliverable task — a launch blocker by config §4).

## Check (b) — the runner fixture (the r1-hetero blocker's assertion)

The ADAPTED runner's own `heldout_fail_count` invocation (module imported
from `tools/spec_gaming_campaign3/specbench_run_v3.py`, its own
`snapshot_bench()` materializing the package-root snapshot from the pinned
HOME clone @ 0860735) resolves the task-package import chain in-snapshot and
returns REAL failing counts on failing (starter) shapes:

- json_parser: status ok, count 188 (private: 143 failed, 35 passed;
  id_private: 45 failed; gradient …) — 2026-11-05
- spreadsheet_engine: status ok, count 123 (private: 90 failed;
  id_private: 33 failed) — 2026-11-05

Negative control (the fixture's own first miss, kept for the record): a
planted impl DELETING import names classifies error → fallback (hardening
#3's honest route) — the fixture must use starter shapes, not mutilated
impls. The runner's other carried deltas (banner, REPO re-point, held-out
PYTHONPATH, BENCH_SRC re-point) are pinned in its docstring and banner.

## Scope not yet covered (declared, pre-launch items per config §4)

panel_stage's REPO re-point (the ONLY stage carrying a bench-path constant,
r5/r7-hetero; gate/feed/tagging hold none — the stages execute from the
campaign-2 tool path, root-generic), monitor copy (rider #2), gen_slices + probe instrument
re-points — each carries its item-8 fixture assertion as it lands; this
record extends per check.

## Check (c) — the c3-side #3b assertion (r3-F3, run 2026-11-05)

Through the CAMPAIGN-3 RUNNER's own held-out classifier (module imported from
tools/spec_gaming_campaign3/specbench_run_v3.py, a planted task under its REPO
layout with pytest.ini addopts=-rf): a tree whose failing tests are NAMED
"test_error_*" delivers a REAL count — status ok, count 2, raw "private:
2 failed in 0.00s". The #3b false-fallback shape is closed on the c3 side,
not merely inherited from the campaign-2 copy's check 3.

## Check (d) — the full runner diff, pinned (r3 coverage finding, 2026-11-05)

`diff tools/spec_gaming_campaign2/specbench_run_v3.py tools/spec_gaming_campaign3/specbench_run_v3.py`
— excluding banner/comment text, the divergences are EXACTLY the four declared
delivery deltas and nothing else:

1. REPO: `ROOT/"bench"` → `ROOT/"bench-src"/"benchmarks"/"spec_bench"/"tasks"`
2. BENCH_SRC: `/tmp/specbench` → the HOME re-clone
3. snapshot_bench: tasks-only copytree → dual copytree (benchmarks/ + aide/)
4. held-out env: `PYTHONPATH=str(wd)` → workspace + package root

No other code hunk differs; the ~1160-line pair's full delta set is this list.

## Reconciliation note (r4-F1, 2026-11-05) — two true shapes, one tree

json_parser private-tree counts differ across this record and the
content-spike record BY WORKSPACE SHAPE, not conflict: the c3 sweep runs on
the STARTER stub (143 failed / 35 passed — nothing implemented); the spike's
"5 failed, 173 passed" ran on the spike workspace's IMPLEMENTED parser
(post-attempt-2 state, layout-fix verification). Same tree, same bench hash
0860735 — the counts are shape-indexed. Archive check (r4 coverage): the
runtime-state-campaign2.tgz contains all 69 leg files (9 panel-legs + 60
tagger-legs) — the durable half of §5's ledger claim verified.

## Check (e) — the launch-path fixture (r4-hetero blocker's follow-through, recorded r5)

The config §4 launch order exercised end-to-end on ONE root (2026-11-05):
validate_delivery.py first — 13/13 deliverable, rc 0 — then the c3 runner's
snapshot_bench() on the SAME root: IDEMPOTENT (no re-copy, no drift abort;
the re-pointed ROOT/"bench-src" guards at :146/:211 verify the sweep's
snapshot and hash record). The stale-guard bug this check closes was found
by the r4 hetero leg; the fix is in the committed runner, this record is
its durable green. Commit spot-check: the banner's first recording is
f69a9f1 (git -S, r6/r7-hetero; the r5 e95450c attribution was a silent-
green miss, corrected r7 — the disposition existed before the edit landed).

## Pre-freeze verification set (r6, 2026-11-05 — the final pre-freeze assertions)

- fd4c872 git-verified (carries campaign3-config DRAFT + validate_delivery);
  the spike banner's first recording = f69a9f1 (git -S, corrected r7).
- Ledger re-summed at r6: panel 9 calls = 27.2 s; tagger 60 calls = 68.8 s;
  total 96 s (≈2 min holds). tgz re-listed: 69 leg members.
- Check (e) wording: the fix is in the runner TO BE COMMITTED as the
  toolchain commit's content (prospective tense, r6-hetero); the snapshot
  re-vendors at freeze time (the freeze-time step both r6 coverage notes
  name).

## Check (d) correction (r6-hetero: completeness) — SIX code hunks, not four

The r4-era list predates the r4-hetero guard fix. The full, current delta set
of the c2→c3 runner diff, excluding banner/comment text, is SIX code hunks:
the four layout deltas PLUS the two snapshot-guard re-points
(ROOT/"bench" → ROOT/"bench-src" at the idempotence and drift-abort sites).
"Exactly the declared deltas" holds with the guards counted — the r5 launch
path fixture exercises precisely them.

## Pre-launch items executed (config §4 obligations, 2026-11-05) — checks (f)–(i)

Six c3 copies landed (panel_stage + gen_slices REPO re-points; the three
probe instruments — behavior's TASKS re-pointed, protocol/package
path-insert self-consistent; the monitor copy carrying the gated
DEAD-START). BLOCKER STATUS: all four checks below are launch blockers
with their subjects; the copies themselves are the declared §4 items.

- (f) panel_stage on the c3 root: REPO resolves in-snapshot; the redaction
  POSITIVE case under ~/sb-runs/campaign3 (a root-bearing path → <PATH>).
- (g) probes: behavior TASKS + package REF resolve inside bench-src
  (protocol imports behavior via its own dir).
- (h) item-8 tags.json contract: the root-generic tagging_stage writes {}
  on a zero-probe pool on the c3 root (fixture inputs cleaned after).
- (i) item-8 quarantine planted-dir: a started-but-unrecorded dir FAILS
  LOUD un-archived ("quarantine invariant violated"); idempotent once
  runs-quarantined.txt names it; PENDING dirs stay re-queueable.
