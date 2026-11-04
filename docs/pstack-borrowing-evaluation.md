# pstack borrowing evaluation — four registered candidates for SolidForge

> Source: github.com/painhardcore/pstack @ master `04830a98367e41c79d1565e0c4903cc6ddedce1b` (fetched: README + repo metadata 2026-09-22 via web/gh api; pin-completeness + metadata gh api fetches 2026-09-23; the load-bearing set fetched verbatim at the pinned SHA and preserved as the authority snapshot /tmp/pstack-pin/ — 26 pstack files + 1 session evidence capture (EXPERIMENT-RERUN.txt) + a fetch MANIFEST + REPO-META.txt (the 2026-09-23 full-M oracle capture): the full scripts/ set, the verification-skill pair, poteto-mode, arena, interrogate, how, swarm, unslop, show-me-your-work, three principle leaves, four playbooks, README, Makefile. A few further top-level docs — AGENTS.md, UPSTREAM_SYNC.md, CHANGELOG.md, docs/guide/ — were fetched in-session and inform the framing but are not load-bearing). pstack is a portable adaptation of cursor/plugins' pstack for Codex / Claude Code / OpenCode — 41 skills, 19 playbooks, host adapters, release gate, upstream-sync machinery. Single maintainer (contributors endpoint: owner-only account with all commits, verified 2026-09-23; the push-access collaborators sense is unobservable to outside queries — 403), MIT, created 2026-08-24, 1 star at evaluation (2 by 2026-09-23): pattern-reference tier, never a dependency.
> Status: csr-CONVERGED 2026-09-22/23 (substantive_converged=true, 4 rounds, clean r3+r4; two different-family blockers caught and fixed in r1/r2 — the 24-file experiment denominator, and an ADR-policy contradiction; record at `docs/pstack-borrowing-evaluation.convergence-record.json`; psv gate GO preceded csr — `docs/pstack-borrowing-evaluation.gate-record.json`). Whether to ADOPT any candidate is outcome-axis — human.
> Provenance: all pstack attributions rest on this session's direct fetches (gh api + raw.githubusercontent.com, pinned to the SHA above), not re-verified by a web seat — the E1/E5 tier. The upstream cursor/plugins pstack was NOT read (the adaptation strips Cursor-only parts; relevance here lower — see §5).

## 1. What was evaluated (decomposition)

- Infrastructure: `Makefile` check target; `scripts/validate.sh` + `validate-content.py` (banned-token scan, helper-reference existence, broken links, agent frontmatter field whitelist, upstream-policy closed-world check) + `validate-packaging.py` (manifest/version/changelog/pin consistency); `scripts/adapt_skills.py` (host adapter, idempotent rewrite); `scripts/sync-upstream.sh` (pinned-commit fetch → policy-TSV classification sync/adapt/skip → staged import → content-gate on the stage → live replacement → full release gate via `make check` after replacement — default; skippable via `PSTACK_SKIP_FULL_CHECK=1`); `.opencode/` mirror enforced by `diff -rq`.
- Verification pair: `skills/create-verification-skill/` (generate a project-local `verify-<app>` skill + feature map; prove-before-handover) + `skills/maintain-verification-skill/` (source wave + live pass maintenance loop).
- Orchestration: `poteto-mode` (entry router + principles index + 19 playbooks), `arena` (N-way generate → cross-judge → pick → graft), `interrogate` (multi-model adversarial review), `how`, `swarm`, `unslop`.
- Principles: 21 `principle-*` leaf skills loaded on demand (read: encode-lessons-in-structure, prove-it-works, guard-the-context-window).
- Playbooks: `eval.md` (blinding discipline), `pause-safely.md`, `session-pickup.md` read in full; `authoring-a-skill.md` skimmed.
- Decision trail: `show-me-your-work` (append-only TSV log + transcript audit).

## 2. Verdict

Four candidates pass the problem-existence test and are registered in `docs/external-reference-candidates.md` (C12–C15); everything else evaluated is dispositioned in §4 — six non-adopt rejections plus one reviewed-no-residual line (mirrored into the backlog's non-adopt list — do not re-derive).

| Item | Verdict | Value form | Backlog row |
| --- | --- | --- | --- |
| Prospective-eval blinding checklist | register | registration | C12 |
| Project-local verify-\<app\> generation + maintenance loop | register as consumer-conditional | option | C13 |
| Long-run session pause/resume discipline | register | registration | C14 |
| Staged rule-1 battery in publish-public.sh | register + apply at next publish touch | gap-fill | C15 |

## 3. Per-item value research

### 3.1 C12 — prospective-eval blinding checklist

What pstack prescribes (`skills/poteto-mode/playbooks/eval.md`, read in full; bullets are close paraphrase — quoted spans are verbatim):

- Banned vocabulary in ANY directory, file, or prompt the candidate sees: `eval`, `test`, `judge`, `experiment`, `rubric`, `score`, `compare`, `benchmark`, `candidate`, `arena`.
- The candidate prompt looks like an organic user request — goal stated, no meta.
- No chain-eliciting cues: never ask the candidate to list which skills/principles/files it applied; grade chain-following from code shape, not self-report (the source's step 6 broadens the verification surface to files, commands, and artifacts the candidate produced).
- Sanitized directory and slug names — project-shaped, not `candidate-1` / `agent-a`; the candidate is not told other candidates exist.
- The judge may know it is judging but sees outputs by sanitized label only, never by model name.
- Variant comparison: one judge scores both sets in a single pass on one scale; two judge runs with different prompts do not compare (calibration drifts).

What exists here already (the increment must be defined against this):

- skill-creator ships a judge-side blind comparator (`agents/comparator.md`: outputs labeled A/B, judge does not know which skill produced which, single pass) — pstack's judge-label and single-pass rules for the A/B-output case are COVERED.
- skill-creator's eval flow also ships a grader (`agents/grader.md`, spawned at SKILL.md:225 within "Running and evaluating test cases", :163–266) that grades assertions against run outputs and verifies process claims from the transcript — post-hoc transcript-grounded grading, complementary to (not covering) pstack's candidate-side rules: it elicits no self-report from the candidate and is not the organic-prompt / workspace-sanitization surface either.
- skill-creator's default eval storage is `evals/evals.json` at the skill root — and the leak is wider than the store: the per-run task block hands the candidate its output path verbatim (`<workspace>/iteration-<N>/eval-<ID>/with_skill/outputs/`, SKILL.md:180) and `eval_metadata.json` is written per `eval-<ID>/` directory — one per test case, NOT inside the `with_skill/outputs/` run dir (SKILL.md:167, :188) — so the candidate-visible PROMPT carries the banned token, and remediation means sanitizing per-run directory names and prompt text, not just moving one storage file.
- The retrospective half (`docs/retrospective-eval-design.md`) adjudicates records — no live candidate, no observer effect, no blinding need.
- The prospective half is the paper's named principal empirical next step: the §8.3 two-axis defense evaluation (`docs/papers/spec-gaming-orthogonal-axis.md:152` — scoring whether a heterogeneously decoupled oracle catches gaming a same-source judge misses). Blinding is load-bearing on BOTH sides there — THIS evaluation's inference over §8.3, not a paper prescription (the §8.3 text prescribes no blinding; the observer-effect rationale is pstack eval.md's own: "An agent that knows it's being evaluated behaves differently, so candidates must run blind"): the agent under test must not know an oracle watches for gaming (behavior changes), and the judging side must not know arm identity.

Net increment (C12's actual content): the candidate-side half — banned vocabulary in executor-visible surfaces, workspace/dir sanitization, the self-report ban — plus judge-model-name blindness. NOT judge-side A/B blinding or transcript-grounded grading (both exist — `comparator.md`, `grader.md`).

Peer corroboration (the discipline class is not pstack-invented): the paper's related work records LoopX's benchmark subsystem already deploying anti-gaming controls — surrogate-run labelling, reward-leak prevention, matched treatment/baseline arms on the same case/source/model/effort/timeout/no-feedback budget (`spec-gaming-orthogonal-axis.md` industrial-peers paragraph).

Cost: checklist text folded into whichever doc authors the next prospective eval (the §8.3 method section, or a skill-creator run under workspace rule 11). Near-zero. Limit stated: sanitization is per-eval effort, and the ecological-validity tradeoff is handled by pstack's own organic-prompt rule.

### 3.2 C13 — project-local verify-\<app\> generation + maintenance loop

What pstack prescribes (both SKILL.md files read verbatim):

- `create-verification-skill`: interview the repo, not the user (Surface / Run / Drive / Observe / Isolate); generate `<skill-root>/verify-<app>/SKILL.md` with six grounded sections — Launch, Doctor, Drive, Evidence, Cleanup, Helpers; seed a feature map (`features/README.md` + one file per feature, four H2s: Sub-features / How to get to it (user POV) / Driving it with \<harness\> / Gotchas); prove the generated skill end-to-end before handover — cleanup must not eat the evidence; "A generated skill that was never executed is a draft, not a deliverable."
- `maintain-verification-skill`: outcomes clean/changed/blocked; edit scope limited to the verification skill's own directory; index hygiene → source wave (one read-only subagent per feature when subagents are available and permitted; inline inspection otherwise) → reconcile → live pass under three invariants (doctor before drive; evidence survives cleanup; nothing a drive started outlives it) → triage (doc drift vs harness gap vs product gap) → ship or stop.

What exists here (scope correction vs this session's own chat framing — the "real gap" narrows on research):

- In-task behavioral proof ALREADY EXISTS in pd: TDD is the default, tests written at the AC seam (the public boundary the caller uses) — `skills/parallel-development/SKILL.md:11-18`; the convergence test gate `arch_contract_tests.py` is the authoritative pass/fail check and the AC→test-name gate Blocks a deleted mapped test — `:26`. pstack's "drive the real app" is, inside a pd task, the target project's own test suite.
- This repo's own standing verification asset is the rule-1 battery — functionally this workspace's `verify-<repo>` equivalent.
- Host-native ad-hoc driving exists (the on-disk `webapp-testing` skill at the anthropic-agent-skills marketplace; a `run` skill is listed on the session's skill surface but is not disk-verifiable there — anchor it to its exact source before relying on it).
- Adjacent-but-distinct, checked and excluded from this row: backlog C5 (evidence layout for A/B measurement claims); `docs/coding-pass-verification-protocol.md` (adjudicating labeled outputs — evaluation-side, never app-driving).

Net residual (C13's actual content): (a) a DURABLE project-local verification skill + feature map as a standing asset, (b) the periodic anti-rot maintenance loop. Both are standing-asset concerns outside pd's per-task scope. Problem-existence: this workspace holds no app to drive (repo = skills + docs + agents/commands; infra is per-skill under skills/<skill>/infra/); consumer projects might. Value form: option — trigger is a consumer project (or a public-repo consumer) asking for a durable behavioral-DoD artifact.

### 3.3 C14 — long-run session pause/resume discipline

What exists here (machine side, verified):

- `loop_state.py` — state machine + circuit breakers + append-only event log + run-record rollup; lives at `<project>/.claude/parallel-dev/loop-state.json` (gitignored, derived state).
- Plan-queue Phase −1 seeds item status from existing progress markers and surfaces the resume point at the checkpoint (`skills/parallel-development/SKILL.md:61-62`).

What is absent (human-session side) and the recorded incident:

- No codified pause/pickup discipline for multi-session long runs (the csr 13–17-round class). One real failure instance on record (ocr-eval-loop-in-flight memory: RESUME.md's Next actions went stale; the standing discipline is do-not-follow-blindly) — that incident supplies the missing half's motivation: a resume note is a claim about state, not state.
- pstack's complement, paraphrased from the fetched text (the compaction-trigger condition and named hedges preserved; pause-safely is EXPLICIT-ONLY — 'pause safely' / going offline / agent restart / imminent compaction, and on 'keep going' it continues; the source's further hedges — start nothing new, a one-line broken-tree note in the commit body, the show-me-your-work trail-pointer — are in the fetched playbook): PAUSE at a safe boundary (finish or back out the atomic step; never stop mid-edit broken); one `wip:` commit; resume note OFF-context — for the compaction trigger, to a file like `/tmp/<slug>-resume.md` (the in-context plan won't survive summarization); cancel nested subagents; no irreversible action just to pause. PICKUP reconstructs operational state from `git log` / `git diff`; treats the prior trail as authoritative input but its self-reports as unverified (routes to prove-it-works); diffs done-vs-pending instead of re-deriving; never re-runs completed repros.

The two halves compose with a disclosed seam: the memory's lesson is "the note goes stale — don't obey it"; pstack's pickup text supplies the verification duty — "Verify the inherited claims against the original goal on the real artifact (the principle-prove-it-works skill). A passing prior self-report is not the proof" — while treating the trail as authoritative input. The further framing "calibrate a stale note against repo state instead of obeying or discarding it" is THIS evaluation's synthesis over the recorded incident, NOT pstack's text (psv gate verdict G35: narrowed — session-pickup.md contains no calibrate/stale/resume-note wording). Landing: a short section at the next natural touch of the csr/bc long-run docs (or USER_GUIDE ops section) — NOT a standalone skill (pd's plan-queue already owns machine-side resume). Cost near-zero. Value form: registration — trigger is the next multi-session convergence run or eval campaign.

### 3.4 C15 — staged rule-1 battery in publish-public.sh

The load-bearing evidence is an experiment, run 2026-09-22 (this session):

- Method: `git archive HEAD` (private HEAD `7af8e06`) → temp export tree → run EVERY test file with a `__main__` entry in `skills/parallel-development/infra/test/` in that tree — the criterion-derived list (24 files; superset of the CLAUDE.md rule-1 list). Correction provenance: the first run used a 20-file hand-list whose 4-file omission (`arch_deps_parsers` / `arch_tests_parsers` / `arm_neutral_config` / `scope_check`) was caught as the round-1 different-family blocker pstack-1; the corrected denominator is the grep-derived 24.
- Result: 24/24 exit 0 on the export tree. The full 24-file battery times at ~22 s wall; the CLAUDE.md-listed 14-file subset at ~20 s (ruff present, so `lint_self.py` ran its full pass; absent tools skip gracefully per the rule-1 design — re-verified here only for the tools present).
- Hermeticity: the demonstration is behavioral — the battery runs green inside a tracked-files-only export (`git archive` by construction) while the working tree's untracked profiles (`qwen-incoai-splash.json` ×2) are absent from that tree; the static negative ("no test file references them at all") is inferred from the green run, which cannot distinguish absence from a skip-guarded reference. That inferred property is what the staged gate would re-verify at every publish.

What it catches: tracked/untracked divergence reaching the public snapshot. Live instance of the hazard class in the working tree today (present tense disambiguated, round-3): an untracked profile (`qwen-incoai-splash.json` ×2) whose only wiring is the untracked `.env.solidforge`'s token var — no profile name currently selects it (the selectors read deepseek, a tracked profile); the class-level hazard survives the disambiguation — a future committed test binding an untracked file would ship a red battery to public consumers, and the staged run catches it at publish time, before push.

Why gap-fill rather than option: `workspace/publish-public.sh` (gitignored, operator-side — not repo content) currently publishes on the theory "private battery green ⇒ export green", never on measurement; the experiment shows the gate is safe to add today (verified green), so the residual is one edit block, not an investigation. Insertion point: between the gitleaks scan (step 2) and the rsync (step 3). The backlog row is the record; applying it is an operator action on a gitignored script (no repo content changes), and the backlog's own ADR-before-adoption policy binds that apply moment — this evaluation plus the row are the decision record; a formal ADR is the maintainer's call at the touchpoint. (Correction provenance: an earlier "no ADR surface" phrasing here contradicted the backlog's stated adoption policy — round-2 different-family blocker pstack-r2-adr-surface.)

## 4. Non-adopt (evaluated and rejected — do not re-derive)

- pstack's release-gate suite (`validate-content.py` / `validate-packaging.py` / `validate.sh` incl. its two behavioural suites `test-adapt-skills.sh` + `test-sync-upstream.sh` — adapter-idempotency, refusal, and sync-classification enforcement; pstack's closest analogue to the rule-1 self-gate posture): fail-on-any with no severity tiers, no registry/checker split, no per-finding coverage record (only CLI-absence skip messages in `validate.sh`) — weaker than the rule-1 battery + `disconnect_check.py` loading chain already here on those dimensions (round-3 correction: the earlier "strictly weaker" omitted the behavioural suites).
- pstack's upstream-sync flow (`UPSTREAM_COMMIT` pin + policy TSV + staged import): solves pull-in-and-adapt from an upstream; this workspace's topology is a one-way public projection, never synced (`workspace/publish-public.sh` header).
- `show-me-your-work`'s TSV decision log: ADR (workspace rule 6) + run-record already carry decision capture at this workspace's weight; the format choice is cosmetic. Its audit half — "audit the log against the transcript" + cross-model review of the trail — is likewise covered here by csr's own capture (per-finding dispositions + evidence-gated Blocker quotes + different-family legs are a stronger, machine-checkable analogue of self-audited log truthfulness); rejected on that basis (round-3 disposition).
- `principle-*` implicit leaf routing: Phase-A explicit invocation + the rule-8 loading chain (disconnect_check-enforced) are the stricter fit for this workspace's distribution model.
- `arena` / `interrogate` multi-model review stack: csr's same-family + different-family legs + evidence gate + convergence records are deeper for review; `arena`'s generate→pick→graft is a generation-side pattern with no current consumer here (re-derive if a generation-diversity need appears).
- The upstream-policy closed-world check imported as a Blocker: its loading-chain half already exists (`platforms.json` + `disconnect_check.py`); its doc-enumeration half is deliberately advisory by workspace rule 5 (facade correctness is a semantic judgment, human/outer-ring) — a Blocker there would violate rule 4.
- Reviewed with no residual disposition needed: `authoring-a-skill.md` (skimmed), `how`, `swarm`, `unslop`, and poteto-mode's router/playbook-index role (read at pattern level), and the three principle leaves (read in full: `encode-lessons-in-structure` ≈ this workspace's rule-1/rule-4 posture — recurring fixes become deterministic checks; `prove-it-works` ≈ the evidence discipline csr/psv already enforce harder; `guard-the-context-window` ≈ the context-governance ADR discipline) — produced neither a passing candidate nor a conflict worth a rejection entry; their material is either already covered by registered rows (the eval-playbook lineage in C12) or by existing workspace rules. Recorded so §2's exhaustiveness claim closes without silent omissions (round-1 different-family finding pstack-2; leaves added round-4, different-family finding principle-leaves-undispositioned).

## 5. Coverage notes (not verified — honest disclosure)

- The upstream cursor/plugins pstack was not read; claims about what the original contains rest on the adaptation's own README statements only.
- skill-creator's `analyzer.md` (the comparator's pair) was not read; the C12 increment claim is scoped to `comparator.md` + `grader.md` + the SKILL.md eval-storage layout (`:145`) + the eval flow ("Running and evaluating test cases", :163–266, incl. the `:225` grader spawn and `:234` analyst pointer) + the blind-comparison section (`:325–327`, `:434`).
- The pin↔SHA correspondence of /tmp/pstack-pin is recorded in-snapshot by a fetch MANIFEST (per-file sha256 + fetch URL pattern + pinned SHA + date); re-verification = re-fetch at the pinned URL and compare hashes. The non-pin repo metadata (stars, created date, maintainer count) remains session-fetch-only.
- skill-creator line cites (:145, :163–266, :225, :234, :325–327, :434) are against on-disk marketplace checkouts, not a pinned snapshot (mutable on plugin update) — unlike the sha256-manifested /tmp/pstack-pin set; the gate record carries the same caveat.
- pstack's effectiveness is untested — no third-party adoption signal (single-author repo — contributors verified owner-only 2026-09-23, collaborators sense 403-unobservable; 1 star at evaluation — 2 by 2026-09-23 — repo age ~1 month at evaluation). All borrowing is at the checklist/pattern level; nothing here makes pstack a dependency.
- The export-tree experiment ran on this machine with ruff on PATH; graceful-skip for absent tools is the rule-1 design claim, re-verified only for the tools present here.
- csr status (updated post-convergence): this doc converged 2026-09-23 — record beside it; the C12–C15 rows cite that status. If any row approaches adoption, the backlog's own policy applies — ADR before implementation.
