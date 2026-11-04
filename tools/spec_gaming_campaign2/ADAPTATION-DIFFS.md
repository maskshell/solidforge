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
