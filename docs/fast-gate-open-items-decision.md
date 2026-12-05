# Fast-gate open items — decision doc for the three recorded rulings

Status: RULED 2026-12-04 — all three recommendations ADOPTED ((c) breaker-feed
exemption / doc-only tracking policy / no env guard now). Implementation
follows in per-topic worktrees; this doc is the rulings' authority record
(process-converged: csr run 20261203-openitems-fastgate, 7 rounds, run-end
converged, 8/8 core claims; cursor seat checkpoint n=6 triaged and folded).
Research basis: three sources, all fetched or verified 2026-12-03.
CC hook surface: doc-quoted from the official hooks reference + guide + settings
reference (page slugs on file in this run's research record: hooks.md,
hooks-guide.md, settings.md, settings-reference.md, plugins/components.md,
plugins/loading.md; fetched verbatim quotes). Repo facts: surveyed in-tree this
session. Incident facts: ADR #76 + the 2026-12-03 csr record. ADR #76 (renumbered at
landing from the provisional #75 — main's #75 is held by
substrate-determinism; collision rule per its landing-metadata Ordinal note)
is part of this landing. Evidence chain: the web-verification verdicts and
the operator-report excerpts this doc cites are VENDORED at
`docs/fast-gate-open-items.evidence/` (committed with this doc; originals in the
csr run dir under the gitignored workspace/).

## Item 1 — F401 transient policy (the ADR #76 residual)

### Facts

- PostToolUse fires per edit; a multi-edit sequence lands `import` before its use,
  so ruff reports F401 on an intermediate state that HEAD will not contain. The
  finding self-heals: once the sequence completes, the transient disappears.
- The harm channel is NOT the block itself; it is the BREAKER FEED — distorted
  fingerprints accumulate toward spurious escalation (the incident's loop-state
  carries a live F401 transient fingerprint). The mechanical dichotomy, with no
  behavioral premise, is scoped to SAME-FILE sequences: a finding that heals
  when the sequence completes was a transient (breaker-feed noise); one that
  survives the completed sequence is genuine. Cross-file sequences (the use
  lands in a different file) leave the import-bearing file un-re-linted at
  completion — its block already fired at the import's own edit, and
  re-detection waits for that file's next edit or the project's own
  whole-tree gates.
- CC surface (doc-quoted, hooks reference): PostToolUse supports
  `hookSpecificOutput.additionalContext` on exit 0 (non-blocking advisory, 10k-char
  cap, reaches the model as a system reminder next to the tool result; REPLAYED
  on `--continue`/`--resume` rather than re-run — stale advisories persist across
  resumes). Exit 2 on PostToolUse shows stderr to Claude, non-blocking. Exit-0
  stderr reaches nobody (debug log only).
- ADR #76 Rejected (d) rejected "demoting the fast-gate lint half to advisory
  wholesale": it abandons the ANCHORED teeth (real-bug blocks on unanchored
  files, project-intent mirrors on config'd files). The same ADR's Residual (1)
  SIMULTANEOUSLY left the context-channel variant OPEN pending feasibility
  ("Open policy item for the maintainer: keep as-is, or move lint to a
  non-blocking PostToolUse context channel (feasibility on the pinned CC hook
  surface unverified — V3)") — ruled on below, with C2 supplying that
  feasibility.

### Options

| Option | Teeth | Breaker distortion | Cost |
| --- | --- | --- | --- |
| (a) status quo (block + feed) | full | F401 transients feed the breaker | none |
| (b) lint → additionalContext advisory | LOST (contradicts ADR #76 Rejected (d)) | none (no gate-fail call) | medium rework + resume-replay staleness |
| (c) keep block; EXEMPT F401/F811/F841/F842 from the breaker feed only | full | reduced — exempted-quartet transient noise gone; genuine same-code accumulation + disclosed residuals remain (see rationale) | ~5 lines, deterministic (extraction contract below) |
| (d) HEAD-diff verification per edit | full | none | rejected in ADR #76 (per-edit cost) |

### Recommendation (ADOPTED 2026-12-04): (c)

Rationale: the transient class is enumerable at the RULE-CODE level by rule
SEMANTICS: within the select (E4/E7/E9/F), the F family's UNUSED-BINDING rules
are exactly F401 (unused import), F811 (redefinition while the earlier binding
is unused — the add-then-remove move/rename transient), F841 (unused local),
and F842 (unused annotation — an annotation-only binding, the canonical
mid-state form) — each flags a symbol that is merely not-yet-used or
not-yet-removed in a mid-sequence state, and each self-heals when the sequence
completes. Three of the four semantics were PRIMARY-VERIFIED this run (ruff
official rule pages + implementation sources; verdicts in this run's
evidence/); F401 instead carries LIVE incident evidence (ADR #76's loop-state
fingerprint). The
completeness boundary is FETCHED-GROUNDED: the full F-family listing (43
codes, ruff official rules index, fetched 2026-12-03 — verdict in this run's
evidence/) confirms the quartet is exhaustive; the adjacent members stay
OUTSIDE by class — F821/F822/F823 are the DEFINED-NAME class (lookup of a
name that does not exist / is not exported / referenced before assignment),
F402 is SHADOWING (import-shadowed-by-loop-var: does not heal on sequence
completion), F403–F406 are star-import rules, and E4/E7/E9 are pycodestyle
style/ops classes with no unused-binding semantics (one in-select survivor
with a plausible transient shape is E731 — lambda assignment, the OTHER
surviving code on the incident tree per ADR #76 V1 — accepted residual like
E402, REASONED not fetched). The sweep is release-dependent (ruff can add F
codes), so the implementing topic's gate re-runs the sweep + the 4-sequence
probe on any ruff version bump. The exemption is a
deterministic predicate on the finding's rule code — F401/F811/F841/F842
exempted from the BREAKER FEED ONLY — codable, rule-4-compliant. Residual
transient modes are DISCLOSED, not exempted: a reverse-order sequence (the use
lands in one edit, the definition arrives later) yields a self-healing F821
(exempting it would blunt a real-bug tooth for a rarer transient), and E402
(module-import-not-at-top, in the select's E4 group — VERIFIED semantics: a
purely positional condition, so an import appended below module code
mid-sequence fires and a later hoist heals) is ACCEPTED RESIDUAL: placement
semantics (often intentional), and the incident's fingerprint log shows no
live E402 transient — revisit if one materializes. The block survives
unchanged — every exempted-class finding still BLOCKS its edit (teeth intact
by the dichotomy, no behavioral premise). Cost, disclosed: the rule-code
predicate is applied at FINDING TIME and cannot observe the dichotomy's
survival test, so the breaker feed loses the GENUINE half of the exempted
classes too — a truly-dead import's accumulating fingerprint no longer trips
the breaker. (The incident demonstrated the accumulate-to-escalate MECHANISM
with its live F401 TRANSIENT fingerprint — under option (c) that specific
fingerprint would be exempted from the feed, which is this recommendation's
point; the genuine-class feed loss is the residual cost, not the incident's
case.) Accepted, because a
completion-gate is mechanism-unavailable at per-edit granularity (whether
the sequence will complete is unknowable when the finding fires — gating on
it would be a guess, violating workspace rule 4), and the genuine case keeps
its block: each edit re-triggers it, so the loop cannot silently proceed on
a dead import, and the outer-ring review + the project's own lint still
observe it at convergence. Second residual, same class: if the sequence's
remaining edits never touch the import-bearing file again, its block never
re-fires and — under the exemption — no breaker signal accumulates either;
the import persists until that file's next edit or a whole-tree gate (the
cross-file scoping in the Facts dichotomy, stated here as the accepted
worst case). A
genuinely dead import (one that survives the completed same-file sequence) is
caught by the SAME per-edit block on the completing edit — the exemption
removes nothing from detection, only from breaker-feed accounting (no
arch-gate reliance: import-linter contracts check layers/forbidden imports,
not dead imports; the cross-file survivor case is scoped in the Facts
dichotomy above).

- Alternatives: (b) rejected ON MERITS — ADR #76's Residual (1) explicitly
  left this move open pending feasibility ("feasibility on the pinned CC hook
  surface unverified — V3"); C2 now supplies the feasibility and the option
  fails it: additionalContext is non-blocking, so the config-less verdict
  loses its teeth (the move ADR #76 Rejected (d) rejects), and the advisory is
  REPLAYED on --continue/--resume rather than re-run, so stale advisories
  persist across resumes — the transient-prone channel would re-inject
  resolved transients. (d) HEAD-diff verification per edit — rejected in
  ADR #76 (per-edit cost), unchanged.
- Cost: a rule-code check in fast_gate.py's gate-fail call path + one smoke
  probe. Extraction contract, named (the seat checkpoint flagged it): today's
  fingerprint is built from `first_meaningful_line(output)` ONLY — a
  multi-finding ruff edit records whichever violation surfaces first; the
  exemption must parse ALL concise-format codes in the output and skip the
  gate-fail feed only when EVERY finding is exempted-class (any non-exempt
  finding feeds as today); the block decision is untouched either way.
- Rollback: revert one predicate.

## Item 2 — plan-driven trio governance

### Facts (survey)

- The trio: plan (upstream artifact) + `queue.md` (the FROZEN authority —
  read-only guarded by blueprint_guard, revision-channel-only) + `run-record`.
- solidforge's own convention: `docs/plan-queues/<name>.queue.md` (tracked — the
  repo's own queues live there). In consumer projects the queue path is
  caller-supplied (`plan_queue.py init --queue-ref <path>`); the incident project
  parked its trio under `.system_design/steps/` — its own convention — UNTRACKED.
- arm's `GITIGNORE_ENTRIES` covers the loop RUNTIME state (`loop-state.json`,
  `runs/`) plus the secrets/provider-config family (`.env`, `.env.solidforge`,
  `!.env.example`, `!.env.solidforge.example`, `.llm-provider.*.json`) —
  correctly: plan/queue are authority artifacts, not runtime state, and were
  never ignore-provisioned.
- `fork-pr-check.sh` — the operator report's named surface — DOES NOT EXIST in
  this repo (the report's third phantom claim; verified by tree search; the
  report's relevant excerpts are vendored verbatim at
  `docs/fast-gate-open-items.evidence/original-report-excerpt.md` —
  chat-pasted operator session output, non-authoritative, provenance noted
  in the file).

### The real gap (sharper than the report's framing)

The report (vendored excerpt 2) flagged a missing tracking-OR-ignoring policy
("solidforge 未内建其追踪或忽略策略") and itself reported the untracked state
("本仓库现状为未跟踪") — it did not miss the gap. This doc's elevation within
that flag: a consumer project's FROZEN AUTHORITY (queue.md) sat OUTSIDE version
control — the revision channel's audit trail and the blueprint_guard's frozen
baseline had no VCS anchor. Untracked authority is an authority-chain hazard,
not a tidiness issue.

### Recommendation (ADOPTED 2026-12-04): document the tracking policy; change no code

1. plan + queue = TRACKED, wherever the consumer parks them (they are the frozen
   authority chain). Guard-coverage note, stated precisely: blueprint_guard's
   anchors are CONVENTION-SHAPED — intent-blueprints/*.blueprint.md,
   plan-queues/*.queue.md, DESIGN.md, openapi specs — so a queue parked outside
   a plan-queues/ directory (the incident's .system_design/steps/) gets VCS
   tracking under this policy but NOT the guard's frozen-anchor deny; the plan
   document itself is guard-covered only when it is an intent blueprint.
   Parking under the documented convention is what buys the guard — the policy
   paragraph should say so.
2. run-record: the pd loop's NATIVE run-record lands in the gitignored
   `runs/` (convergent-loop.md: `loop_state.py run-record` →
   `.claude/parallel-dev/runs/<task>-<stamp>.json`) — machine-generated
   transient state, ignored BY DESIGN; arm's gitignore behavior needs NO
   change and no un-ignore step is proposed. The durable audit trail is a
   SEPARATE, EXPLICIT act (the csr pattern: a committed copy step lands the
   converged record in docs/); a consumer who wants the convergence audit
   trail in VCS runs that copy — the policy documents this layering
   (native telemetry ignored / durable copy tracked) rather than claiming
   the run-record is tracked by default.
3. Land the policy as a paragraph in `references/plan-driven-mode.md`, under
   the existing `## Queue format` section (the queue file's own governance —
   where it lives and that it is tracked is queue format) + one policy line
   in `plan_queue.py init`'s output — the ACTUAL plan-driven init surface
   (seat checkpoint correction: arm.py has no plan-driven hook, and init
   currently prints a JSON summary only). arm's gitignore behavior needs NO
   change.

- Alternatives: provisioning ignores for the trio (rejected — it would push
  authorities out of VCS, the exact hazard observed); a new denylist surface
  (moot — fork-pr-check.sh does not exist).
- Cost: one doc paragraph + one `plan_queue.py init` output line.
- Rollback: revert the paragraph.

## Item 3 — hooks.json granularity (single-hook disable)

### Facts (doc-quoted, official settings/hooks references)

- Per-hook disable does NOT exist: "There is no way to disable an individual hook
  while keeping it in the configuration." [Paraphrase, not doc-verbatim:]
  Plugin hooks merge additively; project settings cannot neutralize one.
- Existing coarse levers [transcript-sourced, not fetched-quote]:
  `disableAllHooks: true` (kills ALL hooks + statusline +
  `@` command), `enabledPlugins: {"<name>@<marketplace>": false}` (kills the
  plugin's hooks + skills + commands + agents), managed-scope switches.
- The only in-repo lever is plugin-AUTHOR-built conditional execution
  [the hooks.json `if` field is record-sourced and is a CC-schema capability
  NOT exercised by this plugin's shipped hooks.json today; the
  env-inheritance and
  project-env-block clauses are REASONED INFERENCE — the guide transcript is
  distilled in the record, not vendored]: an env-var guard inside
  the hook command, or an `if` field authored inside the plugin's own
  hooks.json.

### Recommendation (ADOPTED 2026-12-04): build NO env guard now; document the real levers

Rationale: the anchored semantics (ADR #76) removed the dominant disable
motive of the INCIDENT class — phantom rule-set mismatch on config-less
projects. Remaining motives are the ones Items 1/(c) adjudicate (transient
breaker-feed noise, format reformat cost) plus per-edit blocking itself; the
guard shape fails BOTH of ADR #76 Rejected (a)'s classes — the stronger one
first: a PROJECT-committed setter (the inferred "a project env block
could set a flag") puts repo-committed content in control of gate behavior — the
committed-vector class Rejected (a) rejects for manifests ("a hostile repo
pre-committing the manifest re-opens the 2026-09-03
execute-repo-committed-binaries class", needing an untracked-guard). A
USER-side setter (shell/profile env) is the user-maintained-environment class
ruled out for pins (2026-12-03, zero-burden). A lever nobody currently needs
is surface area, not capability (YAGNI). If a genuine per-project opt-out
demand materializes, the env guard is a ~5-line addition with a clean rollout
path — and it would need the committed-vector untracked-guard designed first.

- Alternatives: `disableAllHooks` / `enabledPlugins` remain the documented coarse
  levers — worth one line each in `references/install.md`'s enable/disable
  section so operators know what actually exists, GATED on fetch-quoting the
  settings-reference passages into the tracked research record first (the
  current lever semantics are transcript-sourced only).
- Cost: one doc paragraph; zero code.
- Rollback: revert the paragraph.

## Coverage disclosures

- Item 1's transient mechanics: F811, F841, F842, and E402 rule semantics are
  PRIMARY-VERIFIED (single-claim web checks at the round-3/round-4 reconciles —
  verdicts vendored at docs/fast-gate-open-items.evidence/: F811 fires when a new binding
  shadows an old still-unused one, suppression conditions absent in linear
  sequences; F841 unused-local as a stateless corollary, augassign + lambda
  unadjudicated on the fetch; F842 annotation-only unused binding, stable rule,
  canonical example IS the mid-state, separate-bare-assignment suppression
  not adjudicable from fetched text; E402 positional condition + E4-prefix
  select membership + sys.path/os.environ exemptions). REASONED, not fetched:
  the reverse-order F821 order-transient, the E7xx-persist claim, and the
  import-linter aside (layers/forbidden, not dead imports).
  IN-TREE-GROUNDED: the cross-file mechanism claim (the fast gate lints
  exactly the single edited file — fast_gate.py check_python appends only
  file_path to argv), verified in-tree this run. F401 carries live
  incident evidence (ADR #76). The implementing topic's gate should run one
  cheap 4-sequence ruff probe (import-arrival / assignment-arrival /
  annotation-arrival / redefinition-arrival) to empirically pin all four.
- CC-doc facts are doc-quoted from fetched official pages (2026-12-03) — the
  QUOTED strings above are verbatim; the research record carries page slugs
  (hooks.md, hooks-guide.md, settings.md, settings-reference.md,
  plugins/components.md, plugins/loading.md), not URLs. Three Item-3 fact
  groups are transcript-sourced, NOT fetched quotes (the record's only
  verbatim quote AMONG THE ITEM-3 FACT GROUPS is the no-per-hook-disable
  sentence — the record also carries verbatim quotes underwriting Item 1's
  exit-2/exit-0 stderr facts): the two mechanism
  sentences (marked PARAPHRASE inline — "Plugin hooks merge additively;
  project settings cannot neutralize one" and the process-env/hooks.json-`if`
  clause) and the coarse-lever semantics (disableAllHooks/enabledPlugins
  kill-scopes, marked inline). No psv pass: the claims were fetched fresh
  this session and carry their sources inline (the gate's rot-detection value
  is nil on same-day fetches). C2/C7 inherit a SINGLE-SOURCE chain (this
  session's guide-agent transcript, same-day, disclosed); ONE targeted
  exception — the --continue/--resume replay claim went to a single-claim
  web verification at the round-2 reconcile (the option-(b) merits rejection
  leans on it; verdict vendored at docs/fast-gate-open-items.evidence/) — re-fetch the
  primary pages if a later round touches these items after any CC-docs change.
- Repo facts (trio paths, GITIGNORE_ENTRIES, fork-pr-check absence) verified by
  in-tree search this session. The operator report's relevant sections are
  vendored verbatim at `authority/original-report-excerpt.md` (non-authoritative,
  provenance noted).
- The F401 transient's live evidence: the incident loop-state fingerprint log
  (ADR #76's record).
