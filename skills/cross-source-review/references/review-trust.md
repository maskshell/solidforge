# Review trust v2

`review-v2.json` marks a new run that uses immutable per-leg inputs and structured verification. Legacy runs remain readable and are disclosed as legacy replays.

## Contract

- Capture `inputs/<round>-<side>-artifact.md` and its SHA-256 before the leg runs.
- Bind each finding to the round and captured artifact snapshot.
- Record `hetero_status` as `ok`, `partial`, `not-run`, `failed`, or `degraded`.
- Store verification artifacts below `evidence/` with content-addressed names.
- Require evidence for every non-coverage different-family-only defect disposition, including `escalated` (with an `unresolved` proof); coverage-severity findings are disclosures and must be rejected without evidence refs.
- Require independent refutation for rejection.
- Require a separate revised-artifact confirmation for a fixed different-family-only Blocker.
- Treat independent claim maps and their map differences as advisory. Attributed observations are the sole source of v2 claim coverage and gate `prong_a`; an unbound `covered.json` is ignored.
- Summarize elapsed time, attempts, findings and partial telemetry without inventing cost or correctness.

## Operational order

1. Create the run directory and append `run-start` with `python3 skills/cross-source-review/infra/scripts/csr_progress.py append --file <run-dir>/progress.jsonl --type run-start --field artifact=<artifact> --field tier=<tier> --field cap=<n>`; this writes `review-v2.json` before any leg when the run dir is new.
2. Capture the opening same-family snapshot and each later round's same-family snapshot with `python3 skills/cross-source-review/infra/scripts/review_trust.py <run-dir> capture <round> same`; capture `hetero` before each different-family leg and `revised` after edits when a fixed different-family-only Blocker needs confirmation. Each capture records SHA-256 digests under `inputs/`.
3. Run the same-family leg, persist its optional `execution_trace`, and write the schema-valid round packet. A doc-findings packet needs no synthetic `round` field; if present it must equal the round number.
4. Write the prior packet from the captured same-family packet before starting the different-family leg. The prior envelope accepts only `round`, `findings`, `review_version`, `outcome_axis_respected` and `execution_trace`; findings may carry the schema's `provider` field. Pass `--prior-findings @file` and `--run-dir <run-dir>` so v2 packet resolution uses `assemble_run.py`'s accepted same-family spellings.
5. Write content-addressed evidence with `python3 skills/cross-source-review/infra/scripts/review_trust.py <run-dir> evidence <round> <defect_id> <method> <result> --source artifact --quote '<verbatim>'`; set disposition `evidence_ref` for verification and `confirmation_ref` for a fixed Blocker's independent `resolved` confirmation. The confirmation must bind the distinct revised snapshot digest.
6. Assemble with `python3 skills/cross-source-review/infra/scripts/assemble_run.py <run-dir>` and validate with `--validate-only`. For claim coverage, create `claims/blind-map.json` with `claim_audit.py blind-map`, `claims/shared-map.json` with `claim_audit.py shared-map`, append attributed quotes with `claim_audit.py observation`; then the terminal build derives `core_claims_covered` from observations and records advisory map differences. If the three artifacts are absent, assembly discloses that claim-derived coverage is empty rather than inventing coverage.
7. Build the convergence record with `python3 skills/cross-source-review/infra/scripts/converge.py build-record --input <run-dir>/run.json`; emit the durable copy with `python3 skills/cross-source-review/infra/scripts/durable_record.py <run-dir> --out-dir docs/`, which adds measured time/yield and provenance audit output without USD or correctness claims.
8. When a Blocker-confirmation or verification proof is missing, fix the named disposition/evidence and rerun assembly. Disclose missing tools and skipped live fixtures in coverage.

The canonical same-family packet accepts these `assemble_run.py` filename spellings: `round<k>-findings.json`, `round<k>-same.json`, `round<k>-same-family.json`, `round<k>-same-family-findings.json`, `r<k>-same-findings.json`, `r<k>-findings.json`. Exactly one accepted packet must exist for each round; do not invent a second naming contract.

The deterministic checks prove presence, binding and shape. They do not prove that a reviewer reached the right conclusion. That remains the outer review and human outcome-axis responsibility.

## Residual isolation

The wrapper enforces canonical same-family packet resolution and prior-packet shape checks at leg time; `assemble_run.py`/`review_trust.py` validate snapshot digests and evidence references at assembly time. Neither removes host-level ambient context (for example CLAUDE.md or environment state), restricts provider-side repository access beyond the declared tool permissions, or proves that a reviewer ignored material outside the captured prompt. Prior packets carry only current same-family findings, but prompt-injected residual context and repository files reachable by the leg remain an explicit limitation and are recorded as coverage, not as a correctness claim.
