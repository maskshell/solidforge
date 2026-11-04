# Project-root provider-profile layer

- Status: CSR-CONVERGED (5 rounds, r4+r5 clean; record: `project-root-profile-proposal.convergence-record.json`) + OUTCOME-AXIS CONFIRMED by maintainer 2026-09-23 — §4 decisions 1-9 stand, §7's disclosed-not-gated credential-redirect boundary accepted, the §3.5 `_family` advisory kept, the dogfood plan (§6 item 9) adopted, and the §5.5 ADR-log conflict resolved DUAL-LOG (rule 6 amended, ADR #61(e) annotated withdrawn). Ready for blueprint-crafting.
- Date: 2026-09-22
- Origin: user request — "a user who wants to temporarily adjust csr/pd's different-family provider profile should be able to place the profile file in their own project root, not the installed plugin root"
- psv gate: SKIPPED under rule 13's low-citation condition. The doc's load-bearing claims are overwhelmingly LOCAL repo facts (file:line anchors, function behaviour, the ripple inventory), not fetchable external sources; rule 13's gate discriminator states that for docs citing mostly local files, csr alone suffices. The two non-local claims are pinned rather than assumed: the gitignore depth semantics (§3.9, gitignore(5)) and the `os.path.join` non-sanitisation (§3.3, the Python `os.path` documentation) — both verified by a web-grounded leg during round 1, quotes in the run's `evidence/`.

## 1. Problem

A provider profile resolves from ONE root today: the plugin directory. `PROFILES_DIR` is script-relative (`hetero_review.py:183`, `hetero_doc_review.py:188`), so a user who wants to add a provider or override a bundled one must write into the installed plugin copy. That root is wrong for both intents the request names:

- It is the install copy, so a plugin update can overwrite or invalidate the user's file
- It is not "the project's" — nothing in the project records that this provider even exists, and a teammate cloning the repo is unaffected
- The natural workaround, editing the bundled file in place, silently makes the user's working tree diverge from the shipped template

## 2. Current state (verified 2026-09-22)

The resolution chain is four ROWS fed by three inputs, mirrored in SHAPE between the two wrappers (rule 7 copy-pattern; the per-file divergences are logged in `hetero_doc_review.divergence.md` — e.g. row 2's error tail, §5.1's last bullet). Exactly ONE input is plugin-anchored — the script-relative `PROFILES_DIR`, which feeds rows 1 and 2; rows 3 and 4 are already root-agnostic.

| Row | Location | Current behaviour |
| --- | --- | --- |
| 1. Profile directory | `hetero_review.py:183` / `hetero_doc_review.py:188` | `PROFILES_DIR` = script-relative → plugin-only lookup |
| 2. Name → path | `hetero_review.py:363-370` / csr `:361-368` | `os.path.join(PROFILES_DIR, f"{name}.json")`; missing → `sys.exit` naming ONE path |
| 3. Name → token var | `hetero_review.py:373-386` / csr `:371-384` | Derived from the profile NAME: `<UPPERCASE-NAME>_ANTHROPIC_AUTH_TOKEN`; `_token_env` overrides (ADR #47). Location-independent. |
| 4. Project env | `hetero_review.py:329-337` / csr `:325-335` | `_load_dotenv()` roots at `$CLAUDE_PROJECT_DIR` or cwd — ALREADY the project root (ADR #48) |

### 2.1 The token side needs no change

This is the load-bearing observation that bounds the change. `_load_dotenv_file` reads the whole file into `os.environ` via `setdefault` (shell wins), and `_resolve_token_var` derives the variable name from the profile NAME — not from the file's location. So a project-root `.env.solidforge` line `MY_GATEWAY_ANTHROPIC_AUTH_TOKEN=…` is already recognised for a profile named `my-gateway`, today, with no code change. Path resolution is the only blocker.

The change is therefore pure path-resolution addition: the profile FORMAT is untouched, ADR #47's naming convention is untouched, and `.env` load order is untouched (ADR #48).

Three in-tree texts describe row 4 as "CWD-based" (`hetero_doc_review.py:331-332`, `hetero_doc_review.divergence.md:99`, and the live contract doc `skills/cross-source-review/references/install.md:26,37`). That wording is already inaccurate — the code reads `os.environ.get("CLAUDE_PROJECT_DIR") or os.getcwd()` — and becomes load-bearing once resolution hangs on the same function; all three are on the §5.4 update list.

### 2.2 Two live defects adjacent to this change

Both are pre-existing; both sit inside the change surface and are fixed by the ripple rather than by dedicated work.

- **A name reaches the path join unvalidated.** `--profile ../../foo` yields the string `PROFILES_DIR/../../foo.json`: `os.path.join` concatenates and performs no collapsing (§3.3 pins this), so the escape materialises when that path is opened. The hole exists today; this proposal widens its blast radius from "escape the plugin directory" to "escape the user's project root" — and the escaped file supplies `ANTHROPIC_BASE_URL`, while the derived CC subprocess runs `--permission-mode bypassPermissions`.
- **The "newly added profile" workaround is already duplicated in-tree.** `qwen-incoai-splash.json` sits as an UNTRACKED copy in BOTH profiles directories, byte-identical (verified 2026-09-22 with `cmp`). The second copy exists because a profile named in only one skill's directory cannot be resolved by the other. Evidence, split by what each half actually shows: csr's use of it is OBSERVED — this run's `progress.jsonl` records the round-1 leg on that provider — while pd's need is INFERRED from the untracked duplicate sitting in pd's own directory, which is the artifact that exists only if pd had to resolve the name itself. A workspace-wide search of TRACKED files finds no other `qwen-incoai-splash` occurrence (the gitignored repo-root `.env.solidforge` carries only the provider's underscore-form token var — wrapper-agnostic credential wiring that evidences neither wrapper's selection), so the sidecar alone does not evidence both wrappers. That duplication is precisely the cost this proposal removes — one file at the project root serves both wrappers. The proposal does NOT move it: it is the user's deliberate fixture for the "newly added profile" scenario, and they move it afterwards as the feature's own dogfood (§6 item 9). It also sets the requirement that the parity gate tolerate deliberate untracked files (§3.7).

  Sourcing note: the provider SELECTION lives in `HETERO_PROFILE` / `HETERO_DOC_PROFILE`, which are read from a gitignored, operator-mutable file. This doc therefore cites the observed provider (recorded in the run's own sidecar) rather than quoting a current value, which would go stale the moment the operator switches providers — as it did mid-run-1 here.

## 3. Design

### 3.1 Resolution

Both wrappers gain the same constant, mirrored verbatim (rule 7). The project path is constructed INLINE in `_resolve_profile` — deliberately NO bare `_project_profile_path(name)` helper, because a module-level join taking a raw name would itself be the reachable unvalidated join §3.3 closes:

```
PROJECT_PROFILE_TMPL = ".llm-provider.{name}.json"
```

`_resolve_profile` evaluates `os.path.join(_project_root_for_env(), PROJECT_PROFILE_TMPL.format(name=name))` at its single call site.

`_resolve_profile_path` is RENAMED to `_resolve_profile(name) -> (path, source)` with `source ∈ {"project", "bundled"}`, and searches in order:

1. `<project_root>/.llm-provider.<name>.json` — project layer, overrides
2. `<PROFILES_DIR>/<name>.json` — plugin-bundled default
3. Neither → `sys.exit` naming BOTH searched paths

The root is `_project_root_for_env()` (`hetero_review.py:311`) — the SAME function that roots `.env.solidforge`, so a profile and its token can never be read from different roots.

**Existence is not enough at the project layer.** A path that EXISTS but is not a regular file (a directory, a socket) must be a loud `sys.exit` naming it, not a silent fall-through to the bundled file. Silent fall-through would defeat §3.6's "shadowing is never silent" for exactly the case where the user tried to shadow and got it wrong. At the bundled layer the same condition is the ordinary "unknown profile" error. Both layers use `os.path.isfile`; symlinks are still followed, which gives "share one profile across projects without committing it" a legitimate mechanism.

`--project-dir` (`hetero_review.py:1240`, loop_state-scoped) deliberately does NOT participate: `_load_dotenv()` runs before `parse_args` by design (ADR #48), so the env root cannot honour a CLI flag. Recorded as a documented asymmetry, not unified here.

Rationale for the rename (not cosmetic): the function no longer returns a path, and a name that contradicts what the code does is an L1 Constitution red line.

### 3.2 One resolution, contract-preserving

Two constraints pull against each other, and the resolution satisfies both.

**The signature is contract.** `hetero_doc_review.divergence.md:23-29` declares `_materialize_profile: (name) -> <temp-path-str>` a preserved signature that Phase-B consumers rely on.

**The provenance must be the one actually used.** The fail-fast loop in `main()` (`:1274-1277` / csr `:1441-1444`) resolves once per provider name, but materialisation happens later and per provider (`:1296-1300` / csr `:1476-1477`). If materialisation re-resolved independently, the two could disagree — a project-layer file appearing or vanishing between the loop and a later provider's turn would make the reported provenance describe a file that was not the one used.

Design: resolution happens ONCE, in the fail-fast loop, which now collects `{name: (path, source)}`. `_materialize_profile` gains an ADDITIVE trailing keyword (`_materialize_profile(name, resolved=None)`) that receives the already-resolved path; omitted, it resolves internally exactly as today. The positional contract is preserved for every existing caller.

Precedent is in the same contract table: ADR #52 extended `_claude_argv` and `run_claude` with trailing kwargs and recorded that "pre-#52 positional callers stay source-compatible". This change follows that shape rather than inventing one (rule 7).

### 3.3 Name validation — closes the traversal (behaviour tightening 1)

Before resolution, the name must fully match `[A-Za-z0-9][A-Za-z0-9._-]*`; otherwise `sys.exit` stating the legal form. This closes §2.2's traversal in BOTH layers, and it makes the name a single path component — the precondition for the filename template meaning anything.

The check lives INSIDE `_resolve_profile`, not beside it, so no caller can reach the path join with an unvalidated name — including `_materialize_profile` when its additive kwarg is omitted (§3.2). The guarantee is STRUCTURAL, not conventional: the project-path join exists only inside `_resolve_profile` itself (§3.1 has no bare join helper). The observable consequence: `--dry-run` fires it, and a direct in-process call cannot bypass it.

Pinned: the Python `os.path` documentation for `os.path.join` states the return value "is the concatenation of path and all members of *paths*, with exactly one directory separator following each non-empty part, except the last" and that an absolute segment discards all previous segments — so a member carrying `..` is handed back verbatim, and the separate `normpath` is the documented function that collapses up-level references. (Web-grounded leg, round 1, verdict `verified`, `evidence/psv-pin-join.json`; its scope note records that the absolute-path prong is explicit while the `..` prong is a bounded reading of "concatenation", and that the return value is a lexical string — the escape materialises at resolution.)

Every SHIPPED name complies (`deepseek`, `bigmodel`, `minimax-cn`, `qwen-token-plan-cn`, `qwen-bailian`) — as do the names the tests actually use (pd `hetero_review_wiring.py`: `--profile` values `deepseek`, the dual `deepseek,bigmodel`, `nonexistent`; in-process `_resolve_token_var` arguments `qwen3` and `openai-compat` at `:340`/`:342`; every csr test invokes `deepseek` only) and `openai-compat`, which is documented but NOT shipped: no `openai-compat.json` exists in either profiles directory. The name appears only as an example — token-var table rows (`model-routing.md:81` and csr `install.md:149`), both wrappers' `_resolve_token_var` docstrings, and one test fixture — and every occurrence satisfies the grammar.

### 3.4 `env` is required (behaviour tightening 2)

The top level must be an object and `env` must be an object; otherwise `sys.exit` naming the file. A bare filename at an arbitrary project root claims a generic name, and this check converts "read somebody else's same-named `llm-provider.foo.json` as our own" from a silent misread into a loud failure (rule 3).

**Placement: one implementation, two call sites, neither skippable.** The shape rule is a single helper — `_check_profile_shape(name, path)` — not logic written twice:

- the fail-fast loop calls it, so `--dry-run` exercises it with no token and no subprocess, which is what makes §6 item 4 a real test;
- `_materialize_profile` calls the same helper, because it must parse that file anyway and must not proceed on a template the loop never saw.

It cannot live ONLY in `_materialize_profile`: that call is skipped under `--dry-run` and off the dry-run paths entirely (`:1299-1300` / csr `:1476-1477`), so the rule would be untestable offline.

**Parse failures take the same loud path.** Because the helper owns reading and parsing, it also owns the failure modes the current code leaves as a bare traceback — malformed JSON, an unreadable file, a permission error. Each is a `sys.exit` naming the path and the reason: never an uncaught exception under `--dry-run` (rule 3), and never a silent fall-through to the bundled layer.

The check is placed on `env` and NOT on `_provider` / `_family`: a precise grep confirms the code never reads either field (metadata only), so gating on them would reject a legitimate minimal user profile.

Today `env` is optional (`tmpl.get("env", {})`). All five bundled profiles satisfy the tightened contract, and a profile with no `env` routes nothing — `env` is the routing carrier — so the tightening is near-free. It is disclosed as a behaviour change for any hand-written profile that omits `env`.

### 3.5 `_family` absence — advisory (not a Blocker)

A PROJECT-layer profile lacking `_family` emits one stderr line, from the same loop step that runs the §3.4 shape check. `_family` is the same-family/different-family judgment anchor in `model-routing.md`; all bundled profiles carry it, so only a hand-authored file can trigger the advisory — zero noise on the common path. Advisory-tier per rule 4: a missing field is incompleteness, not a violation. This item carries no functionality and may be dropped without affecting the rest.

### 3.6 Shadowing is never silent (rule 3)

- **stderr, two distinct lines**:
  - the **shadow line** — when `source == "project"`, ALWAYS (dry-run or not) print one line naming the resolved path AND the resolved `ANTHROPIC_BASE_URL` host; the host is what makes an override legible as a credential REDIRECT rather than merely as a different path (§7). This is the line "shadow" names everywhere else in this doc.
  - the **`--dry-run` source line** — under `--dry-run` only, print for every provider a plain line naming whichever source won. Observability for inputs whose runtime behaviour dry-run cannot show; it is NOT a shadow line and carries no redirect semantics.
  stdout remains the single result JSON (ADR #52's existing invariant).
- **`provider_runs[]`** entries gain `profile_source` ONLY. The absolute `profile_path` is deliberately NOT recorded: `provider_runs` is persisted (below) into artifacts a downstream evidence pipeline consumes, and an absolute machine-local path there would be a volatile, non-portable field — csr ADR #2's recorded principle applies (prefer a durable in-repo carrier over a volatile one; the ADR itself scopes to repo-external adjudication sources, not telemetry fields, so it is the principle that carries here, not its letter). `source` plus the profile `name` makes the path derivable, and the live stderr line carries the full path for debugging.

**The persistence surface, stated correctly.** `provider_runs` does NOT enter `run.json` — verified: no `run.json` under `workspace/` carries the field, so **no schema moves** (ADR #3; csr ADR #3 treats schema evolution as a real cost). But it IS persisted: the orchestrator writes the wrapper's stdout JSON to `<run-dir>/round<k>-hetero.json`, and those leg files are a telemetry carrier for the evidence pipeline (`docs/retrospective-eval-design.md:34` names them; `docs/papers/evidence-corpus/analysis/metrics.py:372` reads the field). Adding a key is assertion-safe: csr `hetero_doc_guards.py:290-297` asserts a SUBSET (`{"name","model","assistant_events","stream_bytes","elapsed_s"} <= set(runs[0])`), and pd `hetero_review_wiring.py` carries no `provider_runs` assertion at all.

- NOT stamped into `record-outer --notes`: shadowing is a configuration event, not a leg degradation, and ADR #41(d)'s notes-stamping targets the latter. Recorded in the ADR.

### 3.7 Parity gate — fields-identical + pointer-valid, csr-side, tracked-only

`hetero_doc_review.divergence.md:159-163` and ADR #68 preserve the two skills' profile sets as lockstep copies. Today that is convention only (and §3.8 measures how well it holds), so the rule becomes a deterministic gate (rule 4).

Placement: csr's `infra/test/disconnect_check.py`, which already carries the `_finding` / `coverage` / `REQUIRED_FILES` shape. NOT pd's: pd's `disconnect_check.py` is `platforms.json`-driven and language-scoped with no required-file map, so a data-parity check is a foreign body there. The invariant is SYMMETRIC lockstep — a basename tracked on one side only is drift in EITHER direction (the class ADR #68 exists for) — and a single csr-side check covers both directions because the comparison reads both directories; pd gains no second gate because this one already answers pd's question.

**Algorithm** (the pass condition is specified, not implied):

1. Enumerate the UNION of git-tracked `*.json` basenames in both skills' `infra/scripts/profiles/` directories.
2. A basename tracked on one side with no counterpart on the other → **finding** (`requirement-missing`), naming the side. This is the drift class ADR #68 exists for.
3. A basename tracked on both sides whose STRUCTURED FIELDS differ — `env`, `model`, `_provider`, `_family`, `_token_env` — → **finding** (`profile-drift`), naming the differing keys. `_token_env` is in the set because the code READS it (`hetero_review.py:383-384`): it is credential wiring, not documentation, so a one-sided change would silently switch which credential a skill reads. `_comment` is deliberately NOT compared (§3.8): it legitimately carries per-skill provenance and per-skill doc pointers.
4. For every compared profile on EITHER side, EVERY `<name>.md` token inside it must resolve under **that skill's** `references/` directory → otherwise **finding** (`profile-reference-dangling`), naming the profile, the skill, and the missing doc. The token pattern is PINNED: `` `[A-Za-z0-9][A-Za-z0-9._-]*\.md` `` — no `/` in the character class, so a path-prefixed mention (`references/install.md`) degrades to its basename token (`install.md`) — and each token is taken as a bare basename looked up directly as `references/<token>`. The pattern is deliberately not narrowed to `See <doc>.md`, and the measurement is why: the `_family` parenthetical — `` `_family` = MODEL LINEAGE (x) — the same/different-family judgment unit (model-routing.md) `` — is carried by ALL FIVE tracked csr profiles, and in four of them (deepseek, bigmodel, qwen-token-plan-cn, minimax-cn) that parenthetical is the ONLY mention. A `See`-only pattern would pass those four dangling references; the wide pattern catches them, and §5.3's remediation repoints all five. This is the class no byte comparison can supply: §3.8's `qwen-bailian` witness is a byte-identical pair whose csr copy cites a document csr does not have.
5. An untracked file present in either directory → **coverage note**, named. Never a finding, and never silent.
6. Peer directory absent → **coverage note + skip** (each skill must remain independently deployable; a false green and a false red both violate rule 3).
7. `git ls-files` unavailable → degrade to a coverage note naming the degradation, and compare the tracked set best-effort.

Comparison set = **git-tracked `*.json` only**, not the whole directory. Two reasons, the second surfaced by §2.2:

- The invariant describes what a CONSUMER receives from each skill. Untracked files never reach a consumer, so they are outside the contract.
- A deliberate untracked local file must not red the gate. `qwen-incoai-splash.json` now sits untracked in BOTH directories (§2.2), and pd's `profiles/.DS_Store` is the same class; a full-directory comparison blocks commits for as long as either exists.

Steps 2-4 are three independent defect classes, and step 4 is the one that would have been missed by the simpler contract this proposal originally carried — see §3.8.

A cross-skill read is not a new shape here: `csr_progress_gates.py:610-617` already reads pd's `references/design-decisions.md`.

### 3.8 The parity contract — measured, then re-derived (decision 6)

The repo holds three statements about the parity contract that do not agree with each other:

| Source | Claim |
| --- | --- |
| `docs/retrospective-eval-design.md:34` | "file bytes are NOT the criterion, one profile carries a sanctioned `_comment` divergence" |
| `skills/parallel-development/references/design-decisions.md:499` (ADR #68, Verified line) | "both profile copies byte-identical (rule 7)" |
| `hetero_doc_review.divergence.md:161` | csr's `deepseek.json` `_comment` cites CSR-I3 — TRUE; and "notes DeepSeek's auto-cache rate (cold-start transient; ADR #43)" — FALSE, no copy mentions caching or ADR #43 |

Neither the tree nor the contract survived contact with the measurement. Two dimensions matter, and an earlier draft of this section looked at only the first.

| pair | provenance trailer (pd, csr) | `See …` pointer (pd, csr) | csr's `_family` parenthetical | csr's references resolve? |
| --- | --- | --- | --- | --- |
| `deepseek` | present, present | `install.md`, `install.md` | `(model-routing.md)` | **NO — the parenthetical dangles** |
| `bigmodel` | present, present | `install.md`, `install.md` | `(model-routing.md)` | **NO — the parenthetical dangles** |
| `qwen-token-plan-cn` | present, present | `install.md`, `install.md` | `(model-routing.md)` | **NO — the parenthetical dangles** |
| `qwen-bailian` | absent, absent | `model-routing.md`, `model-routing.md` | `(model-routing.md)` | **NO — both mentions dangle** |
| `minimax-cn` | absent, present | `model-routing.md`, `install.md` | `(model-routing.md)` | **NO — the parenthetical dangles** |

The last column reads NO on every row, which is the point: **`csr` has no `model-routing.md`, and every tracked csr profile names it.** An earlier draft of this table examined only the `See …` pointer and therefore marked four rows clean; that was a census error, not a policy one — the widened §3.7 step 4 rule was written from a single instance (`qwen-bailian`) without re-running the census the wider rule implies, and the census changes the remediation from one file to five.

Three readings follow, and together they replace both prior contracts.

**1. The trailer is a csr-side fact sitting in pd-side files.** `Sanitized copy of parallel-development's profiles/<X>.json (CSR-I3 substrate — rule 7 copy-pattern)` is TRUE of a csr copy — it is a copy of pd's — and FALSE of a pd copy, which would be asserting it is a copy of itself. So its correct placement is csr-only. Measured: it sits in 3 pd files (wrong) and in 4 of the 5 csr files (right, with `qwen-bailian` missing it). That is 7 files present, target `0 pd + 5 csr` — not "8, strip everywhere", which is what an earlier draft said on the strength of an arithmetic slip the same-family leg's own evidence already contradicted.

**2. The pointer differences are legitimate, not drift.** `csr` has no `model-routing.md` — deliberately: the same class as the `_resolve_profile_path` error message, where `divergence.md:95` records that the pd-specific "see model-routing.md" reference was dropped because csr lacks the file. A contract that forbids per-skill pointers forbids something correct.

**3. Byte-identity provably cannot do the job.** `qwen-bailian` is the named witness: byte-identical AND broken — its csr copy cites a document csr does not have, and a `cmp` gate passes it. It is not alone: of the six pairs all but `minimax-cn` are byte-identical (cmp, 2026-09-22), and ALL FIVE csr copies carry the dangling `(model-routing.md)` parenthetical (§3.8's table, last column NO on every row) — so FOUR byte-identical tracked pairs would slip a `cmp` gate at once. This is the measurement that decided the contract — sameness implies nothing about correctness, and the pairs that would slip through are in the tree right now.

**Decision (human-adjudicated, round 1): fields-identical + pointer-valid.** Profiles must agree on `env`, `model`, `_provider`, `_family`, `_token_env`; every `<name>.md` token inside a profile must resolve within its own skill. `_comment` is out of the comparison. Rationale:

- The invariant that matters is what a consumer receives — the ROUTING — and that is the structured-field set including `_token_env`, which the code reads and which therefore wires a credential rather than documenting one. `_comment` is the only exempt field, and it is documentation.
- It admits the legitimate per-skill pointer that `divergence.md:95` already establishes as a pattern.
- It adds the one check that catches the class byte-identity misses (§3.7 step 4), so it is strictly stronger than the contract it replaces, not weaker.
- Provenance still has a home in `divergence.md`; the trailer is a pointer to it, not a second copy of it, once it lives only where it is true.

An earlier draft held that byte-identity was the judgment-free option that made the gate possible at all. The measurement refutes the premise rather than the preference: the exemption list it was avoiding is one entry long (`_comment`), while the blindness it accepted is a real dangling reference. Two successive rationales for the old contract — "a decaying csr-side marker" and "byte-identity is judgment-free" — are recorded here as superseded, so neither is re-derived later as though it had held.

**Remediation** (§5.3): eight files touched — 3 pd + 5 csr. Strip the trailer from pd's three copies; add it to csr's `qwen-bailian`; and repoint `model-routing.md` → `install.md` in ALL FIVE csr profiles (`qwen-bailian` at both of its mentions, the other four at their `_family` parentheticals). The scope is five files rather than one because the census above shows the parenthetical — not the `See` clause — is the widespread form. `divergence.md:161`'s CSR-I3 sentence stays TRUE (it describes csr's `deepseek.json`, which retains the trailer) and only its stale auto-cache half is narrowed; `retrospective-eval-design.md:34`'s sanctioned-divergence carve-out stands, restated to name the actual scope instead of "one profile".

### 3.9 arm

`GITIGNORE_ENTRIES` (`arm.py:393-405`) gains `.llm-provider.*.json` plus a comment.

Pinned: gitignore(5) states that "if there is a separator at the beginning or middle (or both) of the pattern, then the pattern is relative to the directory level of the particular `.gitignore` file itself. Otherwise the pattern may also match at any level below the `.gitignore` level." The entry carries no separator, so it is not anchored to the repository root but matches at every level — which matters because §3.1 resolves the profile against `_project_root_for_env()` (CLAUDE_PROJECT_DIR when set, else the invocation cwd), so a user invoking the wrapper from a subdirectory — or under a CLAUDE_PROJECT_DIR that differs from the cwd — must still be covered. (Web-grounded leg, round 1, verdict `verified`, `evidence/psv-pin-gitignore.json`; its scope note records that verification means no contradiction was found in the fetched text, and that no `git check-ignore` experiment was run.)

`uninstall_gitignore` (`arm.py:1216-1235`) removes by exact-line match and `update_gitignore` (`arm.py:444-460`) appends idempotently by substring; **neither needs changing**.

The file carries NO secret — routing only (`ANTHROPIC_BASE_URL` + model aliases); the token stays in `.env.solidforge`. So this entry is not a security measure. It follows an existing classification: this workspace already treats provider selection as PERSONAL local config (`HETERO_PROFILE` and the tokens both live in the gitignored `.env.solidforge`), and a project-root profile is the same class of artifact.

Committing a shared routing buys nothing reproducible: the token is still per-person, and the different-family leg is a PROCESS-axis mechanism guarantee (ADR #40 records different-family as PARTIAL), never an outcome-axis guarantee. Uniform team config cannot manufacture a uniform result. A user who wants one profile committed adds `!.llm-provider.<name>.json` after arm's line — documented in one install.md sentence, deliberately NOT built as a feature.

## 4. Decisions and rejected alternatives

| # | Decision | Rejected alternative and why |
| --- | --- | --- |
| 1 | One JSON file per profile | A unified `profiles.json`: the project-layer file would shadow the plugin's ENTIRE catalog, so "temporarily add one" would first require re-declaring the other four; and each entry would need an explicit `_token_env`, restoring the ceremony ADR #47 removed |
| 2 | Bare project-root dotfile `.llm-provider.<name>.json` | A directory (`.solidforge/profiles/`): introduces a concept the user must learn; the bare dotfile is the same shape as the `.env.solidforge` they already have. Hidden because it is machine-local; the `solidforge` marker is dropped in favour of the self-describing `llm-provider` kind-first form, which also makes the glob narrow (`llm-provider.*.json` cannot catch unrelated files) |
| 3 | Project layer overrides the bundled layer | Bundled-wins: defeats the stated "override the plugin's own profile" intent |
| 4 | Shared catalog, per-skill selection | Per-skill project directories: forces the user to duplicate, which is the pain being removed. Selection independence is preserved because `HETERO_PROFILE` / `HETERO_DOC_PROFILE` remain separate — adding a file changes nothing until a skill selects it |
| 5 | Keep both plugin copies | Collapse to one shared copy (csr reading pd's directory): breaks rule 7 self-containment and ADR #46 — each skill must remain independently deployable |
| 6 | Parity = fields-identical + pointer-valid | Byte-identity: it forbids the legitimate per-skill doc pointer that `divergence.md:95` already establishes as a pattern, and — measured — it passes a byte-identical pair whose csr copy cites a file csr does not have (§3.8's `qwen-bailian` witness). Fields-only without the pointer check was also rejected: it misses that same dangling reference, which is why the pointer check is part of the contract rather than an extra |
| 7 | arm writes the gitignore entry | No entry: a transient experiment then pollutes `git status` forever; the workspace's own classification already puts provider selection in local config (§3.9) |
| 8 | Checks that must be offline-observable live in the fail-fast loop | Putting the `env` shape check inside `_materialize_profile`: unreachable under `--dry-run`, so it would need a live token to test (§3.4) |
| 9 | Resolution happens once; `_materialize_profile` gains an additive trailing kwarg | Re-resolving inside `_materialize_profile`: the reported provenance could describe a different file than the one used (§3.2) |

**Disclosed tension (not hidden).** This layer makes the two skills share a resolution INPUT for the first time, which sits awkwardly beside `skills/cross-source-review/references/install.md:48-49` ("csr's profile selector is SEPARATE from pd's — the two skills do not share it"). The honest statement of what changes: the CATALOG becomes shared; SELECTION stays per-skill; the token vars were already shared ("same provider → same credential", same paragraph). The directory-level independence at `:113` ("adding a csr profile does NOT affect pd") survives in its operative sense — adding a file still changes no skill's behaviour until selected.

## 5. Ripple inventory (rule 5)

### 5.1 Code (mirrored verbatim, rule 7)

`skills/parallel-development/infra/scripts/hetero_review.py` and `skills/cross-source-review/infra/scripts/hetero_doc_review.py`, one change set each:

- `PROJECT_PROFILE_TMPL` (the project path is constructed inline in `_resolve_profile` — no bare join helper, §3.1/§3.3)
- `_resolve_profile_path` → `_resolve_profile` (rename + tuple return + both-paths error + `isfile` + the exists-but-not-a-file loud exit + name validation, placed INSIDE so no caller can bypass it)
- new `_check_profile_shape(name, path)` — the `env` requirement (§3.4), the parse-failure exits (§3.4), and the `_family` advisory (§3.5); invoked by the fail-fast loop AND by `_materialize_profile` (one implementation, neither path skippable)
- `_materialize_profile`: gains an ADDITIVE trailing `resolved=None` kwarg; positional contract unchanged
- `main()`: the fail-fast loop collects `{name: (path, source)}` and passes the resolved path into each materialisation; the stderr shadow line; `provider_runs[]` gains `profile_source`
- Text surface (~14 sites each): module-docstring profile paragraph, `--profile` `help=`, `_resolve_token_var` docstring, `_materialize_profile` docstring, the missing-token error, the `# --- provider-template ...` comment block, and the `_load_dotenv` docstring's "CWD-based" wording (§2.1)
- The two wrappers' existing error-message tails differ (pd appends `; see model-routing.md`, csr does not) — each keeps its own

`skills/parallel-development/infra/install/arm.py` — `GITIGNORE_ENTRIES`.

### 5.2 Self-checks

- csr `infra/test/disconnect_check.py` — the §3.7 parity check. Same file, same change: its `--profile` hardcode guard at `:156` uses `re.findall(r"--profile [A-Za-z][A-Za-z0-9_,]*", skill)`. That regex DOES still fire on a dash-bearing name — it matches the truncated prefix (`--profile qwen-token-plan-cn` yields `--profile qwen`), so detection is not lost, and an earlier draft's claim that it "cannot match three of the five shipped names" was wrong. The real gaps are narrower and are what the alignment fixes: the truncated name in the emitted message, and NO match at all for a leading-dot argument (`--profile ../x`) — the very form §3.3 now forbids. Kept in scope on that corrected basis.
- **Test de-cwd-ing.** Resolution becomes dependent on `_project_root_for_env()` (which prefers `CLAUDE_PROJECT_DIR`) for the first time, so the pin target is `CLAUDE_PROJECT_DIR` — never cwd, which stays load-bearing for the tests' `--artifact` arguments:
  - **Already pinned, verify only** — pd `hetero_review_wiring.py` uses a `_env(td)` helper (`:60-61`) at the dual-provider (`:416`) and unknown-provider (`:443`) subprocess calls.
  - **Needs a pin** — the in-process `h._materialize_profile("deepseek")` at `:360`, which currently runs with the developer's own env; its BASE_URL assertions would break under a project-layer override.
  - **Needs a pin** — csr `hetero_doc_guards.py` (check 5 / check 6), `findings_shape_check.py:124,206`, `csr_progress_gates.py:455`, `dogfood.py:72`.
- New cases: project layer wins and reports `source == "project"`; the unknown-name error names BOTH layers; a missing `env` fails loudly under `--dry-run`; a name containing `/` is rejected; an exists-but-not-a-file at the project path exits loudly; and one case per parity defect class — a one-sided tracked profile (finding), a mutated structured field (finding), a profile citing a doc its own skill lacks (two fixtures: a `See …` mention and a `_family` parenthetical, since four of the five csr profiles carry only the latter), and an untracked extra (coverage note, not a finding) — plus the two degrade paths §3.7 marks never-silent: a peer profiles directory absent (coverage note + skip, no finding) and `git ls-files` unavailable (coverage note naming the degradation, best-effort tracked set).
- `arm_copy_config.py` asserts the new gitignore entry; `arm_revert.py` asserts its removal.

### 5.3 Data

- **Eight profile files touched**, per §3.8's placement rule (the trailer belongs where it is true — csr-side only): strip the trailer from pd's three copies; add it to csr's `qwen-bailian.json`; and repoint `model-routing.md` → `install.md` in ALL FIVE csr profiles — `qwen-bailian` at both of its mentions, the other four at their `_family` parentheticals. That last group is the dangling-reference class §3.7 step 4 exists to catch, and it is why the wider pattern is not narrowed. A skill-local doc pointer is the only `_comment` content that survives the fields contract; provenance stays in `divergence.md`. Note two counts that are easy to conflate: the PROVENANCE TRAILER sits in 7 files today with a target of `0 pd + 5 csr` (this bullet), while the separate `copy this file to profiles/<name>.json` RECIPE clause sits in 8 files and is edited in both skills (§5.4).
- repo-root `.gitignore` — add `.llm-provider.*.json` (dogfood)
- `qwen-incoai-splash.json` — NOT touched; the untracked copies in both plugin directories stay until the user moves the file to the project root as the feature's own dogfood (§2.2, §6 item 9). Both are untracked, so the tracked-only parity set excludes them and the gate stays green meanwhile.

### 5.4 Documentation

Must change:

- `.env.solidforge.example` AND `skills/parallel-development/infra/templates/.env.solidforge.example` — **must move together**. The latter is arm's template, and ADR #71 has re-arm REFRESH a consumer's copy from it, so a one-sided edit is overwritten back to the stale contract on the next arm.
- `skills/cross-source-review/references/install.md` — `:26-37` (the `.env` resolution section, whose "CWD-based" wording §2.1 corrects), `:39-49` (selector + "SEPARATE from pd's"), `:79-86` (the `provider_runs[]` observability paragraph gains `profile_source`), `:109-163` (the whole add-a-provider section, its template, the 6-row token-var table, and "Use the new provider")
- `skills/parallel-development/references/model-routing.md` — `:61-64` (the `provider_runs[]` telemetry sentence), `:68-93` (pd's ONLY add-a-provider recipe is `:85`), plus the `--settings profiles/deepseek.json` examples at `:21-34` and `:54`
- `skills/parallel-development/references/install.md` — `:47`, `:111`
- `skills/parallel-development/references/convergent-loop.md:80` — the same `claude -p --settings profiles/<backend>.json` shorthand, reached by the same wrapper
- `skills/cross-source-review/SKILL.md` — `:41`, `:111`, and `:97` (the `disconnect_check.py` line in the self-check battery — its description must gain the parity prongs, since `csr_progress_gates.py:594-604` gates exactly this enumeration: divergence log, REQUIRED_FILES, SKILL.md self-check list, install.md). pd's SKILL.md has ZERO profile mentions; unchanged.
- `USER_GUIDE.md` (`:40`, `:89`, `:232`, `:242`) and `USER_GUIDE.zh-CN.md` (`:40`, `:89`, `:231`, `:241`) — the two lists are line-aligned by paragraph criterion (`:40` is the provisioning cross-reference, present in both files at the same line). The zh file is INDEPENDENTLY AUTHORED Chinese, not a translation (it renders "drop" as 放), so it is hand-edited.
- **The 8 profile files carrying the `copy this file to profiles/<name>.json` clause** (both skills' `deepseek` / `bigmodel` / `qwen-bailian` / `qwen-token-plan-cn`; `minimax-cn` lacks the clause entirely and `qwen-incoai-splash` has no `_comment` at all) — the clause becomes the project-root path. Apply the edit to BOTH skills' copies: the §3.7 contract does not compare `_comment`, but a recipe that differs between the two skills would be a defect in its own right.
- csr `infra/scripts/hetero_doc_review.divergence.md` — add `_resolve_profile` to the contract table, record the additive `_materialize_profile` kwarg (the ADR #52 precedent row is the model), record the new layer as an intentional change, correct the "CWD-based" wording at `:99`, and narrow `:161`'s stale auto-cache clause while leaving its accurate CSR-I3 citation
- `skills/parallel-development/infra/scripts/profiles/*.json` `_comment` — same clause sync as above, mirrored

Changed because of §3.8:

- `docs/retrospective-eval-design.md:34` — restate the carve-out's SCOPE: it reads "one profile carries a sanctioned `_comment` divergence", but under §3.8 the sanctioned set is wider (csr's provenance trailer on all five copies, plus the per-skill doc pointer). The carve-out itself stands — the measurement vindicated it; only its count was wrong.

Drive-by fixes (pre-existing defects found by the ripple census, inside the same surface):

- `USER_GUIDE.md:242` / `USER_GUIDE.zh-CN.md:241` — `--profile deepseek,qwen3`; `qwen3` exists in neither profiles directory. The retirement IS recorded — commit `5b06dd3` (2026-08-25; no ADR — the ADR log mentions `qwen3` only in #47/#48 Rejected lines): qwen3.json retired in both skills, `qwen-token-plan-cn` named as successor. The fix replaces the stale example name with `qwen-token-plan-cn`, attributed to that commit.
- csr `docs/design-decisions.md:36` (ADR #5) — carries `HETERO_DOC_PROFILE=deepseek,minimax`. **Annotate, do not rewrite**: at the time ADR #5 landed the live file really did carry `deepseek,minimax`, so editing its text would assert a then-false state. The annotation records the later rename; it does not retroactively change the decision record (consistent with §7's landed-records convention).

Dispositioned without a file edit: `docs/prompt-content-spec.md:149` / AC-7 (`:212`) — the L6 grandfathering transition. The two clauses' literals DISAGREE: AC-7 arm (c) lapses grandfathering "until its first wrapper change" — unqualified, and §5.1 edits both wrappers — while ODP-2 (`:225`) conditions only the GATE PROMOTION ("promote AC-7's coverage-note grep into a deterministic wrapper gate") on "≥1 wrapper change touching assembly", a precondition §5.1 does not meet (neither wrapper's `adversarial_prompt()` assembly is touched — pd `:432`, csr `:429`, verified against the enumerated changes). The choice between readings is interpretive, not derivable from either clause: HUMAN-ADJUDICATED 2026-09-22 (round-3 escalation, reaffirmed under round-4 review) — the arm-(c) grandfathering STANDS through this change; the wrappers are not promoted to arm (b). A later wrapper change that does touch assembly trips ODP-2's promotion precondition regardless of this disposition. `:148`'s "separate copies" statement remains true and stays in the no-change list below. This paragraph is the record; §5.5's ADR #72 carries a line for it.

Verified as needing NO change: `README.md` / `README.zh-CN.md` (zero profile mentions), `skills/parallel-development/SKILL.md` (zero), `docs/prompt-content-spec.md:148` ("separate copies" remains true), `commands/arm-tools.md:55` (its wording is the generic "gitignore").

### 5.5 ADR

pd `references/design-decisions.md` gains **#72** in the established Context / Decision / Why / Rejected / Tests form, recording: the bare-file choice over a directory; why arm ignores a secretless file (personal-local-config classification, not noise reduction); why `env` is gated but `_provider` / `_family` are not; why the offline-observable checks live in the fail-fast loop; why resolution is single-pass with an additive kwarg; why shadowing reaches stderr + `provider_runs[].profile_source` but not the run record or an absolute path; why the parity gate is csr-side and tracked-only; why "project layer replaces the plugin layer" and "csr reads pd's directory" were rejected; the L6 grandfathering disposition (AC-7 arm c stands — human-adjudicated between the disagreeing literals of AC-7(c) and ODP-2; §5.1 touches no assembly); and the disclosed catalog-vs-selection tension of §4.

**csr owns a first-class numbered ADR log of its own** (`skills/cross-source-review/docs/design-decisions.md`, ADRs #1-#7 — this proposal cites #3 and #5). The csr-side decisions here land as **csr ADR #8**, with a cross-reference to pd #72; csr does not merely borrow pd's numbering. Disclosed conflict, recorded rather than hidden: pd ADR #61's Rejected (e) (`design-decisions.md:450`) rejects "a csr-local design-decisions.md — the workspace keeps ONE ADR log", and workspace rule 6 names only pd's path — but csr's log PREDATES that rejection (added 2026-08-08, `4738baf`; #61 landed 2026-08-27, `1e64a62`), so #61(e)'s ONE-log premise and rule 6's single-path text are the stale side. csr #8 lands in csr's log; the conflict is recorded here and in csr ADR #8 itself for a maintainer to resolve deliberately (the same disclosure discipline §4 applies to the weaker catalog-vs-selection tension). RESOLVED by maintainer ruling 2026-09-23: dual logs — workspace rule 6 amended to name both homes, ADR #61(e) annotated as withdrawn; csr #8 lands in csr's log as planned.

## 6. Definition of done

Self-gates (rule 1): pd's full battery (14 commands, workspace `CLAUDE.md` §1) and csr's full battery (8 commands, csr `SKILL.md` Self-Checks), all green. Load-bearing subset:

- `skills/parallel-development/infra/test/{disconnect_check,hetero_review_wiring,arm_copy_config,arm_revert}.py`
- `skills/cross-source-review/infra/test/{disconnect_check,csr_progress_gates,hetero_doc_guards}.py`
- ruff under the repo config (`line-length 100`, py311, `select E,F,W,I,UP,B,SIM`)

Both batteries are run BEFORE the changed profiles' `_comment` edits land, and again after: the parity gate is new and its two non-byte assertions (structured fields, pointer validity) are exactly the parts a reviewer cannot check by reading a diff. The BEFORE run is EXPECTED RED on csr's side: the gate lands while all five csr profiles still name `model-routing.md` (§3.8's census), so `profile-reference-dangling` fires by construction — that red is the gate catching real drift, not a failure of the change; the AFTER run (gate + §5.3 repoints together) is the green one the DoD names.

End-to-end (all of 1-6 run under `--dry-run`, which reaches the fail-fast loop and therefore every new check except materialisation):

1. No project-layer file → `--profile deepseek --dry-run` resolves the plugin path; no shadow line (the `--dry-run` source line does print, naming the bundled path); `provider_runs[0].profile_source == "bundled"`
2. Project-layer override → drop `.llm-provider.deepseek.json` (one model id changed) in a scratch project root; `--profile deepseek --dry-run` from there resolves the project path, prints the shadow line, and reports `profile_source == "project"`
3. Unknown name → the error names both searched paths
4. Missing `env` AND malformed JSON → a project-layer `{"model":"x"}` and a project-layer truncated-JSON file each fail loudly under `--dry-run`, naming the file and the reason. The second case is the guard against a bare traceback under the new loop placement (§3.4)
5. Name containing `/` → `--profile ../etc/passwd` is rejected by name validation
6. Exists-but-not-a-file → a DIRECTORY named `.llm-provider.deepseek.json` at the project root exits loudly instead of silently falling through to the bundled profile
7. New profile + project-root `.env.solidforge` → `.llm-provider.my-gateway.json` plus `MY_GATEWAY_ANTHROPIC_AUTH_TOKEN=…`; **non-dry-run** materialises a temp settings file (token never printed) — the one item needing a live token
8. arm → in a scratch repo, arm the repo for real — the add path has no preview mode (arm.py's only dry-run is `--revert`'s default) — then verify the armed `.gitignore` carries the entry; `--revert` (dry-run by default) shows the entry removable, and `--revert --apply` removes it
9. Dogfood (user-executed) → move `qwen-incoai-splash.json` to the repo root as `.llm-provider.qwen-incoai-splash.json` and delete the two untracked plugin-dir copies; `--profile qwen-incoai-splash --dry-run` from the repo root must then resolve the project-root file for BOTH wrappers. Before the move, the project layer yields nothing and each wrapper resolves only its own duplicated untracked bundled copy — the state §2.2 records.

## 7. Disclosed risks and non-goals

- **A committed project-root profile can redirect a credential — disclosed, NOT gated.** The provider name defaults to `deepseek` (`hetero_review.py:1124`), decision 3 makes the project layer override the bundled one, and §3.9 sanctions committing a project-root profile. So a `.llm-provider.deepseek.json` arriving with a cloned repo redirects the operator's existing `DEEPSEEK_ANTHROPIC_AUTH_TOKEN` to a repository-supplied endpoint — the same harm shape §2.2 names for the traversal case, reached by design rather than through a malformed name. It is disclosed rather than gated because gating it would defeat the requirement the change exists for: "override the plugin's own profile" must work by default, and an opt-in flag would make the common case the gated one. What bounds it, in order of when a user meets it: the override file is IN the repository, so it is auditable before any run (`git diff`, ordinary code review); the shadow stderr line names the resolved path AND the resolved endpoint host, so a redirect reads as a redirect at the moment it happens (§3.6); and `provider_runs[].profile_source` records post-hoc that an override occurred, which together with the committed file answers "where did the credential go" without persisting a volatile absolute path.
- **Latent cwd-dependence in an existing guard.** csr `hetero_doc_guards.py` runs its subprocess with `cwd=skills/cross-source-review` (`:259` / `:283` — the `cwd=ROOT` call sites; `ROOT` is defined at `:38`), so its project-layer lookup root follows the caller's `CLAUDE_PROJECT_DIR`. The guard asserts only `name == "deepseek"` (the argument, not the path), so it stays green with the new layer — but it does NOT verify that the bundled path resolved. The blind spot is annotated in the test, not papered over (rule 3).
- **Non-goal: `--profile` accepting a path.** Would add a second addressing mode and weaken the name→token-var convention (ADR #47). Symlinks cover the "point at a shared file" case.
- **Non-goal: unifying `--project-dir` with the env root.** ADR #48 fixes the dotenv-before-argparse order deliberately; the asymmetry is documented rather than changed.
- **Non-goal: touching `docs/opencode-review-integration-evaluation*.md`.** Those docs enumerate `skills/*/infra/scripts/profiles/*.json` inside a non-triggering review-scope glob list. Project-root profile paths are outside their stated scope; no edit is warranted, recorded here so the omission is deliberate.
- **Scope inventory honesty, narrowed after review.** The §5 ripple inventory is a targeted census, not a proof of exhaustiveness: it was built from a repo-wide grep for the profile-directory name plus a symbol sweep, and its §5.4 gaps were found by the round-1 review rather than by the census. Specifically NOT audited: the published-snapshot repo (`../solidforge-public`), the untracked evidence corpus beyond the spots used, and historical plan/queue docs — at `skills/*/docs/` AND at the repo root (`docs/record-auditability-iteration-plan.md:74` and `docs/record-auditability-fix-plan.md:109` both carry the profiles path and the stale `qwen3` name) — accepted as landed records per the convention below. The claim this doc makes is therefore "every site found by that census", not "every site".
- **Historical records.** The profile-directory name also appears in landed plan docs under `skills/parallel-development/docs/` (`hetero-orchestration-*`). Those record a landed change; they are annotated where they would mislead, not rewritten.
