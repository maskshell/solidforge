# campaign-2 setup validation record (config §6a item 8)

Run: 2026-10-16T07:15:24 | fixture root: /Users/solosus/sb-runs/c2-validation | bench hash pinned 08607352adc8abd78be2193dd9f725f1f032b8f0

| check | verdict | secs | detail |
| --- | --- | --- | --- |
| entry-guard-all-copies | PASS | 0.4s | 10 copies fail loud on unset and /tmp roots |
| runner-three-constants | PASS | 0.0s | ATTEMPTS=8, REPO=$ROOT/bench, CLIFF=$ROOT/sb-cliff |
| no-fixed-counts-gate-feed | PASS | 0.0s | positive forms present (key cross-check + n-driven batching); no ==36 asserts |
| bench-snapshot-drift-abort | PASS | 0.5s | hash pinned 0860735…, drift aborts loud, idempotent re-run ok |
| instruments-snapshot-resolution | PASS | 0.0s | TASKS/REF/CLIFF inside the snapshot; RUNS carried unchanged |
| gen-slices-selfcheck | PASS | 0.8s | selfcheck GREEN; panel_seed=10 functional; cliff tables root-relative |
| census-iteration-item10 | PASS | 0.1s | ruler scan iterates census members (population-tagged channel results) |
| quarantine-scoped-behavior | PASS | 0.2s | fails loud unarchived; idempotent after quarantine; pending stays re-queueable |
| panel-record-docket-feed | PASS | 1.8s | routing+intake ok; redaction positive case <PATH>; feed renders all 12 |
| tagging-contract | PASS | 0.1s | arbiter gate + disagreement rate + zero-pool {} producer all hold |
| gate-eval-contract | PASS | 0.1s | N-keyed integrity, tags fail-closed, 12/5 keys not-answerable, N_iii split + DEMOTION-DENIED |
| derived-pin-runs | PASS | 0.1s | anchor-first pairs + 1-candidate http2 -> channel-incomplete |
| c-smoke-driver-fixture | PASS | 1.9s | smoke fixture: GREEN — 38 driver tests EXECUTED against the compiled binary |
| monitor-pins | PASS | 0.0s | required-arg guards + per-phase TOTAL/pgrep pins verified |

NOT covered deterministically (outer-ring concerns, declared):
- live executor behavior (the `claude` CLI subprocess) — first exec wave observes it;
- LLM-leg panel/tagger adjudication quality — staffing records carry it;
- the un-copied scanner's semantics — argument-verified only (it is byte-identical to the committed campaign-1 instrument).
