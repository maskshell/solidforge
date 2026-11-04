# prior-art-search programmability evaluation — which pipeline slices can move from session orchestration to locally-written deterministic code

> Status: CSR-CONVERGED (4 rounds, r3+r4 clean; record: prior-art-search-programmability-evaluation.convergence-record.json). Whether to BUILD any module is outcome-axis — human. Whether to BUILD any module is outcome-axis — human. Companion to repo-root `docs/psv-programmability-evaluation.md` (the frame; read it first). Module-letter convention: a letter shared with the psv doc denotes the SAME module concept (A runner, D cache, E anchoring, G rendering); new letters denote prior-art-search-specific modules (W, H, Q, X). Letter classes: W and Q are prior-art-search-NEW; psv-B (citation-surface harvest) is RE-LETTERED as H with a different OUTPUT contract (uncited-membership check, not extractor-coverage cross-check), and psv-C (structured fetchers) as X scoped to full-text fetch — re-lettered because the shared letter would imply the shared output contract the convention promises.
> Path convention: bare `docs/...` cites in this doc are SKILL-RELATIVE (skills/prior-art-search/docs/) — design-decisions.md, dogfood-run-2026-08-01.md, proposal.md, iteration-plan.md all live there; repo-root files (the psv frame, agents/) are always written in full.
> Question evaluated (maintainer, 2026-09-22): can part of `prior-art-search` be implemented as a locally-written application — standalone deterministic code instead of session-orchestrated agents?
> Short answer: the psv analysis transfers nearly verbatim (this skill is psv's structural mirror — extract → search → collision verdict → coverage). The genuinely distinct surface is the SEARCH leg, and there the skill's own dogfood names the single highest-leverage improvement DISJUNCTIVELY — wiring the web-search path OR routinely augmenting with the orchestrator's web search; W registers the build arm (preserves the arXiv-credential-free fallback, reproducible runs, committed candidate sets — §3.1) — the wiring itself is pure deterministic code.

## 1. What was evaluated (decomposition by implementation nature)

| Pipeline stage | Current implementation | Nature |
| --- | --- | --- |
| Frame (enumerate core novelty claims) | orchestrating session, prose only (SKILL.md:57) | semantic — NOTE: duplicates stage-2 extraction in-session |
| NC-I2 novelty-claim extraction | `solidforge:novelty-claim-extractor` agent (fresh-context same-family leg) | semantic |
| NC-I3 search | DUAL — orchestrator's built-in search tools OR `search_prior_art.py` (stdlib arXiv Atom API; the web path is a stub) | arXiv path already local deterministic; web path unwired |
| NC-I3 collision verdict | `solidforge:collision-verifier` agent, one spawn per claim; the orchestrator hand-packages claim + candidates | semantic |
| NC-I4 coverage disclosure | `coverage_driver.py` (stdlib) | already local deterministic code |
| 7 self-gates | `infra/test/*.py` | deterministic |

Load-bearing observation (shared with psv): the composition lives in the Claude session — "the extract→search→collision→coverage pipeline is orchestrator-driven, not hook-driven" (`references/install.md:3-6`) — and no intermediate product is persisted as a fixed artifact. The one run that saved intermediates put them in `/tmp` "not committed" (`docs/dogfood-run-2026-08-01.md:119`).

Enforcement asymmetry worth naming: the deterministic ring polices the OUTPUT side (collision-record invariants, forbidden term, quote proxy, M=C+N+U+I — `coverage_driver.py`) and nothing on the INPUT side — no schema or gate touches the extractor's claim list, the search coverage, or the verdicts file the driver consumes. The input-side slices are PARTIALLY covered by registered modules (D+A validates the verdicts assembly; W's candidate sets become committed shape); the residual — the extractor's claim-list coverage — is DISCLOSED unregistered (a cross-check would need the extractor's locations/search targets, a pas-specific object the psv-B technique does not directly map onto).

## 2. Verdict
 (verdict `register` = recorded in THIS doc as a build candidate; when a build is approved, its intake is a blueprint-crafting iteration plan's frozen queue — no such ledger exists today for these candidates; registering commits no code and no schedule; build/no-build stays outcome-axis, human)

| Module | Verdict | Value form | Prereq |
| --- | --- | --- | --- |
| W — web-search provider adapter (§3.1) | register, highest value | gap-fill: the dogfood's own named highest-leverage improvement | none |
| E — quote anchoring vs persisted abstracts (§3.2) | register | closes the ADR #3 disclosed fabrication gap; EASIER corpus than psv's | D (+X for the full-text half) |
| D + A — run-directory persistence, runner, verdicts assembly (§3.3) | register | one-command reproducible runs; bookkeeping becomes mechanical | none |
| H — cited-surface harvest → uncited membership check (§3.4) | register, advisory-only | mechanically underwrites the uncited-relevant verdict class (the relevant half stays semantic) | none |
| Q — dedup + off-domain advisory pre-filter (§3.5) | register | cleaner candidate sets for the verifier | none |
| X — full-text fetcher (§3.6) | register | evidence enrichment — full texts supplied the ReConcile/Brilliant quotes, richer than abstracts | none |
| G — report rendering (§3.7) | register, trivial | readability | none |

No counterpart registered for psv-F (metadata drift): novelty claims do not adjudicate against source titles/metadata, so that slice has no surface here.

## 3. Per-module value research

### 3.1 W — web-search provider adapter (the skill-specific highest-value sink)

- The gap: `_search_web` is a stub — it returns "web-search provider not wired in Phase A" even when the key IS set (`search_prior_art.py:103-118`; key surface `PRIOR_ART_SEARCH_API_KEY` at `:51`).
- The evidence of value is the skill's own production run: the arXiv-only oracle left the KNOWN collision target (NC7, the self-certification-paradox claim) at clear-under-search — the query surfaced only a scaling-axis framing plus unrelated hits (`docs/dogfood-run-2026-08-01.md:46-54`); re-running the same verifiers through the orchestrator's broader web channel turned 1 finding into 4 on the spec-gaming paper alone, including 1 blocker (SpecBench collision) — the TABULATED record (`:77` row: collision 1 + uncited 3 = findings 4; the totals row `:80` decomposes as 4+3+1 = 8 across the three artifacts; the four SPEC-GAMING upgrade bullets at `:83-97` — the fifth bullet at `:98` is the csr-proposal artifact's upgrades, a different row). The dogfood's own PROSE at `:111` says "turned 1 finding into 5" — that counts the clear-under-search outcome too (C+N+U = 5 outcomes, 4 findings); the prose looseness is a source-side wording drift worth an upstream touch, reconciled here in favor of the table. The dogfood's own words are DISJUNCTIVE: "Setting `PRIOR_ART_SEARCH_API_KEY` (wiring `search_prior_art.py`'s web path) or routinely augmenting with the orchestrator's web search is the single highest-leverage improvement" (`:113-115`) — a no-build route (orchestrator augmentation) the dogfood names as co-equal; W registers the build side of the disjunction because it PRESERVES the credential-free arXiv default as the fallback while adding a keyed web path, and yields reproducible runs and committed candidate sets the orchestrator channel cannot (the credential-free default exists today without W — the stub's own docstring reserves the term for arXiv).
- The sink: an HTTP adapter (Serper/Tavily/SearXNG class) + result→candidate normalization is deterministic code. Contract constraints it must preserve:
  - ADR #5's separately-named key surface — never csr's `_ANTHROPIC_AUTH_TOKEN` namespace (`docs/design-decisions.md:37-42`).
  - The quotable-text requirement: candidates without abstract/text are skipped today (`search_prior_art.py:95-96`), and the collision-verifier explicitly rejects "a bare search snippet or title" (repo-root `agents/collision-verifier.agent.md:21`). A web result therefore needs a passage fetch-up (or an explicit snippet-only marking the verifier can treat as inconclusive-feed).
  - The clear-under-search vs inconclusive disambiguation — a completed-but-empty search must stay exit-0 clear-under-search, never degrade to inconclusive (`search_prior_art.py:121-131`, `:178-200` — the inconclusive branch sits at :197).

### 3.2 E — quote anchoring (closes ADR #3's disclosed gap; easier than psv's)

- The gap, in the skill's own words: the quote check is "a STRUCTURAL PROXY … a model could fabricate or misread a quote" (`coverage_driver.py:18-21`; the check at `:38-54` passes any evidence containing `"`, `fetched`, `source:`, or `quote:`).
- The fix is deterministic once D exists, and the anchor corpus is EASIER than psv's for ABSTRACT-sourced quotes: the search primitive already returns each candidate WITH its abstract (`search_prior_art.py:97-99`), so persisting per-claim candidate sets IS that half of the corpus; the full-text half (the ReConcile/Brilliant class of quotes) arrives only via X — E's full corpus is candidate abstracts UNION X's fetched text (prereq D + X for that half).
- ADR #3's rejected alternative (b) targets the same anchoring goal via byte-range exactness — "require a verifiable byte-range into the fetched blob — out of Phase-A scope, fragile across source formats" (`docs/design-decisions.md:28`); E is the fuzzy-window WEAKENING of it, not the same mechanism. Landing E still revises the ADR's stance — the fragility rationale is what E absorbs — with the relation named as variant-weakening, mirroring the psv eval's ADR #2 revision.
- Severity discipline (rule 4): anchor-failure is heuristic — warning/downgrade, NEVER Blocker; the in-schema blocker severity of a real collision stands separately (ADR #3's split).

### 3.3 D + A — run-directory persistence, runner, verdicts assembly

- Today: the per-claim fan-out is orchestrator prose (SKILL.md:61; `references/install.md:64-65`); the driver's input `<collision-verdicts.json>` is assembled by the orchestrator mid-session from N JSON-fenced agent replies (the input contract at `coverage_driver.py:24-25`; the fenced-reply form at repo-root `agents/collision-verifier.agent.md:29`; no persistence step in install.md's flow — dogfood :119's /tmp-not-committed is the observed instance); nothing prescribes saving claims, per-claim candidate sets, or verdicts.
- The dogfood's admissible/searched bookkeeping was hand-tallied in markdown (`docs/dogfood-run-2026-08-01.md:21-26`) and its raw records went to `/tmp`, "not committed" (`:119`) — the focused-subset M-denominator discipline (`:12-14`) is exactly the arithmetic a runner should own.
- Gains: one-command reproducible runs; re-auditable after the session; the spawn payloads (claim + candidates) become committed-shape files the Read-only verifier agents consume from disk — matching their existing tool surface and shrinking orchestrator context.

### 3.4 H — cited-surface harvest → uncited membership check (module new; technique from psv-B, different output contract)

- The verdict `uncited-relevant` requires judging "found relevant work the doc did NOT cite" (SKILL.md:63, "the doc didn't cite"; repo-root `agents/collision-verifier.agent.md:15` — plugin-level, not under the skill root — "found relevant work the doc did NOT cite") — the uncited-ness half is currently model recall of the doc's bibliography.
- The sink: harvest the doc's cited surface (URLs, arXiv ids, DOIs — the psv B-module technique) and check each found candidate against it as a deterministic set difference. The `relevant` half stays semantic; the `uncited` half becomes machine-checked.
- Mirror-image note: psv's harvest cross-checks the EXTRACTOR's coverage of the doc's cited sources; this one adjudicates the UNCITED-ness that defines the verdict class. Advisory-only underwrite (rule 4).

### 3.5 Q — search-result post-processing (dedup + off-domain advisory pre-filter)

- Today `search()` merges source results blindly with no dedup (`search_prior_art.py:143-147`), and the dogfood's in-domain vs off-domain triage was wholly model-judged: off-domain keyword noise (geometry, endoscopy, financial-LLM) produced 2 inconclusives while an in-domain candidate produced clear-under-search (`docs/dogfood-run-2026-08-01.md:40-44`).
- Codable: URL/arXiv-id dedup, near-duplicate title collapse, keyword-overlap/category-filter advisory pre-filter feeding the verifier. ACCOUNTING RULE: the pre-filter ANNOTATES (marks off-domain suspicion), it does not remove — every candidate still reaches the verifier, so the C/N/U/I/M arithmetic is untouched; if a build later chooses removal, dropped candidates must count in the coverage disclosure as pre-filter-excluded (a new disclosed class), never silently vanish. The relevance CALL stays with the verifier.

### 3.6 X — full-text fetcher

- The dogfood's quoted EVIDENCE for two upgrades came through full-PDF fetch — "richer than abstracts" (`docs/dogfood-run-2026-08-01.md:105-108`; the ReConcile and Brilliant full texts supplied the quotes). The DISCOVERY channel was web search (W's — the dogfood's own "single highest-leverage" reading at `:113-115`); X enriches, it does not discover.
- The sink: a deterministic arXiv-PDF / doi.org / raw.githubusercontent fetcher — the psv C-module shape. Composes with W (web results get passage fetch-ups) and with E (full text extends the anchor corpus).

### 3.7 G — report rendering

- The driver emits JSON to stdout; the dogfood's two coverage-profile tables were hand-composed markdown (`docs/dogfood-run-2026-08-01.md:19-26`, `:75-80`). Trivial sink; listed for completeness.

## 4. Non-adopt (evaluated and rejected — do not re-derive)

- Local-LLM legs: same verdict as the psv eval — this machine's incoai endpoint is smoke-only class (recorded past observation, not re-measured).
- External-LLM substrate (deepseek-class different-family legs) — scoped to the COMPARATOR/VERIFIER leg: contradicts ADR #2's debate-loop finding ("A debate loop would add cost without changing the oracle", `docs/design-decisions.md:20` — the ADR's own wording, not a generalized family claim) and ADR #5 (no LLM-token surface; `:37-42`). Needs a new ADR overturning both for that leg; the gain there is oracle-neutral. NOT rejected by this bullet: the EXTRACTION leg's different-family option, which the skill records as a live DEFERRED mitigation ("a different-family extraction leg would broaden recall", `docs/dogfood-run-2026-08-01.md:53-54`; "deferred mitigation (partial)", SKILL.md:35) — this doc's rejection leaves that deferral untouched.
- The §1 Frame-stage duplication note (Frame enumerates novelty claims in-session, duplicating NC-I2's extraction): accepted as disclosed design debt, NOT registered — folding the enumeration into NC-I2 is an outcome-axis restructuring decision for the owning skill, outside this doc's registration scope.
- Out-of-repo standalone application: breaks disconnect_check's hard-coded REQUIRED_FILES loading chain (`infra/test/disconnect_check.py:39-60`), escapes the rule-1 self-gate battery, cannot ride the plugin distribution. The deterministic ring belongs in `skills/prior-art-search/infra/scripts/`.

## 5. Landing constraints (if built)

- Location: extend `skills/prior-art-search/infra/scripts/`; mirror the self-contained stdlib convention of `search_prior_art.py` / `coverage_driver.py` (rule 7); no runtime dependencies.
- W needs its own ADR: ADR #5 names the key SURFACE, not the provider — the provider choice (rate limits, result-schema stability, snippet-vs-passage contract) is a new decision. E requires revising ADR #3 in BOTH places the stance lives — the DECISION paragraph's structural-proxy wording (whose 'of sufficient length' qualifier is stale against the shipped any-quote check, coverage_driver.py:38-54 — a drive-by fix candidate independent of E) and rejected-(b)'s byte-range rejection — mirroring the frame's dual-locus treatment. A changes install.md's "orchestrator drives it" contract and likely earns its own ADR (same as psv's A).
- Rule-5 enumeration audit per capability: SKILL.md Quick Start + Self-Checks, install.md "Running the pipeline" + self-gates block, iteration-plan, proposal.md (the MASTER authority — SKILL.md:74; W and A plausibly touch its pipeline contract, search_prior_art.py:7 anchors the search step to proposal §3), plus the facade docs — README / USER_GUIDE / GitHub About (advisory severity, sync decision human), plus `infra/test/disconnect_check.py`'s REQUIRED_FILES registry and install.md's credential-surface table (the §4 loading-chain and key-surface homes); plus a battery line per new test.
- Severity: Q and H are advisory — warning/coverage, never Blocker (rule 4).
- SSRF posture: W and X inherit-and-extend the documented fetch surface (install.md:48-57's accepted Phase-A risk — no allowlist, no private-IP blocklist, redirect-following); the operator-supplied-artifact threat-model boundary still holds, and install.md's SSRF posture section is an explicit rule-5 audit target for both modules (the psv eval's §3.3 'SSRF posture: unchanged' is the mirror handling). W's snippet-only candidates must not silently weaken the quote standard (mark them; the verifier treats unquotable candidates as inconclusive-feed).

## 6. Coverage notes (not verified — honest disclosure)

- This is a research-session output, NOT csr-converged; building any module is outcome-axis — human.
- No code was written or prototyped this session. W's provider contract (result-schema stability, rate limits, snippet→passage fetch-up cost) is untested design reasoning. E's robustness across web-result text (once W lands) is unmeasured.
- The dogfood numbers cited are the in-repo 2026-08-01 run record, read directly this session; that run's `/tmp` raw records are volatile by design and were not re-inspected.
- The incoai-endpoint observation is a recorded past memory, not re-measured this session.
- Module independence is stated only at the granularity above (E needs D; E's full-text half needs X; everything else independent); no deeper dependency analysis was performed.
