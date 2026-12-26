# Claim audit

`infra/scripts/claim_audit.py` provides the AC-7 offline claim-trust seam.

## Contract

Call `collect(run_dir, core_claims, rounds, terminal)`. It returns a JSON-ready dict containing:

- `covered`: claims with at least one attributed observation.
- `observations`: validated round, side, quote, and digest records.
- `blind_map` and `shared_map`: the independent pre-share map and later shared map.
- `map_differences`: `only_blind` and `only_shared`; differences are advisory only.
- `coverage_note`: explicit derivation and limitation disclosure.

`rounds` must be the assembled list of round objects. Each round requires `same_findings`, `hetero_findings`, a valid `hetero_status`, and `inputs.same` with `artifact_sha256`. `inputs.hetero` is optional. Authority digests are optional.

## Durable inputs

All claim artifacts live under `<run>/claims/`:

- `blind-map.json` records `opening_artifact_sha256` and the fresh independent map.
- `shared-map.json` records the map made after shared claims are available.
- `observations.jsonl` records one attributed observation per line.

An observation requires `claim`, one-based `round`, `side` (`same` or `hetero`), `quote`, and the captured artifact digest. If an authority digest is bound for that leg, the observation must carry the matching digest. The quote must occur verbatim in `<run>/inputs/<round>-<side>-artifact.md`.

The collector raises `ValueError` for missing or malformed maps, invalid round data, absent snapshots, digest mismatches, unknown claims, duplicate observations, and quotes absent from captured artifact text. It never treats `covered.json`, findings, or a map alone as coverage.

## Offline CLI

Create the blind map after capturing the opening same-family snapshot:

```bash
python3 skills/cross-source-review/infra/scripts/claim_audit.py blind-map RUN --claims '["C1 — claim"]'
```

After the shared map is available, write it explicitly:

```bash
python3 skills/cross-source-review/infra/scripts/claim_audit.py shared-map RUN --claims '["C1 — claim", "C2 — later claim"]'
```

Append an observation only after the real leg returned an artifact-grounded quote:

```bash
python3 skills/cross-source-review/infra/scripts/claim_audit.py observation RUN \
  --claim 'C1 — claim' --round 1 --side same \
  --quote 'verbatim artifact text' --artifact-sha256 SHA256
```

The CLI performs no provider calls. The caller owns the fresh independent mapper and must preserve its returned map and opening artifact binding before sharing claims with later legs. `assemble_run.py` checks all three files together on every v2 build when any claim artifact is present; a partial set refuses loudly. An absent set is allowed and disclosed in coverage, leaving claim-derived coverage empty rather than inventing coverage. The durable record carries `claim_audit` and converts any map differences into an advisory coverage note.
