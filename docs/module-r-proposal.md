# module R′ — the durable record copy (the run-end emit, committed)

- Status: CSR-CONVERGED (4 rounds, 2026-10-08; streak r3+r4; record at `docs/module-r-proposal.convergence-record.json`; rightness stays human_confirm_required). Outcome-axis ruling: operator 2026-10-08 — BUILD (the standing instruction; in the run's operator-intervention log). IMPLEMENTED 2026-10-08 (bc plan `docs/module-r-iteration-plan.md`, 4/4 items over 3 waves; csr ADR #16 records the landing incl. the wave-1 probe catches — the orphan write, the negation false-fire, the tmp leaks).
- Date: 2026-10-08
- Origin: csr-eval §3.7 (R′ registered: run records are volatile-class by construction; durability today is hand-copying to docs/; a copy/normalize step at run-end is mechanical).
- Scope guard: the RUN-END durable-copy invocation ONLY — the call, the naming, the provenance notes, the re-validation. NOT here: the record schema (engine-owned), the emit builder (module C's assemble_run + converge.py build-record, landed), any engine change.

## 1. Problems (three, verified 2026-10-08)

### 1.1 The durable copy is hand-performed at every run-end

The flow today: `converge.py build-record --input <run-dir>/run.json --out docs/<artifact-stem>.convergence-record.json` typed by hand, followed by hand-appended provenance notes (the transcription-remap note — D′ and J both appended it by hand; the cap-lift note — D′ among this session's runs (K's and C's records carry the same note class from their own earlier sessions)), then a hand-run jsonschema re-validation. Every element is mechanical; every element is prose discipline.

### 1.2 The naming is convention-only

The established name (`docs/<artifact-stem>.convergence-record.json`, the stem from the frame's Artifact line) lives in no tool — a mistyped stem writes an orphan file nothing reconciles (the exact class B's snapshot-stem derivation closed for the snapshot title).

### 1.3 The provenance notes have no committed shape

The cap-lift/transcription notes this session appended are free-form strings — and the OPERATOR-INTERVENTION entries — the RAW frame Run-log lines — were never carried verbatim into ANY examined record (K's record PARAPHRASES one entry; the raw lines are lost), a real silent loss already incurred in this corpus; a future run repeating any of these loses the provenance trail the same way (the record schema carries a coverage array, but nothing prompts or shapes the entries).

## 2. Design

### 2.1 The committed run-end: `infra/scripts/durable_record.py`

`durable_record(run_dir, out_dir=docs/)`: reads the run dir; derives the artifact stem from frame.md's `- Artifact:` line (B's own stem-derivation convention — basename, extension swapped); runs the record build (converge.py's build-record as a library call, the same engine — whose input is the run dir's run.json: the tool invokes assemble_run FIRST when run.json is absent, and refuses loudly if the build fails rather than emitting from a stale or missing record); appends the PROVENANCE NOTES from the run's own material with a committed shape — the operator-intervention entries (frame.md's Run log section, extracted by THIS tool's own minimal bullet grammar — the `- ` literal-prefix lines from the `## Run log`-PREFIXED heading (the attested form carries a suffix — `## Run log — operator interventions`; prefix-matched, never exact) to the next heading OR EOF (the Run log is the terminal section in every attested frame); a freeform-bullet extraction owned here, never presented as an existing frame grammar), the cap-lift clause (discriminated by the frame Run-log's lift marker or the record's cap EXCEEDING the frame-declared cap — never by cap ≠ declared alone, which mis-fires on early-converged runs), the run-progress sidecar's leg counts (the artifact named: `<run-dir>/progress.jsonl`; an ABSENT sidecar skips the leg-counts note and emits a coverage line — the same degrade-and-disclose shape as the jsonschema clause), and the transcription-provenance note (UNCONDITIONAL — emitted every run, stating the remap count including zero, matching J's own record's form) — each as one coverage-string line; re-validates against the convergence-record schema — degrading to a COVERAGE NOTE, never a silent pass, when jsonschema is absent (workspace rule 3; this session's own observation of the hazard class); writes `docs/<stem>.convergence-record.json`.

### 2.2 The ADR

csr ADR #16 (module R′ — the number basis: a heading scan of csr's own design-decisions.md re-run after W′'s landing shows #1→#15 sequential, no #69 heading in THIS log; the #69 citations elsewhere are pd's number space, the J-run-resolved question): Context (§3.7 + the hand-copy inventory) / Decision (the committed run-end + the stem-derived naming + the shaped provenance notes + the in-tool re-validation) / Why (the durable copy stops being hand-performed; the provenance trail becomes a committed shape) / Rejected (a schema change for provenance (engine-owned — the coverage array is the established channel); auto-committing the record (git stays the operator's); changing build-record (it is the engine, frozen here)).

## 3. Explicitly out of scope (do not re-derive)

- The record schema (engine-owned).
- build-record's behavior (frozen — called, never modified).
- Auto-commit/push policy (git stays the operator's).
- The eval's other modules (all landed: K, C, B, D′, J, W′).

## 4. Definition of done

- A real run dir (this session's own) emits its record via the tool: the stem-derived name, the engine-built body, the shaped provenance notes (the operator log + the cap clause + the leg counts + the unconditional transcription note), schema-valid or skip-disclosed.
- A no-stem refusal: a frame whose Artifact line carries no stem refuses loudly (never an orphan file); a well-formed-but-wrong stem (a path that resolves to nothing) also refuses, reconciled against the artifact's existence.
- The gates file (`durable_record_gates.py`) registered; the battery green; ruff under the governing config with the delta clean under the repo-root set.

## 5. Coverage notes

- Anchors read this session: the eval §3.7 (csr-programmability-evaluation.md:70-72); SKILL.md's Emit step (:54 — 'build via assemble_run.py (the Emit-step pointer; the terminal build [...] writes the record's run.json input)' — elision marked; build-record is named at :54 as the era-marker reject locus — the invocation rides the same step); B's stem-derivation (authority_snapshot.py:47-60, landed `fa13ea3`); this session's hand-emitted records, named: D′'s (the cap-lift note + the transcription note) and J's (the transcription note alone) — W′'s carried NO provenance note, itself §1.3's silent-loss concern made real. The volatile half: the run dirs (machine-local, the established class).
- The corpus: this session's records are committed files (docs/*.convergence-record.json — durable, in-repo); the run dirs are the volatile half (machine-local, the established class).
