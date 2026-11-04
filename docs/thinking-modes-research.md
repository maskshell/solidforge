# Research: LLM Thinking Modes — Mechanism, Native Control Surface, Orchestration-Level Modes

Research artifact (blueprint-crafting, `artifact_type=research`). Single claim domain: what "thinking" mechanically is in frontier LLMs, what native control surface vendors expose for it, and at which layer qualitatively different thinking modes can be defined and enforced.

Provenance: researcher-agent gathering run 2026-10-05 (8 web searches, 25 page fetches, 19 fetched sources; cost ledger in the plan-model). Claims are quote-bearing against fetched sources. Gaps are listed in §8 (Not-found) rather than padded. Sections 1–6 restate grounded claims; §7 is marked interpretation and separates grounded halves from unverified design hypotheses.

## 1. Terms

- thinking tokens — model-generated tokens in a reserved segment before the final answer. Vendor names: Anthropic thinking blocks, OpenAI reasoning tokens, Gemini thought tokens. One term covers all three.
- knob — a documented API parameter that controls reasoning behavior or its visibility.
- quantity control — a knob bounding how much thinking or response work happens per call (budget_tokens, reasoning_effort, thinking_level, output_config.effort — the last is response-scoped: "effort shapes the overall response").
- tier selector — a knob choosing an execution tier (OpenAI reasoning.mode, standard or pro).
- placement control — a knob choosing where or whether thinking segments occur, including on/off values (thinking.type between_tools and disabled; the interleaved-thinking beta header).
- integrity-signing — pass-back semantics: encrypted reasoning content the caller preserves and returns for multi-turn continuity (Anthropic and Gemini `signature` fields; OpenAI `encrypted_content`; xAI `reasoning.encrypted_content`). All four fetched vendor pages document it (§2, §8 item 13).
- strategy parameter — a knob selecting how the model reasons: a stance, style, or perspective. §3 finds none documented; §7 argues modes of this kind must live at the orchestration layer (§7.1), not the prompt layer (§4).
- visibility control — a knob choosing whether thinking summaries are returned (Anthropic `display` summarized/omitted/updates; Gemini `thinking_summaries`; OpenAI `reasoning.summary`). Documented on three of the four fetched surfaces; outside this doc's knob taxonomy, which is scoped to depth/execution controls.
- orchestration layer — harness code composing model calls: state machines, per-call prompts, output schemas, state passing, gates.
- five-tuple — this doc's formalization of an engineerable thinking mode (§7.2).

## 2. RQ1 — Mechanism: thinking tokens are reserved-segment generation; training evidence is RL (DeepSeek-R1 only); no runtime engine is documented

What the vendor documents say thinking is:

| Vendor | Documented behavior | Visibility / billing |
| --- | --- | --- |
| Anthropic | "one or more thinking content blocks arrive before the text blocks"; the visible text "is never the raw chain of thought" but a summary | display "omitted" is "the default on many models" (blocks returned with an empty thinking field); tokens "are billed as output tokens, even when the thinking text isn't returned"; each block carries an encrypted "signature" to "pass back unchanged in multi-turn and tool-use conversations"; prior-turn preservation is family-specific — "Claude Opus 4.5 and models numbered 4.6 and higher keep prior turns' thinking blocks in context and bill them as input, where Claude Sonnet 4.5, Claude Haiku 4.5, and earlier models stripped them" [src-anthropic-thinking] [src-anthropic-ext] |
| OpenAI | "Reasoning models introduce reasoning tokens in addition to input and output tokens", used "to think, breaking down the prompt and considering multiple approaches" | "not visible via the API", but "still occupy space in the model's context window and are billed as output tokens"; reasoning items carry `encrypted_content` by default — encrypted reasoning tokens passable to future calls (pass-back semantics, §8 item 13) [src-openai-reasoning] |
| Gemini | "Thinking models generate full thoughts to improve the quality of the final response" | "By default, only the final output is returned"; optional thought summaries; pricing "based on the full thought tokens ... despite only the summary being output"; "signature" field is "an encrypted representation of the model's internal reasoning state" [src-gemini-thinking] |

The three vendors describe a common core — extra generation in a reserved segment before the final answer ("autoregressive" is doc-side terminology; no fetched vendor text uses the word), hidden or summarized by default (model-scoped on Anthropic: "the default on many models"), and billed — with attribute-level variation in mechanism naming: integrity-signing (pass-back semantics, §1) is documented by all four fetched vendors — Anthropic and Gemini `signature` fields; OpenAI `encrypted_content` ("encrypted reasoning tokens that you can pass to future calls", with guidance to "preserve every output item" and replay the complete history); xAI `reasoning.encrypted_content` ("can be returned if you pass `include: [\"reasoning.encrypted_content\"]`"; "You can send the encrypted content back to provide more context to a previous conversation") (§8 item 13). Context residency: OpenAI's prior-turn reasoning residency is family-scoped ("reused only within the same model family"), Anthropic's is family-specific, Gemini documents stateful handling ("automatically manages the conversation state, including all thought blocks and signatures"; stateless mode requires resending thought blocks exactly as received), and xAI documents prior-turn retention (pass encrypted reasoning back unchanged in the next request's input "so the model keeps its reasoning across turns"; server-side storage for rehydration governed by `store`, §8 item 13). No fetched vendor page documents a separate runtime inference engine behind it.

The behavior is trained, not engineered at runtime (training-process evidence fetched for DeepSeek-R1 only; the cross-vendor generalization is extrapolation — no fetched vendor page documents its training process):

- DeepSeek-R1: R1-Zero applies "RL to the base model without relying on supervised fine-tuning (SFT)", via GRPO ("estimates the baseline from group scores"); a "rule-based reward system" — accuracy reward ("evaluates whether the response is correct") plus format reward ("enforces the model to put its thinking process between <think> and </think> tags"); "self-verification, reflection, and generating long CoTs" and the "aha moment" emerge through RL; "thinking time ... shows consistent improvement throughout the training process". Abstract: "the reasoning abilities of LLMs can be incentivized through pure reinforcement learning (RL)". Published in Nature 645:633-638 (2025) [src-deepseek-html] [src-deepseek-abs]
- Test-time compute scaling: in FLOPs-matched evaluation, "test-time compute can be used to outperform a 14x larger model"; compute-optimal allocation "improve[s] the efficiency of test-time compute scaling by more than 4x" over best-of-N; effectiveness varies "depending on the difficulty of the prompt", motivating adaptive per-prompt allocation [src-snell]

## 3. RQ2 — Native depth/execution knobs are quantity, tier, and placement; no strategy parameter is documented

| Vendor | Knob | Kind | Documented semantics |
| --- | --- | --- | --- |
| Anthropic | thinking.budget_tokens | quantity | "Minimum of 1,024 tokens"; "Less than max_tokens"; "The budget is a target rather than a strict cap"; "Minimum of 1,024 tokens"; "Less than max_tokens" (interleaved mode excepted, §3); "The budget is a target rather than a strict cap"; currency note: deprecated on Claude 4.6 (requests still succeed), rejected by 4.7+ (400 error); output_config.effort is the remaining quantity control (response-scoped, next row) [src-anthropic-ext] |
| Anthropic | output_config.effort | quantity | "effort shapes the overall response while budget_tokens sets thinking depth" [src-anthropic-ext] |
| Anthropic | thinking.type ∈ {adaptive, enabled, between_tools, disabled} | placement | per-model configuration table [src-anthropic-thinking] |
| OpenAI | reasoning.effort | quantity | "guides the model on how much to think"; values "model-dependent and can include none, minimal, low, medium, high, xhigh, and max" [src-openai-reasoning] |
| OpenAI | reasoning.mode ∈ {standard, pro} (GPT-5.6/GPT-6) | tier | "Reasoning mode and reasoning effort are independent"; mode "selects standard or pro execution" for tasks that "need more model work and can tolerate higher latency" — a compute-tier selector, not a documented reasoning strategy; the page documents no parameter named style or strategy (page-level observation, not vendor prose) [src-openai-reasoning] |
| OpenAI | reasoning.context ∈ {auto, current_turn, all_turns} | placement | selects which prior-turn reasoning renders into new samples [src-openai-reasoning] |
| Gemini | thinking_level ∈ {minimal, low, medium, high} (per-model subsets) | quantity | the model "engage[s] in dynamic thinking by default, automatically adjusting the amount of reasoning effort"; the 2.5-era thinkingBudget parameter (0/-1 semantics per search corroboration, §8 item 4) no longer appears on the current page [src-gemini-thinking] |
| xAI | reasoning_effort ∈ {low, medium, high (default), xhigh (grok-4.6+; lower models treat xhigh as high)} | quantity | "controls how much effort the model spends thinking before responding"; "Reasoning cannot be disabled"; reasoning content "is encrypted by us" and returnable/passable back (`reasoning.encrypted_content`, §8 item 13); on grok-4.20-multi-agent the parameter is repurposed as an agent-count control (4 or 16 collaborating agents) rather than reasoning depth [src-xai-reasoning] |

Negative result (scoped to depth/execution knobs): across the four fetched vendor doc sets, every documented depth/execution knob is a quantity control (under budget, effort, or level naming — budget_tokens, reasoning_effort, thinking_level), a tier control (reasoning.mode standard/pro), or a placement control including on/off values (thinking.type incl. between_tools and disabled); no parameter named for a reasoning strategy, style, or perspective exists. Visibility controls (§1) are documented on three of the four surfaces and sit outside this taxonomy — they choose what is returned, not how the model reasons. A deliberate search for strategy/style vendor parameters returned no such parameter names (search-derived corroboration of the absence; the absence itself is asserted over fetched pages).

Claude's interleaved thinking (the only vendor's interleaving behavior fetched) is turned on and shaped at the API/harness layer in manual mode — on adaptive-thinking models the API ignores the scheduling header and interleaving is automatic (bullets below); no model-internal switch is documented on the fetched pages:

- manual mode requires the "interleaved-thinking-2025-05-14" beta header; "Interleaved thinking lets Claude think between tool calls within a single assistant turn"; in interleaved mode "budget_tokens can exceed max_tokens ... because the budget spans all thinking blocks within one assistant turn"; "adaptive thinking interleaves automatically, and the Claude API ignores the header on these models"; the caller passes signed thinking blocks back unchanged; some models expose thinking.type "between_tools" as an API-side placement control [src-anthropic-ext] [src-anthropic-thinking]

## 4. RQ3 — Documented failure modes of prompt-layer stance control

- Self-correction without external feedback: LLMs "struggle to self-correct their responses without external feedback" and "their performance even degrades after self-correction"; intrinsic self-correction means correcting "based solely on its inherent capabilities" without "the crutch of external feedback" (ICLR 2024) [src-huang]
- Mistake-finding is the bottleneck: "poor self-correction performance stems from LLMs' inability to find logical mistakes" rather than inability to fix a located error; state-of-the-art LLMs "generally struggle" at mistake-finding "even [on] highly objective, unambiguous cases"; "a small classifier with out-of-domain data ... exhibits stronger mistake-finding performance than prompting a large model" (BIG-Bench Mistake) [src-tyen]
- Mid-context decay: performance "is often highest when relevant information occurs at the beginning or end of the input context" and "significantly degrades when models must access relevant information in the middle of long contexts", even "for explicitly long-context models" [src-liu]
- Role collapse under cognitive load: role-conditioned LLMs show task-dependent context collapse — GPT-5 showed "complete contextual collapse and adopted a singular identity towards optimal responses" (PERMANOVA p=1.000), Gemini 2.5 Flash partial collapse, Claude Sonnet 4.5 "retained limited but measurable role-specific variation"; role separation was near zero on math items ("vs near zero separation for math") while "socio-affective variation can reemerge when cognitive constraints are relaxed"; cause stated by the authors as "optimization-driven identity convergence under cognitive load combined with impaired role-contextual understanding" — the authors' interpretation; evaluation design (task framing inducing optimization pressure) is an unexcluded alternative explanation [src-persona-collapse]

Grounded implication (synthesis over heterogeneous evidence): stance, persona, or framework instructions inside one prompt act as a soft bias with documented degradation modes, not an enforcement mechanism. The four sources cover different phenomena (self-correction prompts, mistake-finding, context-position decay, role conditioning); direct stance-adherence studies were not fetched (§8 item 11).

## 5. RQ4 — Orchestration-layer prior art

- State-machine orchestration: LangGraph — "One of LangGraph's core strengths is the ability to mix deterministic steps with LLM-driven agentic steps in a single graph"; nodes receive a shared state object and return updates; "bespoke workflows where parts of the logic are fully predictable and auditable"; "LangGraph is very low-level, and focused entirely on agent orchestration" [src-langgraph]
- Agent delegation: OpenAI Agents SDK — "Handoffs allow an agent to delegate tasks to another agent"; "Handoffs are represented as tools to the LLM"; the new agent "gets to see the entire previous conversation history"; "If you have multiple possible destinations, register one handoff per destination and let the model choose among them" [src-agents-handoffs]
- Output-contract enforcement: OpenAI Structured Outputs "ensures the model will always generate responses that adhere to your supplied JSON Schema" with "Reliable type-safety: No need to validate or retry incorrectly formatted responses"; qualifiers: safety refusals "does not necessarily follow the schema", token-limit truncation can break adherence; only structured outputs (vs JSON mode) "ensure schema adherence" [src-structured-outputs]
- Prompt-layer scaffolds (for contrast): ReAct — "the use of LLMs to generate both reasoning traces and task-specific actions in an interleaved manner" [src-react]; Tree of Thoughts — "a new framework for language model inference" that "generalizes over the popular Chain of Thought approach to prompting" (Game of 24: 4% CoT vs 74% ToT) [src-tot]. Reflexion and the CoT paper were not fetched (§8 item 7); CoT is covered only indirectly through the ToT abstract

## 6. RQ5 — Formalization precedents for engineerable "modes"

- CoALA: describes a language agent with "modular memory components", "a structured action space to interact with internal memory and external environments", and "a generalized decision-making process to choose actions" [src-coala]
- DSPy: "abstracts LM pipelines as text transformation graphs" with "LMs ... invoked through declarative modules"; "DSPy modules are parameterized, meaning they can learn"; "We design a compiler that will optimize any DSPy pipeline to maximize a given metric" [src-dspy]
- Adjacent, not fetched: adaptive fast/slow thinking orchestration (HDFlow) and product-layer thinking/non-thinking toggles (Qwen3, DeepSeek-V3.1) surfaced as search leads only (§8 item 5)

## 7. Synthesis — interpretation (grounded halves marked; hypotheses marked)

### 7.1 Three-layer model

| Layer | What lives there | Control character | Grounding |
| --- | --- | --- | --- |
| model layer | thinking tokens; the reasoning strategy (training-process evidence: DeepSeek-R1 only, §2) | quantity / tier / placement knobs only (§3); no strategy parameter documented | grounded |
| prompt layer | stance, persona, and framework instructions in one context | soft bias; documented degradation modes: self-correction degrades, mistake-finding blind spots, mid-context decay, role collapse (§4) | grounded (degradation side) |
| orchestration layer | state machines, per-call prompts, output schemas, state passing, gates | externally enforced process shape (§5, §6 prior art) | grounded as established practice |

Claim (stated at evidence strength): no documented strategy parameter exists today on any fetched vendor surface (§3); the wider absence is search-corroborated only (§8 item 9). A qualitatively different thinking mode is therefore defined and enforced at the orchestration layer. Per-call API control spans quantity, tier, and placement (§3); placement (e.g. thinking.type between_tools) is partial process shape exposed at the API layer, not orchestration-layer code — the dichotomy below accounts for it. Mode and intensity are orthogonal axes (the axis name "mode" is this doc's own — not the vendor parameter `reasoning.mode`, which is a tier knob on the intensity side, §3): mode = process shape (owned by the orchestration layer, with the API exposing a thin placement slice; visibility controls are a separate observability surface — what is returned, not how the model reasons, §3), intensity = per-call budget/effort (the quantity and tier kinds both fold into the intensity axis — how much and how hard the model works per call).

### 7.2 The five-tuple

An engineerable thinking mode is a five-tuple:

1. stage sequence — ordered stages (e.g., a hat order, a pipeline of skills)
2. per-stage role and instruction — the controlled generation condition for that call
3. per-stage output schema — the output contract (structured outputs enforce; §5)
4. state passing between stages — form unspecified by current evidence: the fetched prior art grounds a shared state object with per-node updates [src-langgraph]; the one-line-summary form (each stage passes a single rewritten summary line — the host harness's own convention, stated in this workspace's rule 15, outside this doc) is a home-harness convention, not an evidence-based universal
5. acceptance gates — deterministic checks first (adjacent prior art: LangGraph's deterministic steps, §5; gate semantics themselves are substrate-carried); the advisory-heuristics-never-blocking half is substrate-carried doctrine

Design hypothesis (unverified — §8 item 3): splitting a multi-persona framework (e.g., Six Thinking Hats) into independent calls with per-call schemas improves adherence over the single-prompt form. The grounded half is the degradation side only (§4). The single located empirical study of hats-with-LLMs (Rachmann; venue attribution search-derived, unverified) was not fetched; the fetched snippet describes a prototype deployment, and whether the paper compares the two forms is unknown (§8 item 2).

### 7.3 Mapping to the solidforge substrate

- The cross-source-review (csr) convergence loop (same-family + different-family LLM legs adjudicated by a deterministic converge driver, substantive-convergence stop condition) is an instance of the five-tuple: an externally enforced review mode.
- role-agent-mapping is the role-to-agent-type instantiation of five-tuple element 2's per-stage roles.
- different-family legs implement perspective diversity at the model-family level. Design hypothesis (unverified): switching model families finds defects that intra-model persona swapping misses, because same-model verification draws on one generation distribution (mechanism by analogy: Tyen et al. show an out-of-domain detector finds mistakes the model itself misses [src-tyen]). §4 grounds prompt-layer degradation generally; no fetched source compares family-switching against persona-switching (§8 item 12).
- The codable/uncodable split (deterministic drivers and gates vs LLM review legs — converge.py adjudicates csr's legs; blueprint-crafting (bc) and parallel-development (pd) pair a deterministic inner ring with an LLM outer ring) is five-tuple element 5.
- Fit caveat: the five-tuple was abstracted partly from this substrate, so the csr instance confirms fit, not generality; generality rests on the §5–§6 prior art for elements 1 and 3 and element 4's state-object half; element 2 has prompting-scaffold adjacency only (ReAct/ToT), and element 5's gate semantics are substrate-carried.

### 7.4 What would falsify the framing

- A vendor shipping a documented reasoning-strategy/style/perspective parameter (would expose reasoning-strategy control at the model layer, adding a strategy kind to §3's knob taxonomy).
- Empirical evidence that single-prompt multi-persona frameworks adhere as well as split-call forms under matched budgets (would weaken the five-tuple's separation of element 2 from elements 1/3).
- Matched-budget evidence that intra-family persona swapping matches cross-family review on defect-finding (would weaken §7.3's family-switching hypothesis).

## 8. Not-found / coverage (do not pad)

1. Multi-agent debate (RQ4): the task brief's ID arXiv 2306.08521 resolves to an unrelated mathematics paper ("The induced metric and bending lamination on the boundary of convex hyperbolic 3-manifolds", Mesbah) — fetched and verified as a mismatch (re-confirmed live by the round-1, round-3, and round-5 different-family legs; carriers: round1-hetero.json, round3-hetero.json, round5-hetero.json in the csr run dir). The debate paper is likely arXiv 2305.14325 per recall, unverified within budget. Claim ungrounded; this doc does not cite the debate result.
2. Six Thinking Hats empirical study (RQ4): located via search — Rachmann, "Six Thinking Chatbots: A Creativity Technique deployed via a Large Language Model"; venue attribution CEUR-WS Vol-3672 (REFSQ 2024 / CreaRE) is search-derived and unverified. Not fetched; the snippet describes a prototype deployment, not a single-prompt-vs-split-calls comparison. A different-family review leg downloaded the CEUR PDF but could not extract its content streams; a search summary of that paper mentions an experiment asking "whether a normal prompt would produce the same results" — possibly a single-prompt baseline relevant to §7.2's comparative half; unverified, no fetched quote.
3. Five-tuple design hypothesis, comparative half (§7.2): no fetched empirical support either way. Attempted: two persona/instruction-competition searches; candidates surfaced (Abdulhai et al. persona consistency; "Steer Model beyond Assistant" system-prompt strength) but not fetchable within budget.
4. Gemini thinkingBudget -1 semantics (RQ2): the current official thinking page replaced thinkingBudget with thinking_level; the Firebase ThinkingConfig reference returned only navigation chrome (truncated). Search results corroborate 0=disable / -1=dynamic for 2.5-era models; no fetched primary quote exists.
5. RQ5 switchable-mode prior art: HDFlow and product-layer thinking/non-thinking toggles (Qwen3, DeepSeek-V3.1) are search leads, not fetched. Closest fetched mode-switching evidence is Anthropic's thinking.type table — an API-side placement switch.
6. Public write-ups of convergence loops combining deterministic gates with LLM review: one candidate blog surfaced, not fetched. No grounded claim.
7. Reflexion (2303.11366) and the CoT paper (2201.11903): not fetched. Indirect CoT coverage via the ToT abstract only.
8. Claude Code /effort or EFFORT_LEVEL harness knobs (RQ2 adjacent): not separately fetched; nearest grounded evidence is the API-level output_config.effort parameter.
9. The §3 negative result's breadth: the absence of a strategy parameter is asserted over the four fetched vendor doc sets; the wider absence (any vendor, any time) is search-corroborated only.
10. Provenance tags: arXiv pages without a stated venue are tagged "unknown" (advisory warning tier); DeepSeek-R1, Huang et al., Tyen et al. (ACL 2024 Findings), and Liu et al. (TACL 2023) are "peer-reviewed" (venue stated on page — the arXiv Comments field counts as a stated venue; Tyen and Liu retagged at round 7 after a live check found their Comments fields carry venues); vendor API docs are "official-spec"; framework/SDK documentation pages (LangGraph, OpenAI Agents SDK) are "vendor-doc".
11. RQ3 stance-adherence coverage (added at outer-ring review): §4's four sources cover heterogeneous phenomena (self-correction prompts, mistake-finding, context-position decay, role conditioning); the directly on-point stance/persona-adherence literature (Abdulhai et al. persona consistency; "Steer Model beyond Assistant" system-prompt strength) was not fetched; §4's closing implication is therefore a synthesis over heterogeneous sources, weaker than per-phenomenon grounding.
12. Family-switching-vs-persona-switching comparison (added at csr round 2): no fetched source makes this comparison. Items 3 and 11 cover adjacent but distinct gaps (split-call-vs-single-prompt adherence; stance-adherence literature); neither subsumes this one. Round-1 pointers to items 3 and 11 were both wrong for this reason.
13. Round-4 attribute-matrix live verification (added at csr round 4): §2's attribute-level matrix was corrected against live page fetches. OpenAI documents pass-back (`encrypted_content`, "encrypted reasoning tokens that you can pass to future calls") and family-scoped residency ("reused only within the same model family"); Gemini documents stateful thought-block management (its page is not silent on residency); xAI documents pass-back (`reasoning.encrypted_content`; "You can send the encrypted content back to provide more context to a previous conversation") — refuting this doc's own earlier "no pass-back semantics" clause (web-claim-verifier verdict refuted, 2026-10-05; evidence archived in the csr run dir). research.json's vendor quotes are under-inclusive for these attributes (re-quote action for the full-M psv run). The round-4-corrected attributes (OpenAI encrypted_content and family-scoped residency, Gemini stateful handling, xAI pass-back) rest on these live-fetched quotes, absent from research.json claims — the psv gate (8-claim load-bearing subset; round-1 NO-GO on two narrowed claims — claims[0]'s family-scoped preservation clause and claims[14]'s cognitive-load clause, both repaired and re-verified at re-gate 1; record: docs/thinking-modes-research.gate-record.json) did not adjudicate those; the Anthropic signature/mechanism/billing content it did adjudicate. xAI prior-turn residency: the page documents it — pass-back in the next request's input keeps reasoning across turns, and server-side storage for rehydration is governed by `store` / `previous_response_id` (round-5 different-family live fetch). This item's earlier "silent on it" sentence (round 5, written from an incomplete fetch) was refuted and corrected the same round. Live-quote carriers for the round-4/5 corrections: round4-hetero.json and round5-hetero.json (findings evidence), plus evidence/tm-attr-openai-integrity-xai-half.json (xAI half) and evidence/src-anthropic-ext-deprecation.json (the §3 budget_tokens currency note), all in the csr run dir (workspace/cross-source-review/runs/20261005-165140-thinking-modes-research/ — gitignored workspace-local; "archived" means workspace-local until the full-M psv record lands the re-quotes in a tracked artifact); no raw page snapshots are archived — the full-M psv re-quote action stands, extended to the twelve sources not live-verified during csr (live-verified across csr rounds 4-6, all verbatim: Anthropic ×2, OpenAI, Gemini, xAI, Snell, persona-collapse; not live-verified: DeepSeek ×2, Huang, Tyen, Liu, LangGraph, Agents-SDK handoffs, structured-outputs, ReAct, ToT, CoALA, DSPy).

## 9. Sources

| id | ref | provenance | fetched | grounds |
| --- | --- | --- | --- | --- |
| src-anthropic-thinking | https://platform.claude.com/docs/en/build-with-claude/thinking | official-spec | yes | §2 mechanism, §3 thinking.type + interleaved thinking |
| src-anthropic-ext | https://platform.claude.com/docs/en/build-with-claude/extended-thinking | official-spec | yes | §2 signatures/billing, §3 budget rules, interleaved thinking |
| src-openai-reasoning | https://developers.openai.com/api/docs/guides/reasoning | official-spec | yes | §2 reasoning tokens + encrypted_content/residency, §3 effort/mode/context |
| src-gemini-thinking | https://ai.google.dev/gemini-api/docs/thinking | official-spec | yes | §2 thought tokens, §3 thinking_level |
| src-xai-reasoning | https://docs.x.ai/docs/guides/reasoning | official-spec | yes | §3 xAI effort + multi-agent repurposing; §2 pass-back/residency (§8 item 13) |
| src-deepseek-html | https://arxiv.org/html/2501.12948v1 | peer-reviewed | yes | §2 RL training detail |
| src-deepseek-abs | https://arxiv.org/abs/2501.12948 | peer-reviewed | yes | §2 abstract, Nature venue |
| src-snell | https://arxiv.org/abs/2408.03314 | unknown | yes | §2 test-time compute |
| src-huang | https://arxiv.org/abs/2310.01798 | peer-reviewed | yes | §4 self-correction |
| src-tyen | https://arxiv.org/abs/2311.08516 | peer-reviewed | yes | §4 mistake-finding, §7.3 analogy |
| src-liu | https://arxiv.org/abs/2307.03172 | peer-reviewed | yes | §4 mid-context decay |
| src-persona-collapse | https://arxiv.org/abs/2511.15573 | unknown | yes | §4 role collapse |
| src-langgraph | https://docs.langchain.com/oss/python/langgraph/overview | vendor-doc | yes | §5 state-machine orchestration, §7.2 element 4 |
| src-agents-handoffs | https://openai.github.io/openai-agents-python/handoffs/ | vendor-doc | yes | §5 handoffs |
| src-structured-outputs | https://developers.openai.com/api/docs/guides/structured-outputs | official-spec | yes | §5 schema enforcement |
| src-react | https://arxiv.org/abs/2210.03629 | unknown | yes | §5 ReAct |
| src-tot | https://arxiv.org/abs/2305.10601 | unknown | yes | §5 ToT, indirect CoT |
| src-coala | https://arxiv.org/abs/2309.02427 | unknown | yes | §6 CoALA |
| src-dspy | https://arxiv.org/abs/2310.03714 | unknown | yes | §6 DSPy |

All accesses 2026-10-05 (doc-side statement; the plan-model carries no access-date field). The cost ledger is carried in the plan-model (`docs/thinking-modes-research.model.json`); this section is the doc-side index.
