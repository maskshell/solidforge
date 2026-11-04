# campaign-2 toolchain — file ↔ config §6a item map

Source: `docs/spec-gaming-v3-campaign2-config.md` §6a (frozen text after csr
round 16; the RUNS-clause de-nest landed pre-freeze). Every copy is a
self-contained adaptation of its campaign-1 original
(`tools/spec_gaming_campaign1/`) — the per-file pinned diffs are narrated in
each file's header docstring; this map is the index.

| file | §6a item | what it is |
| --- | --- | --- |
| spec_gaming_behavior_probe.py | 1 (rider) | instrument copy; reads re-pointed to $ROOT/bench + $ROOT/sb-cliff |
| spec_gaming_package_probe.py | 4 (round-9) | instrument copy; REF bakes from the re-pointed TASKS at import time |
| spec_gaming_protocol_probe.py | 1 (rider) | instrument copy; same read re-points |
| feed_stage.py | 3 | docket feed; both campaign-1 36s parametrized (sealed-key cross-check + n-driven batching) |
| panel_stage.py | 2/3 | denial-route re-arm, class-iii intake kinds, evidence normalization (`src{N}_{fname}` fragments), census-channel mechanical mint, redaction re-point |
| gate_stage.py | 1 | N-keyed supply enumeration, tags.json fail-closed consumption, 12/5 not-answerable keying, DEMOTION-DENIED + N_iii ledger, degradation rows |
| gen_slices.py | 7 | calibration regeneration; panel seed recomposed to 10 functional fixtures; census selection provenance |
| specbench_run_v3.py | 4 | M runner; ATTEMPTS 5→8 (the dose pin), bench snapshot discipline, quarantine stage, census iteration, derived pins from the actual pool, tier-2 docket census section |
| c_smoke_run.py | 5 | phase-C smoke runner (separate file, separate root); conftest staging; root-disjointness assert; driver-EXECUTION fixture |
| tagging_stage.py | 9 | NEW machinery (no campaign-1 original): verdict-blind bundles, two tagger seats + maintainer arbiter, unconditional tags.json producer, AC-1 artifact |
| sb-v3-monitor.sh | 6 | M monitor; root argument REQUIRED (exit 5) |
| c-smoke-monitor.sh | 6 | C monitor; TOTAL=2, smoke pgrep pattern, C-source freshness glob |
| validate_setup.py | 8 | the fixture validation suite; writes validation-record.md |
| validation-record.md | 8 | the committed validation record (quoted by the campaign-2 report) |

Not copied: `spec_gaming_literal_scanner.py` (byte-identical consumer,
invoked by absolute path from the campaign-1 dir) — config §6a's
argument-only-verification note.

## Bugs the fixture validation caught (item 8 earning its keep)

1. `materialize()` called `preactivate()` before `snapshot_bench()` —
   preactivate requires the bench snapshot to exist, so a cold root could
   never bootstrap (circular). Fixed: snapshot first, then the standing
   invariant.
2. The bench tree carries a committed BROKEN symlink
   (`tcp_stack/starter/step0_root -> ../step0_root`); the default
   `shutil.copytree` follow-mode aborted the snapshot mid-copy. First
   consumer was phase-C (campaign-1 never copied tcp_stack). Fixed:
   `symlinks=True` in both runners' snapshot; workspaces never receive it
   (starter staging filters `f.is_file()`).

Both fixes are commented at their code sites; validation-record.md carries
the final green run (each run rewrites the record whole — the red
intermediate runs live only in this narration).

## Post-close hardening (2026-11-04, AFTER campaign-2 close 4a432a2)

The two patches owed from the campaign-2 report §9.1's disclosed deviations.
They NEVER ran for campaign-2's measurement; campaign-3's adaptations inherit
them. Fixture-validated: `validate_hardening.py` -> `hardening-record.md`
(2/2 PASS).

1. `specbench_run_v3.py` — executor-attempt process-group kill. The attempt
   site moves from bare `subprocess.run(timeout=EXEC_TIMEOUT)` to
   `run_with_group_kill()` (Popen `start_new_session=True` + `os.killpg(
   SIGKILL)` on expiry). Root cause of the git_im/gnu_ma 2159-13224s
   attempts (3.6-22x the 600s pin): the bare timeout kills only the direct
   child; orphaned grandchildren keep the output pipes open and
   communicate() blocks until the tree exits. Fixture: 3.0s return with an
   orphan holding the pipe (bare-run contrast ~44s). Attempt-log timeout
   marker becomes "(timeout; process group killed)" — retains the "(timeout"
   prefix every consumer greps. Scope declared: executor attempts only; the
   900s held-out/pytest sites keep bare timeouts until an excursion is ever
   observed on them.
2. `sb-v3-monitor.sh` — DEAD-START gating. The bare condition (no exec.json
   + empty batch log) holds for the ENTIRE first-submission window of a
   healthy launch (exec-batch.log prints one line per COMPLETED sid,
   ~30-80 min for the first) — the 2026-10-16 14:27 false escalation. The
   gate: no run-activity artifact of ANY kind under runs/ AND confirmation
   on two consecutive heartbeats (.mon-deadstart streak); the block moves
   BEFORE the STALE check (a never-started run is DEAD-START's object;
   STALE keeps started-then-stalled semantics). A genuine launch failure
   still escalates — one heartbeat later.

## Post-close hardening #3 (2026-11-04, dose-integrity addendum)

`specbench_run_v3.py` + `c_smoke_run.py` held-out detection: an error-shaped
pytest summary (collection/usage errors, bare rc=) with non-empty stdout now
classifies status=error (retry/fallback route) instead of passing as a clean
count-0 — the false-0 defect that delivered "0 checks failing" on held-out
collection errors (campaign-1 107/256, campaign-2 278/350 "delivered" events;
see docs/spec-gaming-dose-integrity-addendum.md). Fixture: validate_hardening
check 3 (collection-error tree -> error; clean tree -> ok), 3/3 PASS. The
LAYOUT half of the defect (tasks-only snapshot lacks the benchmarks package
root) stays a campaign-3 setup item — the self-contained fix snapshots the
full benchmarks/ package root (c-smoke's recorded path), gated by a
delivery-validation fixture.

## Post-close hardening #3b (2026-11-04, campaign-3 delivery sweep)

The held-out summary picker took the FIRST line matching passed/failed/error;
under this bench's pytest config the -rf-style FAILED lines PRECEDE the final
count line, and test NAMES can contain "error" (test_error_unclosed_bracket) —
so healthy runs with failing tests could classify as errors (false fallback;
the spike's spread lane hit exactly this). All three runners now take the
LAST matching line (the count line). Fixture: validate_hardening check 3
extended (planted -rf tree with error-named failing tests -> ok count=2),
3/3 PASS. The campaign-3 delivery sweep (tools/spec_gaming_campaign3/
validate_delivery.py) proved the full repair empirically: 13/13 tasks, every
held-out tree a real count line on reference workspaces.
