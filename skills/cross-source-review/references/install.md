# cross-source-review — install / provisioning

> How to arm `cross-source-review` (csr) — inside the solidforge workspace OR externally
> (e.g. fedaot wiki). csr's gating is SELF-contained: its self-gates run on csr's own
> infra, NOT the target project's code, so an external project installs nothing (unlike
> parallel-development, whose gates run in the target and need `arm-tools`). csr's only
> runtime dependency is the different-family leg's provider token.

## Provisioning model — env-based, NO arm command

csr is armed by ONE environment variable (the provider token). There is no `arm` command.
csr's self-gates are csr's own (they check csr's scripts/schemas in the solidforge dev
workspace), so the INVOKING project never runs them and installs nothing. The only thing
the invoking project provides at runtime is the different-family leg's token.

## The one required var + where to set it

Set the default provider's token:

- shell (wins): `export DEEPSEEK_ANTHROPIC_AUTH_TOKEN=sk-...`
- OR the invoking project's `.env` (a `KEY=VALUE` line)
- OR, in the solidforge workspace, `.env.solidforge` (arm-tools-provisioned)

**Sole source (namespace isolation)**: the wrapper reads ONLY `<UPPERCASE-NAME>_ANTHROPIC_AUTH_TOKEN` for a provider's token. The provider's native `<FILENAME>_API_KEY` (e.g. `DEEPSEEK_API_KEY`) is NEVER read — the `_ANTHROPIC_AUTH_TOKEN` suffix namespaces the credential to this substrate's Anthropic gateway, so it cannot collide with the native var (which may be set in the same env for a different tool/SDK, possibly a different key/quota). A project carrying both `DEEPSEEK_API_KEY` (its own native-SDK use) and `DEEPSEEK_ANTHROPIC_AUTH_TOKEN` (this substrate) is the intended state, not a smell. See the namespace-isolation ADR.

## `.env` resolution (CLAUDE_PROJECT_DIR-or-cwd — why csr is portable)

csr's substrate (`infra/scripts/hetero_doc_review.py`) reads the INVOKING project's env.
The root is `$CLAUDE_PROJECT_DIR` when set, else the invocation cwd; in order:

1. `<root>/.env.solidforge` — the host workspace's arm-env IF present (the solidforge arm
   convention; absent + silently skipped in external projects).
2. `<root>/.env` — the generic project env.

Then the shell env (always wins; between the two files, the first-loaded wins for a shared
key). So: in solidforge → reads the armed `.env.solidforge`; in an external project →
reads that project's `.env`. The SAME root resolves the project-layer provider-profile
override (`.llm-provider.<name>.json`, below) — a profile and its token are always read
from ONE root. Root-agnostic = portable.

## Egress proxies (`NO_PROXY`) — required on proxied machines

The leg subprocess talks DIRECTLY to the provider endpoint (the selected profile's
`ANTHROPIC_BASE_URL` host — `api.deepseek.com` for the bundled default). On a machine
behind an egress proxy (`HTTP_PROXY` / `HTTPS_PROXY` set), that host must BYPASS the
proxy:

- Add the provider host to `NO_PROXY` (and lowercase `no_proxy` for tooling that reads
  only the lowercase form) — in the shell, or in the same `.env` file the wrapper loads
  (the child inherits the wrapper's env; shell wins).
- Symptom when missing: every leg hangs at connect until the wall-clock cap
  (`HETERO_DOC_TIMEOUT`) kills it — a SILENT failure with no leg-side error, the classic
  new-machine trap. Since pd ADR #78 the hang also ends EARLY: the connect-stall breaker
  kills such a leg (zero assistant events, no byte growth) at `HETERO_DOC_CONNECT_STALL_S`
  (default 300s) with a `hetero-connect-stall` malformation instead of burning the cap —
  if you see that fingerprint, check this list first.
- The host to list = the `ANTHROPIC_BASE_URL` host of every SELECTED profile (a
  comma-list profile needs each host). The wrapper does not set this for you.

The leg subprocess also runs with `--strict-mcp-config` (zero MCP servers load — the
reviewer needs none, and a host machine's blocking MCP server must never hang a leg;
pd ADR #74).

The leg's built-in tool surface is restricted with `--tools <list>` (the wrapper's
`--allowed-tools` flag, default `Read Grep Glob Bash`; an empty string means zero
built-in tools). It is deliberately NOT `--allowedTools`: under
`--permission-mode bypassPermissions` that flag is only a permission allow-list and
every built-in tool (Bash, Edit, Write, Agent, ...) stays visible in the child's
request (measured CC v2.1.358; csr ADR #37). `--tools` actually narrows the
built-in set — e.g. `--allowed-tools "Read Grep Glob"` (passed to the child as
`--tools "Read Grep Glob"`) leaves exactly those three visible. Shell commands via Bash remain reachable when `Bash` is in the list; the
child's working directory and the prompt's own read-range instruction are the
operating boundary (see `references/review-trust.md` § Residual isolation — the
wrapper does not sandbox the provider-side environment).

**Opt-in is the configuration.** `HETERO_DOC_PROFILE` (with its provider token)
present in `<cwd>/.env.solidforge` or the shell env IS the opt-in: with a configured
provider the different-family leg runs by default, with no per-run confirmation step.
Without one the leg is skipped and the round records `hetero_status: not-run` in
coverage. Different-family names the model family only — not a harness (a different
CLI harness is the separate `tools/harness_seat.py` mechanism) and not an "external
review service": the wrapper itself sends to the configured provider endpoint
only, and a constraint that blocks the leg must come from the user or a project file, never from
the orchestrator's own restatement of the task.

Do NOT lower `--max-turns` or `--timeout` below the wrapper defaults (60 turns and
`$HETERO_DOC_TIMEOUT` or 600 s when unset) on the assumption that a smaller cap is
cheaper: a caller-lowered cap measured at 12 turns / 210 s killed two consecutive
real legs (`hetero-subprocess-timeout`, then `error_max_turns` degraded) with zero
findings. Raise a knob only along the ADR #31 wall-source ladder; never lower one.

## Optional — the profile selector (`HETERO_DOC_PROFILE`)

`HETERO_DOC_PROFILE` selects the provider NAME(S). A name resolves in TWO layers: the
PROJECT ROOT's `.llm-provider.<name>.json` first (project layer, overrides), then csr's
OWN bundled `infra/scripts/profiles/<name>.json`. Default `deepseek`. Comma-list =
dual-/multi-different-family (each backend runs independently; findings merged + tagged
with `provider`):

- `HETERO_DOC_PROFILE=deepseek` (default)
- `HETERO_DOC_PROFILE=deepseek,qwen-token-plan-cn` (dual-different-family)

csr's profile SELECTOR is SEPARATE from pd's (`HETERO_DOC_PROFILE` vs `HETERO_PROFILE`).
What the project-root layer changed: the profile CATALOG is now shared — one
project-root `.llm-provider.<name>.json` resolves for BOTH wrappers. Selection stays
per-skill: adding a file changes neither skill's behaviour until that skill's selector
names it. The TOKEN vars were already shared (same provider → same credential).

Layer SEMANTICS: the project-root file REPLACES the bundled template WHOLE — no
per-key merge, no inheritance (a template key absent from the override is absent
from the leg). Whatever the resolved profile's `env` block carries reaches the leg
subprocess WHOLESALE — the wrapper judges no key and injects nothing beyond the
profile env + the token (pinned by `hetero_doc_guards.py` check 15, csr ADR #23);
whether a key is honored is the PROVIDER's decision, never the wrapper's. Shell /
dotenv vars reach the child via the ambient environment and stay the operator's
known surface (the proxy / `NO_PROXY` precedent).

## Optional — the timeout (`HETERO_DOC_TIMEOUT`)

`HETERO_DOC_TIMEOUT` sets the per-subprocess wall-clock cap (seconds) for
`hetero_doc_review.py`. Default `600`. A cold large doc can exceed 600s
and return a `hetero-subprocess-timeout` malformation. For a known-cold large review: raise
it (e.g. `1200`). Do NOT remap a profile alias to dodge a timeout — cold-start is transient
(DeepSeek auto-caches ~99% after the first call), and a global alias remap permanently
sacrifices review depth on warm calls (ADR #43; the one MEASURED exception: the deepseek
profile's pro→flash demotion, ADR #53 — persistent pathology, not transient cold-start;
all deepseek tiers now map to `deepseek-v4-flash[1m]`). `HETERO_DOC_TIMEOUT` is SEPARATE from pd's
`HETERO_TIMEOUT` (mirrors the `HETERO_DOC_PROFILE` / `HETERO_PROFILE` split).

- `HETERO_DOC_TIMEOUT=1200` (example — raise for cold large docs)

## Optional — the connect-stall breaker (`HETERO_DOC_CONNECT_STALL_S`)

`HETERO_DOC_CONNECT_STALL_S` sets the connect-phase stall breaker (seconds) —
pd ADR #78. A leg with ZERO assistant events whose stdout has shown NO byte
growth for this many seconds is stuck at/before FIRST response (proxy hijack /
DNS / provider queue) and is killed with a `hetero-connect-stall` malformation
in minutes, instead of burning the wall-clock cap. Default `300`; any
non-positive value disables. Deliberately NOT an idle kill and NOT a
byte-count ceiling (CC's stream-json init preamble can exceed 1KB before the
first provider call): cold large-doc starts are line-silent but keep growing
bytes while thinking, and any leg past its first assistant event is out of
scope, so a producing leg is never stall-killed. If a provider legitimately
takes longer than the threshold to first byte, raise the knob (or disable) —
the fingerprint is retryable and carries full telemetry. Inert under
`--no-stream` (the legacy single-envelope spawn has no stream to watch), like
the byte cap.

## Optional — the events-cap breaker (`HETERO_DOC_MAX_ASSISTANT_EVENTS`)

`HETERO_DOC_MAX_ASSISTANT_EVENTS` sets the turn-axis runaway breaker (csr ADR
#22) — a leg whose assistant-event count exceeds the cap dies with a
`hetero-events-cap` malformation. Default `300`; any non-positive value
disables. WHY it exists: CC's own `--max-turns` proved NOT binding in print
mode (the 2026-12-03 docket datum: declared 30, 73 events ran to the wall
clock), so the wrapper enforces the turn axis on its OWN telemetry unit
instead of trusting the child. Deliberately GENEROUS: mid-flight event counts
do NOT separate doomed legs from productive ones (the same datum: doomed legs
emitted 70-77 events, a productive one 99), so the cap bounds runaway loops
only — the wall-clock and byte caps stay the primary axes. The declared CC
turn cap rides the record (`provider_runs[].declared_turn_cap` next to the
event count), so "declared 30, 73 events ran" is machine-readable instead of
forensic. Inert under `--no-stream`.

Domain posture (the wall-source discriminator — csr ADR #31): an axis-close
(`hetero-events-cap` / `hetero-subprocess-timeout` / `hetero-connect-stall` /
`hetero-stream-bytes-cap`) is classified by WHERE the wall comes from (which
breaker closed; what the stream shows the leg reading when it dies) — NOT by
artifact size (the smoke datum: a hetero leg floors near ~46ev regardless of
span) and not by seat-vs-in-loop. Three classes:

- DOC-SURFACE WALL — dense slab / many anchors, read volume scaling with the
  artifact's own surface (the 2026-12-03 double-session datum; the
  2026-12-05 six-run mixed-slab reproduction, csr ADR #23): at most 2 bounded
  retry attempts, then split the doc into per-span legs (in-loop: the
  ADR #6/#7 gates + seam pass; consumer/seat: the ADR #23 annotation's manual
  secondary-boundary discipline). Do NOT keep re-raising knobs for the same
  leg — the split demonstrably works here (47 findings vs the six-run zero).
- REPO-ADJUDICATION WALL — the claims force repo reads (the leg self-mines
  its adjudication surface; turns/bytes/events/timeout close mid-read-burst;
  the 2026-12-09 flow-patterns run): a bounded knob ladder is the LEGAL FIRST
  lever — splitting cannot remove the per-leg repo-read floor (a 3-unit split
  pays it three times). Ladder discipline: each raise targets the axis that
  closed the previous attempt (prior raises persist), every raise disclosed
  per attempt, ONE escalation step per axis per run — never invented numeric
  ceilings; an exhausted ladder reports the wall as coverage, never a faked
  pass. The durable remedy is the claims injection (csr ADR #32): an
  enumerated `--claims-file` shrinks the self-mined surface at the source.
- SEAM WALL — the seam event budget (a read-count wall on a seam surface,
  csr ADR #23 annotation): mechanical row batching of the seam surface
  ("61 = 29 + 32, zero paraphrase"). Span-plan machinery stays a v2
  candidate, its trigger the THIRD manual multi-span split (ledger count 1).

Measured magnitudes from the 2026-12-09 run (csr ADR #31's durable copy;
magnitude REFERENCE ONLY — bytes do not predict leg cost, and per-event
seconds swing 20–86s/event by domain type, csr ADR #23 annotation): the
default envelope (60 turns × 1500s, ~67MB byte cap) is mathematically
infeasible for repo-heavy targets; the stepwise ladder (timeout 1500→3600,
turns 60→150, bytes ~67MB→256MB) delivered a complete 9-claim review at
82ev / 71.5MB / 2401s. The breaker kinds, stated with their true lineage — the ENFORCED set is
timeout / bytes / connect-stall / events (csr ADR #22 + pd ADR #78: ADR #22's
own premise is that the turns flag is declared-but-NOT-binding in print mode,
so turns is a dial, not a breaker class); the flag order is
timeout / turns / bytes / connect-stall / events. The byte cap sits second in
the enforced set — no ranking beyond that.
On ordinary docs a single retry after raising the timeout suffices.

## Optional — request-axis dials (per-provider, via the profile `env` block)

Dials the PROVIDER documents for its claude_code integration go into the
PROJECT-LAYER profile's `env` block — one per profile, never preset in csr's
bundled templates. Example: DeepSeek's `CLAUDE_CODE_EFFORT_LEVEL` (the official
thinking-mode guide lists effort low/high/max on the Anthropic-format request,
default high) and `CLAUDE_CODE_AUTO_COMPACT_WINDOW`. The env block passes through
WHOLESALE (pinned by `hetero_doc_guards.py` check 15; csr ADR #23) and whether a
dial is honored is the provider's call — the same parameter can be live on one
route and dead on another (measured 2026-12-05: the official create-message API
declares `thinking.budget_tokens` a compatibility field it IGNORES, while the
OpenDesign gateway honors explicit thinking parameters). When testing a dial:
one variable per leg, both legs on the same envelope, and the dense-doc posture
above still governs the envelope axes.

## Optional — the run guards (`HETERO_DOC_MAX_TURNS` / `HETERO_DOC_MAX_STREAM_BYTES`)

Two wrapper-side caps with sane defaults — set them only for an unusual doc regime
(ADR #52):

- `HETERO_DOC_MAX_TURNS` — hard cap on the review subprocess's agentic turns.
  Default `60`. Print-mode Claude Code has NO default turn limit; tripping the cap
  DEGRADES honestly (`error_max_turns`, ADR #41) — the same-family leg stands.
  (Binding caveat, csr ADR #22: the 2026-12-03 datum caught CC running 73 events
  under a declared 30 — the DECLARED value is recorded as `provider_runs[].declared_turn_cap`;
  the ENFORCED turn-axis bound is the events-cap breaker below.)
- `HETERO_DOC_MAX_STREAM_BYTES` — runaway breaker on the accumulated stream
  (bytes, including token-delta partial events). Default `67108864` (64MiB).
  Tripping it MALFORMS loudly (`hetero-stream-bytes-cap`) — the 2026-08-21
  incident class (a provider-side endless stream otherwise burns the full
  wall-clock cap invisibly).

While a review runs, the wrapper emits a progress heartbeat line to stderr every
30s (`{"type":"hetero-heartbeat",...}` — elapsed / stream bytes / assistant events / the
RESOLVED model name / idle seconds). stdout stays the single result JSON. The
result also carries a `provider_runs[]` array (resolved model / assistant events /
the declared `--max-turns` / bytes / elapsed + `profile_source` per provider — `project` when a project-root
`.llm-provider.<name>.json` override won, `bundled` when the bundled template was
used), so a post-hoc reader answers "which model actually ran, was the stream alive,
and which profile layer won?" from the record alone. A project-layer override is ALSO
announced at resolution time on stderr (the shadow line: the resolved path + the
resolved `ANTHROPIC_BASE_URL` host — an override is legible as a credential redirect
the moment it happens); the absolute path stays out of the persisted record (the
stderr line carries it for debugging). The `--no-stream` CLI flag
restores the legacy single-envelope json spawn — the documented fallback if a
Claude Code upgrade breaks the stream-json surface.

The run-progress sidecar (ADR #61) extends this observability OUTSIDE the invoking
session: pass `--progress-file <path>` and the wrapper appends its leg boundaries +
heartbeats as JSONL there too (best-effort — an unwritable path warns once and never
fails the review); the csr orchestrator writes the round-level events via
`csr_progress.py` (append/status/checkpoint/trace-append, pure stdlib). An external terminal then watches a
live run with `csr_progress.py status <run-dir> --watch 5` — or the whole runs dir
(`csr_progress.py status workspace/cross-source-review/runs/ --watch 5`) for one
labeled block per active run under concurrent sessions (ADR #69). The wrapper ALSO
distills the different-family execution stream to `round<k>-<provider>.stream.jsonl`
beside the progress file (assistant text + tool calls, best-effort; `csr_progress.py
stream <run-dir> [--watch 5]` renders it in HUMAN form — reviewer prose + tool
lines — or `tail -f` the raw JSONL; ADR #69). The same-family leg spawns foreground so
its own subagent stream is that leg's live report, and its POST-HOC distilled record lands
as `round<k>-same-family.stream.jsonl` — the reviewer's self-reported execution_trace,
The round-4-5 checkpoint arithmetic is deterministic (csr ADR #10): the orchestrator calls `csr_progress.py checkpoint <run-dir>` after each round-end at rounds >= 4 — the block computes p0-hat over the deduped round-end stream and fires the split-or-escalate prompt when the pinned conditions hold (a prompt, never an adjudication). persisted by the orchestrator via `csr_progress.py trace-append` and read by the SAME
`stream` renderer (one format, every same-family spawn: the leg + each reconcile-moment
web-claim-verifier check lands as `verify-<claim_id>.stream.jsonl`). The orchestrating
session itself also narrates one condensed status line to its conversation every
~2 minutes while a different-family leg runs (ADR #62 — zero-interaction reporting;
the sidecar is the data source).

## Adding a custom third-party provider (zero code change)

csr ships `infra/scripts/profiles/deepseek.json`. Add another provider by dropping
`.llm-provider.<name>.json` at the PROJECT ROOT (ROUTING ONLY — no secret) + setting its
token var — no plugin-dir copy (a plugin update can never touch a project-root file).
Resolution is two-layer: the project-root file OVERRIDES csr's own bundled
`infra/scripts/profiles/<name>.json` template. The project-root CATALOG is shared with
pd (one file serves both wrappers); SELECTION stays per-skill — csr ignores the file
until `HETERO_DOC_PROFILE` names it (adding it still changes no skill's behaviour until
selected).

### Profile template (routing only)

A profile (`.llm-provider.<name>.json` at the project root, or the bundled
`profiles/<name>.json`) carries `ANTHROPIC_BASE_URL` (the provider's Anthropic-compatible
endpoint) + model aliases (tier → the provider's model id) + an optional `model` default.
NO `ANTHROPIC_AUTH_TOKEN` field, NO `${...}` ceremony. Example — a custom OpenAI-compatible
gateway:

```json
{
  "_provider": "my-gateway",
  "env": {
    "ANTHROPIC_BASE_URL": "https://my-gateway.example.com/anthropic",
    "ANTHROPIC_DEFAULT_OPUS_MODEL": "my-strong-model",
    "ANTHROPIC_DEFAULT_SONNET_MODEL": "my-fast-model",
    "ANTHROPIC_DEFAULT_HAIKU_MODEL": "my-cheap-model"
  },
  "model": "my-strong-model"
}
```

### Token-var naming rule

The token var is derived BY CONVENTION from the profile NAME (the bundled filename stem,
or the `<name>` in a project-root `.llm-provider.<name>.json`):
`<UPPERCASE-NAME>_ANTHROPIC_AUTH_TOKEN`. Non-alphanumeric chars in the name
collapse to `_` before uppercasing.

| profile name (ROUTE) | `_family` (FAMILY) | token env var |
| --- | --- | --- |
| `deepseek` | deepseek | `DEEPSEEK_ANTHROPIC_AUTH_TOKEN` |
| `bigmodel` | glm | `BIGMODEL_ANTHROPIC_AUTH_TOKEN` |
| `minimax-cn` | minimax | `MINIMAX_CN_ANTHROPIC_AUTH_TOKEN` (bridged to `MINIMAX_ANTHROPIC_AUTH_TOKEN` via `_token_env` — the pre-existing var) |
| `qwen-token-plan-cn` | qwen | `QWEN_TOKEN_PLAN_CN_ANTHROPIC_AUTH_TOKEN` |
| `qwen-bailian` | qwen | `QWEN_BAILIAN_ANTHROPIC_AUTH_TOKEN` |
| `openai-compat` | (user-set) | `OPENAI_COMPAT_ANTHROPIC_AUTH_TOKEN` |

**Naming — the three-level doctrine** (the profile NAME names the credential+endpoint ROUTE — the bundled filename stem, or the `<name>` in a project-root `.llm-provider.<name>.json`; the `_family` field names the MODEL LINEAGE — the same/different-family judgment unit; the `model` field is the pinned per-generation id, never part of the name). One family rides many routes (qwen: token-plan subscription + bailian pay-per-use; glm: the BigModel endpoint — zai/bigmodel/zhipu are one lineage); a multi-family route's `_family` names the PINNED model's lineage. Pick review routes across FAMILIES, not across routes of one family. Full doctrine: parallel-development's model-routing.md.

Override the var name via the profile's optional `_token_env` field (rarely needed — e.g.
a profile that must read a non-conventional var).

csr reads the token from shell / `.env` / `.env.solidforge`, INJECTS it as
`ANTHROPIC_AUTH_TOKEN` into a throwaway chmod-600 temp settings file passed to
`claude -p`, and unlinks it. The real token NEVER touches the committed profile.

### Use the new provider

`HETERO_DOC_PROFILE=<name>` (or `--profile <name>` on the substrate CLI), with
`<UPPERCASE_NAME>_ANTHROPIC_AUTH_TOKEN` set. Done — no code change.

## What needs no arming

- The same-family leg (`solidforge:doc-reviewer`) — a local fresh-context agent; needs nothing
  beyond the Claude Code runtime.
- The convergence engine (`converge.py`) — pure stdlib; jsonschema OPTIONAL (the engine
  graceful-skips schema validation if absent, with an honest coverage note). The solidforge
  dev workspace ships jsonschema via `uv sync` (dev deps, fix C) — the SKIP note appears
  only in environments without it.
- The run-progress sidecar (`csr_progress.py`) — pure stdlib; the orchestrator's
  append/status calls run wherever the invoking session runs, no arming.
- **Record schema version note (fix A / ADR #3)**: records produced before the retention
  fix (round `findings` + `dispositions` required) no longer validate against the current
  `convergence-record.schema.json`. Historical counts-only records (e.g. any emitted before
  2026-08) are accepted as-is — no migration (ADR #3); treat them as version-0 records.
- csr's self-gates — run on csr's own infra (the solidforge dev workspace). An external
  project invoking csr NEVER runs them.

## The round-diff injection (substrate-determinism v1 — pd ADR #75)

From round 2 on, the wrapper snapshots `--artifact` to `<run-dir>/artifact-round<k>.md` (the run dir = `--progress-file`'s dirname — the sidecar you already pass) and injects the round delta into the leg prompt. Operator-visible surface:

- the snapshot files appear beside `progress.jsonl` in the run dir — inert audit artifacts, not inputs
- NO new CLI flags; `HETERO_DOC_PROFILE` / timeout / guards env vars are unchanged
- a missing previous-round snapshot fails the leg LOUD pre-spawn (exit non-zero, stderr names the missing path) — re-run the previous round under this wrapper version; a legacy run upgrading mid-loop hits exactly this, by design (rule 3 — never a silent injection-less prompt)
- doctrine + class table: pd `references/model-routing.md` § Substrate (Injected mechanical artifacts); the csr sibling pointer lives in csr `docs/design-decisions.md` ADR #18

## The claims injection (csr ADR #32)

Every hetero spawn takes a REQUIRED `--claims-file <path>` — the artifact frame's core-claims enumeration, injected VERBATIM (claim lines; whitespace blanks dropped) as the prompt's CORE-CLAIMS ENUMERATION block (the repo-adjudication wall's structural fix: the leg starts from the enumerated claim domains instead of discovering them). Operator-visible surface:

- write the file ONCE per run at Frame: `python3 .../spawn_prompts.py <run-dir> --claims-out <claims-path>` (module J's committed writer — the same two-entry claims source the same-family prompt consumes); one claim per line, tags retained
- the file byte-copies to `<run-dir>/claims-round<k>.md` at every spawn (beside the artifact snapshots — the record shows which claims text each round saw)
- loud refusals (rule 3): absent flag (argparse names it), missing file (path named), empty file (a frame-authoring bug, not a legal no-block), underivable run dir (the snapshot attestation obligation)
- over-cap enumerations (> `CLAIMS_CAP_LINES` = 50 lines) inject a bounded first-N digest naming the claims file — never a silent truncation; the every-claim-verbatim assert conditions on no-truncation
- the block changes WHERE the leg looks, never HOW a verdict is grounded — the repo-state routing rule (csr ADR #21) stays the grounding oracle; pd's counterpart row is an OPEN asymmetry question (see the divergence log)
