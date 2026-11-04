# module W′ — iteration plan

- Status: blueprint-crafting input, authored from a CLOSED authority
- Authority: `docs/module-w-proposal.md` (csr-converged 2 rounds, streak r1+r2; record `docs/module-w-proposal.convergence-record.json`; outcome-axis BUILD, in the run's operator-intervention log). This plan ONLY sequences and gates the proposal's §2 + §4.
- artifact_type: iteration-plan (constraints-profile per bc `constraints.json`)

## 1. Work items

| id | title | scope | source |
| --- | --- | --- | --- |
| MW1 | `ingest_hetero.py` — the committed ingest | reads the result-JSON path; validates the envelope (the FIVE keys it reads of the wrapper's nine-key result — verdict/findings/coverage/degraded/provider_runs); kind via the packet check's duplicate-pinned enum, severity via the schema half (jsonschema-dependent, skip-capable with the same disclosure); writes `round<k>-hetero.json` (the established shape: round/source/findings + the wrapper's own verdict/degraded/coverage carried); the happy path appends NOTHING to the sidecar (the wrapper's own leg-end is the owner, :1741-1744); the failure branches append a `hetero-leg-end` event CARRYING the failure cause (§2.2's pinned type — never a new event name; the established scans count leg-end events) | §2.1, §2.2 |
| MW2 | SKILL.md:49's clause + the disconnect registration | :49 gains ONE clause naming the --no-stream branch (the flag, the identical top-level shape, the ingest's mode-blindness); the ingest pointer (the parse step's committed tool) rides the same clause; disconnect_check's row for ingest_hetero.py (MW2's OWN artifact registration — the gates file's battery row rides MW3, its creator) | §2.2, §4 |
| MW3 | `ingest_hetero_gates.py` — the family block + the battery registration | the happy path (a real envelope → the round file in shape; the wrapper's leg-end asserted present + the ingest's append absent); the fail-fast branch (non-zero exit/empty stdout → wrapper.stderr's cause surfaced, no round file, the failure event); the sync-fallback + --no-stream envelopes parse identically (synthesized fixtures); the FOURTH branch (a bad kind refuses at ingest — no round file, the failure event carries the key/value, the round stays open); the severity-skip disclosure family (jsonschema absent → the disclosed skip, never silent); the jsonschema-PRESENT bad-severity refusal family (refuse at ingest, no round file, the failure event carries key/value, the round stays open); the TRUNCATED-ENVELOPE family (a synthesized missing-key envelope refuses at ingest — no round file, the failure event carries the offending key, the round stays open — the module's motivating §1.3 class); the gates file's battery-list registration (the creator registers) | §4 |
| MW4 | csr ADR #15 + end-to-end | ADR #15 per §2.3's payload (the number basis stated); the battery green; ruff the repo-root set | §2.3, §4 |

## 2. Complexity tiers

| tier | items | basis |
| --- | --- | --- |
| M | MW1, MW3 | the envelope validation + the four-branch topology; the family matrix |
| S | MW2, MW4 | one clause + registrations; one ADR + the end-to-end |

## 3. Dependency edges and DAG

- MW1 → (none)
- MW2 → MW1 (prescribes the finished tool)
- MW3 → MW1 (tests it)
- MW4 → MW1, MW2, MW3

```
wave 1:  MW1
wave 2:  MW2 → MW3        (overlapping file: both touch SKILL.md (:49's clause vs :106's battery row) — DISJOINT regions, serialized; the distinct-files claim withdrawn at the final check)
wave 3:  MW4
```

## 4. Per-iteration definition of done

- MW1 done when: a real envelope ingests to the established round-file shape; the KIND and (jsonschema-present) SEVERITY refusals both fire pre-write; the severity skip disclosed when jsonschema absent; no happy-path sidecar append.
- MW2 done when: the :49 clause grep-verified (the --no-stream branch named + the ingest pointer); the disconnect row resolves (MW2's own artifact).
- MW3 done when: every family green over synthesized fixtures (no volatile originals); the battery row resolves (the file exists, MW3 created it).
- MW4 done when: ADR #15 landed with the number basis; the battery green; the delta ruff-clean under the repo-root set.

## 5. Phase acceptance gates

- G1 (after wave 1): the happy path + the fourth branch demonstrable on a scratch envelope.
- G2 (after wave 2): the SKILL grep + the families green.
- G3 (MW4): the full battery in one pass.

## 6. Risks and mitigations

| risk | mitigation |
| --- | --- |
| Envelope-shape drift from the wrapper's real output | the five keys validated are the wrapper's OWN stamped keys (read from the landed script at implementation time); the fixtures synthesized FROM the wrapper's real outputs, never copied volatilely |
| Double-append on the happy path | the no-double-append family asserts the ingest's absence |
| The severity-skip degrading silently | the skip-disclosure family (jsonschema absent → the note, never silence) |

## 7. Out of scope (carried from proposal §3)

- The wrapper's output contract (frozen; the ingest is a consumer).
- The spawn side (module J, landed).
- Any converge.py change.
- Auto-retry policy.

## 8. Cross-cutting tasks

- RED LINE #1: post-write grep verification after every edit
- RED LINE #2: one outer code-review per wave
- ruff under the governing config per code item; the delta clean under the repo-root set at MW4

## 9. Facade impact assessment

User-visible capability introduced: none (the ingest is orchestrator-facing; the round file's name and shape unchanged). Facade sites: README/USER_GUIDE — no edit warranted (stated); install.md — no enumeration beyond the battery list (MW3 — the creator registers; the wave-2 reassignment propagated); GitHub About — no change.
