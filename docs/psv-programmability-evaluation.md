# psv programmability evaluation — which pipeline slices can move from session orchestration to a locally-written deterministic application

> Status: CSR-CONVERGED (6 rounds, r5+r6 clean; record: psv-programmability-evaluation.convergence-record.json). Whether to BUILD any module is outcome-axis — human. Whether to BUILD any module is outcome-axis — human. psv itself is not indicated for this doc: its load-bearing claims are predominantly LOCAL (in-repo file:line anchors — code-symbol-admissible, so this is not an M=0 doc — M being psv's extracted-claim count in its coverage disclosure: N verified / R refuted / W narrowed / K unverifiable of M), and psv's added value concentrates on EXTERNAL fetchable citations — the ODP-5 local-citation discriminator (psv design-decisions.md ADR #8): csr alone suffices. Every in-repo anchor below was read directly this session.
> Question evaluated (maintainer, 2026-09-22): can part of `primary-source-verification` (psv) be implemented as a locally-written application — standalone deterministic code instead of session-orchestrated agents?
> Short answer: yes, and a large part already IS local code. `fetch_source.py` and `coverage_driver.py` are stdlib-only standalone scripts; what is missing is (a) composition into one runnable program and (b) sinking the mechanical sub-slices of the two LLM legs into deterministic code. The semantic core (extraction judgment + propositional verdict) stays with the LLM legs.

## 1. What was evaluated (decomposition by implementation nature)

| Pipeline stage | Current implementation | Nature |
| --- | --- | --- |
| Frame (declare scope) | orchestrator, in-session | semantic |
| PSV-I2 claim extraction | `solidforge:claim-extractor` agent (fresh-context same-family leg) | semantic judgment + one mechanical sub-slice (citation-surface scan, §3.5) |
| PSV-I3 source fetch | install.md step 2 presents an UNRANKED choice: the orchestrator's built-in fetch tool OR `fetch_source.py` (the stdlib testable primitive) | local deterministic code EXISTS as one of the two documented options |
| PSV-I3 per-claim verdict | `solidforge:claim-verifier` agent (spawned per claim) | semantic judgment + two mechanical sub-slices (quote anchoring §3.1; metadata drift §3.4) |
| PSV-I4 coverage disclosure | `coverage_driver.py` (stdlib) | already local deterministic code |
| 7 self-gates | `infra/test/*.py` | deterministic (dogfood degrades to a documented skip without network; SKILL.md:79's maturity note says "six" — stale against its own seven-script list) |

Load-bearing observation: the deterministic ring already exists as locally-written code, but the COMPOSITION lives in the Claude session — `install.md` "Running the pipeline" prescribes four orchestrator-driven steps. Persistence today is PARTIAL: the fix-B findings packet (per-FINDING claim_ref / verdict / source_ref / fetched quote, persisted beside the coverage-record — SKILL.md Quick Start step 4) survives the session, but the fetched blobs and the full claims/verdicts lists are not fixed run artifacts. A run is therefore not reproducible; post-session re-audit reaches the packet's per-finding slice PLUS the registry's pointers for every VOLATILE-SOURCED claim, verified ones included (verified claims are counted-not-listed in the packet; a volatile-sourced one's only re-fetchability signal is the registry; a durable-sourced one re-fetches by its durable citation — fix B). NB: SKILL.md step 4's phrasing "covering ALL claims" is loose authority wording, inconsistent with step 2's volatile-marking rule and the schema's {claim_ref, volatile_source} shape — an upstream wording fix worth recording — what is actually missing is verdict bodies, the full claims list, and fetched blobs.

## 2. Verdict

Seven programmable modules, ranked by value (verdict `register` = recorded in THIS doc as a build candidate; when a build is approved, its intake is a blueprint-crafting iteration plan's frozen queue (no such ledger exists today FOR THESE CANDIDATES — bc queue ledgers for other work exist under docs/*-iteration-plan.queue.md and docs/plan-queues/; registering creates no artifact outside this doc). It commits no code and no schedule; build/no-build stays outcome-axis, human); three routes evaluated and rejected (§4 — two LLM-substrate routes plus one placement route). Each module lands independently except where a prerequisite is stated.

| Module | Verdict | Value form | Prereq |
| --- | --- | --- | --- |
| E — quote anchoring (§3.1) | register, highest value | closes the ADR #2 disclosed fabrication gap | D |
| D — fetch cache + provenance ledger (§3.6) | register | reproducibility + token economics | none |
| A — runner/CLI composition (§3.2) | register | one-command reproducible runs, persisted artifacts | D |
| C — structured source fetchers (§3.3) | register | metadata claims become string comparison | none |
| F — metadata drift check (§3.4) | register | model-free adjudication of title/author/year claims | C |
| B — citation-surface harvest (§3.5) | register, advisory-only | partial deterministic cover of the extractor blind-spot | none |
| G — report rendering (§3.7) | register, trivial | readability | none |

## 3. Per-module value research

### 3.1 E — quote anchoring (closes ADR #2's disclosed gap)

- The gap, in psv's own words: `_has_fetched_quote` is a "STRUCTURAL PROXY … not a semantic proof that the quote is real — a model could fabricate a quote" (`coverage_driver.py:17-19`; the check itself at `:38-52` passes any evidence containing a `"` or a `fetched`/`source:` marker).
- The fix is deterministic once D exists: normalize (casefold, whitespace collapse, punctuation strip) both the evidence quote and the cached fetched blob, then require a substring or fuzzy window match (`difflib.SequenceMatcher`).
- In-workspace precedent, same technique shape already in production: csr's evidence gate — `_MIN_QUOTE_SPAN = 30` normalized chars against the artifact/authority text (`skills/cross-source-review/infra/scripts/converge.py:118`). psv's variant matches against the FETCHED SOURCE blob instead of the artifact.
- ADR #2 (psv's `docs/design-decisions.md` — all bare ADR numbers in this doc name that log, not csr's) rejected alternative (b) targets the same anchoring goal via byte-range exactness ("require a verifiable byte-range into the fetched blob — out of Phase-A scope, fragile across source formats"); E is the fuzzy-window WEAKENING of it, not the same mechanism. Landing E still revises the ADR's stance — the rejection's fragility rationale is what E absorbs (fuzzy matching plus advisory severity, below) — but the record should name the relation as variant-weakening, not identity.
- Severity discipline (rule 4): anchor-failure is a heuristic signal — warning/downgrade, NEVER Blocker. Anchor-success strengthens evidence; it does not rewrite a verdict.

### 3.2 A — runner/CLI composition

- Today: four orchestrator-driven steps (install.md "Running the pipeline"); no persisted intermediate products.
- With a runner — composing the DETERMINISTIC legs (fetch-cache → coverage_driver → artifact emission) and CONSUMING the two agent legs' outputs as files rather than spawning them: `claims.json` (the extractor leg's output, read from disk) → per-claim fetch (cache) → `verdicts.json` (the verifier legs' outputs, read from disk) → `coverage_driver`, emitting a five-artifact run directory: claims.json / fetch-cache / verdicts.json / coverage-record.json / findings-packet — the record and the packet as TWO files beside each other, per SKILL.md Quick Start step 4's persistence contract. The fetch-cache artifact in that directory IS D's — A composes and persists it, so A depends on D (the §2 Prereq column says so).
- Gains: runs reproducible, re-auditable after the session, and survivable across session boundaries.
- Side capability: the runner can mechanically pre-populate the `volatile_authority_registry` (coverage-record.schema.json:56-68) with path-pattern CANDIDATES (repo-external paths, `/tmp`, `~/`) that the extraction leg's volatile marks CONFIRM-or-override — extraction wins on conflict, so the two producers have stated precedence — while the volatile-or-not JUDGMENT stays where SKILL.md Quick Start step 2 puts it — the EXTRACTION leg marks a claim volatile at extraction (ADR #7's fresh-context extractor), not the orchestrator.
- GATE MODE synergy (ADR #8): a pre-fetch pass can run before the orchestrator starts; the gate's ≈1.5-round cost sheds its network-wait component.

### 3.3 C — structured source fetchers

- Today: `fetch_source.py` is a bare urllib HTML fetch (cap 200 KB, `fetch_source.py:29`).
- Structured endpoints, all open and credential-free (ADR #4 surface unchanged): arXiv API (`export.arxiv.org/api/query`, Atom), Crossref (`api.crossref.org/works/<doi>`, JSON), doi.org content negotiation (citeproc-json) — plus `raw.githubusercontent.com` for raw file CONTENT (no metadata; it serves bytes, so it contributes nothing to §3.4).
- Effect: title/authors/date arrive as structured metadata from the three metadata endpoints, which makes §3.4 possible.
- SSRF posture: unchanged — same operator-supplied-artifact threat model and the same Phase-B hardening options already recorded in install.md.

### 3.4 F — metadata drift check

- Claim shape amenable: "source S is titled T", "S is authored by A", "S appeared in year Y", "id X belongs to S".
- Method: normalized string comparison of the doc's citation text against C's structured metadata.
- Coverage honesty: this is the MECHANICAL slice of the verdict leg only — genuine title/author/year drift. It does NOT cover psv's origin case: CaMeL (proposal.md:38's canonical `refuted` example) is a LINEAGE misattribution in a draft that cited the correct arXiv id — verified in-repo (`docs/papers/spec-gaming-orthogonal-axis.convergence.json:55` adjudicated the claim "correct ID" with the phrase-purge reconfirmed) — a propositional claim, which stays with claim-verifier and which string comparison against correctly-titled metadata passes.

### 3.5 B — citation-surface harvest

- Method: regex/markdown extraction of URLs, arXiv ids, DOIs, and bibliography entries from the artifact.
- Use 1: cross-check that the doc's actually-carried citations are covered by the extractor's listed adjudicating sources — a partial deterministic cover of the extractor blind-spot (the "claims neither party can see" caveat). Advisory only (rule 4); it can never prove the extractor saw every PROPOSITION.
- Use 2: dead-link / unfetchable-citation detection as a byproduct.

### 3.6 D — fetch cache + provenance ledger

- Content: URL → (timestamp, sha256, body), on disk under the run directory.
- Prerequisite for E (anchoring needs the fetched blob to check against).
- Token economics: verifier legs Read the cached text from disk instead of the orchestrator inlining up to 200 KB per claim into session context (derived from the install.md flow + fetch cap; not measured — §6).

### 3.7 G — report rendering

- coverage-record JSON → markdown report. Trivial; listed for completeness.

## 4. Non-adopt (evaluated and rejected — do not re-derive)

- Local-LLM legs (this machine's incoai endpoint): recorded observation is ~12 min for 4 assistant events, unfinished — smoke-only class; cannot carry per-claim verdicts. Re-evaluate only against different local hardware/software.
- External-LLM substrate (deepseek-class different-family legs for extractor/verifier): mechanically exercised in production by csr's different-family wrappers — substrate trail in PD's design-decisions.md (skills/parallel-development/references/design-decisions.md), hetero ADRs #40/#41/#43/#45/#47/#48/#52; csr's own mirror-home is hetero_doc_review.py's divergence log. (This is the doc's only pd-log citation.) Adopting the route contradicts psv's positioning — ADR #1 (single pipeline, no heterogeneous substrate; the oracle is the fetched text, so a different model family adds cost without changing the oracle) and ADR #4 (no LLM-token surface). Adopting it needs a new ADR overturning both, and the gain is oracle-neutral. Re-derive only if session-bound spawning becomes the actual bottleneck.
- Out-of-repo standalone application: breaks the rule-8 loading chain (disconnect_check cannot reach it), escapes the rule-1 self-gate battery and dogfood coverage, and cannot ride the plugin's distribution. The deterministic ring belongs in `skills/primary-source-verification/infra/scripts/`.

## 5. Landing constraints (if built)

- Location: extend `skills/primary-source-verification/infra/scripts/`; mirror the self-contained stdlib convention of `fetch_source.py` / `coverage_driver.py` (rule 7); no runtime dependencies.
- Per capability, the rule-5 enumeration audit covers:
  - SKILL.md Quick Start + Self-Checks
  - install.md "Running the pipeline" + self-gates block
  - iteration-plan
  - proposal.md's Contract + Pipeline sections — the MASTER authority above all of the above (psv design-decisions.md:3); A/D/C in particular touch it
  - the facade docs — README / USER_GUIDE / GitHub About (advisory severity, sync decision human)
  - the stale-authority counts this doc already flagged — SKILL.md:79's "six" vs its own seven-script list, SKILL.md:97's "the 7 non-obvious decisions" vs the log's eight, and SKILL.md step 4's "covering ALL claims" registry phrasing vs the schema's per-volatile-claim entry — drive-by fix candidates in the same touch
- Module A's doc-touch points INCLUDE the GATE-MODE cost figure's homes (SKILL.md:75 and ADR #8); its install.md contract change is spelled out in the "A changes the orchestrator-drives-it contract" bullet below — the list is not exclusive.
- SKILL.md Quick Start step 2's extraction-leg volatile-marking contract must NOT be displaced by A's registry pre-population.
- E requires revising ADR #2 in BOTH places the stance lives: the DECISION paragraph's structural-proxy wording and rejected-(b)'s byte-range rejection. The DECISION paragraph is stale against the code TODAY independent of E — coverage_driver.py:49-52 removed the apostrophe branch (outer-ring W1) while ADR #2:16 still names it — so the drive-by scope absorbs that wording drift even if E never lands.
- A changes the "orchestrator drives it" contract in install.md and likely earns its own ADR.
- Each new module ships with a test in `infra/test/` and a battery line in SKILL.md's Self-Checks list.
- Severity: all heuristic checks (B, E-failure) are advisory — warning/coverage, never Blocker (rule 4).

## 6. Coverage notes (not verified — honest disclosure)

- This is a research-session output, NOT csr-converged; building any module is outcome-axis — human.
- No code was written or prototyped this session. The quote-anchoring robustness claim (fuzzy matching workable across psv's actual fetch corpus — HTML pages, Atom, JSON) is design reasoning from the csr converge.py precedent, not measured.
- The token-economics gain (§3.6) is derived from the documented flow and fetch cap, not measured.
- The GATE MODE pre-fetch synergy (§3.2) is inferential; no timing data exists.
- The incoai-endpoint slowness is a recorded past observation (memory), not re-measured this session.
- Module independence is stated only at the granularity above (E needs D; F needs C; A needs D); no deeper dependency analysis was performed.
- The §3.3 structured-endpoint list (arXiv API / Crossref / doi.org / raw.githubusercontent shapes) is design knowledge, not fetch-tested this session.
- F's string-comparison efficacy across real citation-format variance (abbreviated titles, author-list forms, year rendering) is design reasoning, not measured.
- The §3.4 id-correctness premise is in-repo verified — the vendored paper's own convergence record (`docs/papers/spec-gaming-orthogonal-axis.convergence.json:55`) adjudicated the CaMeL claim "correct ID" and reconfirmed the phrase purge; an earlier draft of this disclosure wrongly stated no in-repo record existed.
