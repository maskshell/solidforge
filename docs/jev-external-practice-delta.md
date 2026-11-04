# Jev external practice delta — post-freeze ecosystem evidence (2026-09-25 session)

> Saved: 2026-09-29. Evaluator: session orchestrator. Status: DRAFT — session research record only. NO psv gate, NO csr convergence run, NO per-claim fresh-context verification ran on this doc; grounding tiers are stated per source below and every unverified class is labeled. Companion to `jev-system-one-evaluation.md` (FINAL draft-15, substantive_converged 2026-09-18/19) — that doc remains the authoritative frozen evaluation; this delta does not reopen it and does not by itself change any disposition. Scope: what the two 2026-09-23/24 practice articles and the surrounding ecosystem (official adapter, LangChain middleware, competitor signal) add to, or leave untouched in, the frozen evaluation. No backlog entry lands in external-reference-candidates.md — the parent doc's Stage 0 discipline gates that on a trial being opened; none has been.

## 1. Sources and provenance

| Source | Access path | Grounding tier | Pin |
| --- | --- | --- | --- |
| Avid X article (x.com/i/article/2102781294761701376, promoted by tweet 2102802621664985241, 2026-09-23) | WebFetch / web-reader / kindly get_content — ALL login-walled ("only available on the app") | NOT OBTAINED | article ID stable |
| Companion repo `codejunkie99/jev-engineering` — paper manuscript + artifacts | raw.githubusercontent.com fetch, 2026-09-25 11:49 | FETCHED-RAW (this session) | HEAD d938c516df5d, 2026-09-21; md5s in §7 |
| elvis X article (x.com/i/article/2102570923941367808, tweet 2102762406204076532, 2026-09-23) | login-walled on X; DAIR Academy mirror `academy.dair.ai/resources/jev-decisions-in-a-pi-sdk-harness` email-walled — free intro only | BODY NOT OBTAINED; structure reconstructed (§3) | article ID stable |
| LangChain blog "Building a Harness with Jev" (S. Runkle, H. Lovell, 2026-09-17, langchain.com/blog/building-a-harness-with-jev) | WebFetch model-mediated extraction; quoted fragments and code preserved as extracted | FETCHED, MODEL-MEDIATED | fetched 2026-09-25 |
| `typesafe-ai/system-one-adapter-python` README | raw fetch 2026-09-25 11:52 | FETCHED-RAW | HEAD e1d4cc938204 = "Release v0.2.1", 2026-09-22 |
| `codejunkie99/keel` README | raw fetch 2026-09-25 11:52 | FETCHED-RAW | HEAD 5cef4569e7f8, 2026-09-25 |
| Tweets / quote tweets (Avid, elvis, secondhand readers) | twitterapi-io API | API-FETCHED (engagement counts are time-point, as of 2026-09-25) | tweet IDs cited inline |

The Avid article and the companion paper are the same content in two forms: reader quote "Open the article / Cmd A / open your agent / Cmd V" (rada_xy, 2026-09-23) marks the article as a paste-into-your-agent build guide; the repo's `jev-integration-prompt.txt` is exactly that artifact. The paper (`jev-engineering.md`, 34 pages, dated 2026-09-19, self-declared: independent review, NOT official TypeSafe, NOT peer-reviewed, zero live provider requests made for the paper, demo thresholds uncalibrated) is the durable form. Where this doc says "the paper", the raw fetch is the oracle.

## 2. The paper's contribution (decomposition)

### 2.1 Framework

Five-way decomposition of a decision step (paper eq. 2): `s = B(O); a = J(s,Q); d = P(a,s); r = E(d); v = V(r, O_new)` — state builder, model judgment, deterministic policy, executor, verifier. Jev occupies only J; permissions, execution, and verification stay in host code. This is the same red line as the parent doc's R1 (calibrated probability is advisory signal, never a verdict/Blocker position), stated as architecture rather than as a review rule.

Four engineering disciplines the paper adds beyond our frozen inventory:

- Candidate-set construction is part of model quality. A Choice cannot select an omitted option; evaluate candidate recall before selection accuracy; record the candidate list that existed at decision time, not the one that exists at inspection time.
- Failures are attributed by layer (thirteen classes: missing source, wrong retrieval, unclear question, omitted candidate, numeric task misassigned to the model, semantic error, conflicting answers, stale state, invalid response, provider failure, policy bug, execution failure, disputed label). Adding a question does not fix an authorization bug.
- Confidence thresholds do not transfer across providers. A provider swap preserves state schema, question versions, and branch tests, and triggers a new semantic evaluation.
- Question wording is a versioned unit. Changing "supported" from "some evidence exists" to "every material assertion is established" changes the task and invalidates old thresholds.

### 2.2 Benchmark audit (paper Table 1 — new-to-us rows)

Tier: REPORTED-IN-FETCHED-PAPER. The paper audited these against their original sources; this session did NOT fetch the underlying sources (every.to, browser-use repo, mobile-jev repo, the two cookbooks). Numbers below are the paper's restatement.

| Report | Result | Boundary the paper attaches |
| --- | --- | --- |
| Every (Mike Taylor) | 777 judgments across 37 documents in <0.7 s, ~quarter-cent | quality tradeoff datapoint: of 7 intended defects Jev caught 6, Fable 5.1 caught 7; separate comparison 0.35 s vs 8.83 s median; author himself calls for stronger accuracy testing |
| Browser Use Jev Ultrafast | median 9.450 s → 7.092 s (3 matched Flights runs) | BOTH arms use Jev — measures runtime engineering, not LLM replacement; navigation/setup outside the clock; completed purchase not the claim |
| Mobile Jev | 9 actions in ~21 s to reach payment selection | repo itself says a completed booking is not demonstrated |
| Hermes skill suggestion | wrong loads 16.8% → 7.3%; needless loads 9.8% → 4.0% (488 requests, 182-skill catalog; 315 covered / 173 uncovered) | the intervention fixes some previously-wrong cases AND breaks some previously-correct ones — measure both directions |
| Legal re-ranking | top-1 5% → 18%, top-10 38% → 62% (40 CLERC queries, 3,565 passages, BM25 top-30 candidates) | retrieval performance on a small constructed corpus; cannot recover candidates the generator omitted |

### 2.3 Economics (paper eqs. 3–5)

- Token model (eq. 3): N separate requests ≈ N·S + Σq vs one batch = S + Σq — why the 54k-character parallel-questions saving (12.2x) does not transfer to every N-question workload.
- Amdahl (eq. 4): at 40% decision share, a 100x local speedup yields 1.66x end-to-end; at 99% share, 50.25x. The strongest available quantitative counterweight to headline multipliers.
- Selective automation (eq. 5): coverage = |A|/N, selective error = errors(A)/|A|; zero automation leaves selective error undefined, not zero; a policy that escalates nearly everything shows low error and no value — report review burden alongside.

### 2.4 Recipes overlapping the parent doc's candidates

- A8 citation checking ≙ parent A1: same atomic claim/passage shape; supported/contradicted/insufficient Choice + missing-evidence as a separate application state; the worked example (§6) is the same pattern as the vendor citation cookbook the parent doc already verified.
- A13 disagreement triage ≙ parent A2 (csr finding dedup / already-resolved triage): anonymized candidate IDs, material-disagreement Noul, exact-duplicate detection in code before semantic overlap. Two evaluation clauses the parent doc lacks: count wrongly-suppressed disagreements as a first-class measure; test candidate-order permutations for position sensitivity.
- A5 stuck-agent detection ≙ ADR #52's bounded-observability problem domain: semantic-repetition / scope-drift / unsupported-completion Nouls, with hard budgets always in code regardless of the model's recommendation.
- A7 compaction retention: deterministic retention rules first, Jev scores only optional chunks, summarization stays generative. Adjacent new candidate; the parent doc has no equivalent entry.

## 3. elvis × Pi SDK article — reconstructed structure

Tier: SECOND-HAND RECONSTRUCTION, multi-source consistent; body unfetched. Free intro (model-mediated): an agent is an LM in a loop; the harness is the loop code; per-step checks are historically skipped because each check costs a chat-model call; Jev's premise is making per-step checks cheap enough to run on every step. The page credits Sydney Runkle's LangChain post as inspiration and says it rebuilds those ideas on the Pi SDK (github.com/earendil-works/pi, TypeScript toolkit) adding patterns for failure handling and answer checking.

Structure corroborated by independent readers plus the author's own series tweet (omarsar0, 2026-09-24: "gates, routing, and verifiers... in follow-ups, I plan to go deeper into newer ideas and benchmark cost and efficiency"):

- Model routing — Jev picks which model handles a request
- Tool gating — Jev blocks risky tool calls pre-execution
- Answer checking — Jev validates the agent's own answers
- Interactive playground with adjustable thresholds (reader Xudong07452910, 101 likes: 工具门禁/模型路由/答案校验 + 可调阈值 sandbox; reader realSamHu: "interactive playground included")

Author's adjacent Jev-as-a-Judge signal (tweet 2102934356108972278, 2026-09-24, API-fetched): use Jev for high-confidence verdicts, escalate low-confidence verdicts to a frontier model (GPT-6 or Opus 5.5); "early results point to an optimized flow"; full write-up pending. Single-source, author-stated, unverified — but it is the parent doc's A1 confidence-gated routing + evidence-gate escalation shape, independently derived.

## 4. Ecosystem facts new since the freeze

### 4.1 Official adapter (FETCHED-RAW) — the substantive change

`typesafe-ai/system-one-adapter-python` (v0.2.1): vendor-shipped drop-in replacement for `typesafe_sdk`'s `system_one` evaluation API, backed by LLM APIs. Providers: OpenAI-compatible (native extras), native Anthropic, native Gemini; custom endpoints pluggable (e.g. xAI base_url). `structured_outputs=True` uses provider-native structured output; `llm_answer_mode="probabilities"` requests probability-shaped answers; `normalize_probabilities=True`. Response extends `SystemOneResponse` with `input_tokens_total` / `output_tokens_total` (across retries), `n_retries`, `n_retries_malformed_structure`, `latency`, plus `debug.llm_attempts` recording every provider call including transient failures. Refusals and context overflow raise `TypeSafeError` without corrective retries.

Effect on the parent doc's Stage 1: the waitlist no longer blocks design or development of a Stage-2 trial — the entire pipeline can be built and exercised on the adapter today, with the Jev-native arm as a swap-in. The waitlist still gates the Jev-native arm itself. The paper's §6.4 caution carries over verbatim as a trial-record obligation: interface compatibility is not behavioral equivalence, and confidence thresholds measured on the adapter arm are not portable to the Jev arm.

### 4.2 LangChain middleware (FETCHED, MODEL-MEDIATED)

`langchain-typesafe` ships `TypeSafeClassifier` plus experimental `ModelRouterMiddleware` (criteria-based model choice per run; probabilities and confidence retained in agent state) and `AutoModeMiddleware` (pre-execution blocking of risky tool calls, e.g. `tools=["bash"]`). The post's framing: coding harnesses have always classified dangerous actions before execution, but "locked away in the closed source parts of the harness" (as-extracted quote); a cheap classifier generalizes the pattern. Caveat unchanged: "Jev isn't a drop-in replacement for an LLM." Precision note: the post repeats the rounded vendor form "up to 200x faster / 400x lower cost" — a rounding of the 193.6x/444.6x precise form the parent doc verified; neither is new evidence.

### 4.3 keel (FETCHED-RAW) — productized host-side validation

`codejunkie99/keel` 0.2.0 (Rust/GPUI macOS workspace, Avid's productization): a LOCAL selector "Laya" (Core ML, pinned checkpoint) is the default decision arm; hosted Jev is opt-in ("sends a bounded decision request directly to TypeSafe"); a Normal mode makes no selector call. Selector applies only to fresh, unpinned tasks; external ACP agents keep their own loops. The one-line safety design, quotable for the future adoption ADR: "The selector chooses from allowed options. Keel checks the choice before applying it." The does-not-claim list (no automatic training; build checks do not establish better outcomes; `computer-use decide` selects an action ID, does not click) is itself a small specimen of the honesty discipline.

### 4.4 Competitor class (SINGLE-SOURCE, UNCORROBORATED)

elvis tweet 2103139055013646646 (2026-09-24): a "Contrastive Language Model" (CLM) — "9x faster than Jev", "seems to be a better verifier than Jev, particularly at long-horizon tasks"; contrastive (embed situation + candidate actions, compare similarity, rank/select) vs Jev's RLCD (situation + predefined questions → typed decisions with probabilities). No primary source obtained; treat as a lead, not a fact. It matters directionally: the parent doc's §5 prediction that a decision-model class (not just a Jev SKU) is the durable integration target now has both a hosted second vendor (CLM) and a local arm (Laya) as candidate instances.

## 5. Delta against the frozen evaluation

| Parent locus | Change from this evidence | Tier of the change |
| --- | --- | --- |
| §2.1 R1 (no verdict/Blocker position) | UNCHANGED, reinforced — paper's architecture excludes authority from the model; keel productizes the same boundary; LangChain post repeats the not-a-replacement caveat | corroboration, no edit |
| §2.1 R2, R3 | UNCHANGED — no new evidence touches context-rot guidance or counting/arithmetic/date reliability | none |
| §2.2 A1 homology | upgraded from SESSION INFERENCE to externally corroborated pattern (vendor cookbook + paper A8 + LangChain structured-output middleware + elvis judge flow); precision evidence still absent — Every's 6/7 vs 7/7 defect catch remains the only quality datapoint and it favors the slower option | corroboration |
| §2.2 A2 homology | externally corroborated (paper A13); two evaluation clauses worth absorbing into Stage 2 if a trial opens (wrongly-suppressed count; order-permutation sensitivity) | corroboration + candidate additions |
| §2.2 A3 | the routing pattern is now shelf-ware (`ModelRouterMiddleware`) and product form (keel modes) | corroboration |
| §2.2 A4, A5 | A4 unchanged (no new evidence); paper A5/A7 are adjacent candidates the parent doc never enumerated — recorded here, not promoted | record only |
| §2.3 Stage 1 | adapter removes the waitlist as a blocker for DESIGN and DEVELOPMENT; the Jev-native arm remains gated; Stage 1 items (b)(c)(d) NOT re-verified this session (models page not re-fetched) | substantive if a trial opens |
| §2.3 Stage 2 / evidence gate | measurement vocabulary adoptable: paper Table 2 six measures (overall quality on all eligible labeled events; automatic coverage; selective error; critical miss rate; tail latency; cost per accepted outcome) + the two A13 clauses; Hermes two-direction lesson sharpens "trial gain on a declared measure" — declare both error directions, never net alone | candidate additions |
| §5 Dispositions | the model-agnostic wrapper-slot prediction cashed out: official adapter (vendor), Laya (local), CLM (hosted competitor); keel's one-liner quotable for the ADR | corroboration |
| CJK caveat | UNCHANGED — none of the new sources touches CJK coverage; the Stage-2 CJK condition stands | none |

Bottom line: all three rejections hold; the candidate-value tier is externally corroborated as a recognized pattern family; the only structural change is the adapter's effect on Stage-1 arithmetic. Nothing here authorizes adoption without the evidence gate.

## 6. Open leads (unfetched / uncorroborated — listed for provenance, not for citation)

- "Jev + Opus 5.5" vendor document (noisyb0y1 quote tweet, 2026-09-24, amplified by Avid's retweet 2103190764775977210): "8 agents close a task in 3 iterations instead of 10" — original not obtained; the quote's marketing-amplified form makes it untrustworthy without the primary doc.
- elvis's full Jev-as-a-Judge write-up ("entire write-up coming soon") and the "Jev-as-a-Judge" paper mentioned in a dair_ai retweet — neither fetched.
- evals.typesafe.ai — referenced as the paper's citation [3]; outside the parent doc's 7-of-109 fetch base and unfetched here.
- CLM primary source — unfetched; all CLM claims trace to one tweet.

## 7. Claims inventory (grounding tiers)

- FETCHED-RAW, THIS SESSION (2026-09-25 11:49–11:52, /tmp/jev-article/ — volatile, repo SHAs authoritative; md5: jev-engineering.md 8b66f0597d86122c61e68586c5e998f8, README.md 09dd362d56aa4fdf8025da207d78e2ee, jev-first-request.json af9ce9db769e45a524c70e7fd05d3804, jev-practice-cases.json 711aa183575ba56d923a6272b5bdff2c, jev-integration-prompt.txt 52a25dc143672af86eea713771eeb117, jev-workflow-demo.mjs 0d91b012716a598d5e3648ae089578d6, adapter-readme.md 5ab6745e9a3fab1821988b4a7c43b4f3, keel-readme.md a8e2ab47773a841b02635de11850c3d3): everything quoted from the paper's own text (framework, equations, disciplines, Table 1's boundaries-as-the-paper-states-them, recipe structures, staged deployment), the adapter's interface and usage fields, keel's modes and claims/no-claims.
- FETCHED, MODEL-MEDIATED (WebFetch extraction with quoted fragments preserved, 2026-09-25): LangChain blog facts (package names, middleware behavior, quoted caveats); DAIR Academy free intro (loop framing, three use cases, attribution to Runkle's post).
- API-FETCHED SOCIAL (twitterapi-io, 2026-09-25): all tweet texts and IDs cited above; engagement counts are time-point snapshots.
- REPORTED-IN-FETCHED-PAPER (underlying sources NOT fetched by this session): the five Table 1 experiments' numbers in §2.2 — the paper vouches for their attribution; this doc does not independently verify them.
- SECOND-HAND RECONSTRUCTION (multi-source consistent, body unfetched): elvis article structure in §3.
- SINGLE-SOURCE, UNCORROBORATED: CLM claims; Jev-as-a-Judge early-results claim; the leaked Jev+Opus document's contents.
- SESSION INFERENCE (ours, falsifiable): the pattern-convergence judgment in §5 (three independent practices landing on one pattern family is evidence the pattern is real, not evidence it is accurate); the Stage-1 arithmetic change; the identification of paper Table 2 + A13 clauses as Stage-2 adoptables.
- ACCESS-FAILURE RECORD: both X articles login-walled across three fetch routes; DAIR body email-walled; kindly web_search backend (SearXNG) unreachable throughout the session — the search-engine substitution the user attempted could not run, and no conclusion in this doc depends on it.

## Addendum — 2026-10-05 session (post-commit facts)

Appended after the 0d0b677 commit; the 2026-09-25 record above is unchanged.

- Official Claude Code integration form, first-party confirmed: TypeSafe ships an agent-skill plugin (`claude plugin marketplace add typesafe-ai/skills` → `claude plugin install typesafe@typesafe-ai`; v0.5.7, MIT, single SKILL.md, no hooks/commands/agents — installed user-scope this session). The vendor page `docs.typesafe.ai/introduction/coding-agents` (fetched-raw 2026-10-05, 3,934 bytes) states it plainly: Jev is "not a drop-in replacement for the LLM behind Claude Code, Cursor, opencode...", there is "no `model: "jev-latest"` setting that turns your coding agent into a Jev-powered agent", and the official coding-agent route is exactly that authoring-time skill (it teaches the agent to WRITE TypeSafe integrations; a playground exists at console.typesafe.ai). This first-party confirms §4.2's framing and the earlier session's "no native runtime integration" reading — the vendor's Claude Code presence is build-time guidance, not a runtime decision layer.
- Agent-skill page `docs.typesafe.ai/agent-skill` (fetched-raw 2026-10-05, 5,911 bytes), extending the above: three install routes — the Claude Code plugin, a cross-agent skills.sh route (`npx skills add typesafe-ai/skills --skill typesafe-ai`, project-local default, agent chosen at prompt — the same authoring skill reaches Codex/Pi-class agents this way), and manual directory copy; "choose one installation method to avoid duplicate copies". The session's install instruction was verbatim the page's own paste-prompt (Claude Code branch). Update mechanics: marketplace/plugin update commands + `/reload-plugins` + optional auto-update; the page's named staleness failure mode is "the agent invents request or response fields". Vendor usage guidance worth keeping: questions and threshold constants belong in ONE reviewable place ("agents aren't great at writing questions"); for pick-the-best-option use the highest confidence rather than thresholds, and use probabilities when a statistical algorithm is intended. One recorded divergence: the page's example prompts export the native `TYPESAFE_API_KEY` for agent-run experiments — this workspace deliberately does NOT (ADR #47 isolation: `TYPESAFE_ANTHROPIC_AUTH_TOKEN` sole source, native var never read; the Stage-2 native arm ran exactly so).
- Stage 1(a) satisfied: access obtained 2026-10-05 via user-provided key, stored under the ADR #47 isolated namespace (`TYPESAFE_ANTHROPIC_AUTH_TOKEN` in gitignored `.env.solidforge`). Stage-2 A1 trial FIRED same day, both arms (adapter/DeepSeek prompted-mode; Jev-native jev-1.13.0) — record: `jev-stage2-a1-trial.md`. Headline: arms land on opposite failure modes; the native arm suppresses 3 of 6 findings on the declared summary-form inputs with confidence not separating the misses — not promotion evidence; extractor-form rerun is the standing follow-up.
