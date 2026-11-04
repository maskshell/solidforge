# Project-root provider-profile layer — iteration plan

- Status: blueprint-crafting input, authored from a CLOSED authority
- Authority: `docs/project-root-profile-proposal.md` (csr-converged 5 rounds, r4+r5 clean; record `docs/project-root-profile-proposal.convergence-record.json`; maintainer rulings 2026-09-23 recorded in its status header). This plan ONLY sequences and gates the proposal's §5 ripple and §6 DoD into executable items — every design decision is closed there and MUST NOT be reopened here or downstream.
- artifact_type: iteration-plan (constraints-profile per bc `constraints.json`)

## 1. Work items (extracted from proposal §5)

| id | title | scope | source |
| --- | --- | --- | --- |
| P1 | Wrapper substrate, both wrappers mirrored | `PROJECT_PROFILE_TMPL`; `_resolve_profile` (rename + two-layer search + name validation INSIDE + `isfile` loud-exits + inline project-path join, no bare helper); `_check_profile_shape` (env-required + parse-failure exits + `_family` advisory) at the fail-fast loop AND `_materialize_profile`; `_materialize_profile(name, resolved=None)` additive kwarg; main() loop collects `{name:(path,source)}`; stderr shadow line + `--dry-run` source line; `provider_runs[].profile_source`; ~14-site text surface per wrapper | §5.1 |
| P2 | arm + gitignore | `GITIGNORE_ENTRIES` gains `.llm-provider.*.json` + comment (`arm.py:393-405`); repo-root `.gitignore` dogfood line. Revert path needs no change (C8) | §3.9, §5.3 |
| P3 | Parity gate (csr `disconnect_check.py`) | §3.7 algorithm steps 1–7 (tracked-only union; one-sided→finding; structured-fields diff incl. `_token_env`; pinned `` `[A-Za-z0-9][A-Za-z0-9._-]*\.md` `` token check; untracked→coverage; peer-absent→coverage+skip; git-absent→degrade note) + `--profile` hardcode-guard alignment (§5.2 corrected basis) + fixture cases for every defect class incl. the two degrade paths | §3.7, §5.2 |
| P4 | Data remediation — 8 profile files | Strip provenance trailer from pd's 3 copies; add it to csr `qwen-bailian.json`; repoint `model-routing.md`→`install.md` in ALL FIVE csr profiles (`qwen-bailian` both mentions, other four at the `_family` parenthetical) | §5.3 |
| P5 | Test de-cwd-ing + new wrapper cases | Pin `CLAUDE_PROJECT_DIR` at: wiring in-process `:360`; csr `hetero_doc_guards.py` checks 5/6, `findings_shape_check.py:124,206`, `csr_progress_gates.py:455`, `dogfood.py:72` (wiring subprocess `_env(td)` sites verify-only). New cases: project-layer wins + `source=="project"`; unknown name names BOTH paths; missing-`env` + malformed JSON loud under `--dry-run`; `/`-bearing name rejected; directory-at-project-path exits loudly; `--dry-run` source line on bundled | §5.2 |
| P6 | Documentation ripple | §5.4 list in full: both `.env.solidforge.example` files together (ADR #71 refresh); csr `install.md:26-37,39-49,79-86,109-163`; pd `model-routing.md:21-34,54,61-64,68-93`; pd `install.md:47,111`; `convergent-loop.md:80`; csr `SKILL.md:41,97,111`; `USER_GUIDE.md:40,89,232,242` + zh `:40,89,231,241`; the 8 recipe-clause profile files (both skills); `divergence.md` (contract table `_resolve_profile` row, additive kwarg, new layer, `:99` CWD wording, `:161` narrowing); `retrospective-eval-design.md:34` scope restatement; drive-bys (USER_GUIDE `qwen3`→`qwen-token-plan-cn` per commit `5b06dd3`; csr `docs/design-decisions.md:36` ADR #5 annotation); AC-7 disposition already recorded in the proposal (no spec edit) | §5.4 |
| P7 | ADRs | pd **#72** (full record list per proposal §5.5, incl. the L6 grandfathering disposition line) + csr **#8** (cross-referenced to #72; dual-log per maintainer ruling 2026-09-23 — rule 6 amended, ADR #61(e) withdrawn) | §5.5 |
| P8 | End-to-end verification | §6 items 1–8 executed (items 1–6 under `--dry-run`; item 7 non-dry-run with a live token; item 8 real arm + `--revert` preview + `--revert --apply`); both batteries green (the red→green cycle was witnessed at G1/G2 — precondition, not re-run here); ruff under both configs | §6 |
| P9 | Dogfood (operator-executed) | Move `qwen-incoai-splash.json` to repo root as `.llm-provider.qwen-incoai-splash.json`; delete the two untracked plugin-dir copies; `--dry-run` resolves the project file for BOTH wrappers | §6 item 9, §2.2 |

## 2. Complexity tiers

| tier | items | basis |
| --- | --- | --- |
| L | P1, P3 | dual-site rule-7 mirroring over ~14 text sites each (P1); seven-step deterministic gate with fixture matrix (P3) |
| M | P5, P6, P8 | pin-and-case test surface (P5); ~15-file census-verified doc ripple (P6); executed verification matrix incl. the red→green battery cycle (P8) |
| S | P2, P4, P7, P9 | one-constant arm addition (P2); eight mechanical file edits verified by the P3 gate (P4); two records whose content the proposal already enumerates (P7); one move + two deletions + one dry-run (P9) |

No XL: the proposal's five-round convergence removed the design uncertainty that would justify it.

## 3. Dependency edges and DAG

Edges (`item → depends_on`):

- P1 → (none)
- P2 → (none)
- P3 → (none)
- P4 → P3 (the gate must exist to witness the expected-red before its data fix turns it green)
- P5 → P1 (cases target the new wrapper surface)
- P6 → P1, P3, P4 (docs state the final behaviour, the gate's name, and the post-remediation data state)
- P7 → P6 (records land last, including the doc decisions)
- P8 → P2, P4, P5, P6 (the full matrix needs every surface in final state)
- P9 → P8 (dogfood only after all gates green)

DAG + parallel fan-out:

```
wave 1 (parallel fan-out): P1 ∥ P2 ∥ P3
wave 2:                    P4 (after P3) ∥ P5 (after P1)
wave 3:                    P6 (after P1+P3+P4)
wave 4:                    P7 (after P6)
wave 5:                    P8 (after P2+P4+P5+P6)
wave 6:                    P9 (after P8, operator-executed)
```

Critical path: P3 → P4 → P6 → P7 → P8 → P9 (P1 rides wave 1 in parallel; P5 fills wave 2).

## 4. Per-iteration definition of done

- P1 done when: both wrappers pass their existing self-gates; `--dry-run` reaches name validation, both-paths error, shape check, and both stderr lines (§6 intro's reachability claim); ruff green under repo-root config; the divergence.md preserved-signature table still byte-true for pre-existing rows.
- P2 done when: `arm_copy_config.py` asserts the new entry; `arm_revert.py` asserts its removal; the repo-root `.gitignore` carries the dogfood line and `git check-ignore -v .llm-provider.qwen-incoai-splash.json` resolves from the repo root (the §6-item-8 scratch-repo round-trip is P8's, not duplicated here).
- P3 done when: csr's battery runs with the gate landed and P4's data edits NOT yet applied, and the run is EXPECTED RED on `profile-reference-dangling` (§6's before-run clause — the red is the gate catching §3.8's census, not a failure); every §5.2 fixture case (incl. peer-absent and git-ls-files-unavailable degrade paths) exercises its step.
- P4 done when: the same battery re-runs GREEN (gate + data together); `cmp`-level verification that pd's three copies lost the trailer, csr `qwen-bailian` gained it, and all five csr profiles point only at docs csr owns.
- P5 done when: every named test site runs under a pinned `CLAUDE_PROJECT_DIR` (a developer-env project-layer override cannot flip an assertion); every new case from §5.2 passes.
- P6 done when: each §5.4 site's edit lands and its anchor re-resolves; each zh edit aligns with its en paragraph per the authority's line map (en `:40/:89/:232/:242` ↔ zh `:40/:89/:231/:241`) and every workspace term rendered into Chinese follows `docs/terminology.zh-CN.md`; no `_comment` recipe clause remains that names the plugin path as the only location.
- P7 done when: pd #72 and csr #8 exist in their OWN logs per the dual-log ruling, cross-referenced, each recording the rejected alternatives §5.5 enumerates.
- P8 done when: §6 items 1–8 each pass as written (item 7 with a live token; item 8 against arm's real flag surface); both batteries green; ruff green under both configs.
- P9 done when: the operator has moved the fixture, deleted both untracked copies, and BOTH wrappers' `--dry-run` resolves the project-root file — the layer's first real use.

## 5. Phase acceptance gates

- G1 (after wave 1): P1+P2+P3 self-gates green; P3's expected-red witnessed and recorded (run-record note, not a failure).
- G2 (after wave 2): P4's green re-run + P5's pinned tests — the parity gate has completed one full red→green cycle on real data.
- G3 (after wave 3): P6's doc census re-verified — every §5.4 anchor re-resolves post-edit.
- G4 (after waves 4–5): P7's records + P8's full matrix — the proposal's §6 DoD minus the operator item is machine-verified.
- G5 (operator): P9 executed by the maintainer; working tree left with zero untracked profile fixtures.

## 6. Risks and mitigations

| risk | mitigation |
| --- | --- |
| Dual-site mirror drift between the wrappers (P1) | rule-7 mirror discipline + divergence.md contract rows + both batteries; the parity gate covers the DATA, the divergence log covers the CODE |
| A §5.1 text-surface site missed (~14 each) | §5.4's census is the checklist; csr_progress_gates' enumeration sync fires on SKILL.md/install.md drift |
| The expected-red battery misread as breakage (P3) | §6 states the pre-fix status in the DoD itself; G1 records the witnessing |
| Doc ripple edited while a battery expects the old text (P6 vs P3/P4) | P6 sequenced AFTER P4; batteries re-run at G1/G2/G4 only — never ad hoc between gated waves (§8) |
| AC-7 grandfathering misread as a wrapper obligation | the proposal's §5.4 disposition paragraph is the record — no spec edit, no wrapper note; P6 does not touch prompt-content-spec.md |
| Credential-redirect harm via a committed override | accepted boundary (maintainer ruling 2026-09-23): disclosed not gated; bounded by in-repo audit + shadow line host + `profile_source` |

## 7. Out of scope

Carried verbatim from proposal §7 (do not expand downstream):

- `--profile` accepting a path (symlinks cover the shared-file case)
- unifying `--project-dir` with the env root (ADR #48's ordering is deliberate)
- gating the credential-redirect disclosure
- touching `docs/opencode-review-integration-evaluation*.md`
- the published-snapshot repo, the untracked evidence corpus, historical plan/queue docs (landed records — annotated, never rewritten)
- moving `qwen-incoai-splash.json` before P9 (it is the deliberate fixture until then)

## 8. Cross-cutting tasks

- ruff under BOTH configs (repo-root `pyproject.toml` set + csr's per-skill override) after every code-touching item
- rule-7 mirror check after P1 (each wrapper edit mirrored; error-tail divergence preserved per side)
- battery re-runs at G1/G2/G4 — never ad hoc between gated waves
- git hygiene: the two untracked `qwen-incoai-splash.json` fixtures stay untracked until P9 removes them

## 9. Facade impact assessment

User-visible capability introduced: "place a provider profile at the project root". Facade sites:

- `USER_GUIDE.md` (`:40` provisioning cross-reference context, `:89`, `:232`, `:242`) and `USER_GUIDE.zh-CN.md` (`:40`, `:89`, `:231`, `:241`) — MUST sync (P6); zh hand-authored
- `README.md` / `README.zh-CN.md` — verified ZERO profile mentions (proposal §5.4 no-change list); no edit warranted
- GitHub About — dev-facing layer, no facade text names provider profiles; no change (content advisory: revisit only if the About ever names the different-family substrate)
- `skills/*/references/install.md` + `model-routing.md` — in-repo reader surfaces, covered by P6
