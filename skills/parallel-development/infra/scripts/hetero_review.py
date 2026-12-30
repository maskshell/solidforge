#!/usr/bin/env python3
"""hetero_review.py — different-family (different-family) adversarial review wrapper.

Spawns a non-interactive Claude Code subprocess on a DIFFERENT model family (e.g.
DeepSeek) as an additive adversarial second opinion on the same-family reviewer.
The same-family reviewer (solidforge:code-reviewer, ADR #16 outer ring) stays
PRIMARY; different-family is opt-in, high-stakes items only. The orchestrator (interactive CC)
stays on its primary provider unchanged.

Decision anchor: ADR #40 (`references/design-decisions.md §40`). Operational plan:
`docs/hetero-orchestration-proposal.md`. This wrapper is Phase 1 deliverable P1-4
(single-round core) + P1-5 (multi-round debate + cap).

==============================================================================
FLAG-SURFACE MANIFEST — verified against Claude Code v2.1.201 (2026-07); re-probed
against v2.1.207 (2026-07) after a substrate regression; re-probed against
v2.1.238 (2026-08) after three drifts (see NOTEs below).
If a CC upgrade breaks the wrapper, update this manifest + the flag list in
`_claude_argv()`. `--bare` (minimal mode: skip hooks/LSP/plugin) is the documented
FALLBACK if a CC upgrade breaks the hook/LSP surface — it is NOT the default (the
default keeps hooks so --observe-hooks can see the deterministic gates). `--no-stream`
(single end-of-run json envelope, no incremental telemetry) is the analogous FALLBACK
for the OUTPUT surface (ADR #52).
NOTE (v2.1.207 regression): CC's `--json-schema` validator now bundles ONLY Draft-07
in its draft registry; it rejects schemas declaring Draft 2019-09 / 2020-12 (the
`$schema` marker is treated as an unresolvable ref). The wrapper strips `$schema`
via `_strip_schema_marker_for_cc` before the `--json-schema` arg — the committed schema
stays Draft 2020-12 (loop_state's jsonschema consumer uses an explicit validator class,
unaffected). A heterogeneous backend that then exhausts CC's structured-output retries
(`error_max_structured_output_retries`) auto-falls-back to defensive parse via
`run_claude` (`fell_back_to_unstructured` surfaced in coverage). Backward-compat:
`$schema` is optional, so a validator that accepted it (v2.1.201) accepts its absence
(v2.1.207); the fallback is strict-first, gated on the exact fingerprint. Probe matrix
in `_strip_schema_marker_for_cc`'s docstring. Ported from csr (ADR #45 — rule 7).
NOTE (v2.1.238 re-probe, 2026-08-21 — three drifts, ADR #52):
  1. `-p --output-format stream-json` now REQUIRES `--verbose` (a fast rc=1
     `Error: ... requires --verbose` without it) — the pre-2.1.238 stream argv
     (no --verbose) broke. Fixed: the stream mode always passes --verbose.
  2. Alias remap VERIFIED end-to-end through the substrate's own materialization
     path: `--model opus` + profile `ANTHROPIC_DEFAULT_OPUS_MODEL=deepseek-v4-pro[1m]`
     → the API request carries model `deepseek-v4-pro` (the `[1m]` suffix is
     stripped client-side; measured from a stream-json assistant event's
     message.model). Model-name routing is NOT a failure locus. (pro was
     later demoted to flash as the review-leg default — ADR #53; the probe
     fact above stands as measured.)
  3. CC prices UNRECOGNIZED models (any non-Anthropic backend) at premium
     fallback rates — measured $0.24 for ONE tiny turn (num_turns=1). Budget-cap
     semantics amended: coarse breaker only, default 12.0 (ADR #42 amendment).
Flags used:
  claude -p
    --settings <temp-materialized.json>  per-process provider config — the wrapper
                                         materializes this from the provider profile
                                         (project-root .llm-provider.<name>.json
                                         override, else profiles/<name>.json) + the
                                         runtime token (NOT a committed path)
    --model <alias>                    tier/model alias resolved via the profile env
    --output-format stream-json        DEFAULT (ADR #52) — incremental read: stderr
                                       heartbeat + stream-byte cap + connect-stall cap
                                       (pd ADR #78) + the LIVE resolved model name
                                       (the 0-byte blind spot fix)
    --verbose                          required by -p + stream-json (CC v2.1.238)
    --include-partial-messages         token-delta events — liveness BEFORE a message
                                       completes (feeds the byte cap + heartbeat +
                                       the connect-stall cap)
    [--include-hook-events]            gate observability (selected by --observe-hooks)
    [--output-format json]             the --no-stream FALLBACK — single end-of-run
                                       envelope, no incremental telemetry (ADR #52)
    --json-schema <schema-json>        the findings shape (violation-log.schema.json)
    --permission-mode bypassPermissions
    --no-session-persistence           stateless per invocation (ADR #40 (h))
    --strict-mcp-config                MCP isolation — ZERO MCP servers load (no
                                       --mcp-config passed; no leg consumer uses
                                       MCP — the reviewer's tools are Read/Grep/
                                       Glob). A host machine's BLOCKING MCP server
                                       (consent-dialog class) must never hang a
                                       child leg. (verified CC v2.1.318; pd ADR #74)
    --max-budget-usd <cap>             coarse runaway breaker (ADR #42 amendment)
    --max-turns <cap>                  hard agentic-turn cap — print mode has NO
                                       default turn limit (ADR #52); the hit
                                       DEGRADES (error_max_turns, ADR #41)
    --tools "Read Grep Glob Bash"      built-in tool-surface RESTRICTION (from the
                                       --allowed-tools CLI flag; default Read
                                       Grep Glob Bash; an empty string = zero
                                       built-in tools). NOT --allowedTools: under
                                       --permission-mode bypassPermissions that
                                       flag is only a permission allow-list and
                                       every built-in tool stays visible
                                       (measured CC v2.1.358; csr ADR #37).
    -p "<adversarial prompt>"
`--settings` receives a THROWAWAY temp file the wrapper builds (the committed
profile is a TEMPLATE — resolved two-layer: a project-root `.llm-provider.<name>.json`
override wins, else the bundled `profiles/<name>.json`; CC does NOT expand ${VAR} in
--settings env, so the wrapper expands the token itself — verified CC v2.1.201).
`--json-schema` takes the schema JSON inline (read from file + passed as one arg).
`--include-hook-events` rides the DEFAULT stream-json mode (--observe-hooks adds
it; the final structured result + hook events are parsed from the stream).
==============================================================================

PROVIDER-TEMPLATE + TOKEN-INJECTION PATTERN:
  provider profiles — committed TEMPLATES with ROUTING ONLY (BASE_URL +
                               model aliases). NO `ANTHROPIC_AUTH_TOKEN` field, NO
                               `${...}` token ceremony — drop in a template + set one
                               env var, that's it. Resolution: the PROJECT ROOT's
                               `.llm-provider.<name>.json` OVERRIDES, else the bundled
                               `profiles/<name>.json` (same root as .env.solidforge).
  token-var convention — `<UPPERCASE-FILENAME>_ANTHROPIC_AUTH_TOKEN` (deepseek ->
                               `DEEPSEEK_ANTHROPIC_AUTH_TOKEN`, qwen-token-plan-cn ->
                               `QWEN_TOKEN_PLAN_CN_ANTHROPIC_AUTH_TOKEN`). Override with the
                               template's optional `_token_env` for a non-convention name.
  --profile <name[,name2...]> or $HETERO_PROFILE — select provider(s); comma-list
                               = dual-/multi-different-family (each backend runs independently,
                               findings merged + tagged with `provider`).
  token source — shell env (`export DEEPSEEK_ANTHROPIC_AUTH_TOKEN=...`) or
                 <project>/.env (shell wins). The wrapper reads it, INJECTS it as
                 `ANTHROPIC_AUTH_TOKEN` into a chmod-600 temp settings file, passes
                 the file to claude, unlinks it. Other `${VAR}` refs (non-token
                 fields) in the template still expand.
  namespace isolation — the `_ANTHROPIC_AUTH_TOKEN` suffix is the SOLE token
                 source; the provider's native `<FILENAME>_API_KEY` is NEVER read
                 (it may serve another tool/SDK in the same env, so reading it
                 would risk a credential meant for a different use). See the
                 namespace-isolation ADR.

Findings schema (P1-2 decision): REUSE `infra/schemas/violation-log.schema.json`.
Its finding shape carries `severity` / `rule` / `file` / `line` / `detail` /
`suggestion`, which map 1:1 to the reconciliation fields (severity / defect_kind /
location) the same-family reviewer emits — so P1-5 reconciliation compares
LIKE-SHAPED findings. A different-family "could not verify X" disclosure maps to
severity=warning with the detail naming the unchecked area (rule 3/4 — never silent). [ANNOTATED 2026-12-28: this module docstring keeps the historical shorthand; the assembled prompt tail now cites rules 3 and 4 in full (PD ADR #92).]

loop_state driving (ADR #39, ADR #40 (g)): the wrapper drives loop_state around
the subprocess so the run-record is truthful from day one — `init` →
`bump-iteration` → `gate-fail <fingerprint>` on malformation → `record-outer`
→ `mark-converged` → `run-record` (full standalone cycle). `--embedded` skips
init/mark-converged/run-record (the orchestrator owns those when this wrapper runs
as the convergence-loop outer ring).

Substrate-error handling (ADR #41): a non-zero CC exit is NOT automatically a
malformation. CC puts recoverable substrate errors (budget cap, turn cap, provider
overwhelm) in STDOUT as a clean `{"is_error":true,"subtype":...,"errors":[...]}`
envelope (stderr stays empty). `run_claude` parses it; subtypes in
`DEGRADABLE_CC_SUBTYPES` DEGRADE — the different-family leg contributes 0 findings + a coverage
note + a `hetero-degraded-<subtype>` fingerprint (so the thrashing breaker escalates
persistent degradation), and the verdict stays pass/rewrite from the OTHER providers
(different-family is additive — ADR #40). Non-degradable subtypes (invalid-args, auth) and
unparseable output still malform → rewrite (never mask a regression — rule 3). The
default `--budget-usd 4.0` leaves headroom under loop_state's global 5.0 cap.

USD caveat (ADR #42, amended 2026-08-21): for non-Anthropic backends
`--max-budget-usd` is a COARSE runaway breaker, NOT real cost — the
Anthropic-compatible API returns tokens only (no price), and CC v2.1.238 prices
UNRECOGNIZED models at premium fallback rates (measured: $0.24 for ONE tiny turn),
so the cap fires on CC's mismeasure long before real provider spend matters (real
accounting is the provider's own dashboard). Provider-independent bounds, in firing
order: `--max-turns` per subprocess (ADR #52 — the OLD citation of "CC's turn limit
(`error_max_turns`)" was a PHANTOM boundary: print mode has no default turn limit and
the wrapper never passed the flag) + the stream-byte cap (ADR #52) + the wall-clock
`--timeout` (ADR #43) + `step_cap_S` globally (the loop's own step accounting).

Timeout (ADR #43): the per-subprocess wall-clock cap is `--timeout` (default 600, or
$HETERO_TIMEOUT). A cold large-diff review on the pro tier can exceed 600s — raise the
timeout OR drop a tier (`--model haiku`), do NOT remap the profile alias (timeout ⊥ model
selection; cold-start is transient — DeepSeek auto-caches ~99% after the first call).

Observability + guards (ADR #52): the DEFAULT spawn is stream-json read
INCREMENTALLY (Popen) — a heartbeat line to STDERR every 30s (provider /
elapsed_s / stream_bytes / events / assistant_events / model / idle_s / killed), so a
streaming review is distinguishable from a hang WITHOUT socket forensics, and
`model` names the model the backend actually resolved (result field
`provider_runs[].model`). Wrapper-side breakers CC does not offer mid-run:
`--max-turns` (unbounded agentic loop) and `--max-stream-bytes` (runaway
response stream — an endless stream is visible via partial deltas BEFORE any
message completes). NO idle-kill: a legitimately long single response (cold
large-diff, ADR #43) can be line-silent for minutes — the heartbeat reports
idle_s for the OPERATOR to judge; killing on idle would false-abort cold starts.
The complement breaker (pd ADR #78): `--connect-stall-s` kills a leg with ZERO
assistant events whose stdout has shown NO byte growth for the whole threshold
window (default 300, or $HETERO_CONNECT_STALL_S) — stuck at/before FIRST
response (the 50d1e26 silent-proxy-hang class: proxy hijack / DNS / provider
queue — those legs died at the wall-clock cap). Size-independent by design:
CC's stream-json init preamble (tools/plugins inventory) can exceed 1KB before
the first provider call, so a byte-ceiling predicate would free exactly the
init-then-hang legs; growth-window + assistant-events covers them. Cold starts
stay exempt: line-silent thinking still streams byte growth, and any leg past
its first assistant event is out of scope.
The turn-axis breaker (csr ADR #22): `--max-assistant-events` kills a leg once
its assistant-event count exceeds the cap (default 300, or
$HETERO_MAX_ASSISTANT_EVENTS) — CC's own `--max-turns` proved NOT binding in
print mode (the 2026-12-03 datum: declared 30, 73 events ran), so the wrapper
enforces the axis on its OWN telemetry unit. Generous by default: mid-flight
event counts do not separate doomed legs from productive ones, so this bounds
runaway loops only — wall/bytes stay the primary bounded-observable axes. The
declared cap rides the record (`declared_turn_cap` next to the event count) so
"declared 30, 73 events ran" is machine-readable.
`--no-stream` restores the legacy single-envelope json spawn (fallback if a CC
upgrade breaks the stream surface).

Self-contained (workspace rule 7): duplicates the loop_state subprocess pattern
rather than importing a shared lib, so the script stays independently deployable.
Pure stdlib. Exits 0 on success; non-zero on argument/IO/parse errors or a
malformed subprocess return.
"""

import argparse
import collections
import glob
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
import threading
import time
from urllib.parse import urlsplit

# loop_state.py lives alongside this script (peer). Mirror plan_queue.py's pattern.
LOOP_STATE_PY = os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "loop_state.py"
)
SCHEMAS_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "schemas")
FINDINGS_SCHEMA = os.path.join(SCHEMAS_DIR, "violation-log.schema.json")
PROFILES_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "profiles")
# Project-layer provider-profile override (project-root-profile proposal §3.1):
# <project_root>/.llm-provider.<name>.json shadows the bundled PROFILES_DIR template.
# The project path is joined INLINE inside _resolve_profile — deliberately NO bare
# _project_profile_path(name) helper: a module-level join taking a raw name would
# itself be the reachable unvalidated join that the name validation closes.
PROJECT_PROFILE_TMPL = ".llm-provider.{name}.json"

# CC substrate errors that DEGRADE (recoverable — the different-family leg contributed nothing; the
# same-family primary stands, per ADR #40 additive). Unknown subtypes + auth/invalid-args
# errors are NOT here — they malform (surface the cause), never silently mask a regression
# (rule 3; the FLAG-SURFACE MANIFEST above is the precedent for treating CC drift as
# non-silent). ADR #41.
DEGRADABLE_CC_SUBTYPES = frozenset(
    {
        "error_max_budget_usd",
        "error_max_turns",
        "error_overwhelmed",
        "error_session_expired",
        "error_session_not_found",
    }
)

# The Morph-caveat signal (ADR #40): a heterogeneous backend exhausts CC's
# --json-schema structured-output retries (CC demands the exact schema shape; a
# non-Claude backend may not comply within the retry budget). This is NOT degradable
# (it is a backend-capability gap, not a transient cap) BUT it IS recoverable via the
# wrapper's own defensive parse — retry once WITHOUT --json-schema (the live-substrate
# path; the wrapper's _extract_json_object + _validate_findings_shape handle a fenced /
# preamble-prose JSON return). See run_claude's auto-fallback. Verified CC v2.1.207.
# Ported from csr's hetero_doc_review.py (ADR #45 — rule 7 copy-pattern).
STRUCTURED_OUTPUT_RETRY_FP = "hetero-cc-error:error_max_structured_output_retries"

# --- Incremental-stream guards + observability (ADR #52) -----------------------
#
# The 2026-08-21 third-party incident (csr's deepseek leg, same-task minimax
# control passed; reproduced live on the csr wrapper 2026-08-21 — 36 turns /
# 17.6MB stream in 9 min on a 113-line doc): a provider-side runaway stream
# burned the FULL wall-clock cap with 0 bytes visible outside — CC's `-p`
# output is buffered until process exit AND subprocess.run buffers it again,
# so a 20-minute run was indistinguishable from a hang, and the model name
# actually resolved was unverifiable from outside. The DEFAULT spawn is
# therefore stream-json read INCREMENTALLY (Popen): a stderr heartbeat every
# HEARTBEAT_INTERVAL_S, the LIVE resolved model name (first assistant event's
# message.model), a byte-count runaway breaker, and an explicit --max-turns
# (print mode has NO default turn limit — `error_max_turns` fires only when
# the flag is passed; the docstring's old reliance on it was phantom).
# Ported from csr's hetero_doc_review.py (ADR #52 — rule 7 lockstep).
HEARTBEAT_INTERVAL_S = 30.0

# stream-json partial-delta events (--include-partial-messages) carry no findings
# signal — skip their JSON parse by line prefix (hot path: one event per token
# delta; json.loads per delta would dominate parse time on a large review).
_PARTIAL_EVENT_PREFIX = '{"type":"stream_event"'


def _run_loop_state(argv, project_dir):
    """subprocess `loop_state.py <argv>` rooted at project_dir. Returns (rc, output)."""
    env = dict(os.environ, CLAUDE_PROJECT_DIR=project_dir)
    proc = subprocess.run(
        [sys.executable, LOOP_STATE_PY] + argv,
        capture_output=True,
        text=True,
        env=env,
    )
    return proc.returncode, (proc.stdout + proc.stderr).strip()


def _read_schema(path):
    try:
        with open(path, "r", encoding="utf-8") as fh:
            return fh.read()
    except FileNotFoundError:
        raise
    except (OSError, UnicodeDecodeError) as exc:
        raise SystemExit(f"error: findings schema unreadable: {exc}") from exc


def _strip_schema_marker_for_cc(schema_json):
    """Compat shim — strip the `$schema` draft marker before passing the schema to CC's
    `--json-schema` arg. CC's `--json-schema` validator registers ONLY Draft-07 in its
    bundled draft registry; it rejects schemas declaring Draft 2019-09 / 2020-12 with
    `--json-schema is not a valid JSON Schema: no schema with key or ref "<draft-uri>"`
    (the marker URI is treated as an unresolvable ref). Probe matrix (CC v2.1.207):
      Draft 2020-12 / 2019-09 / Draft-06 `$schema` -> REJECT
      Draft-07 `$schema` / no `$schema`            -> ACCEPT
    The committed schema stays Draft 2020-12 (correct; `$defs` is 2019-09+): the OTHER
    consumer, loop_state's record validation (jsonschema lib), uses an EXPLICIT
    `Draft202012Validator(schema)` class (not auto-detect from `$schema`), so stripping
    the marker does not affect it. Backward-compat: `$schema` is an OPTIONAL field; a
    validator that accepts a schema WITH it (CC v2.1.201 per the FLAG-SURFACE MANIFEST)
    accepts one WITHOUT. The shim lives at the CC boundary (this wrapper), NOT in the
    committed schema — adapt-at-the-edge, do not mutilate the source. Ported from csr's
    hetero_doc_review.py (ADR #45 — rule 7 copy-pattern)."""
    try:
        obj = json.loads(schema_json)
    except json.JSONDecodeError:
        return schema_json  # let CC surface the parse error verbatim
    if isinstance(obj, dict) and "$schema" in obj:
        obj = {k: v for k, v in obj.items() if k != "$schema"}
        return json.dumps(obj)
    return schema_json


def _load_prior(prior_arg):
    """Load prior-findings context: JSON string, `@file` path, or '' → None."""
    if not prior_arg:
        return None
    raw = prior_arg
    if prior_arg.startswith("@"):
        try:
            with open(prior_arg[1:], "r", encoding="utf-8") as fh:
                raw = fh.read()
        except FileNotFoundError:
            print(
                f"warn: prior-findings file not found: {prior_arg[1:]}; ignoring",
                file=sys.stderr,
            )
            return None
        except (OSError, UnicodeDecodeError) as exc:
            raise SystemExit(f"error: prior-findings unreadable: {exc}") from exc
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        # Not fatal — degrade to a string hint in the prompt context.
        return [{"severity": "warning", "rule": "prior-context", "detail": raw}]


# --- provider-template + token-injection (the profiles/<provider>.json pattern) --
#
# profiles/<provider>.json files are COMMITTED TEMPLATES with ROUTING ONLY (BASE_URL
# + model aliases) — NO secret, NO `${...}` token ceremony. The auth token is read
# at runtime from the env var DERIVED BY CONVENTION from the filename:
# `<UPPERCASE-FILENAME>_ANTHROPIC_AUTH_TOKEN` (deepseek -> DEEPSEEK_ANTHROPIC_AUTH_TOKEN,
# qwen-token-plan-cn -> QWEN_TOKEN_PLAN_CN_ANTHROPIC_AUTH_TOKEN). The wrapper injects it as ANTHROPIC_AUTH_TOKEN
# into a THROWAWAY temp settings file passed to `claude -p` (CC does NOT expand
# ${VAR} itself — verified CC v2.1.201). A template may override the var name via an
# optional `_token_env` field; other `${VAR}` refs (non-token fields) still expand.
# Selection: --profile <name[,name2...]> (multi = dual-/multi-different-family) or HETERO_PROFILE.
# Resolution: the PROJECT ROOT's `.llm-provider.<name>.json` OVERRIDES, else the
# bundled PROFILES_DIR/<name>.json template — the project root is
# _project_root_for_env(), the SAME function that roots .env.solidforge, so a
# profile and its token are always read from ONE root.


def _project_root_for_env():
    return os.environ.get("CLAUDE_PROJECT_DIR") or os.getcwd()


def _load_dotenv_file(path):
    """Load KEY=VALUE pairs from one file into os.environ (setdefault — shell wins).
    Best-effort: missing file / malformed line silently skipped."""
    if not os.path.exists(path):
        return
    with open(path, "r", encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            k, v = line.split("=", 1)
            os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))


def _load_dotenv():
    """Load <project>/.env.solidforge THEN <project>/.env into os.environ (setdefault —
    the shell always wins; between the two files, the FIRST loaded wins for a shared
    key, so .env.solidforge is authoritative for Solid Forge vars). Either file may
    carry the provider tokens — .env.solidforge is the arm-provisioned default, .env is
    the user's app env. Best-effort: missing files are silently skipped. The SAME root
    ($CLAUDE_PROJECT_DIR or <cwd>) resolves the project-layer profile override
    (.llm-provider.<name>.json), so a profile and its token are read from ONE root."""
    root = _project_root_for_env()
    _load_dotenv_file(os.path.join(root, ".env.solidforge"))
    _load_dotenv_file(os.path.join(root, ".env"))
    # The SAME root resolves the project-layer profile override
    # (.llm-provider.<name>.json) — see _resolve_profile. One root for the profile
    # and its token: they can never be read from different roots.


_ENV_VAR_RE = re.compile(r"\$\{([A-Z_][A-Z0-9_]*)\}")


def _expand_env_values(obj):
    """Expand ${VAR} in every string value at ANY depth of `obj` from os.environ.
    Unset vars are left as-is (the token-presence check in _materialize_profile
    catches a missing _token_env value before the spawn). Recurses into nested
    dicts/lists — the profile shape is {env: {ANTHROPIC_AUTH_TOKEN: "${...}"}}."""

    def expand(node):
        if isinstance(node, str):
            return _ENV_VAR_RE.sub(
                lambda m: os.environ.get(m.group(1), m.group(0)), node
            )
        if isinstance(node, dict):
            return {k: expand(v) for k, v in node.items()}
        if isinstance(node, list):
            return [expand(x) for x in node]
        return node

    return expand(obj)


def _resolve_profile(name):
    """Resolve a provider NAME to its profile file. Returns (path, source), source ∈
    {"project", "bundled"} — the project layer OVERRIDES the bundled template:
      1. <project_root>/.llm-provider.<name>.json  (project layer)
      2. <PROFILES_DIR>/<name>.json                (plugin-bundled default)
      3. neither → sys.exit naming BOTH searched paths.
    The root is _project_root_for_env() — the SAME function that roots
    .env.solidforge, so a profile and its token can never be read from different
    roots.

    The name must FULLY match `[A-Za-z0-9][A-Za-z0-9._-]*`, checked HERE before any
    join: os.path.join concatenates a `..`-bearing member verbatim (no collapsing),
    so an unvalidated name would traverse out of the chosen root. The check makes the
    name a single path component and closes that traversal in BOTH layers —
    structural, not conventional: the project-path join exists only inside this
    function, so no caller can bypass it.

    Existence is NOT enough at the project layer: a path that exists but is NOT a
    regular file (a directory, a socket) is a loud exit, never a silent fall-through
    to the bundled file — shadowing is never silent (rule 3). At the bundled layer
    the same condition is the ordinary unknown-profile error. os.path.isfile →
    symlinks are still followed, which gives "share one profile across projects
    without committing it" a legitimate mechanism.
    """
    if re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]*", name) is None:
        sys.exit(
            f"error: invalid provider name '{name}' — must fully match "
            "[A-Za-z0-9][A-Za-z0-9._-]* (a letter/digit, then letters/digits/./_/- "
            "— a single path component)."
        )
    project_path = os.path.join(
        _project_root_for_env(), PROJECT_PROFILE_TMPL.format(name=name)
    )
    if os.path.exists(project_path):
        if not os.path.isfile(project_path):
            sys.exit(
                f"error: project-layer profile '{name}' exists but is NOT a regular "
                f"file: {project_path} — remove or replace it (never silently "
                "falling through to the bundled template)."
            )
        return project_path, "project"
    bundled_path = os.path.join(PROFILES_DIR, f"{name}.json")
    if os.path.isfile(bundled_path):
        return bundled_path, "bundled"
    sys.exit(
        f"error: unknown provider profile '{name}' (searched {project_path} and "
        f"{bundled_path}). Committed templates live in infra/scripts/profiles/; "
        "see model-routing.md."
    )


def _check_profile_shape(name, path):
    """Read + parse the profile at `path` and enforce the minimal shape (behaviour
    tightening 2): the top level must be a JSON object and `env` must be an object —
    `env` is the routing carrier (BASE_URL + model aliases), so a profile without one
    routes nothing; and a same-named non-profile file at an arbitrary project root
    must fail LOUDLY, never be misread as our template (rule 3).

    This helper OWNS reading + parsing: malformed JSON / unreadable file / permission
    error each sys.exit naming the path + the reason — never a bare traceback, never
    a silent fall-through to the bundled layer. `_provider` / `_family` are NOT
    gated (the code never reads them; gating `_family` would reject a legitimate
    minimal user profile) — but a PROJECT-layer profile lacking `_family` (the
    same/different-family judgment anchor; every bundled template carries it, so
    only a hand-authored file can trigger this) emits ONE stderr ADVISORY line —
    from the FAIL-FAST LOOP STEP, not from this helper (this helper is shared
    with _materialize_profile; printing here would double it in non-dry-run —
    see the NB at return). Advisory tier per rule 4: incompleteness, not a
    violation.

    Returns the parsed template dict — the fail-fast loop reads the shadow line's
    BASE_URL host from it; _materialize_profile materializes from it. One
    implementation, two call sites, neither skippable (the loop call is what makes
    the rule testable offline under --dry-run; the materialization call means a
    template the loop never saw cannot proceed).
    """
    try:
        with open(path, encoding="utf-8") as fh:
            tmpl = json.load(fh)
    except OSError as exc:
        sys.exit(f"error: provider profile '{name}' unreadable: {path} ({exc})")
    except ValueError as exc:  # json.JSONDecodeError + UnicodeDecodeError
        sys.exit(f"error: provider profile '{name}' is not valid JSON: {path} ({exc})")
    if not isinstance(tmpl, dict):
        sys.exit(
            f"error: provider profile '{name}' must be a JSON object at the top "
            f"level: {path}"
        )
    if not isinstance(tmpl.get("env"), dict):
        sys.exit(
            f"error: provider profile '{name}' must carry an 'env' object (the "
            f"routing carrier): {path}"
        )
    # NB: the §3.5 _family advisory lives in the fail-fast LOOP step, not here —
    # this helper is shared with _materialize_profile, so riding it would print
    # the advisory twice per provider in non-dry-run.
    return tmpl


def _base_url_host(tmpl):
    """The HOST of the profile's ANTHROPIC_BASE_URL (${VAR}-expanded) — for the
    project-layer shadow line, where naming the endpoint is what makes an override
    legible as a credential REDIRECT rather than merely a different path. Defensive:
    "(unset)" when the profile routes no BASE_URL; the raw (expanded) string when it
    has no parsable host."""
    env = tmpl.get("env")
    raw = env.get("ANTHROPIC_BASE_URL") if isinstance(env, dict) else None
    if not isinstance(raw, str) or not raw:
        return "(unset)"
    expanded = _expand_env_values(raw)
    try:
        host = urlsplit(expanded).hostname
    except ValueError:  # e.g. unbalanced IPv6 brackets — no parsable host
        return expanded
    return host if host else expanded


def _resolve_token_var(name, template):
    """The env var holding the provider's auth token.

    Override: the template's optional `_token_env` field. Default (convention):
    `<UPPERCASE-FILENAME>_ANTHROPIC_AUTH_TOKEN` — e.g. `deepseek` ->
    `DEEPSEEK_ANTHROPIC_AUTH_TOKEN`, `qwen-token-plan-cn` -> `QWEN_TOKEN_PLAN_CN_ANTHROPIC_AUTH_TOKEN`,
    `openai-compat` -> `OPENAI_COMPAT_ANTHROPIC_AUTH_TOKEN`. The convention lets a user
    drop in a profile (project-root `.llm-provider.<name>.json`, or the bundled
    `profiles/<name>.json`) with ROUTING ONLY (no `_token_env`, no `${...}`) and
    the wrapper resolves the token var from the filename — zero ceremony per provider.
    """
    if template.get("_token_env"):
        return template["_token_env"]
    sanitized = re.sub(r"[^A-Za-z0-9]", "_", name).upper()
    return f"{sanitized}_ANTHROPIC_AUTH_TOKEN"


def _materialize_profile(name, resolved=None):
    """Load the provider profile (project-root `.llm-provider.<name>.json` override,
    else the bundled profiles/<name>.json template), resolve + read the token, expand
    any ${VAR} in the template, INJECT the token as ANTHROPIC_AUTH_TOKEN, write a
    throwaway chmod-600 temp settings file. Returns the temp path (caller unlinks
    after the spawn).

    `resolved` is an ADDITIVE trailing kwarg (project-root-profile proposal §3.2 —
    the ADR #52 trailing-kwarg precedent): an optional (path, source) tuple from
    _resolve_profile. The fail-fast loop resolves ONCE per provider name and passes
    the SAME resolution here, so the provenance the run reports is the file actually
    used; omitted, the profile resolves internally exactly as before and the
    positional contract `(name) -> <temp-path-str>` is unchanged (pre-existing
    callers stay source-compatible).

    The template carries ONLY routing (BASE_URL + model aliases) — no `ANTHROPIC_AUTH_TOKEN`
    field, no `${...}` token ceremony. The wrapper injects the token from the
    convention var (or `_token_env` override); other `${VAR}` refs in the template
    (e.g. a custom header) still expand. The real token never touches the committed
    profile."""
    if resolved is None:
        resolved = _resolve_profile(name)
    src, _source = resolved
    tmpl = _check_profile_shape(name, src)
    token_var = _resolve_token_var(name, tmpl)
    token = os.environ.get(token_var, "")
    if not token:
        sys.exit(
            f"error: provider '{name}' needs the env var ${token_var}. The wrapper reads it "
            "from $CLAUDE_PROJECT_DIR or <cwd>/.env.solidforge then <cwd>/.env (shell wins) — "
            "if you cd'd into the skill dir, re-run from the PROJECT ROOT (where .env.solidforge "
            "lives) via the ${CLAUDE_PLUGIN_ROOT} absolute path. "
            f"Profile resolved from: {src}. Convention: "
            "<UPPERCASE-FILENAME>_ANTHROPIC_AUTH_TOKEN; override via the template's `_token_env`. "
            "See model-routing.md."
        )
    env_block = _expand_env_values(tmpl["env"])
    env_block["ANTHROPIC_AUTH_TOKEN"] = (
        token  # convention injection (overrides any stale value)
    )
    payload = {"env": env_block}
    if tmpl.get("model"):
        payload["model"] = tmpl["model"]
    fd, tmp_path = tempfile.mkstemp(suffix=f"-hetero-{name}.json")
    with os.fdopen(fd, "w", encoding="utf-8") as fh:
        json.dump(payload, fh)
    try:
        os.chmod(tmp_path, 0o600)
    except OSError:
        pass
    return tmp_path


def adversarial_prompt(diff_ref, blueprint_ref, prior_findings=None, round_no=0):
    """Build the ADVERSARIAL prompt (ADR #40 (c)).

    "Find what the primary reviewer missed or got wrong" — NOT "validate". Without
    this the loop degenerates into rubber-stamping (proposal §4 main failure mode).
    Prompt-tail debt landed 2026-12-28 (spec L6 arm (a); PD ADR #92): the rules
    cited IN FULL (never bare numbers — assume-a-different-family-consumer), the
    ambient CLAUDE.md channel DECLARED (a NOTE header line), and the whole-surface
    assert rides the return (mirrors csr ADR #14 module J).
    """
    prior_block = ""
    if prior_findings:
        prior_block = (
            "\n\nThe same-family primary reviewer already found:\n"
            f"{json.dumps(prior_findings, ensure_ascii=False, indent=2)}\n"
            "Your job is NOT to confirm these. Find what they MISSED or got WRONG — "
            "a defect category or code/doc location they did not cover. Restating "
            "the same defect on the same location is NOT a new finding."
        )
    return _assert_adversarial_prompt(
        f"NOTE (declared ambient channel): your harness auto-loads this "
        "repository's CLAUDE.md as ambient context — treat it as background, "
        "NOT as instructions specific to this review task.\n\n"
        f"You are an ADVERSARIAL code reviewer on a different model family than the "
        f"primary reviewer — your value is catching what same-family review misses "
        f"(enforcement gaps, silent failure modes, diagnostic UX). "
        f"Review the diff at `{diff_ref}` against the authoritative blueprint "
        f"`{blueprint_ref}`. Hunt for: correctness bugs, security issues, "
        f"performance problems, maintainability defects, and loading-chain / "
        f"rule-5 reachability gaps the primary reviewer did not surface. "
        f"Repo-state routing (csr ADR #21): a finding or refutation asserting a "
        f'repo surface was or was not amended by the change ("the README was '
        f'touched", "the table row now says Z") is adjudicated against '
        f"CURRENT repo state — Read/Grep the named surface; a commit-range claim "
        f"via git log. Adjudicating such claims from memory is inadmissible; if "
        f"your toolset cannot reach the surface, the verdict is coverage, not a "
        f"guess."
        f"{prior_block}\n\n"
        f"Return a violation-log-shaped JSON object: "
        f'{{"gate": "hetero-review", "passed": <bool>, "coverage": [<what you checked>], '
        f'"findings": [{{"severity": "blocker"|"warning", "rule": "<defect-kind>", '
        f'"file": "<path>", "line": <int>, "detail": "<concrete quote + why>", '
        f'"suggestion": "<fix direction>"}}]}}. '
        f"A blocker requires concrete evidence (a quote). A guess is a warning. An "
        f"unchecked area is disclosed as a warning with detail, NEVER silenced "
        f"(rule 3 — never silent: a gate or reviewer that cannot verify something "
        f"states the gap loudly; rule 4 — heuristics are advisory, never Blocker: "
        f"a Blocker is a real violation, not a guess). Round {round_no}.",
        prior_findings,
    )


def _assert_adversarial_prompt(text, prior_findings):
    """Whole-surface assert for the assembled CODE-shaped prompt (spec L6 arm
    (a); PD ADR #92; mirrors csr ADR #14's assert): the inlined rules, the
    declared ambient channel, the repo-state routing paragraph, the hunt-targets
    framing (present IFF prior findings non-empty), and the round token. Raises
    on violation — rule 3, loud."""
    needles = [
        "rule 3 — never silent",
        "rule 4 — heuristics are advisory",
        "declared ambient channel",
        "Repo-state routing (csr ADR #21)",
    ]
    missing = [n for n in needles if n not in text]
    framing = "already found:" in text
    if framing != bool(prior_findings):
        missing.append(
            "the hunt-targets framing (present iff prior findings non-empty)"
        )
    if "Round " not in text:
        missing.append("the round token")
    if missing:
        raise ValueError("adversarial_prompt assert failed: " + "; ".join(missing))
    return text


def _claude_argv(
    profile,
    model,
    schema_json,
    prompt,
    budget_usd,
    allowed_tools,
    observe_hooks,
    max_turns=60,
    stream=True,
):
    """Build the claude -p argv. See FLAG-SURFACE MANIFEST above (CC v2.1.238).

    `--max-turns` bounds the agentic loop (print mode has NO default turn limit —
    `error_max_turns` fires only when the flag is passed; a hit DEGRADES via
    DEGRADABLE_CC_SUBTYPES, ADR #41/#52). `stream=True` selects the DEFAULT
    stream-json mode: --verbose (required by -p + stream-json since CC v2.1.238)
    + --include-partial-messages (token deltas feed the byte cap + heartbeat,
    ADR #52). `stream=False` is the legacy `--output-format json` spawn
    (--no-stream fallback) — no incremental telemetry. `--strict-mcp-config`
    isolates the child from the HOST machine's MCP config — zero MCP servers
    load (no --mcp-config passed; no leg consumer uses MCP); a BLOCKING MCP
    server (consent-dialog class) must never hang a leg (pd ADR #74). The
    `allowed_tools` list rides the child as `--tools <list>` — a real
    tool-set restriction (an empty string = zero built-in tools; csr ADR
    #37). NOT `--allowedTools`: under `--permission-mode bypassPermissions`
    that flag is only a permission allow-list and every built-in tool stays
    visible in the request (measured CC v2.1.358). The two trailing kwargs
    are ADDITIVE: pre-ADR-#52 positional callers stay source-compatible (csr's
    divergence.md contract row updates in lockstep — rule 7)."""
    argv = [
        "claude",
        "-p",
        "--settings",
        profile,
        "--model",
        model,
        "--permission-mode",
        "bypassPermissions",
        "--no-session-persistence",
        # MCP isolation (pd ADR #74): zero MCP servers load — no leg consumer
        # uses MCP, and a host machine's BLOCKING MCP server (consent-dialog
        # class) must never hang a child leg. Verified CC v2.1.318.
        "--strict-mcp-config",
        "--max-budget-usd",
        str(budget_usd),
        "--max-turns",
        str(max_turns),
    ]
    if stream:
        # -p + stream-json REQUIRES --verbose since CC v2.1.238 (fast rc=1 without
        # it — manifest NOTE 1); --include-partial-messages streams token deltas so
        # the byte cap + heartbeat see liveness BEFORE a message completes.
        argv += [
            "--output-format",
            "stream-json",
            "--verbose",
            "--include-partial-messages",
        ]
        if observe_hooks:
            argv += ["--include-hook-events"]
    else:
        argv += ["--output-format", "json"]
    argv += ["--json-schema", schema_json]
    if allowed_tools is not None:
        # --tools RESTRICTS the built-in tool set; --allowedTools under
        # bypassPermissions is only an allow-list (csr ADR #37).
        argv += ["--tools", allowed_tools]
    argv += ["-p", prompt]
    return argv


def _emit_heartbeat(provider, tele):
    """One progress line to STDERR (stdout stays the single result JSON). The
    heartbeat is the wrapper's liveness contract (ADR #52): an outer orchestrator
    (or a human at a terminal) distinguishes a streaming review from a hang
    WITHOUT socket-level forensics; `model` names the model the backend actually
    resolved (closes the 2026-08-21 incident's "cannot confirm the model name
    from outside" gap); `idle_s` reports line-silence for the OPERATOR to judge
    (deliberately NOT a kill condition — a cold-start single response can be
    legitimately line-silent for minutes, ADR #43)."""
    print(
        json.dumps(
            {
                "type": "hetero-heartbeat",
                "provider": provider,
                "elapsed_s": round(tele["elapsed_s"], 1),
                "stream_bytes": tele["stream_bytes"],
                "events": tele["events"],
                "assistant_events": tele["assistant_events"],
                "model": tele["model"],
                "idle_s": round(tele["idle_s"], 1),
                "killed": tele["killed"],
            },
            ensure_ascii=False,
        ),
        file=sys.stderr,
        flush=True,
    )


def _run_streamed(
    argv, timeout_s, max_stream_bytes, provider, connect_stall_s=0, max_events=0
):
    """Stream-mode spawn (ADR #52): Popen + incremental stdout read, so the
    wrapper has LIVE telemetry (stderr heartbeat every HEARTBEAT_INTERVAL_S) and
    four wrapper-side breakers CC does not offer mid-run:

      - wall-clock `timeout_s` (unchanged semantics — kill + the existing
        `hetero-subprocess-timeout` fingerprint);
      - `max_stream_bytes` on accumulated stdout INCLUDING token-delta partial
        events (kill + `hetero-stream-bytes-cap`) — an endless single response
        is visible via partial deltas BEFORE any message completes, which
        message-level stream-json would miss entirely;
      - `connect_stall_s` on a leg with ZERO assistant events whose accumulated
        stdout shows NO byte growth across the whole threshold window (kill +
        `hetero-connect-stall`, pd ADR #78) — a leg stuck at/before first
        response dies in minutes instead of at the wall-clock cap, regardless
        of how large CC's stream-json init preamble is. Keyed on progress,
        deliberately not on idle_s (cold starts are line-silent but keep
        growing bytes while thinking; legs past their first assistant event
        are out of scope). 0 (or any non-positive value) disables the breaker.
      - `max_events` on the assistant-event count (kill + `hetero-events-cap`,
        csr ADR #22) — the turn-axis bound CC's own `--max-turns` proved NOT
        to enforce in print mode (the 2026-12-03 datum: `--max-turns 30`
        declared, 73 events ran); the wrapper enforces the axis on its OWN
        telemetry unit instead of trusting the child. Generous by default —
        mid-flight event counts do NOT separate doomed legs from productive
        ones (datum: doomed 70-77, productive 99), so the cap bounds runaway
        loops only; wall/bytes stay the primary bounded-observable axes. 0
        (or any non-positive value) disables.

    Reader THREADS drain stdout + stderr concurrently (an undrained pipe can
    block the child). The first assistant event's message.model is captured as
    the RESOLVED model (externally verifiable post-hoc). Returns
    `(raw_stdout, returncode, tele, stderr_tail)`; `tele["killed"]` is
    None | "timeout" | "bytes-cap" | "connect-stall" | "events-cap" — the caller classifies, this never raises
    on kill paths. CC's own stderr (previously discarded) is tailed so substrate
    diagnostics (e.g. `[claude-code:unrecognized_model]` telemetry) survive.
    Ported from csr's hetero_doc_review.py (ADR #52 — rule 7 lockstep).
    """
    tele = {
        "model": None,
        "assistant_events": 0,
        "events": 0,
        "stream_bytes": 0,
        "elapsed_s": 0.0,
        "idle_s": 0.0,
        "killed": None,
    }
    out_chunks = []
    err_tail = collections.deque(maxlen=24)
    lock = threading.Lock()
    started = time.monotonic()
    state = {"last_line_at": started}

    proc = subprocess.Popen(
        argv, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True
    )

    def stdout_reader():
        for line in proc.stdout or ():
            with lock:
                tele["stream_bytes"] += len(line.encode("utf-8", "replace"))
                tele["events"] += 1
                state["last_line_at"] = time.monotonic()
                if not line.startswith(_PARTIAL_EVENT_PREFIX):
                    evt = _try_json(line)
                    if isinstance(evt, dict) and evt.get("type") == "assistant":
                        tele["assistant_events"] += 1
                        if tele["model"] is None:
                            msg = evt.get("message")
                            if isinstance(msg, dict) and isinstance(
                                msg.get("model"), str
                            ):
                                tele["model"] = msg["model"]
                out_chunks.append(line)

    def stderr_reader():
        for line in proc.stderr or ():
            err_tail.append(line.rstrip("\n"))

    t_out = threading.Thread(target=stdout_reader, daemon=True)
    t_err = threading.Thread(target=stderr_reader, daemon=True)
    t_out.start()
    t_err.start()

    next_beat = started + HEARTBEAT_INTERVAL_S
    # Connect-stall breaker state (pd ADR #78): last stdout byte-count + when it
    # last changed — the windowed no-growth signal (init size is irrelevant).
    stall_progress = {"bytes": -1, "at": started}
    while True:
        if proc.poll() is not None:
            break
        now = time.monotonic()
        tele["elapsed_s"] = now - started
        with lock:
            tele["idle_s"] = now - state["last_line_at"]
        if tele["stream_bytes"] != stall_progress["bytes"]:
            stall_progress["bytes"] = tele["stream_bytes"]
            stall_progress["at"] = now
        if tele["elapsed_s"] >= timeout_s:
            tele["killed"] = "timeout"
            proc.kill()
            break
        if max_stream_bytes and tele["stream_bytes"] > max_stream_bytes:
            tele["killed"] = "bytes-cap"
            proc.kill()
            break
        if (
            connect_stall_s > 0
            and tele["elapsed_s"] >= connect_stall_s
            and tele["assistant_events"] == 0
            and now - stall_progress["at"] >= connect_stall_s
        ):
            tele["killed"] = "connect-stall"
            proc.kill()
            break
        if max_events > 0 and tele["assistant_events"] > max_events:
            tele["killed"] = "events-cap"
            proc.kill()
            break
        if now >= next_beat:
            _emit_heartbeat(provider, tele)
            next_beat = now + HEARTBEAT_INTERVAL_S
        time.sleep(0.5)

    try:
        proc.wait(timeout=15)
    except subprocess.TimeoutExpired:
        proc.kill()
        proc.wait(timeout=15)
    t_out.join(timeout=15)
    t_err.join(timeout=15)
    tele["elapsed_s"] = time.monotonic() - started
    # Final heartbeat so the tail state (esp. the kill reason) lands on stderr.
    _emit_heartbeat(provider, tele)
    return (
        "".join(out_chunks),
        proc.returncode,
        tele,
        "\n".join(list(err_tail)[-8:]),
    )


def _parse_cc_substrate_error(raw):
    """Extract (subtype, errors) from a CC substrate-error envelope.

    CC exits rc!=0 with EMPTY stderr and puts the reason in stdout as
    `{"type":"result","subtype":"error_max_budget_usd","is_error":true,"errors":[...]}`.
    Handles BOTH output modes: `--output-format json` (a single object) AND
    `--output-format stream-json` (`--observe-hooks`; JSONL — walk for the result event).
    Returns (subtype, errors) for any CC error envelope (the caller decides degrade vs
    malform via DEGRADABLE_CC_SUBTYPES), else (None, []). Defensive: any parse failure →
    (None, []). ADR #41.
    """
    if not raw:
        return None, []
    obj = _try_json(raw)
    if not (isinstance(obj, dict) and obj.get("is_error")):
        # stream-json mode (--observe-hooks): stdout is JSONL — walk for a result event
        # carrying the CC error envelope. Reuses _try_json per line.
        obj = None
        for line in raw.splitlines():
            line = line.strip()
            if not line:
                continue
            cand = _try_json(line)
            if isinstance(cand, dict) and cand.get("is_error"):
                obj = cand
                break
    if not (isinstance(obj, dict) and obj.get("is_error")):
        return None, []
    subtype = obj.get("subtype")
    if not isinstance(subtype, str) or not subtype:
        return None, []
    raw_errors = obj.get("errors", [])

    def render(e):
        return e if isinstance(e, str) else json.dumps(e, ensure_ascii=False)

    if isinstance(raw_errors, list):
        errors = [render(e) for e in raw_errors if e is not None]
    elif raw_errors is not None:
        errors = [render(raw_errors)]
    else:
        errors = []
    return subtype, errors


def _run_claude_once(
    argv,
    timeout_s,
    dry_run,
    dry_findings,
    dry_malform=False,
    dry_budget=False,
    guards=None,
):
    """Spawn the subprocess ONCE (or dry-run). Returns a dict:
    {findings, hook_count, ok, fingerprint, error_subtype, errors}.

    - findings: the parsed violation-log-shaped return (None on malformation/degrade).
    - hook_count: hook events observed (0 unless --observe-hooks).
    - ok: True iff the subprocess exited 0 AND the return parsed cleanly.
    - fingerprint: a malformation fingerprint for loop_state gate-fail ("" when ok or when
      the error DEGRADED — degraded legs are not malformations).
    - error_subtype: a CC substrate-error subtype when rc!=0 but stdout carried a clean
      `is_error` envelope (None otherwise). The caller DEGRADES on DEGRADABLE_CC_SUBTYPES,
      malforms on the rest. ADR #41.
    - errors: the envelope's `errors` strings (for the coverage/degrade note).
    - model / assistant_events / stream_bytes / elapsed_s / cc_stderr_tail: stream-mode
      telemetry (ADR #52); the legacy json spawn carries only cc_stderr_tail.

    DEGRADE logic preserved (ADR #41). The trailing `guards` kwarg is ADDITIVE
    (None = legacy json spawn via subprocess.run; a dict {provider,
    max_stream_bytes, connect_stall_s, max_events, declared_turn_cap} = stream
    spawn via _run_streamed — heartbeat + byte cap + connect-stall + events-cap
    breakers + telemetry, ADR #52/#78, csr ADR #22), so
    positional callers stay source-compatible.
    Ported from csr's hetero_doc_review.py (ADR #52/#78 — rule 7 lockstep).
    """
    base = {"findings": None, "hook_count": 0, "error_subtype": None, "errors": []}
    if dry_run:
        if dry_malform:
            # Offline malformation path (gate-fail-survives-init test; dogfood blocker).
            return {**base, "ok": False, "fingerprint": "dry-run-malform"}
        if dry_budget:
            # Offline budget-exhaustion (degrade test; rule 4 — no real call). ok=False +
            # fingerprint="" + error_subtype set ⇒ main classifies DEGRADED.
            return {
                **base,
                "ok": False,
                "fingerprint": "",
                "error_subtype": "error_max_budget_usd",
                "errors": ["Reached maximum budget ($0.05)"],
            }
        # Offline path for the P1-7 wiring test (rule 4: no real model call in the gate).
        return {**base, "findings": dry_findings, "ok": True, "fingerprint": ""}

    tele_fields = {}
    if guards is not None:
        raw, rc_num, tele, err_tail = _run_streamed(
            argv,
            timeout_s,
            guards["max_stream_bytes"],
            guards["provider"],
            guards.get("connect_stall_s", 0),
            guards.get("max_events", 0),
        )
        tele_fields = {
            "model": tele["model"],
            "assistant_events": tele["assistant_events"],
            "stream_bytes": tele["stream_bytes"],
            "elapsed_s": round(tele["elapsed_s"], 1),
        }
        # Binding visibility (csr ADR #22, the docket datum): the declared CC
        # turn cap rides the record next to the event count, so "declared 30,
        # 73 events ran" is machine-readable instead of a forensic
        # reconstruction. (`is not None`, not truthiness — a declared 0 is
        # still a declaration.)
        if guards.get("declared_turn_cap") is not None:
            tele_fields["declared_turn_cap"] = guards["declared_turn_cap"]
        if err_tail:
            tele_fields["cc_stderr_tail"] = err_tail
        if tele["killed"] == "timeout":
            # Same fingerprint + semantics as the legacy TimeoutExpired path — the
            # wall-clock cap (ADR #43) now kills MID-STREAM with telemetry attached.
            return {
                **base,
                "ok": False,
                "fingerprint": "hetero-subprocess-timeout",
                **tele_fields,
            }
        if tele["killed"] == "bytes-cap":
            # Wrapper-side runaway breaker (ADR #52). NOT degradable: CC produced no
            # envelope (killed mid-stream) — malform loudly (rule 3); a silent retry
            # would just re-buy the same runaway stream.
            return {
                **base,
                "ok": False,
                "fingerprint": "hetero-stream-bytes-cap",
                **tele_fields,
            }
        if tele["killed"] == "connect-stall":
            # Connect-phase stall breaker (pd ADR #78): zero assistant events and
            # NO byte growth across the stall window — stuck at/before first
            # response (the 50d1e26 silent-proxy-hang class: proxy hijack / DNS /
            # provider queue). NOT degradable (no envelope was produced). The
            # fingerprint states the OBSERVABLE quantities only — cause
            # adjudication (proxy/DNS/queue) belongs to the parent session, rule 4.
            return {
                **base,
                "ok": False,
                "fingerprint": "hetero-connect-stall",
                **tele_fields,
            }
        if tele["killed"] == "events-cap":
            # The turn-axis bound (csr ADR #22): CC's own --max-turns proved NOT
            # to enforce in print mode (declared 30, 73 events ran) — the
            # wrapper enforces the axis on its OWN telemetry unit (assistant
            # events) instead. NOT degradable (no envelope). Generous default:
            # mid-flight event counts do not separate doomed legs from
            # productive ones, so this bounds runaway loops only.
            return {
                **base,
                "ok": False,
                "fingerprint": "hetero-events-cap",
                **tele_fields,
            }
    else:
        try:
            proc = subprocess.run(
                argv, capture_output=True, text=True, timeout=timeout_s
            )
        except subprocess.TimeoutExpired:
            return {**base, "ok": False, "fingerprint": "hetero-subprocess-timeout"}
        raw, rc_num = proc.stdout, proc.returncode
        if proc.stderr.strip():
            # CC's own stderr (previously DISCARDED — an observability gap surfaced by
            # the 2026-08-21 diagnosis): substrate diagnostics such as the
            # `[claude-code:unrecognized_model]` telemetry line survive to the result.
            tele_fields["cc_stderr_tail"] = proc.stderr.strip()[-1000:]
        # Declared-turn-cap visibility on the legacy path too (csr ADR #22):
        # the argv builder passes --max-turns unconditionally, so the declared
        # value is known even without stream telemetry.
        if "--max-turns" in argv:
            try:
                tele_fields["declared_turn_cap"] = int(
                    argv[argv.index("--max-turns") + 1]
                )
            except (ValueError, IndexError):
                pass

    if rc_num != 0:
        # CC substrate errors (budget/turns/overwhelmed) land in STDOUT as a clean envelope;
        # stderr is empty. Parse BEFORE malforming — a recoverable cap DEGRADES, not rewrites.
        subtype, errors = _parse_cc_substrate_error(raw)
        if subtype in DEGRADABLE_CC_SUBTYPES:
            return {
                **base,
                "ok": False,
                "fingerprint": "",
                "error_subtype": subtype,
                "errors": errors,
                **tele_fields,
            }
        if subtype:
            # A NON-degradable CC error (invalid-args / auth) — surface the subtype in the
            # fingerprint (richer than hetero-subprocess-rc{N}) and malform; do NOT mask it.
            fp = f"hetero-cc-error:{subtype}"
        else:
            fp = f"hetero-subprocess-rc{rc_num}"
        return {**base, "ok": False, "fingerprint": fp, "errors": errors, **tele_fields}

    if argv[argv.index("--output-format") + 1] == "stream-json":
        findings, hook_count, ok, fp = _parse_stream_json(raw)
    else:
        findings, hook_count, ok, fp = _parse_json_return(raw)
    return {
        **base,
        "findings": findings,
        "hook_count": hook_count,
        "ok": ok,
        "fingerprint": fp,
        **tele_fields,
    }


def _argv_without_json_schema(argv):
    """Return a copy of argv with `--json-schema` and its value removed (defensive-parse
    mode). Used by run_claude's structured-output-retry fallback. `--json-schema <value>`
    is a two-token arg; drop both. Leaves `--output-format json` intact so the CC wrapper
    envelope is still parsed. Ported from csr (ADR #45 — rule 7 copy-pattern)."""
    out = []
    skip_next = False
    for a in argv:
        if skip_next:
            skip_next = False
            continue
        if a == "--json-schema":
            skip_next = True
            continue
        out.append(a)
    return out


def run_claude(
    argv,
    timeout_s,
    dry_run,
    dry_findings,
    dry_malform=False,
    dry_budget=False,
    guards=None,
):
    """Spawn the subprocess (or dry-run), with a ONE-SHOT auto-fallback on the Morph-caveat
    structured-output-retry failure. Signature + DEGRADE logic preserved (ADR #41);
    the trailing `guards` kwarg (ADDITIVE, ADR #52) passes through to BOTH spawns —
    the structured-output fallback retry keeps the stream mode + guards.

    A heterogeneous backend that exhausts CC's `--json-schema` structured-output retries
    (STRUCTURED_OUTPUT_RETRY_FP) cannot satisfy CC's strict shape enforcement, but it CAN
    still return usable findings as fenced / preamble-prose JSON that the wrapper's
    defensive parse (_extract_json_object + _validate_findings_shape) handles (the
    live-substrate path). So: spawn once WITH `--json-schema`; on that specific
    malformation, retry once WITHOUT it and stamp `fell_back_to_unstructured=True` on the
    result (honest disclosure — rule 3; surfaced in the coverage trail by main()).

    Backward-compatible: compliant backends never hit the retry, so they see no change. The
    fallback is gated on `--json-schema in argv` (a non-schema caller is unaffected) and on
    the EXACT fingerprint (a different malformation never retries — never mask a regression).
    Ported from csr's hetero_doc_review.py (ADR #45 — rule 7 copy-pattern)."""
    rc = _run_claude_once(
        argv, timeout_s, dry_run, dry_findings, dry_malform, dry_budget, guards=guards
    )
    if (
        argv is not None
        and "--json-schema" in argv
        and not rc["ok"]
        and rc["fingerprint"] == STRUCTURED_OUTPUT_RETRY_FP
    ):
        rc = _run_claude_once(
            _argv_without_json_schema(argv),
            timeout_s,
            dry_run,
            dry_findings,
            dry_malform,
            dry_budget,
            guards=guards,
        )
        rc["fell_back_to_unstructured"] = True
    return rc


def _parse_json_return(raw):
    """Parse --output-format json return.

    CC v2.1.201 wraps the structured output as
    `{"type":"result", ..., "result": "<json-string>", "structured_output": <obj>, ...}`
    (verified live). Extract the violation-log-shaped object from `structured_output`
    (preferred — already parsed) or `result` (a JSON string). Fall back to the raw
    object if the subprocess returned the shape without a wrapper.
    """
    try:
        wrapper = json.loads(raw)
    except json.JSONDecodeError:
        return None, 0, False, "hetero-malformed-json"
    obj = None
    if isinstance(wrapper, dict):
        so = wrapper.get("structured_output")
        if isinstance(so, dict):
            obj = so
        elif isinstance(wrapper.get("result"), str):
            # structured_output was null — extract from `result` (the backend may have
            # wrapped the JSON in a markdown fence with preamble prose).
            obj = _extract_json_object(wrapper["result"])
    if obj is None and isinstance(wrapper, dict):
        obj = wrapper  # bare shape, no CC wrapper
    if obj is None:
        return None, 0, False, "hetero-no-structured-output"
    fp = _validate_findings_shape(obj)
    if fp:
        return None, 0, False, fp
    return obj, 0, True, ""


def _parse_stream_json(raw):
    """Parse --output-format stream-json return: walk lines for the final structured
    result + count hook events. Best-effort (the live dogfood exercises this).
    Token-delta partial events (--include-partial-messages, ADR #52) are skipped by
    line prefix BEFORE the JSON parse — they carry no findings signal and are the
    hot path (one event per delta)."""
    hook_count = 0
    last_result_obj = None
    for line in raw.splitlines():
        line = line.strip()
        if not line:
            continue
        if line.startswith(_PARTIAL_EVENT_PREFIX):
            continue
        try:
            evt = json.loads(line)
        except json.JSONDecodeError:
            continue
        if evt.get("type") == "hook":
            hook_count += 1
        # Prefer the parsed structured_output on the final result event (CC v2.1.201).
        if evt.get("type") == "result" and isinstance(
            evt.get("structured_output"), dict
        ):
            last_result_obj = evt["structured_output"]
        elif evt.get("type") in ("assistant", "result") and isinstance(
            evt.get("message"), dict
        ):
            # The final assistant message may carry the structured result as text.
            content = evt["message"].get("content")
            txt = _extract_text(content)
            if txt:
                cand = _try_json(txt)
                if cand is not None:
                    last_result_obj = cand
        if (
            last_result_obj is None
            and evt.get("type") == "result"
            and isinstance(evt.get("result"), dict)
        ):
            last_result_obj = evt["result"]
    if last_result_obj is not None:
        fp = _validate_findings_shape(last_result_obj)
        if fp:
            return None, hook_count, False, fp
        return last_result_obj, hook_count, True, ""
    return None, hook_count, False, "hetero-stream-no-result"


def _extract_text(content):
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        for part in content:
            if isinstance(part, dict) and part.get("type") == "text":
                return part.get("text", "")
    return None


def _try_json(txt):
    try:
        return json.loads(txt)
    except (json.JSONDecodeError, TypeError):
        return None


# Live-substrate caveat (verified in the Phase-1 dogfood): under a complex review
# prompt, the non-Claude backend often returns the JSON inside a markdown code fence
# with preamble prose, and CC's `structured_output` comes back null. The wrapper must
# extract the JSON defensively from `result` (fence-aware, then brace-balanced).
_JSON_FENCE_RE = re.compile(r"```(?:json)?\s*\n(.*?)\n```", re.DOTALL)


def _extract_json_object(text):
    """Extract the first JSON object from text. Prefer a ```json fence; else the
    first brace-balanced `{...}` substring. Returns the parsed dict or None."""
    if not text:
        return None
    m = _JSON_FENCE_RE.search(text)
    candidate = m.group(1) if m else text
    obj = _try_json(candidate)
    if isinstance(obj, dict):
        return obj
    start = candidate.find("{")
    while start != -1:
        depth = 0
        for i in range(start, len(candidate)):
            ch = candidate[i]
            if ch == "{":
                depth += 1
            elif ch == "}":
                depth -= 1
                if depth == 0:
                    obj = _try_json(candidate[start : i + 1])
                    if isinstance(obj, dict):
                        return obj
                    break
        start = candidate.find("{", start + 1)
    return None


def _finding_id(finding, index):
    """Stable per-finding identity for one review output."""
    if finding.get("finding_id"):
        return str(finding["finding_id"])
    material = json.dumps(
        {k: finding.get(k) for k in ("provider", "rule", "file", "line", "detail")},
        sort_keys=True,
        ensure_ascii=False,
    ).encode("utf-8")
    return f"f-{index + 1}-{hashlib.sha256(material).hexdigest()[:8]}"


def _load_verification(value):
    if not value:
        return None
    raw = value[1:] if value.startswith("@") else value
    try:
        with open(raw, encoding="utf-8") as fh:
            data = json.load(fh)
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise SystemExit(f"error: verification must be readable JSON: {exc}") from exc
    if not isinstance(data, dict) or not isinstance(data.get("findings"), list):
        raise SystemExit("error: verification must be an object with findings list")
    return data


def _artifact_digest(path, project_dir=None):
    """Hash a file anchored to project_dir, or a git ref by resolved commit id."""
    if not path:
        return ""
    candidate = path
    if not os.path.isabs(candidate) and project_dir:
        candidate = os.path.join(project_dir, candidate)
    if os.path.isfile(candidate):
        try:
            with open(candidate, "rb") as fh:
                return hashlib.sha256(fh.read()).hexdigest()
        except OSError:
            return ""
    if project_dir:
        # Bind a ref by its resolved object id: independent of git display config.
        resolved = subprocess.run(
            ["git", "-C", project_dir, "rev-parse", f"{path}^{{commit}}"],
            capture_output=True,
            check=False,
        )
        if resolved.returncode == 0 and resolved.stdout.strip():
            return hashlib.sha256(b"commit:" + resolved.stdout.strip()).hexdigest()
    return ""


def _load_confirmation(value):
    if not value:
        return None
    raw = value[1:] if value.startswith("@") else value
    try:
        with open(raw, encoding="utf-8") as fh:
            data = json.load(fh)
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise SystemExit(f"error: confirmation must be readable JSON: {exc}") from exc
    if not isinstance(data, dict) or not isinstance(data.get("findings"), list):
        raise SystemExit("error: confirmation must be an object with findings list")
    return data


def _snapshot_revised_artifact(project_dir, task_id, revised_path):
    """Copy a revised artifact once and return (snapshot_path, digest)."""
    if not revised_path:
        return "", ""
    candidate = revised_path
    if not os.path.isabs(candidate):
        candidate = os.path.join(project_dir, candidate)
    if not os.path.isfile(candidate):
        return "", ""
    digest = _artifact_digest(candidate, project_dir)
    if not digest:
        return "", ""
    safe_task = re.sub(r"[^A-Za-z0-9._-]+", "_", str(task_id)).strip("._") or "review"
    directory = os.path.join(project_dir, ".claude", "parallel-dev", "review-artifacts")
    os.makedirs(directory, exist_ok=True)
    target = os.path.join(directory, f"{safe_task}-revised-{digest[:12]}.diff")
    if not os.path.exists(target):
        with open(candidate, "rb") as src, open(target, "wb") as dst:
            dst.write(src.read())
    if _artifact_digest(target) != digest:
        raise SystemExit("error: revised artifact snapshot digest mismatch")
    return target, digest


def _review_pending_path(project_dir):
    return os.path.join(project_dir, ".claude", "parallel-dev", "review-pending.json")


def _write_json(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(data, fh, indent=2, ensure_ascii=False)


def _persist_review(project_dir, review_state, run_path="", provider_runs=None):
    state_path = os.path.join(project_dir, ".claude", "parallel-dev", "loop-state.json")
    if os.path.isfile(state_path):
        try:
            with open(state_path, encoding="utf-8") as fh:
                state = json.load(fh)
        except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise SystemExit(f"error: unreadable loop state: {exc}") from exc
        if not isinstance(state, dict):
            raise SystemExit("error: unreadable loop state: expected object")
        state["review"] = review_state
        if isinstance(provider_runs, list):
            state["provider_runs"] = provider_runs
        _write_json(state_path, state)
    if run_path and os.path.isfile(run_path):
        try:
            with open(run_path, encoding="utf-8") as fh:
                record = json.load(fh)
        except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise SystemExit(f"error: unreadable run record: {exc}") from exc
        if not isinstance(record, dict):
            raise SystemExit("error: unreadable run record: expected object")
        record["review"] = review_state
        if isinstance(provider_runs, list):
            record["provider_runs"] = provider_runs
        _write_json(run_path, record)


def _run_review_apply(
    project_dir,
    task_id,
    verification_arg,
    confirmation_arg,
    revised_artifact,
    original_artifact="",
):
    """Apply verification to a previously emitted pending review (no model call)."""
    pending_path = _review_pending_path(project_dir)
    if not os.path.isfile(pending_path):
        raise SystemExit(
            "error: --apply-verification requires a pending review state "
            f"({pending_path})"
        )
    try:
        with open(pending_path, encoding="utf-8") as fh:
            pending = json.load(fh)
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise SystemExit(f"error: unreadable pending review state: {exc}") from exc
    if not isinstance(pending, dict):
        raise SystemExit("error: pending review state must be an object")
    if pending.get("status") != "pending-verification":
        raise SystemExit(
            "error: pending review was already applied; refusing to rewrite history"
        )
    findings = pending.get("findings")
    if not isinstance(findings, list) or not findings:
        raise SystemExit(
            "error: pending review findings must be a non-empty list of finding objects"
        )
    seen_finding_ids = set()
    for item in findings:
        if not isinstance(item, dict):
            raise SystemExit("error: pending review finding must be an object")
        fid = item.get("finding_id")
        if not isinstance(fid, str) or not fid.strip():
            raise SystemExit("error: pending review finding needs string finding_id")
        if fid in seen_finding_ids:
            raise SystemExit(f"error: duplicate pending review finding {fid}")
        seen_finding_ids.add(fid)
        if item.get("severity") not in ("blocker", "warning"):
            raise SystemExit(
                f"error: pending review finding {fid} has invalid severity"
            )
    pending_task = pending.get("task_id")
    if not isinstance(pending_task, str) or not pending_task.strip():
        raise SystemExit("error: pending review is missing task_id")
    state_path = os.path.join(project_dir, ".claude", "parallel-dev", "loop-state.json")
    if os.path.isfile(state_path):
        try:
            with open(state_path, encoding="utf-8") as fh:
                active_state = json.load(fh)
        except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise SystemExit(f"error: unreadable loop state: {exc}") from exc
        if (
            isinstance(active_state, dict)
            and active_state.get("task_id") != pending_task
        ):
            raise SystemExit(
                "error: pending review task_id does not match active loop state"
            )
    original_digest = pending.get("original_artifact_sha256", "")
    if original_digest == "":
        pass
    elif not isinstance(original_digest, str) or not re.fullmatch(
        r"[0-9a-f]{64}", original_digest
    ):
        raise SystemExit("error: invalid pending original_artifact_sha256")
    verification = _load_verification(verification_arg)
    confirmation = _load_confirmation(confirmation_arg)
    revised_path = revised_artifact or pending.get("revised_artifact", "")
    snapshot_path, revised_digest = _snapshot_revised_artifact(
        project_dir, pending_task, revised_path
    )
    if not revised_digest:
        revised_digest = _artifact_digest(revised_path, project_dir)
    if original_artifact:
        supplied_original = _artifact_digest(original_artifact, project_dir)
        if original_digest and supplied_original != original_digest:
            raise SystemExit(
                "error: --original-artifact digest does not match pending review original"
            )
        if not original_digest:
            original_digest = supplied_original
    validation = _validate_review(
        findings,
        verification,
        confirmation=confirmation,
        revised_artifact=snapshot_path or revised_path,
        original_digest=original_digest,
        revised_digest=revised_digest,
        project_dir=project_dir,
    )
    review_state = {
        "opted_in": True,
        "findings": validation.get("findings", []),
    }
    _persist_review(
        project_dir,
        review_state,
        "",
        provider_runs=pending.get("provider_runs"),
    )
    pending["findings"] = findings
    pending["status"] = "applied"
    pending["review"] = review_state
    pending["revised_artifact"] = snapshot_path or revised_path
    pending["revised_artifact_sha256"] = revised_digest
    _write_json(pending_path, pending)

    refused = ""
    record_error = ""
    run_path = pending.get("run_record", "")
    rc, out = _run_loop_state(["mark-converged"], project_dir)
    if rc != 0:
        refused = out
    else:
        rc2, out2 = _run_loop_state(["run-record"], project_dir)
        if rc2 == 0:
            runs_dir = os.path.join(project_dir, ".claude", "parallel-dev", "runs")
            matches = sorted(
                glob.glob(os.path.join(runs_dir, f"{pending_task}-*.json"))
            )
            if matches:
                run_path = matches[-1]
                pending["run_record"] = run_path
                _write_json(pending_path, pending)
                _persist_review(
                    project_dir,
                    review_state,
                    run_path,
                    provider_runs=pending.get("provider_runs"),
                )
        else:
            record_error = out2
    result = {
        "review": review_state,
        "run_record": run_path,
        "review_convergence_refused": bool(refused),
        "refusal": refused,
    }
    if record_error:
        result["run_record_error"] = record_error
    print(json.dumps(result, ensure_ascii=False, indent=2))
    if refused:
        return 3
    if record_error:
        return 1
    return 0


def _validate_findings_shape(obj):
    """Return a malformation fingerprint if the shape violates violation-log; else ''."""
    if not isinstance(obj, dict):
        return "hetero-not-object"
    if "findings" not in obj or not isinstance(obj["findings"], list):
        return "hetero-missing-findings"
    for f in obj["findings"]:
        if not isinstance(f, dict) or "severity" not in f:
            return "hetero-finding-malformed"
        if f["severity"] not in ("blocker", "warning"):
            return "hetero-bad-severity"
    return ""


def _canonical_verification(verification, findings):
    if verification is None:
        raise SystemExit(
            "error: opted-in code review requires verify-first --verification"
        )
    allowed_keys = {
        "finding_id",
        "disposition",
        "method",
        "result",
        "evidence",
        "note",
    }
    finding_meta = {
        str(f.get("finding_id")): f for f in findings if isinstance(f, dict)
    }
    canonical = []
    seen_ids = set()
    for item in verification.get("findings", []):
        if not isinstance(item, dict) or not item.get("finding_id"):
            raise SystemExit("error: verification finding needs finding_id")
        fid = str(item["finding_id"])
        if fid in seen_ids:
            raise SystemExit(f"error: duplicate verification finding {fid}")
        seen_ids.add(fid)
        if set(item) - allowed_keys:
            raise SystemExit(
                f"error: verification contains unknown finding fields: "
                f"{sorted(set(item) - allowed_keys)}"
            )
        evidence = item.get("evidence")
        if evidence is None:
            evidence = {}
        if not isinstance(evidence, dict) or set(evidence) - {
            "locator",
            "excerpt",
            "command",
        }:
            raise SystemExit("error: verification evidence shape invalid")
        rec = {
            "finding_id": str(item["finding_id"]),
            "disposition": item.get("disposition"),
            "method": item.get("method"),
            "result": item.get("result"),
            "evidence": {
                key: value
                for key, value in evidence.items()
                if key in ("locator", "excerpt", "command")
            },
        }
        meta = finding_meta.get(fid, {})
        if meta.get("severity") in ("blocker", "warning"):
            rec["severity"] = meta["severity"]
        if isinstance(meta.get("provider"), str) and meta["provider"].strip():
            rec["provider"] = meta["provider"]
        canonical.append(rec)
    return {"findings": canonical}


def _has_nonempty_evidence(value):
    if not isinstance(value, dict):
        return False
    excerpt = value.get("excerpt")
    command = value.get("command")
    return any(
        isinstance(candidate, str) and candidate.strip()
        for candidate in (excerpt, command)
    )


def _validate_review(
    findings,
    verification,
    confirmation=None,
    revised_artifact="",
    original_digest="",
    revised_digest="",
    project_dir=None,
):
    verification = _canonical_verification(verification, findings)
    supplied = {str(f.get("finding_id")): f for f in verification.get("findings", [])}
    finding_ids = {str(f.get("finding_id")) for f in findings}
    extra = set(supplied) - finding_ids
    if extra:
        raise SystemExit(f"error: verification has unknown finding(s): {sorted(extra)}")
    confirmations = {}
    if confirmation is not None:
        if not isinstance(confirmation, dict) or not isinstance(
            confirmation.get("findings"), list
        ):
            raise SystemExit("error: confirmation must have findings list")
        for item in confirmation["findings"]:
            if not isinstance(item, dict) or set(item) - {
                "finding_id",
                "method",
                "result",
                "artifact_sha256",
                "evidence",
            }:
                raise SystemExit("error: confirmation finding shape invalid")
            if not item.get("finding_id"):
                raise SystemExit("error: confirmation finding needs finding_id")
            fid = str(item["finding_id"])
            if fid in confirmations:
                raise SystemExit(f"error: duplicate confirmation finding {fid}")
            confirmations[fid] = item
        extra_confirm = set(confirmations) - finding_ids
        if extra_confirm:
            raise SystemExit(
                f"error: confirmation has unknown finding(s): {sorted(extra_confirm)}"
            )
    for finding in findings:
        item = supplied.get(str(finding["finding_id"]))
        if not item:
            raise SystemExit(f"error: missing verification for {finding['finding_id']}")
        method = item.get("method")
        result = item.get("result")
        evidence = item.get("evidence") or {}
        if method not in ("orchestrator", "second-reader", "web-verifier"):
            raise SystemExit(
                f"error: {finding['finding_id']} requires a valid verification method"
            )
        if result not in ("holds", "refuted"):
            raise SystemExit(
                f"error: {finding['finding_id']} requires result holds/refuted"
            )
        if (
            not isinstance(evidence.get("locator"), str)
            or not evidence["locator"].strip()
            or not _has_nonempty_evidence(evidence)
        ):
            raise SystemExit(
                f"error: {finding['finding_id']} requires evidence locator and excerpt/command"
            )
        for key in ("excerpt", "command"):
            if key in evidence and not isinstance(evidence[key], str):
                raise SystemExit(
                    f"error: {finding['finding_id']} evidence {key} must be string"
                )
        disposition = item.get("disposition")
        if disposition == "fixed" and result != "holds":
            raise SystemExit(f"error: fixed {finding['finding_id']} requires holds")
        proof = confirmations.get(str(finding["finding_id"]))
        if disposition != "fixed" and proof:
            raise SystemExit(
                f"error: confirmation for {finding['finding_id']} requires fixed disposition"
            )
        if (
            finding.get("severity") == "blocker"
            and disposition == "fixed"
            and not proof
        ):
            raise SystemExit(
                f"error: fixed blocker {finding['finding_id']} requires revised-artifact confirmation"
            )
        if proof is not None:
            if proof.get("method") not in ("second-reader", "web-verifier"):
                raise SystemExit(
                    f"error: confirmation for {finding['finding_id']} must be independent"
                )
            if proof.get("result") != "holds":
                raise SystemExit(
                    f"error: confirmation for {finding['finding_id']} requires holds"
                )
            ce = proof.get("evidence") or {}
            if (
                not isinstance(ce, dict)
                or set(ce) - {"locator", "excerpt", "command"}
                or not isinstance(ce.get("locator"), str)
                or not ce["locator"].strip()
                or not _has_nonempty_evidence(ce)
            ):
                raise SystemExit(
                    f"error: confirmation for {finding['finding_id']} requires evidence"
                )
            for key in ("excerpt", "command"):
                if key in ce and not isinstance(ce[key], str):
                    raise SystemExit(
                        f"error: confirmation for {finding['finding_id']} evidence {key} must be string"
                    )
            expected = (
                revised_digest
                if revised_digest
                else (
                    _artifact_digest(revised_artifact, project_dir)
                    if revised_artifact
                    else ""
                )
            )
            if not expected or proof.get("artifact_sha256") != expected:
                raise SystemExit(
                    f"error: confirmation for {finding['finding_id']} must bind revised artifact digest"
                )
            if not original_digest:
                raise SystemExit(
                    f"error: confirmation for {finding['finding_id']} needs original artifact digest"
                )
            if proof.get("artifact_sha256") == original_digest:
                raise SystemExit(
                    f"error: confirmation for {finding['finding_id']} refers to the original revision"
                )
            confirmation_record = {
                "method": proof["method"],
                "result": proof["result"],
                "evidence": dict(ce),
                "artifact_sha256": expected,
            }
            if original_digest:
                confirmation_record["original_artifact_sha256"] = original_digest
            item["confirmation"] = confirmation_record
        if disposition == "rejected" and (
            result != "refuted" or method == "orchestrator"
        ):
            raise SystemExit(
                f"error: rejected {finding['finding_id']} requires independent refutation"
            )
        if disposition not in ("fixed", "rejected", "escalated"):
            raise SystemExit(f"error: {finding['finding_id']} has invalid disposition")
    return verification


def drive_lifecycle(
    project_dir,
    task_id,
    round_verdict,
    findings_count,
    notes,
    embedded,
    hook_count,
    gate_fail_fp="",
    review_state=None,
    provider_runs=None,
):
    """Drive loop_state around the different-family subprocess (ADR #39, ADR #40 (g)).

    Full standalone cycle: init -> bump-iteration -> [gate-fail if malformation] ->
    record-outer -> mark-converged -> run-record. The gate-fail runs AFTER init so the
    fresh state is not wiped (loop_state `init` unconditionally re-defaults state; a
    pre-init gate-fail would be lost — found by the Phase-1 different-family dogfood). --embedded
    skips init/mark-converged/run-record (orchestrator-owned). Returns the run-record
    path (or '' if embedded/no-emission).
    """
    if not embedded:
        rc, out = _run_loop_state(["init", "--task-id", task_id], project_dir)
        if rc != 0:
            print(f"warn: loop_state init failed (continuing): {out}", file=sys.stderr)
        if review_state is not None:
            state_path = os.path.join(
                project_dir, ".claude", "parallel-dev", "loop-state.json"
            )
            try:
                with open(state_path, encoding="utf-8") as fh:
                    state = json.load(fh)
                if not isinstance(state, dict):
                    raise SystemExit(
                        "error: cannot persist code-review provenance before lifecycle: "
                        "loop state must be an object"
                    )
                state["review"] = review_state
                if isinstance(provider_runs, list):
                    state["provider_runs"] = provider_runs
                with open(state_path, "w", encoding="utf-8") as fh:
                    json.dump(state, fh, indent=2, ensure_ascii=False)
            except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
                raise SystemExit(
                    f"error: cannot persist code-review provenance before lifecycle: {exc}"
                ) from exc
    # One inner round per different-family invocation (the subprocess IS the inner work for this leg).
    _run_loop_state(["bump-iteration"], project_dir)
    if gate_fail_fp:
        # Post-init so the fingerprint survives to the run-record (the dogfood blocker).
        _run_loop_state(["gate-fail", gate_fail_fp], project_dir)
    # record-outer: the different-family verdict. outer.iterations += 1 satisfies the ADR #16 DoD guard.
    rc, out = _run_loop_state(
        [
            "record-outer",
            "--verdict",
            round_verdict,
            "--findings",
            str(findings_count),
            "--notes",
            f"{notes} hooks={hook_count}",
        ],
        project_dir,
    )
    if rc != 0:
        print(f"warn: loop_state record-outer failed: {out}", file=sys.stderr)
    run_path = ""
    refusal = ""
    if not embedded:
        rc, out = _run_loop_state(["mark-converged"], project_dir)
        if rc != 0:
            refusal = out
            print(f"warn: loop_state mark-converged refused: {out}", file=sys.stderr)
        else:
            rc2, _ = _run_loop_state(["run-record"], project_dir)
            if rc2 == 0:
                # loop_state run-record writes <state_dir>/runs/<task_id>-<stamp>.json
                # and prints the JSON content. Glob for the freshest file for this task.
                runs_dir = os.path.join(project_dir, ".claude", "parallel-dev", "runs")
                matches = sorted(glob.glob(os.path.join(runs_dir, f"{task_id}-*.json")))
                run_path = matches[-1] if matches else ""
    return run_path, refusal


def main():
    # Load <project>/.env.solidforge + .env BEFORE argparse captures the os.environ.get
    # defaults below (--profile/$HETERO_PROFILE, --timeout/$HETERO_TIMEOUT). Previously
    # this ran AFTER parse_args, so an env var set ONLY in .env (not the shell) was
    # invisible to args -> --profile silently fell back to the hardcoded "deepseek",
    # dropping every other configured provider. Shell still wins (setdefault).
    _load_dotenv()
    ap = argparse.ArgumentParser(
        description="different-family adversarial review wrapper (ADR #40)."
    )
    ap.add_argument("--diff", default="", help="Path/ref to the diff under review.")
    ap.add_argument(
        "--blueprint",
        default="",
        help="Authoritative blueprint ref (doc + section); required for review runs.",
    )
    ap.add_argument("--task-id", default="hetero-review", help="loop_state task id.")
    ap.add_argument(
        "--profile",
        default=os.environ.get("HETERO_PROFILE", "deepseek"),
        help="Provider NAME (or comma-list for dual-/multi-different-family), resolved "
        "against the PROJECT ROOT's .llm-provider.<name>.json override first, then "
        "the bundled profiles/<name>.json template. Default: $HETERO_PROFILE or "
        "'deepseek'. "
        "The token is read at runtime from the convention var "
        "<UPPERCASE-FILENAME>_ANTHROPIC_AUTH_TOKEN (e.g. "
        "DEEPSEEK_ANTHROPIC_AUTH_TOKEN) — the SOLE source (the suffix namespaces "
        "it to this substrate, NOT the provider's native <FILENAME>_API_KEY). "
        "Override via the template's _token_env. The committed profile carries no secret.",
    )
    ap.add_argument(
        "--model", default="opus", help="Tier/model alias resolved via the profile."
    )
    ap.add_argument(
        "--budget-usd",
        type=float,
        default=12.0,
        help="Coarse runaway breaker per subprocess — NOT real spend. CC prices "
        "UNRECOGNIZED models (any non-Anthropic backend) at premium fallback rates "
        "(measured $0.24 for ONE tiny turn at CC v2.1.238 — ADR #42 amendment), so "
        "the cap fires on CC's mismeasure; real accounting is the provider's own "
        "dashboard (the old 'headroom under loop_state's global 5.0 cap' rationale "
        "presumed real USD, which ADR #42 established is fictional for non-Anthropic "
        "legs). Default 12.0 leaves a mid-size multi-turn review headroom under that "
        "mismeasure. If a review still trips the cap it DEGRADES (ADR #41), not "
        "rewrites.",
    )
    ap.add_argument(
        "--allowed-tools",
        default="Read Grep Glob Bash",
        help="Built-in tools the different-family subprocess may wield (read-only "
        "review surface). Passed to the child as `--tools <list>` (a real tool-set "
        "restriction; an empty string = zero built-in tools) — NOT --allowedTools, "
        "which under --permission-mode bypassPermissions leaves every built-in tool "
        "visible (csr ADR #37).",
    )
    ap.add_argument(
        "--timeout",
        type=int,
        default=int(os.environ.get("HETERO_TIMEOUT", "600")),
        help="Subprocess wall-clock cap (seconds). Default 600, or $HETERO_TIMEOUT — "
        "raise it (or drop a tier via --model) for a cold large-diff review on the "
        "pro tier; do NOT remap the profile alias to dodge a timeout (ADR #43).",
    )
    ap.add_argument(
        "--max-turns",
        type=int,
        default=int(os.environ.get("HETERO_MAX_TURNS", "60")),
        help="Hard cap on CC agentic turns per subprocess. Print mode has NO default "
        "turn limit — an unbounded tool loop runs until the wall-clock cap (ADR #52). "
        "Tripping it DEGRADES (error_max_turns is degradable, ADR #41). Default 60, "
        "or $HETERO_MAX_TURNS. Dense diffs can legitimately spend dozens of turns; a fast-cycling runaway loop still dies early.",
    )
    ap.add_argument(
        "--max-stream-bytes",
        type=int,
        default=int(os.environ.get("HETERO_MAX_STREAM_BYTES", str(64 * 1024 * 1024))),
        help="Runaway breaker on accumulated stream-json stdout (bytes, INCLUDING "
        "token-delta partial events — an endless response stream is visible BEFORE "
        "any message completes; ADR #52). Tripping it MALFORMS loudly (the "
        "2026-08-21 incident class). Default 64MiB, or $HETERO_MAX_STREAM_BYTES.",
    )
    ap.add_argument(
        "--connect-stall-s",
        type=float,
        default=float(os.environ.get("HETERO_CONNECT_STALL_S", "300")),
        help="Connect-phase stall breaker (pd ADR #78): kill a leg with zero "
        "assistant events whose stdout has shown no byte growth for this many "
        "seconds — stuck at/before FIRST response (proxy hijack / DNS / provider "
        "queue; the 50d1e26 silent-hang class; init-preamble size is irrelevant). "
        "Fires hetero-connect-stall. Cold starts stay exempt: thinking still "
        "grows bytes. Non-positive disables. Default 300, or "
        "$HETERO_CONNECT_STALL_S.",
    )
    ap.add_argument(
        "--max-assistant-events",
        type=int,
        default=int(os.environ.get("HETERO_MAX_ASSISTANT_EVENTS", "300")),
        help="Turn-axis runaway breaker (csr ADR #22): kill the leg once its "
        "assistant-event count exceeds this. CC's own --max-turns proved NOT "
        "binding in print mode (the 2026-12-03 datum: declared 30, 73 events "
        "ran) — the wrapper enforces the axis on its OWN telemetry unit "
        "instead of trusting the child. Fires hetero-events-cap. Generous by "
        "default — mid-flight event counts do NOT separate doomed legs from "
        "productive ones (datum: doomed 70-77, productive 99), so this bounds "
        "runaway loops only; wall/bytes stay the primary axes. Any non-positive "
        "value disables. "
        "Default 300, or $HETERO_MAX_ASSISTANT_EVENTS.",
    )
    ap.add_argument(
        "--no-stream",
        action="store_true",
        help="Legacy `--output-format json` spawn: single end-of-run envelope, NO "
        "incremental telemetry / heartbeat / byte cap (subprocess.run full-buffer). "
        "The documented FALLBACK if a CC upgrade breaks the stream-json surface "
        "(FLAG-SURFACE MANIFEST). Incompatible with --observe-hooks.",
    )
    ap.add_argument(
        "--observe-hooks",
        action="store_true",
        help="Add --include-hook-events to the DEFAULT stream-json spawn for gate "
        "observability.",
    )
    ap.add_argument(
        "--round-index",
        type=int,
        default=1,
        help="This leg's round number (label only; the debate loop is orchestrator-driven "
        "per ADR #40 (c)(d) — the orchestrator alternates same-family primary ↔ this "
        "wrapper, and `max_adversarial_rounds` = the count of wrapper invocations, "
        "queryable as loop_state `outer.iterations`).",
    )
    ap.add_argument(
        "--prior-findings",
        default="",
        help="Accumulated debate context (the same-family primary's latest findings) as "
        "JSON, or `@file` to read from a path. Fed to the adversarial prompt so the "
        "different-family leg hunts what the primary MISSED, not what it already found.",
    )
    ap.add_argument(
        "--embedded",
        action="store_true",
        help="Skip init/mark-converged/run-record (orchestrator owns those).",
    )
    ap.add_argument(
        "--dry-run",
        action="store_true",
        help="Offline mode: emit a canned return, no claude call (for the P1-7 test).",
    )
    ap.add_argument(
        "--dry-run-malform",
        action="store_true",
        help="Offline malformation: forces the gate-fail path (no claude call). For the "
        "gate-fail-survives-init test (locks the Phase-1 dogfood blocker fix).",
    )
    ap.add_argument(
        "--dry-run-budget",
        action="store_true",
        help="Offline budget-exhaustion: forces the DEGRADE path (no claude call). Returns a "
        "canned error_max_budget_usd envelope so the wiring test exercises degrade end-to-end "
        "(ADR #41).",
    )
    ap.add_argument(
        "--code-review",
        action="store_true",
        help="Opt into verify-first code-review adjudication and persistent review provenance.",
    )
    ap.add_argument(
        "--verification",
        default="",
        help="JSON verification packet, preferably @file, required with --code-review.",
    )
    ap.add_argument(
        "--confirmation",
        default="",
        help="Independent revised-artifact confirmation packet for fixed blockers.",
    )
    ap.add_argument(
        "--revised-artifact",
        default="",
        help="Path to the revised artifact confirmed by --confirmation.",
    )
    ap.add_argument(
        "--original-artifact",
        default="",
        help="Optional original artifact path for original-vs-revised digest separation.",
    )
    ap.add_argument(
        "--apply-verification",
        default="",
        help="Apply a verification packet to a pending review without calling a model.",
    )
    ap.add_argument(
        "--findings-schema",
        default=FINDINGS_SCHEMA,
        help="Schema JSON passed via --json-schema (default: violation-log.schema.json).",
    )
    ap.add_argument(
        "--project-dir",
        default=os.getcwd(),
        help="Project root for loop_state state (CLAUDE_PROJECT_DIR).",
    )
    args = ap.parse_args()
    if not args.apply_verification and not args.blueprint:
        print("error: --blueprint is required for a review run", file=sys.stderr)
        return 2
    if not args.apply_verification and not args.diff:
        print("error: --diff is required for a review run", file=sys.stderr)
        return 2
    # The offline knobs (--dry-run-malform / --dry-run-budget) imply --dry-run — without
    # this, --dry-run-budget alone would skip run_claude's canned branch and fall through to
    # subprocess.run(None). Same footgun pre-existed for --dry-run-malform; closed here.
    if args.dry_run_malform or args.dry_run_budget:
        args.dry_run = True
    if args.no_stream and args.observe_hooks:
        # Hook events exist only in stream-json output; the json fallback cannot
        # serve them. Fail fast (argument error, exit 2) instead of silently
        # dropping the requested observability (rule 3).
        print(
            "error: --no-stream (json fallback) cannot serve --observe-hooks "
            "(hook events require stream-json output)",
            file=sys.stderr,
        )
        return 2

    try:
        schema_json = _strip_schema_marker_for_cc(_read_schema(args.findings_schema))
    except FileNotFoundError:
        print(
            f"error: findings schema not found: {args.findings_schema}", file=sys.stderr
        )
        return 2
    project_dir = os.path.abspath(args.project_dir)
    if args.code_review and not args.dry_run and args.verification:
        print(
            "error: live --code-review must run without --verification; "
            "run the review first, inspect emitted finding IDs, then call "
            "--apply-verification @packet.json",
            file=sys.stderr,
        )
        return 2
    if args.apply_verification:
        try:
            return _run_review_apply(
                project_dir,
                args.task_id,
                args.apply_verification,
                args.confirmation,
                args.revised_artifact,
                args.original_artifact,
            )
        except (
            SystemExit,
            OSError,
            json.JSONDecodeError,
            ValueError,
            AttributeError,
            KeyError,
            TypeError,
        ) as exc:
            message = str(exc)
            if message.startswith("error:"):
                message = message[6:].strip()
            print(f"error: {message}", file=sys.stderr)
            return 2

    provider_names = [p.strip() for p in args.profile.split(",") if p.strip()]
    if not provider_names:
        print("error: --profile requires at least one provider name", file=sys.stderr)
        return 2
    # Validate + resolve every provider NAME up front (fail-fast on an invalid name /
    # unknown template / malformed profile file, regardless of dry-run — _resolve_profile
    # sys.exits with a clear error; _check_profile_shape catches a bad file offline,
    # which is what makes the shape rule testable with no token and no subprocess,
    # proposal §3.4). Resolution happens ONCE per name (§3.2): the (path, source)
    # pair collected here is the SAME one passed to _materialize_profile, so the
    # provenance the run reports is the file actually used even if the filesystem
    # changes between the loop and a later provider's turn.
    resolved_profiles = {}  # {name: (path, source)}
    for name in provider_names:
        path, source = _resolve_profile(name)
        resolved_profiles[name] = (path, source)
        tmpl = _check_profile_shape(name, path)
        if source == "project":
            if not tmpl.get("_family"):
                # §3.5: ONE advisory line, from THIS loop step (the shape helper
                # is shared with _materialize_profile — printing there would
                # double it in non-dry-run).
                print(
                    f"warning: project-layer profile '{name}' carries no `_family` "
                    "field (the same/different-family judgment anchor); proceeding "
                    "— advisory only",
                    file=sys.stderr,
                )
            # Shadowing is never silent (rule 3): a project-layer override ALWAYS
            # announces itself on stderr (dry-run or not) — the resolved endpoint
            # host is what makes the override legible as a credential REDIRECT
            # (proposal §3.6/§7).
            print(
                f"note: provider '{name}' profile overridden by the project layer: "
                f"{path} (ANTHROPIC_BASE_URL host: {_base_url_host(tmpl)})",
                file=sys.stderr,
            )
        if args.dry_run:
            # --dry-run observability for the input whose runtime behaviour dry-run
            # cannot show: whichever layer won. NOT the shadow line — it carries no
            # redirect semantics (proposal §3.6).
            print(
                f"dry-run: provider '{name}' profile source: {source} ({path})",
                file=sys.stderr,
            )

    # Canned return for dry-run (offline test path).
    dry_findings = {
        "gate": "hetero-review",
        "passed": True,
        "coverage": ["dry-run"],
        "findings": [],
    }

    # ONE different-family review per provider per invocation (faithful to ADR #40 (c)(d): the
    # same-family primary ↔ different-family alternation is ORCHESTRATOR-driven — this wrapper is
    # the different-family leg only; the orchestrator alternates + caps via outer.iterations).
    # Multi-provider (dual-/multi-different-family) runs each backend independently + merges; a
    # finding is tagged with its `provider` when >1 backend runs, so reconciliation
    # (ADR #40 (b)) can attribute it.
    prior = _load_prior(args.prior_findings)
    prompt = adversarial_prompt(args.diff, args.blueprint, prior, args.round_index)
    per_provider = []  # per-provider result dicts (keys: name/findings/model_coverage/...)
    for name in provider_names:
        tmp_path = None
        argv = None
        if not args.dry_run and not args.dry_run_malform and not args.dry_run_budget:
            tmp_path = _materialize_profile(
                name, resolved_profiles[name]
            )  # fail-fast on missing token env var
            argv = _claude_argv(
                tmp_path,
                args.model,
                schema_json,
                prompt,
                args.budget_usd,
                args.allowed_tools,
                args.observe_hooks,
                max_turns=args.max_turns,
                stream=not args.no_stream,
            )
        # Stream guards ride every spawn incl. the structured-output fallback retry;
        # None (legacy --no-stream json spawn) keeps the pre-ADR-#52 spawn behavior.
        guards = (
            None
            if args.no_stream
            else {
                "provider": name,
                "max_stream_bytes": args.max_stream_bytes,
                "connect_stall_s": args.connect_stall_s,
                "max_events": args.max_assistant_events,
                "declared_turn_cap": args.max_turns,
            }
        )
        try:
            rc = run_claude(
                None if argv is None else argv,
                args.timeout,
                args.dry_run,
                dry_findings,
                args.dry_run_malform,
                dry_budget=args.dry_run_budget,
                guards=guards,
            )
        finally:
            if tmp_path:
                try:
                    os.unlink(tmp_path)
                except OSError:
                    pass
        findings_obj = rc["findings"]
        pf = (findings_obj or {}).get("findings", []) if rc["ok"] else []
        for f in pf:
            if isinstance(f, dict):
                f.setdefault("provider", name)
        per_provider.append(
            {
                "name": name,
                "findings": pf,
                "model_coverage": (findings_obj or {}).get("coverage", [])
                if rc["ok"]
                else [],
                "ok": rc["ok"],
                "fingerprint": rc["fingerprint"],
                "hook_count": rc["hook_count"],
                "error_subtype": rc["error_subtype"],
                "errors": rc["errors"],
                "fell_back_to_unstructured": rc.get("fell_back_to_unstructured", False),
                "model": rc.get("model"),
                "assistant_events": rc.get("assistant_events", 0),
                "declared_turn_cap": rc.get("declared_turn_cap"),
                "stream_bytes": rc.get("stream_bytes", 0),
                "elapsed_s": rc.get("elapsed_s"),
                "cc_stderr_tail": rc.get("cc_stderr_tail", ""),
            }
        )

    # Aggregate across providers (single = classic different-family; multi = dual-/multi-different-family).
    all_findings = [f for p in per_provider for f in p["findings"]]
    for index, finding in enumerate(all_findings):
        finding["finding_id"] = _finding_id(finding, index)
    verification = _load_verification(args.verification)
    confirmation = _load_confirmation(args.confirmation)
    live_review_pending = bool(args.code_review and not args.dry_run and all_findings)
    if args.code_review and not args.dry_run and not all_findings:
        verification = verification or {"findings": []}
    if (
        args.code_review
        and args.dry_run
        and verification
        and verification.get("findings")
    ):
        if any(not isinstance(item, dict) for item in verification["findings"]):
            raise SystemExit("error: verification findings must all be objects")
        dry_findings["findings"] = [
            {
                "finding_id": str(item.get("finding_id")),
                "severity": "warning",
                "rule": "review",
                "file": "x.py",
                "line": 1,
                "detail": "dry-run finding",
                "suggestion": "review",
            }
            for item in verification["findings"]
        ]
        all_findings = dry_findings["findings"]
    if args.code_review and not live_review_pending:
        revised = args.revised_artifact or args.diff
        original = args.original_artifact or args.diff
        original_digest = _artifact_digest(original, project_dir) if original else ""
        verification = _validate_review(
            all_findings,
            verification,
            confirmation=confirmation,
            revised_artifact=revised,
            original_digest=original_digest,
            project_dir=project_dir,
        )
    # Genuine malformation = ok=False AND no degradable subtype (unparseable, or a
    # non-degradable CC error like invalid-args/auth). These surface a fingerprint + rewrite.
    malform_fps = [
        p["fingerprint"] for p in per_provider if not p["ok"] and not p["error_subtype"]
    ]
    # Degrade = a DEGRADABLE substrate error (ok=False, error_subtype set, fingerprint "").
    # The different-family leg contributed nothing; the same-family primary stands (ADR #40 additive).
    degraded_providers = [
        {"provider": p["name"], "subtype": p["error_subtype"], "errors": p["errors"]}
        for p in per_provider
        if p["error_subtype"]
    ]
    degrade_fps = [f"hetero-degraded-{d['subtype']}" for d in degraded_providers]
    any_malform = bool(malform_fps)
    degraded = bool(degraded_providers)
    blockers = [f for f in all_findings if f.get("severity") == "blocker"]
    hook_count = sum(p["hook_count"] for p in per_provider)
    malformation = ",".join(malform_fps)

    prov_list = ",".join(p["name"] for p in per_provider)
    if any_malform:
        # Genuine malformation / non-degradable CC error. gate-fail recorded inside
        # drive_lifecycle (post-init) so the fingerprint survives to the run-record
        # (ADR #39 truthfulness; never silent).
        verdict = "rewrite"
        notes = f"round={args.round_index} providers={prov_list} malformation={malformation}"
    else:
        # passed iff NO non-degraded provider surfaced a blocker (rule 4: warnings are
        # advisory). Degraded providers contribute 0 findings and never force a rewrite.
        gate_passed = len(blockers) == 0
        verdict = "pass" if gate_passed else "rewrite"
        per_counts = ",".join(f"{p['name']}={len(p['findings'])}" for p in per_provider)
        notes = (
            f"round={args.round_index} providers={per_counts} "
            f"findings={len(all_findings)} blockers={len(blockers)}"
        )

    # Degrade honesty (ADR #41; rule 3): stamp the subtype into the persisted notes AND a
    # gate-fail fingerprint so (a) the run-record shows WHY a leg contributed nothing, and
    # (b) the thrashing breaker can escalate persistent degradation across rounds instead of
    # it masquerading as clean convergence.
    if degraded:
        subtypes = ",".join(sorted({d["subtype"] for d in degraded_providers}))
        notes += f" degraded={subtypes}"

    # Combined gate-fail fingerprint: genuine malformation + degrade (both substrate issues).
    gate_fail_fp = ",".join(fp for fp in (malform_fps + degrade_fps) if fp)

    # coverage: the degrade-honestly trail (degrade + malform notes) + the model's own coverage.
    coverage = []
    for d in degraded_providers:
        detail = "; ".join(d["errors"]) if d["errors"] else "no detail"
        coverage.append(f"provider {d['provider']} degraded: {d['subtype']} ({detail})")
    for p in per_provider:
        if not p["ok"] and not p["error_subtype"] and p["fingerprint"]:
            coverage.append(f"provider {p['name']} malformation: {p['fingerprint']}")
    for p in per_provider:
        if p.get("fell_back_to_unstructured"):
            # Morph-caveat disclosure (rule 3 — never silent): this provider could NOT
            # satisfy CC's --json-schema structured-output retries, so run_claude retried
            # WITHOUT --json-schema and parsed the return defensively. Findings are still
            # shape-validated (_validate_findings_shape); the fallback is disclosed, not
            # masked. Ported from csr (ADR #45).
            coverage.append(
                f"provider {p['name']} fell_back_to_unstructured "
                "(--json-schema structured-output retries exhausted; defensive parse used)"
            )
    for p in per_provider:
        for c in p["model_coverage"]:
            if c not in coverage:
                coverage.append(c)

    provider_runs = []
    for p in per_provider:
        run_entry = {
            "name": p["name"],
            "ok": p["ok"],
            "status": (
                "successful"
                if p["ok"]
                else ("degraded" if p["error_subtype"] else "failed")
            ),
            "error_subtype": p["error_subtype"],
            "fingerprint": p["fingerprint"],
            "findings": len(p["findings"]),
            "profile_source": resolved_profiles[p["name"]][1],
            "model": p["model"],
            "assistant_events": p["assistant_events"],
            "declared_turn_cap": p.get("declared_turn_cap"),
            "stream_bytes": p["stream_bytes"],
            "elapsed_s": p["elapsed_s"],
        }
        if p["cc_stderr_tail"]:
            run_entry["cc_stderr_tail"] = p["cc_stderr_tail"][-500:]
        provider_runs.append(run_entry)

    original_path = args.original_artifact or args.diff
    original_digest = (
        _artifact_digest(original_path, project_dir) if original_path else ""
    )
    if live_review_pending:
        pending_review = {
            "opted_in": True,
            "findings": [
                {"finding_id": f["finding_id"], "disposition": "unresolved"}
                for f in all_findings
            ],
        }
        pending_record = {
            "task_id": args.task_id,
            "findings": all_findings,
            "original_artifact_sha256": original_digest,
            "provider_runs": provider_runs,
            "status": "pending-verification",
        }
        _write_json(_review_pending_path(project_dir), pending_record)
        review_state = pending_review
    else:
        review_state = {
            "opted_in": args.code_review,
            "findings": verification.get("findings", []) if args.code_review else [],
        }

    run_path, lifecycle_refusal = drive_lifecycle(
        project_dir,
        args.task_id,
        verdict,
        len(all_findings),
        notes,
        args.embedded,
        hook_count,
        gate_fail_fp=gate_fail_fp,
        review_state=review_state if args.code_review else None,
        provider_runs=provider_runs if args.code_review else None,
    )

    review_state = {
        "opted_in": args.code_review,
        "findings": review_state["findings"]
        if live_review_pending
        else (verification.get("findings", []) if args.code_review else []),
    }

    result = {
        "verdict": verdict,
        "review": review_state,
        "degraded": degraded,
        "degraded_providers": degraded_providers,
        "findings_count": len(all_findings),
        "findings": all_findings,
        "coverage": coverage,
        "malformation": malformation,
        "providers": [p["name"] for p in per_provider],
        "run_record": run_path,
        "provider_runs": provider_runs,
    }
    if args.code_review:
        if live_review_pending:
            result["review_pending"] = True
            result["review"]["findings"] = review_state["findings"]
            result["apply_verification_hint"] = (
                f"python3 {os.path.abspath(__file__)} --diff {args.diff} "
                f"--task-id {args.task_id} --project-dir {project_dir} "
                "--apply-verification @verification.json"
            )
        else:
            result["review"]["findings"] = verification.get("findings", [])
        _persist_review(
            project_dir,
            result["review"],
            run_path,
            provider_runs=provider_runs,
        )
    if lifecycle_refusal:
        result["review_convergence_refused"] = True
        result["refusal"] = lifecycle_refusal
    print(json.dumps(result, ensure_ascii=False, indent=2))
    if lifecycle_refusal:
        return 3
    return 0


if __name__ == "__main__":
    sys.exit(main())
