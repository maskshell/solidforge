# module W′ — the wrapper-output ingest (the different-family leg's result parsing, committed)

- Status: CSR-CONVERGED (2 rounds, 2026-10-08; streak r1+r2 — the corpus's fastest alongside module B; record at `docs/module-w-proposal.convergence-record.json`; rightness stays human_confirm_required). Outcome-axis ruling: operator 2026-10-08 — BUILD (the standing instruction; in the run's operator-intervention log). IMPLEMENTED 2026-10-08 (bc plan `docs/module-w-iteration-plan.md`, 4/4 items over 3 waves; csr ADR #15 records the landing).
- Date: 2026-10-08
- Origin: csr-eval §3.5 (W′ registered: the happy path + the branches SKILL.md:49 prescribes + one wrapper-side branch it does not name).
- Scope guard: the RESULT-JSON ingest ONLY — parse, validate, round-tag, merge into the round store + sidecar counts. NOT here: the wrapper's own output contract (frozen), the spawn side (module J, landed), the engine (converge.py).

## 1. Problems (three, verified 2026-10-08)

### 1.1 The ingest is narration-prescribed and hand-performed every round

SKILL.md:49 prescribes the PARSE (the result JSON from the task's output file — stdout carries ONLY the result, with `provider_runs[]` stamped in it); per the eval §3.5's registration, the extract/tag/merge that follows — findings/coverage/degraded/verdict extracted, the round tagged, merged into the round store (`round<k>-hetero.json`) + the sidecar's counts — is hand-performed every round. Every step is mechanical parsing of an already-clean JSON the wrapper emits — and every step is prose discipline today.

### 1.2 The failure branches are split across two documents — and one is named nowhere

:49 prescribes the non-zero-exit/empty-stdout case (read `<run-dir>/wrapper.stderr` for the pre-leg fail-fast cause: missing token / unknown profile) and the harness-lacks-background synchronous fallback. The wrapper's OWN `--no-stream` mode (a single end-of-run envelope, no incremental telemetry — the documented FALLBACK if a CC upgrade breaks the stream-json surface) is a third branch SKILL.md names NOWHERE: a run whose output arrives as a single end-of-run envelope — a LAUNCH/telemetry difference, never a parse difference (§2.2) — and the prescription gives the operator no route for it.

### 1.3 Nothing validates the parsed shape before it enters the round store

A truncated or malformed envelope hand-parsed on a tired round writes a junk round file with NOTHING catching it before the round-store write (post-D′, the packet check catches bad KINDS at the round's own validate call — but the envelope's shape, and every non-kind field, ride uncovered until the terminal build; the emit-bound drift class D′ closed for dispositions, still open for the hetero result envelope itself).

## 2. Design

### 2.1 The committed ingest: `infra/scripts/ingest_hetero.py`

`ingest_hetero(run_dir, result_path, round_no)` — reads the result JSON (the task's output file); validates the envelope (the FIVE keys the ingest reads — verdict/findings/coverage/degraded/provider_runs — of the wrapper's own nine-key top-level result; the ingest never claims the other four); extracts the round entry; writes `round<k>-hetero.json` (the established name, the shape the builder's scan already routes); leaves the happy-path `hetero-leg-end` event to the WRAPPER (it appends the event itself, unconditionally per provider, hetero_doc_review.py:1742 — the ingest never double-appends); the ingest's own sidecar append is FAILURE-branch-only, where no leg-end exists. The findings' KIND passes the packet check's own duplicate-pinned enum (reused, never re-derived); the SEVERITY half rides the schema half's jsonschema dependency and is SKIP-capable when jsonschema is absent (the packet check's own disclosed skip — same behavior, same disclosure).

### 2.2 The three branches, each loud

- NON-ZERO EXIT / EMPTY STDOUT: read `<run-dir>/wrapper.stderr`, report the fail-fast cause loudly (missing token / unknown profile — the pre-leg classes), write NO round file, append a `hetero-leg-end` carrying the failure; the round stays open for retry (the session's own rc143/token-rotation history is the corpus witness).
- THE SYNC FALLBACK (harness lacks background): the same result JSON, synchronously produced — the orchestrator writes the tool result's JSON span to a file and passes THAT path (the ingest takes a path, never a live stream — mode-blind by design, stated); the branch is the LAUNCH mode, not a parse mode.
- `--no-stream` (the un-named third branch): a single end-of-run envelope with the SAME top-level shape — the ingest accepts it, and SKILL.md:49 gains the branch (one clause, the flag's name + the identical-shape statement). The envelope-vs-stream difference lives in provider_runs' telemetry richness, never in the top-level keys the ingest reads.

### 2.3 The ADR

csr ADR #15 (module W′ — the number basis: csr's own log runs #1→#14 after module J's landing; the #69 citation in SKILL.md is a cross-log reference into pd's number space per ADR #14's resolved clause (that clause adjudicated #69 specifically; #52/#61/#62 predate this log's own numbering and live in the sidecar/observability lineage — cross-references, not this log's slots)): Context (§3.5 + the three branches) / Decision (the committed ingest + the envelope validation + the sidecar event + the :49 clause) / Why (the round store's hetero entries stop being hand-parsed; the failure routes stop being split across documents) / Rejected (validating the wrapper's output contract itself (frozen — the ingest validates the CONSUMER side); re-deriving the kind enum (the packet check's own); auto-retry on failure (the round stays open — retry is the orchestrator's call)).

## 3. Explicitly out of scope (do not re-derive)

- The wrapper's output contract (frozen; the ingest is a consumer).
- The spawn side (module J, landed `ea8d389`).
- Any converge.py change.
- Auto-retry policy (the round stays open; the operator/orchestrator decides).

## 4. Definition of done

- The happy path: a real result JSON ingests → the round file written in the established shape; the WRAPPER's own single hetero-leg-end asserted present and the ingest's append asserted ABSENT (no double-append); the counts read from that event.
- Each failure branch: the fail-fast cause surfaced from wrapper.stderr loudly, no round file, the sidecar carries the failure; the sync-fallback and --no-stream envelopes parse identically (asserted over synthesized fixtures).
- The validation-refusal route, named as the FOURTH loud branch: a bad kind/severity refuses AT INGEST — no round file written, a sidecar failure event carrying the offending key and value, the round stays open (the same openness as the fail-fast branch).
- SKILL.md:49's clause landed (the --no-stream branch named); the gates file (`ingest_hetero_gates.py`) registered; the battery green; ruff under the governing config with the delta clean under the repo-root set.

## 5. Coverage notes

- Anchors read this session: SKILL.md:49 (the launch + poll + parse prescription); the wrapper's `--help` (the --no-stream clause: "single end-of-run envelope, NO incremental telemetry [...] The documented FALLBACK"); the eval §3.5 at csr-programmability-evaluation.md:63-65; the session's own hetero legs as the live corpus (basis: leg-end events per run dir at authoring time — D′ 18, J 5, this run's r1: a point-in-time reading).
- The corpus fixtures: this session's `round<k>-hetero.json` files + `wrapper.stderr` (machine-local volatile evidence, re-derivable on this machine at an instant — the gates use SYNTHESIZED fixtures, never the volatile originals).
