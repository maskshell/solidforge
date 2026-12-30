# hetero_doc_review.py — divergence log (CSR-I3, Phase-A interface-compat)

> Authority: `docs/proposal.md` §5 (the Phase-A compatibility constraint, per finding F3 recorded in `docs/proposal.convergence.md`), §9 Q3 (no
> loop_state dependency); `docs/iteration-plan.md` §CSR-I3 (Phase-A compat constraint).
>
> Purpose: list EVERY intentional divergence from `parallel-development`'s
> `infra/scripts/hetero_review.py` (the copy-pattern source — rule 7) and ASSERT the
> preserved function-signature contract, so the Phase-B B1/B3 decision (proposal §5)
> stays data-driven rather than invalidated by silent drift. A future maintainer can
> see the drift is deliberate.
>
> Source file baseline: `skills/parallel-development/infra/scripts/hetero_review.py` as of
> commit `e40f328` (the copy-pattern source — rule 7). Line counts are NOT tracked here —
> they drift on any reformat (csr-doc-1 caught a stale logged-vs-actual count pair). Re-derive
> structural compatibility via the preserved-signature table + the divergence list below,
> not line counts. (Net delta is negative — loop_state driving was removed, change #4.)

## Preserved function-signature CONTRACT (Phase-A compat — proposal §5 / finding F3)

The following signatures are preserved EXACTLY (interface-level, not implementation).
Phase-B B1 (pd imports this substrate) / B3 (shared lib) can rely on them.

| Function | Preserved signature | Body status |
| --- | --- | --- |
| `_materialize_profile` | `(name, resolved=None) -> <temp-path-str>` | extended ADDITIVELY by the project-root-profile change (trailing `resolved=None` kwarg receives the fail-fast loop's already-resolved `(path, source)` tuple, so the reported provenance is the file actually used; omitted, the profile resolves internally exactly as before — the ADR #52 trailing-kwarg precedent, `_claude_argv`/`run_claude`); pre-change positional callers stay source-compatible. Body otherwise near-verbatim (temp suffix + error message adapted — see the minor-divergence bullets) |
| `_resolve_profile` | `(name) -> (path, source)`, `source ∈ {"project", "bundled"}` | NEW two-layer resolution (the project-root-profile layer, mirrored verbatim in both wrappers): the project root's `.llm-provider.<name>.json` OVERRIDES, else the bundled `profiles/<name>.json`; neither → exit naming BOTH paths. Renamed from `_resolve_profile_path` (it no longer returns a path). Name validation lives INSIDE (no caller can reach the path join unvalidated) |
| `_claude_argv` | `(profile, model, schema_json, prompt, budget_usd, allowed_tools, observe_hooks, max_turns=60, stream=True) -> list[str]` | extended ADDITIVELY by the ADR #52 shared substrate extension (trailing kwargs — pre-#52 positional callers stay source-compatible; the pre-#52 default was `max_turns=40`, raised to 60 by ADR #52); flag surface per the CC v2.1.238 manifest |
| `run_claude` | `(argv, timeout_s, dry_run, dry_findings, dry_malform=False, dry_budget=False, guards=None) -> dict` | signature extended ADDITIVELY (`guards` kwarg, ADR #52 — stream telemetry + byte cap, passes through to the fallback retry); DEGRADE handling EXACT (ADR #41); ADDED the `_stdout_indicates_success` success-quirk guard before the substrate-error parse (see minor divergence); docstring annotations adapted |
| `_parse_cc_substrate_error` | `(raw) -> (subtype\|None, errors[list])` | verbatim (ADR #41 — preserved EXACTLY) |
| `_validate_findings_shape` | `(obj) -> str` (malformation fingerprint, '' on success) | signature preserved; validation LOGIC diverges — see change #3 |

Also preserved verbatim (not in the explicit contract list, but part of the substrate):

- `_load_dotenv` / `_load_dotenv_file` / `_project_root_for_env` / `_ENV_VAR_RE` / `_expand_env_values` / `_resolve_token_var` — provider-template + token-injection pattern (ADR #40).
- `_parse_json_return` / `_parse_stream_json` / `_extract_text` / `_try_json` / `_extract_json_object` / `_JSON_FENCE_RE` — fence-aware JSON parse (`_parse_stream_json` gained the ADR #52 partial-event prefix skip, both sides).
- `_run_streamed` / `_emit_heartbeat` / `HEARTBEAT_INTERVAL_S` / `_PARTIAL_EVENT_PREFIX` — NEW shared substrate functions (ADR #52): incremental Popen stream read, stderr heartbeat, resolved-model capture, byte-cap breaker.
- `DEGRADABLE_CC_SUBTYPES` — frozenset of recoverable CC subtypes (ADR #41), byte-identical.
- `_read_schema` — trivial schema reader.
- The FLAG-SURFACE MANIFEST docstring block — structure preserved; the `--json-schema` line names `doc-findings.schema.json` (was `violation-log.schema.json`) — faithful doc-adaptation, not a drift.
- The `--dry-run` / `--dry-run-malform` / `--dry-run-budget` offline paths (needed by CSR-I5's offline gate).
- The multi-provider merge (`per_provider` loop + provider-tagging when >1 backend + aggregate).
- Self-contained, pure stdlib, exits 0 on success (rule 7).

## Intentional divergences (the 5 mandated CSR-I3 changes + minor consequences)

### Change 1 — CLI surface (doc-domain: a doc has no diff/blueprint)

- `--diff` (required) → REMOVED.
- `--blueprint` (required) → REMOVED.
- `--artifact` (required) → ADDED (the doc under review).
- `--authority` (optional, default `""`) → ADDED (the authoritative reference; empty = self-contained — verify against the doc's own internal consistency).
- `--task-id`, `--embedded`, `--project-dir` → REMOVED (loop_state args — see change #4).
- `--profile` env-var default → `HETERO_DOC_PROFILE` (was `HETERO_PROFILE`) — keeps the doc wrapper's provider selection independent from pd's. The flag name `--profile` is unchanged.
- `--timeout` env-var default → `int(os.environ.get("HETERO_DOC_TIMEOUT", "600"))` (was a bare `default=600`) — mirrors pd's `HETERO_TIMEOUT`; keeps the per-call wait cap configurable without touching model selection (ADR #43). The flag name + the 600 default (when the env is unset) are unchanged.
- KEPT: `--profile`, `--model`, `--budget-usd`, `--allowed-tools`, `--timeout`, `--observe-hooks`, `--round-index`, `--prior-findings`, `--findings-schema`, `--dry-run`, `--dry-run-malform`, `--dry-run-budget`.
- Multi-provider normalization (review-v2): when more than one provider runs, every finding gains `provider=<name>` and `defect_id=<name>:<defect_id>`; `provider_runs[]` entries now also carry `ok` and `error_subtype`.
- Review-v2 extension (2026-12-22): `--run-dir` added; `--prior-findings` is now `@file`-only and closed-packet validated; the old non-JSON synthetic-stub fallback is removed; prior packets may carry `provider` and `execution_trace`; v2 canonical same-family packet resolution uses `assemble_run.classify_file`; the canonical packet must declare `outcome_axis_respected: true` and a matching round; malformed prior/config errors return clean exit 2 without a traceback; every result carries a residual-isolation coverage line.

### Change 2 — adversarial_prompt (CODE-shaped → DOC-shaped)

- pd's prompt hunts `correctness bugs, security issues, performance problems, maintainability defects, loading-chain / rule-5 reachability gaps` against a diff + blueprint.
- This copy hunts the Q2 6 doc defect kinds (`contradiction` / `authority-chain-break` / `scope-creep` / `structural-gap` / `citation-error` / `coverage-gap`) against `--artifact` (optionally checked against `--authority`, or self-contained).
- BARRED from outcome-axis (proposal §2): does NOT judge whether the doc is "right".
- Returns a doc-findings object (was violation-log).
- KEPT: the prior-findings framing ("find what the primary MISSED, not what it already found") fed via `--prior-findings`.
- Signature changed: `(diff_ref, blueprint_ref, prior_findings, round_no)` → `(artifact_ref, authority_ref, prior_findings, round_no)`. This function is NOT in the preserved-contract list.

### Change 3 — findings schema (violation-log → doc-findings)

- `FINDINGS_SCHEMA` default → `infra/schemas/doc-findings.schema.json` (was `violation-log.schema.json`).
- `_validate_findings_shape` — signature `(obj) -> str` PRESERVED; validation LOGIC diverges:
  - accepts top-level `outcome_axis_respected` (bool) + `findings` (list) — was just `findings` (list).
  - per-finding `severity` ∈ {blocker, warning, coverage} — was {blocker, warning}. The `coverage` severity is PRESERVED per proposal §9 Q2 / plan-reviewer novel-3 (the reviewer's honest-disclosure mechanism, rule 3; DISTINCT from the `coverage-gap` KIND).
  - per-finding `kind` ∈ the 6 Q2 doc kinds — NEW check (violation-log had no `kind`).
- Two NEW malformation fingerprints introduced (doc-domain): `hetero-missing-outcome-axis`, `hetero-bad-kind`. The existing fingerprints (`hetero-not-object`, `hetero-missing-findings`, `hetero-finding-malformed`, `hetero-bad-severity`) are preserved verbatim.
- The `dry_findings` canned return is doc-findings-shaped `{"outcome_axis_respected": True, "findings": []}` — was violation-log-shaped `{"gate", "passed", "coverage", "findings"}`.

### Change 4 — REMOVE loop_state driving (proposal Q3: no loop_state dependency)

The doc domain does NOT drive pd's `loop_state` state machine. The CSR-I4 convergence driver (built separately) calls this wrapper once per round and assembles the convergence-record itself.

- DELETED: `_run_loop_state`, `LOOP_STATE_PY` constant, `drive_lifecycle` function + its call.
- DELETED: the `glob` import (was only used inside `drive_lifecycle` for run-record path resolution).
- The wrapper now runs ONE 异源 review and PRINTS a clean result dict:
  `{verdict, degraded, degraded_providers, findings_count, findings, coverage, malformation, providers}`
  (pre-ADR-#52 shape — the shared substrate extension below later added `provider_runs`).
- The `notes` field (pd feeds it to loop_state `record-outer`) and `run_record` field are DROPPED from the result.

### Change 5 — module docstring updated

- Describes the doc-domain purpose; points to `proposal.md` §3/§5/§8/§9 Q2+Q3 and `iteration-plan.md` §CSR-I3; notes it is a copy-pattern of pd's `hetero_review.py` (rule 7); records the exit-code contract.

## Minor consequential divergences (drift hygiene — not CSR-I3 mandates)

- Exit code semantics. pd always exits 0 because its loop_state/driver interprets the verdict. This wrapper is STANDALONE (no loop_state — proposal Q3), so it surfaces malformation via exit 1 for the CSR-I4 subprocess contract: `0` = produced a usable result (pass OR rewrite-due-to-blocker OR degrade — read the structured fields for which); `1` = malformation (could NOT parse a usable return); `2` = argument/IO error.
- `_extract_coverage` NEW helper. Doc-domain: the reviewer's "could not verify X" disclosures arrive as `coverage`-severity findings (the schema has NO top-level `coverage` array, unlike violation-log). The helper collects their evidence/location strings for the coverage trail. `per_provider.model_coverage` is sourced via this helper (was `(findings_obj or {}).get("coverage", [])`).
- `_load_prior` validation (review-v2): all callers require `@file` and validate the closed packet plus finding/trace shapes loudly; malformed prior never becomes a synthetic prompt finding.
- `_resolve_profile_path` error message. Dropped the pd-specific "see model-routing.md" reference (cross-source-review has no model-routing.md). Now reads "Committed templates live in infra/scripts/profiles/.".
- `_materialize_profile` temp suffix. `-hetero-doc-<name>.json` (was `-hetero-<name>.json`) — domain-distinct, helps debugging when both wrappers run in the same project.
- `_materialize_profile` missing-token error message. Dropped the pd-specific "See model-routing.md." trailer. The convention-explanation body is preserved.
- `run_claude` + `_parse_json_return` + `_parse_stream_json` docstring annotations. "violation-log-shaped" → "doc-findings-shaped"; "P1-7 wiring test" → "CSR-I5 wiring gate". The LOGIC is preserved exactly; only docstring prose adapts.
- `_load_dotenv` docstring reframed to host-generic language (was pd's "Solid Forge vars" / "arm-provisioned default" — solidforge-centric wording in portable code). The BODY is unchanged (still reads `<root>/.env.solidforge` then `<root>/.env`, where the root is `$CLAUDE_PROJECT_DIR` when set, else the invocation cwd — portable: csr reads the invoking project's env). The provisioning model + custom-provider guide live in `references/install.md`.
- `_load_dotenv` body comment (2026-09-23, project-root-profile P1). pd's copy gained a 3-line trailing BODY comment inside `_load_dotenv` (the same-root-as-`_resolve_profile` note, pointing at `_resolve_profile`); csr's body carries no comment — the same statement lives in csr's docstring only. Comment-only, zero behaviour delta (both bodies read the same two files from the same root).
- `run_claude` ADDED the `_stdout_indicates_success(raw)` guard before the substrate-error parse: a non-zero exit WITH a success envelope (CC `subtype:"success"`) short-circuits to the normal parse — the result is usable. Surfaced by the CSR-I6 dogfood on a long doc (a CC backend quirk: `subtype:"success"` + `is_error:true` + non-zero exit; the wrapper had malformationed `hetero-cc-error:success`, discarding the result). ADR #41 DEGRADE handling unchanged (a genuinely-degraded/error envelope still degrades/malforms). pd's copy does NOT have this guard yet — candidate B2 pattern-refresh if pd hits the same quirk on its domain. The `run_claude` SIGNATURE is unchanged (preserved-contract).

## Shared substrate extension (ADR #52, 2026-08-21) — csr-first port

The bounded-turns + streamed-observability extension originated in CSR (the
2026-08-21 third-party incident was a csr invocation) and ports to pd's
`hetero_review.py` IDENTICALLY — the csr→pd direction again (ADR #45's shim
precedent; the ORIGINAL copy was pd→csr at CSR-I3), same rule-7 lockstep.
NO new divergence is introduced; the shared
surface (both copies, equivalent modulo the documented domain divergences):

- `_claude_argv` always passes `--max-turns` (default 60; env
  `HETERO_DOC_MAX_TURNS` / pd `HETERO_MAX_TURNS`) — print-mode CC has NO default
  turn limit; the hit DEGRADES (`error_max_turns`, ADR #41).
- DEFAULT spawn = stream-json read incrementally (Popen + reader threads):
  `--verbose` (required by `-p + stream-json` since CC v2.1.238) +
  `--include-partial-messages` (token deltas → liveness BEFORE a message
  completes). stderr heartbeat every 30s; the first assistant event's
  `message.model` is captured as the resolved model.
- `--max-stream-bytes` runaway breaker (default 64MiB; env
  `HETERO_DOC_MAX_STREAM_BYTES` / pd `HETERO_MAX_STREAM_BYTES`; trip =
  malformation `hetero-stream-bytes-cap`, NOT degradable). `--no-stream`
  restores the legacy single-envelope json spawn (output-surface fallback).
- `--connect-stall-s` connect-phase stall breaker (pd ADR #78; default 300s;
  env `HETERO_DOC_CONNECT_STALL_S` / pd `HETERO_CONNECT_STALL_S`; `0` or any
  non-positive value disables): a leg with ZERO assistant events and NO byte
  growth across the whole threshold window dies with malformation
  `hetero-connect-stall` (NOT degradable) — stuck at/before first response
  (the 50d1e26 silent-proxy-hang class), minutes instead of the wall-clock
  cap. Inert under `--no-stream`. The guards kwarg gains the
  `connect_stall_s` key (legacy two-key dicts default it to 0 = disabled).
- `--max-assistant-events` turn-axis breaker (csr ADR #22, 2026-12-04; both
  wrappers, csr-first port; default 300; env `HETERO_DOC_MAX_ASSISTANT_EVENTS`
  / pd `HETERO_MAX_ASSISTANT_EVENTS`; `0` or any non-positive value
  disables): a leg whose assistant-event count exceeds the cap dies with
  malformation `hetero-events-cap` (NOT degradable). CC's own `--max-turns`
  proved NOT binding in print mode (the 2026-12-03 docket datum: declared 30,
  73 events ran to the wall clock) — the wrapper enforces the turn axis on
  its OWN telemetry unit instead of trusting the child. Generous by default:
  mid-flight event counts do NOT separate doomed legs from productive ones
  (datum: doomed 70-77, productive 99), so the cap bounds runaway loops only;
  wall/bytes stay the primary bounded-observable axes. Inert under
  `--no-stream`. Binding visibility: the guards kwarg gains `max_events` +
  `declared_turn_cap` keys; `declared_turn_cap` (the CC `--max-turns` value
  the wrapper passed) rides the result telemetry (`tele_fields` →
  `provider_runs[].declared_turn_cap`), so "declared 30, 73 events ran" is
  machine-readable instead of forensic. The BREAKER is inert under
  `--no-stream` (guards is None — the legacy spawn has no stream to watch);
  the declared-turn-cap VISIBILITY is not — the legacy path parses the value
  the argv builder passed, so `provider_runs[].declared_turn_cap` is honest
  on both spawn modes.
- Repo-state routing rule in the adversarial prompts (csr ADR #21): BOTH
  wrappers' adversarial prompts carry the routing paragraph — a repo-surface
  claim ("X was touched" / "row Y now says Z") is adjudicated against
  CURRENT repo state (Grep/Read; commit-range via git log), never from
  memory; an unreachable surface is coverage, never a guess. csr's
  DOC-shaped prompt asserts the paragraph via `_assert_adversarial_prompt`'s
  needle; pd's CODE-shaped prompt carries the same paragraph (pd's prompt
  has no assert surface — disclosed here rather than silently assumed).
- Result gains `provider_runs[]` (name / model / assistant_events / stream_bytes /
  elapsed_s, + `cc_stderr_tail` when present — CC's stderr was previously
  discarded).
- `--budget-usd` default 4.0 → 12.0 (ADR #42 amendment: CC v2.1.238 prices
  unrecognized models at premium fallback rates — measured $0.24 per tiny turn —
  so the cap is a coarse breaker on a mismeasure; the old "headroom under the
  global 5.0 cap" rationale presumed real USD, which ADR #42 already established
  is fictional for non-Anthropic backends).
- `_run_claude_once` / `run_claude` gain a trailing `guards=None` kwarg
  (ADDITIVE — positional compatibility preserved per the contract table above).

## csr-only extension (ADR #61, 2026-08-27) — run-progress sidecar tee (`--progress-file`)

csr-FIRST, NOT ported to pd's `hetero_review.py` — a REAL divergence until a
candidate port lands (ADR #52's precedent: csr-first extensions record their
csr→pd port status here). Surface:

- `--progress-file <path>` CLI flag: leg boundaries (`hetero-leg-start` /
  `hetero-leg-end`) + streamed heartbeats (`hetero-heartbeat`) ALSO append as
  JSONL to the given path, in addition to the UNCHANGED stderr heartbeat
  (ADR #52). The different-family leg of a csr run is then externally observable
  even while its stdout/stderr sit inside the invoking session's pending tool
  call.
- Module-global `_PROGRESS_PATH` + `_progress_append` — deliberately NOT a
  `run_claude` / `_run_streamed` kwarg, so the preserved-signature CONTRACT
  table above stays byte-true (an additive kwarg would also have worked; the
  global avoids re-opening the contract for a csr-only concern). `_emit_heartbeat`
  gained a sidecar tee call; its signature is unchanged.
- BEST-EFFORT by contract: OSError caught, warned once on stderr, never fails
  the review (observability must not become a new failure axis).
- The orchestrator half (`csr_progress.py` append/status + the SKILL.md
  Run-progress sidecar vocabulary) is csr-domain only — no pd counterpart.
- pd port candidacy: pd's convergence loop has the same external-opacity shape;
  porting = the same ~40-line block + pd's own orchestrator-side contract
  (a pd-side decision to make when wanted — NOT silently assumed here).

## Supporting infra created alongside the wrapper (rule 7 — mirror the exemplar)

- `infra/scripts/profiles/deepseek.json` — sanitized copy of pd's `profiles/deepseek.json` (routing-only, no secret). The `_comment` cites CSR-I3 / rule 7 (copy-pattern). (Narrowed 2026-09-23: an earlier revision of this bullet also claimed the `_comment` "notes DeepSeek's auto-cache rate (cold-start transient; ADR #43)" — no copy ever carried that note; the live `_comment` carries the ADR #53/#68 annotations.)
- `../../ruff.toml` (skill root) — mirrors pd's `skills/parallel-development/ruff.toml` `[lint]` rule set: selects `E4/E7/E9/F` only (real bug-catchers, no style churn), ignores E501. Necessary so the substrate (which deliberately uses `try/except/pass` and an `if/else` for the ADR #41 fingerprint logic, exactly like pd's source) lints under the SAME standard as its pd source. The repo-root `pyproject.toml` selects the broader `E/F/W/I/UP/B/SIM` set; this per-skill override is deliberate and matches pd exactly. Do NOT "widen" it without re-deriving the rule-7 rationale.
- `open(..., "r", encoding="utf-8")` → `open(..., encoding="utf-8")` at 4 sites (`_read_schema`, `_load_prior`, `_load_dotenv_file`, `_materialize_profile`). Behavior-preserving (read is the default); the UP015 lint is enforced under the repo-root config but not under the per-skill override — this cleanup keeps the file clean under EITHER config.

## Verification (CSR-I3 DoD)

- `uv run --no-project --with ruff ruff check skills/cross-source-review/infra/scripts/hetero_doc_review.py` → `All checks passed!` (under the per-skill `ruff.toml`).
- `python3 -c "import ast; ast.parse(open(...).read())"` → `AST PARSE OK`.
- `--dry-run` → exit 0, `{verdict: pass, findings_count: 0, findings: [], degraded: false, ...}`.
- `--dry-run-malform` → exit 1, `verdict: rewrite`, `malformation: "dry-run-malform"`, coverage notes the malformation.
- `--dry-run-budget` → exit 0 (ADR #41 — degrade is NOT a malformation), `degraded: true`, `degraded_providers: [{provider: deepseek, subtype: error_max_budget_usd, ...}]`.
- `_materialize_profile("deepseek")` → resolves `profiles/deepseek.json` + reads `DEEPSEEK_ANTHROPIC_AUTH_TOKEN` from `.env.solidforge` (via `_load_dotenv`), writes a chmod-600 temp, injects the token, preserves BASE_URL routing (token NOT printed in the verification).

## CC-side additive: --round-index derivation from --prior-findings (2026-09-07)

CC wrapper: `--round-index` default changed 1 → None; when unset, the round is
derived from the prior-findings JSON's `round` field (explicit flag wins; fallback 1); review-v2 additionally requires `--prior-findings @file` and validates the packet before derivation.
Driver: the sidecar-round incident (every wrapper-emitted leg event labeled round=1
because the SKILL.md protocol command never passed the flag — deterministic default
beat prompt compliance). pi note: pi's wrapper takes the same shape if its footers/
sidecar surface ever labels rounds from argv; substrate-neutral, copyable verbatim.

## csr-only extension (ADR #69, 2026-09-16) — assistant-event execution stream log

csr-FIRST, NOT ported to pd's `hetero_review.py` — a REAL divergence until a
candidate port lands (same recording convention as the ADR #61 entry above).
Surface:

- `<run-dir>/round<k>-<provider>.stream.jsonl`: one distilled JSONL line per
  stream-json ASSISTANT content block — text → `{"ts","kind":"text","text"}`;
  tool_use → `{"ts","kind":"tool","tool","input_head"}` (json.dumps capped
  300 chars; text capped 2000). Preceded by ONE `spawn-start` line per spawn
  carrying `schema` bool (`"--json-schema" in argv`) — the structured-output
  retry's argv drops that flag, so retries self-identify with zero state.
  Partials (`stream_event`), tool_result/user/system events, and the result
  event are skipped; unknown block shapes are skipped, never errors
  (isinstance-guarded, ASSUME-3 defense). tailable live (`tail -f`) — the
  different-family counterpart of a foreground subagent's visible activity.
- Module-globals `_STREAM_LOG_PATH` + `_STREAM_LOG_WARNED` + helpers
  `_stream_log_append` / `_stream_log_assistant_event` — deliberately NOT a
  `_run_streamed` kwarg or `guards` key, so the preserved-signature CONTRACT
  table above stays byte-true (ADR #61 rejected-(d) precedent). The path is
  derived in `main()`'s per-provider loop from `--progress-file` +
  `--round-index` + provider name; no `--progress-file` (or `--no-stream` /
  dry-run, which never reach `_run_streamed`) → the hook stays inert and NO
  file is created (no false promise).
- The hook sits AFTER all `tele` updates in `stdout_reader` and never touches
  counters (`hetero_doc_guards.py` asserts exact values). The
  same-file double-append from the retry is ts-ordered and self-identifying
  via `schema:false`.
- BEST-EFFORT by contract (ADR #61 doctrine): OSError AND ValueError caught
  (ValueError covers UnicodeEncodeError — a lone-surrogate escape in
  model-derived text passes json.dumps and explodes at write; the stream log
  is the first progress-family writer whose payload is model-derived,
  outer-ring W1), warned once on stderr, never fails the review. The hook runs
  OUTSIDE the `tele` lock (filesystem I/O never couples to idle_s sampling,
  outer-ring W2). The no-kill guarantee is scoped to SEMANTIC
  intermediates (helper present, global still None → "no stream log"); the
  import-time kill edge (a spawn against a mid-edit partial file → SyntaxError)
  is excluded by edit discipline, not code (ADR #69 ASSUME-1).
- pd port candidacy: pd's loop has the same what-is-it-doing opacity; porting =
  the same ~80-line block (helpers + hook + loop wiring), a pd-side decision
  when wanted — NOT silently assumed here.

## Shared substrate extension (2026-09-23) — the project-root provider-profile layer

Mirrored VERBATIM in both wrappers (rule 7) — NO new divergence is introduced
except the pre-existing one each side keeps (pd's error-tail "see
model-routing.md" trailer; csr drops it — see the `_resolve_profile_path`
minor-divergence bullet above). Surface (the project-root-profile proposal
§3.1-§3.6; csr ADR #8 cross-references pd ADR #72):

- `PROJECT_PROFILE_TMPL = ".llm-provider.{name}.json"` — the project path is
  joined INLINE inside `_resolve_profile`; deliberately NO bare join helper (a
  module-level join taking a raw name would itself be the reachable
  unvalidated join the name validation closes).
- `_resolve_profile` (renamed from `_resolve_profile_path`) returns
  `(path, source)`, `source ∈ {"project", "bundled"}`; searches the project
  root first, then the bundled dir; neither → exit naming BOTH paths; a
  project path that exists but is NOT a regular file exits loudly (never a
  silent fall-through); `os.path.isfile` → symlinks still followed. Name
  validation (`[A-Za-z0-9][A-Za-z0-9._-]*`) lives INSIDE the function — no
  caller can reach the path join with an unvalidated name.
- `_check_profile_shape(name, path)` — the `env` requirement + the
  parse-failure exits (malformed JSON / unreadable file → loud exit naming the
  path, never a bare traceback) + the `_family` stderr ADVISORY for a
  project-layer profile lacking it. One implementation, two call sites (the
  fail-fast loop AND `_materialize_profile`) — neither skippable, so
  `--dry-run` exercises it offline.
- `main()`'s fail-fast loop resolves ONCE per name (`{name: (path, source)}`)
  and passes the resolution into `_materialize_profile` via the ADDITIVE
  trailing `resolved=None` kwarg (contract table updated above) — the reported
  provenance is the file actually used.
- Shadowing is never silent: when the project layer wins, ONE stderr line
  names the resolved path + the resolved `ANTHROPIC_BASE_URL` host (an
  override is legible as a credential redirect at the moment it happens);
  under `--dry-run`, ONE source line per provider names whichever layer won.
  stdout stays the single result JSON.
- `provider_runs[]` gains `profile_source` ONLY — the absolute `profile_path`
  is deliberately NOT persisted (a volatile machine-local field in artifacts a
  downstream evidence pipeline consumes; `source` + the name make the path
  derivable, and the stderr line carries it for debugging).
- 2026-10-08 (module J, csr ADR #14): the prompt-tail rules citation inlined IN FULL ("rule 3 — never silent: ...; rule 4 — heuristics are advisory, never Blocker: ..." replacing the bare "(rule 3/4)") and the ambient CLAUDE.md channel DECLARED (a NOTE header line in the assembled prompt) — pd's `hetero_review.py` still carries its own bare-citation form; the whole-surface assert (`_assert_adversarial_prompt`) is csr-side only for now (pd adopts on its next wrapper change — the same arm-(c)-expiry rule applies there). [LANDED 2026-12-28 — pd arm (a): hetero_review.adversarial_prompt() inlines rules 3/4 in full, declares the ambient CLAUDE.md channel, and self-asserts (PD ADR #92); ODP-2 gate in both self-tests (csr ADR #36); prompt-content-spec v4.]

## csr-only extension (pd ADR #75 / csr ADR #18, 2026-12-03) — round-diff injection (substrate-determinism v1)

- `_snapshot_artifact`-equivalent (`snapshot_artifact`) + `prepare_round_injection` are NEW csr-local functions: the wrapper byte-copies `--artifact` to `<run-dir>/artifact-round<k>.md` on every invocation and, on rounds >= 2, injects `diff -u` of the k-1 vs k snapshots into the adversarial prompt (deterministic size cap `DIFF_CAP_LINES` with a loud hunk-header digest fallback; a missing k-1 snapshot — or a missing run dir — fails LOUD pre-spawn, rule 3).
- `adversarial_prompt` extended ADDITIVELY (trailing `diff_block=None` kwarg — the ADR #52 trailing-kwarg precedent); `_assert_adversarial_prompt` extended ADDITIVELY (trailing `injection_present=False`): the injection needles are present IFF the injection BUILD INPUT (the mirror of the hunt-targets check — the build input, not the text, is the ground truth).
- pd takes NO counterpart: its leg input IS a diff (`adversarial_prompt(diff_ref, blueprint_ref, ...)`) — the mechanical artifact is inherent to the code domain; this row is the recorded asymmetry (pd ADR #75's Decision (b) "pd zero-change").
- Operator surface: the snapshot files appear beside the progress sidecar in the run dir; NO new CLI flags; a legacy run upgrading mid-loop fails loud at round >= 2 until the previous round re-runs under this wrapper version (disclosed in the ADR, not silently absorbed).

## csr-only extension (csr ADR #32, 2026-12-11) — claims injection (the core-claims enumeration enters the hetero prompt)

- `snapshot_claims` + `prepare_claims` + `build_claims_block` are NEW csr-local functions: the wrapper takes a REQUIRED `--claims-file` (argparse-enforced — absent flag fails loud naming the flag), loads the CLAIM lines VERBATIM (no normalization of claim lines — the `--prior-findings` loading precedent; the blank-line drop rides this section's later disclosure), byte-copies the file to `<run-dir>/claims-round<k>.md` (the artifact-snapshot pattern, pd ADR #75(b)), and injects the CORE-CLAIMS ENUMERATION block ordered AFTER the routing paragraph and BEFORE the prior-findings framing (an order constraint, not adjacency).
- `adversarial_prompt` extended ADDITIVELY (trailing `claims_lines=None, claims_path=""` kwargs — the ADR #52 trailing-kwarg precedent; r1-delta run corrected the single-kwarg spelling here); `_assert_adversarial_prompt` extended ADDITIVELY (trailing `claims_lines=None, claims_truncated=False`): the THREE claims needles (header / floor-not-ceiling / claims-specific quote phrase) are present IFF the claims BUILD INPUT; every claim line verbatim IFF not truncated. Three needles, not one: distinct pinning phrases mirroring the live `inj_needles` 3-tuple — the pd ADR #75(d) "single needle" letter targets duplicate copies of one invariant, which these are not (the basis is stated in csr ADR #32).
- pd-side: OPEN question, NOT a landed counterpart — whether pd's CODE-shaped, diff-based adversarial prompt takes a claims block at all is its own adjudication (its input and shape differ from the DOC-shaped surface); this row records the asymmetry, never a silent assumption. pd's OWN prompt-tail debt (the ADR #14(c) expiry) is unchanged by csr ADR #32. [ADJUDICATED 2026-12-27 — pd ADR #89: NO — pd's prompt takes no claims block; the asymmetry is deliberate and stands.]
- csr-only surface: `spawn_prompts.py --claims-out <path>` — module J gains a committed claims WRITER (the same two-entry `_load_claims` source; one claim per line, tags retained) so the claims file's author is a committed primitive, not orchestrator by-hand. pd's `hetero_review.py` has no counterpart flag.
- Operator surface: `--claims-file` is a new REQUIRED wrapper flag (a legacy caller upgrading mid-loop fails loud at the next invocation until it passes the file — disclosed in csr ADR #32, never silently absorbed); the snapshot files appear beside the artifact snapshots in the run dir; the gate home is `infra/test/hetero_claims_gates.py` (ONE file for the mechanism's matrix — the CLI refusals landed beside the prompt families rather than split across guards, the converged proposal §3.4's letter adjusted in the landing ADR).
- csr ADR #32 r1-delta-run disclosure (2026-12-11): `prepare_claims` DROPS whitespace-only lines (`if ln.strip()`) — the "VERBATIM — no normalization" letter holds for claim lines; blank separators are filtered (inert in the committed chain: the writer never emits blank lines, and an all-blank file trips the empty-file refusal first). The `--prior-findings` precedent comparison is likewise precise-only: that loader is a JSON parse with no line filtering — a different surface, not a filtering twin.

## Shared substrate extension (csr ADR #37, 2026-12-29) — the tool-surface restriction flag: `--tools`, not `--allowedTools` (lockstep in BOTH wrappers)

- Both wrappers' `_claude_argv` emit the allowed-tools list as `--tools <list>` (an empty string = zero built-in tools; `None` = neither flag) and never as `--allowedTools`. The CLI flag name `--allowed-tools` is unchanged (the operator-facing surface keeps its name); only the child argv changes.
- Why: measured on CC v2.1.358 against a local mock endpoint — under `--permission-mode bypassPermissions`, `--allowedTools "Read Grep Glob"` leaves the request advertising the full built-in set (Bash, Edit, Write, Agent, Skill, ...); `--tools "Read,Grep,Glob"` narrows the request to exactly those tools (plus the harness placeholder). The old flag was a permission allow-list, not a tool-surface restriction, so a leg asked to stay read-only could still run Bash.
- Guard: csr `hetero_doc_guards.py` check 17 (`tool-surface-restriction`) and pd `hetero_review_wiring.py` check 14 (`check_claude_argv_tool_surface_restriction`) — mutation-probe verified (reverting to `--allowedTools` fails loud).
- No new divergence between the two copies: identical change in both (rule 7 lockstep).
