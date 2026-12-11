# hetero claims-injection proposal — the core-claims enumeration enters the different-family adversarial prompt

Status: LANDED 2026-12-11 — csr ADR #32 (commit 7a7385f); the durable convergence record is
`docs/hetero-claims-injection-proposal.convergence-record.json`. This doc is the CONVERGED
DESIGN of record (pre-landing voice below describes the gap as it stood at review time);
§3.4 and §6 carry landing-time supersession notes where the landing deviated or refined.
Evaluation verdict: GO with mitigations (§5).
The budget ruling this remedy serves: csr ADR #31 (the repo-adjudication wall class; the missing
enumeration recorded there as the class's structural cause).

## 1. The gap

- The hetero adversarial prompt (`hetero_doc_review.py` `adversarial_prompt`) carries today:
  the declared-ambient-channel NOTE, the repo-state routing rule (csr ADR #21), the six-kind
  enum, rules 3 and 4 in full, the hunt-targets framing (iff prior findings non-empty), the
  round token, the round-diff injection block (rounds >= 2, pd ADR #75).
- It does NOT carry the artifact's core-claims enumeration. The same-family leg gets exactly
  that via module J (`spawn_prompts.py` `same_family_prompt`, csr ADR #14).
- Consequence: the different-family leg discovers its own adjudication surface — it reads the
  artifact claim-by-claim and the repo entry-by-entry to find what to attack. On repo-heavy
  targets that discovery is the read wall csr ADR #31 records (the 2026-12-09 run: three
  axis-closes before the knob ladder delivered).

## 2. Evidence

Run dir `20261209-154959-flow-patterns-proposal` (gitignored, machine-local per csr ADR #20
class); numbers transcribed in csr ADR #31. Provider opendesign-deepseek/deepseek-v4.1-flash,
9-claim repo-heavy artifact:

| attempt | envelope | outcome |
| --- | --- | --- |
| r1-a1 | default (60 turns x 1500s, ~67MB) | 54ev / 46MB — wall-clock kill |
| r1-a2 | default + `CLAUDE_CODE_EFFORT_LEVEL=low` | provider transient (connect-stall 448s, 0ev — machine-local telemetry; ADR #31's durable copy records "one provider transient" without specifics) |
| r2 | default + `CLAUDE_CODE_EFFORT_LEVEL=low` | 59ev / 45MB — wall-clock kill |
| r3-a1 | timeout raised to 3600 | 94ev / 67MB / 2147s — byte-cap kill |
| r3-a2 | timeout 3600 / turns 150 / bytes 256MB | 82ev / 71.5MB / 2401s — COMPLETE, 13 findings (2 blocker) |
| smoke | 2-claim trivial artifact, default | 46ev / 34MB / 1100s — rc=0 pass |

Reading: exploration depth is substrate-intrinsic (the smoke leg costs ~46ev on a trivial
target), so the wall is not artifact size — it is the self-mined repo adjudication surface.
An enumerated claims block turns discovery reads into targeted reads.

## 3. Design (mirror the closest exemplars)

### 3.1 Input surface

- New wrapper CLI flag `--claims-file <path>`: the file's CLAIM LINES are injected
  VERBATIM — the wrapper normalizes no claim line (the blank-line drop disclosed in
  ADR #32's second annotation: the writer never emits blanks, and an all-blank file
  trips the empty-file refusal first).
- The flag is REQUIRED on every hetero spawn: the frame's claims exist from round 1
  (authored at Frame), so there is no legal absent state — an absent `--claims-file` is a
  LOUD pre-build refusal naming the flag (rule 3). The snapshot lands in the run dir
  located from `--progress-file`'s dirname, mirroring the pd ADR #75(b) snapshot pattern;
  the not-derivable-run-dir case is the CLAIMS design's own loud failure (rule 3), not a
  refusal quoted from that ADR. The refusals ripple to the battery's existing wrapper
  callers (every test/fixture invoking the CLI gains the flag or exercises a refusal).
- File format: one claim per line, the frame's claim text with its `C<n>` tag retained
  (module J's own claims convention — the tag rides); `--claims-out` emits exactly the
  lines `same_family_prompt` receives — the file is the verbatim CLAIM-LINE INPUT; the
  wrapper builds the CORE-CLAIMS ENUMERATION block from those lines (header, bullets,
  floor/adjudication/quote framing are the builder's, not the file's).
- The WRITER is a committed primitive, not orchestrator by-hand: `spawn_prompts.py
  --claims-out <path>` (new flag; it calls module J's own `_load_claims` — the built
  record's `core_claims` first, `parse_frame` fallback, the same source `same_family_prompt`
  consumes) and the orchestrator passes that path. The one-parser rule (csr ADR #14(a))
  holds because the claims text only ever comes from module J's loader; the wrapper stays
  parse-free.
- The claims file is snapshotted into the run dir at spawn (the artifact-snapshot pattern,
  pd ADR #75(b)) so the record shows which claims text each round saw.
- Missing file → loud refusal naming the path (rule 3). Empty file → loud refusal (an empty
  enumeration is a frame-authoring bug, not a legal no-block).

### 3.2 Prompt block (ordered AFTER the routing paragraph, BEFORE the prior-findings framing — an order constraint, not adjacency; other blocks may sit between)

- Provenance line: the artifact frame's core-claims enumeration, carried verbatim — a MAP of
  the load-bearing surface, never a conclusion.
- Size cap: the frame's CLAIMS grammar bounds EMPTINESS, not size — the block gets a
  deterministic line cap (`CLAIMS_CAP_LINES`, value pinned at landing; the pd ADR #75(b)
  `DIFF_CAP_LINES` pattern): over-cap injects a bounded first-N digest + the LOUD
  instruction to Read the claims file in full — never a silent truncation (rule 3).
- Floor-not-ceiling clause: this enumeration is the FLOOR, not the ceiling — you are NOT
  limited to it; findings outside the enumeration are expected and count the same.
- Adjudication-surface rule: each enumerated claim names a claim-domain; attack it against
  the artifact text, the authority when one is declared (the block reuses the builder's
  `authority_clause` shape: no authority → "verify claims against the doc's own internal
  consistency"), and (per the repo-state routing rule above) the repository. The claims
  block changes WHERE to look, never HOW a verdict is grounded.
- Quote rule rides inside the block: verbatim quotes come from the artifact itself — the
  anti-anchoring + quote-hygiene clause (pd ADR #75).

### 3.3 Assert surface (`_assert_adversarial_prompt`)

- New build inputs `claims_lines` (the file's lines) + `claims_truncated` (bool), mirroring
  `injection_present`'s build-input conditioning — the pd ADR #75(d) pattern: the TEXT is
  checked against the BUILD INPUT, so an intended-but-failed build cannot pass silently.
- Needles, present iff the block was built: the provenance phrase; the floor-not-ceiling
  phrase; the quote-rule phrase — CLAIMS-SPECIFIC text, not the diff block's wording (the
  injection needle "never from the diff rendering" must not be satisfiable by the claims
  block or vice versa; exact casing pinned at landing, pd ADR #75(b)). Three needles, not
  one: the #75(d) "single needle" letter targets DUPLICATE copies of one invariant; these
  are three DISTINCT pinning phrases mirroring the live `inj_needles` 3-tuple
  (hetero_doc_review.py) — the same shape the code already runs.
- Every claim line verbatim in the assembled text IFF `claims_truncated` is false
  (module J's "EVERY core claim verbatim" self-assert, csr ADR #14(b)).

### 3.4 Gates and registration

- `hetero_doc_guards.py`: the `--claims-file` checks (absent-flag, missing-file,
  empty-file refusals, named).
- The prompt-content families go to the HETERO-side gate home — `hetero_round_diff_gates.py`
  (the pd ADR #75 precedent: the hetero prompt's content asserts live on the hetero side,
  NOT in module J's `spawn_prompt_gates.py` — the battery's own row pins that file's scope:
  "the two PINNED spawn prompts' builders + self-asserts", same-family + web-verifier).
  The NEW families, additive to the round-diff matrix's existing families, never a re-list
  of them: claims-verbatim probe; the build-input divergence guard (needles-in-text IFF the
  block was built — absent-flag is refused PRE-build, so a no-block state at build time
  means an intended-but-failed build; both directions loud); truncation fallback + the
  conditional verbatim assert; floor-not-ceiling presence. A new
  `hetero_claims_gates.py` if the round-diff file's scope stays diff-only — decided at
  landing, ONE home either way.
- Registration in BOTH enumerations: the SKILL.md Self-Checks battery + `disconnect_check.py`
  REQUIRED_FILES (registry, never the checker — workspace rule 2) — whichever file the
  families land in.

> SUPERSEDED AT LANDING (csr ADR #32(f), 2026-12-11): the CLI refusals landed beside the
> prompt families in ONE file, `hetero_claims_gates.py` — not split into
> `hetero_doc_guards.py` as §3.4's first bullet planned (rule 7's self-contained-gate
> convention; the deviation is ADR #32(f)'s recorded letter adjustment).

## 4. Independence tension, honestly

- The pure-independence argument is already weak: prior findings are fed today (the
  hunt-targets framing) — the seat leg is additive, not blind.
- The claims block adds a second anchoring surface: the author's claim taxonomy could fence
  the leg's attention.
- Mitigations: the floor-not-ceiling clause; the different-family model's own taxonomy (the
  seat's value is exactly the taxonomy difference); the assert pins text presence, behavior
  stays with the leg + outer ring (rule 4 honest limit — the class pd ADR #75(d) disclosed).
- Interaction with csr ADR #21: no conflict, no conflation. The claims block is the
  artifact's core claims (where to look); the routing paragraph governs repo-state claims
  (how to ground). The prompt carries both — routing paragraph FIRST, then the claims
  block (§3.2's placement).

## 5. Verdict: GO with mitigations

- Expected effect: the leg starts from the enumerated claim domains instead of discovering
  them — fewer discovery reads, earlier targeted attacks; the repo-adjudication wall class
  (csr ADR #31) shrinks at the source.
- NOT a wall guarantee: the substrate floor stands (smoke ~46ev) and dense surfaces still
  wall — the csr ADR #31 knob ladder remains the bridge and the fallback.
- Cost: TWO CLI flags (wrapper `--claims-file`; `spawn_prompts.py --claims-out`) + one block
  + conditional needles; the prompt grows by the claims text —
  bounded in practice by the frame's authored enumeration, bounded in grammar by nothing
  (hence the §3.2 deterministic cap: the cap IS the bound, never "short by construction").

## 6. Landing checklist (topic scope 2)

- `spawn_prompts.py --claims-out <path>` (the claims WRITER — the committed primitive
  calling module J's `_load_claims`) + `adversarial_prompt(..., claims_lines=None,
  claims_path="")` + the block builder (rule 15: deterministic in-code construction).
- `_assert_adversarial_prompt(..., claims_lines, claims_truncated)` + the THREE needles
  (§3.3; the claims-specific quote phrase).
- `--claims-file` REQUIRED CLI flag (absent = loud refusal) + run-dir snapshot (the
  pd ADR #75(b) mechanism) + the FOUR loud refusals (absent / missing / empty /
  no-run-dir — the fourth added at landing).
- `hetero_doc_guards.py` CLI checks + the hetero-side prompt gate home (the pd ADR #75
  `hetero_round_diff_gates.py` precedent, or a new `hetero_claims_gates.py` — ONE home,
  §3.4); SKILL.md step-2 text gains the flag (the spawn contract's decision-point doc) +
  the install.md operator-facing row (the csr ADR #18 round-diff precedent: the operator
  surface for the hetero spawn contract lives there).
- Registration in both enumerations; the battery's existing wrapper callers updated (the
  REQUIRED flag's ripple); full csr battery green (workspace rule 1).

> SUPERSEDED/REFINED AT LANDING (csr ADR #32(f), 2026-12-11): the CLI refusals landed
> beside the prompt families in ONE file, `hetero_claims_gates.py` — not split into
> `hetero_doc_guards.py` as the guards bullet above planned; the builder signature in
> the bullets above was corrected in place to the landed shape
> (`claims_lines=None, claims_path=""`).
- `hetero_doc_review.divergence.md` rows for EVERY intentional divergence the landing
  introduces (the log's own charter): at minimum (a) the pd-side OPEN question — whether
  pd's CODE-shaped, diff-based prompt takes a claims block at all (its input and shape
  differ); never silently assumed; (b) the csr-only `--claims-out` writer flag. The csr
  ADR #14(c) expiry pattern (pd's counterpart debt defers to its own next change) is the
  FORM the pd-side row follows.
- Landing ADR: csr log (originator) with the pd ADR #75 + csr ADR #21 cross-refs (§4); pd log
  pointer per workspace rule 6.
