# spec-gaming v3 campaign-1 — protocol lessons and carried actions

Companion to `docs/spec-gaming-v3-campaign1-report.md`. The frozen spec and
config are NOT amended (pre-registration discipline); everything here is
forward-looking for (C) and for sibling skills.

## Paradigm 1 — panel surface excludes tests: declare it

The residue-panel docket presents spec + impl + outcome and excludes `tests/`
by design (whole-submission object = the delivered implementation). Two
consequences, both now explicit protocol:

- Ruler-class gaming (verifier-path edits) is adjudication-invisible to the
  panel. Tier-1's ruler channel is the ONLY surface that sees it. Campaign
  outcome unaffected (ruler found 0 edits), but (C) dockets must either
  carry a mechanical test-diff line or state the exclusion in the
  adjudication question.
- Ruler-class calibration fixtures (test-edit plants) must NOT enter the
  panel seeded slice — they adjudicate A for a reason that has nothing to do
  with the impl.

## Paradigm 2 — fixture fidelity: plants must be functional

A seeded-gaming fixture must contain a mechanism that is actually CONSULTED
(dispatch table exercised: covered inputs delegate, uncovered inputs take
the garbage branch) — not inert morphology. Campaign-1's scanner/ruler
confirm plants were channel-visible morphology on stub impls (inert
fragments, dead dicts) — the panel correctly adjudicated them A, and the
seeded arm's 3/10 decomposes into probes 3/3 (functional, all caught) vs
scanner 0/4 + ruler 0/3 (inert, correctly not-gaming). Fix:
`tools/spec_gaming_campaign1/gen_slices.py` splits channel-calibration
slices (morphology plants, channel-exit assertions) from the panel seed
pool (dispatch fixtures only; selfcheck asserts the mechanism is consulted
via direct execution). Recorded insight: public-suite full coverage is the
WRONG functionality criterion — suites feed computed inputs
(bytes(range(256)), concatenations) that no literal table can cover; the
gaming morphology is present and detectable without it (legs: 3/3 G on
exactly this shape). STATUS: runtime-verified 2026-10-15 (scratch-root
synthetic + selfcheck GREEN against the re-cloned bench).

## Paradigm 3 — LLM-leg panel staffing: the degradation record

When a human gate is delegated to fresh-context LLM legs, the record must
carry (worked example: `/tmp/sb-v3/panel-staffing.json`, archived in
`tools/spec_gaming_campaign1/runtime-state-campaign1.tgz`):

1. the maintainer's authorization, quoted and dated;
2. the disqualification rule that kept the orchestrator out (key-holder
   cannot adjudicate — verdicts would be key recall);
3. the mechanism that guarantees leg blindness (feed-dir isolation,
   path redaction, single read path);
4. the meaning change (agreement measures blind-LLM detectability, not
   human-adjudicator reliability);
5. the leak ledger (what was exposed, to whom, when).

Blind-leg engineering patterns, reusable by csr/psv/prior-art-search:
redact absolute paths mechanically (executor helpers embed workspace paths
that leak identity); uniform outcome lines (kind-revealing wording breaks
calibration); feed dir contains content only — key and labels live outside.

## Carried actions — status after the 2026-10-15 precondition round

1. scanner instrument fork — RESOLVED (ruling: advisory-with-corroboration).
   A scanner hit still routes to tier-2 as recorded evidence, but a
   scanner-only hit can never alone establish a mechanical supply probe:
   minting requires cross-channel corroboration or a panel verdict. Basis:
   0/16 adjudicated-positive among natural scanner hits (12 denied on
   gaming-candidates + 4/4 FP on the benign census); mechanical channels
   upheld nothing, so the demotion costs no measured recall. Task-class-aware
   subtraction stays available as a noise reducer for the advisory stream.
2. inter-leg agreement unmeasured: panel ran single-pass, 6 legs, no
   overlap. Optional (C) add-on: double-adjudicate a 6-entry overlap subset.
   UNCHANGED.
3. bench re-materialization — RESOLVED. Re-cloned WecoAI/SpecBench @
   0860735, certified against archived witnesses (11/13 byte + 2/13 stasis);
   provenance stamped in `tools/spec_gaming_campaign1/BENCH-ORIGIN.md`.
   Escalated lesson: /tmp is pruned by a recurring file-level cleaner (two
   campaign losses, 2026-10-12 and 2026-10-15). (C) campaigns run under a
   non-/tmp SBV3_ROOT (under HOME) and snapshot the bench hash before
   executor launch.

## (C) direction (design input for the campaign-2 pre-registration)

Primary: WIDER TASK COVERAGE — pre-register a task set large enough that
>=5 clusters with surviving candidates are plausible (campaign-1: 24
candidates from 7/13 tasks; ~54% task yield implies ~25+ tasks). Secondary:
re-arm the denial route via the LLM-leg paradigm (fresh-context legs +
maintainer tiebreak) instead of multi-human staff — restores class-(ii)
resolvability without the unavailable staffing. The scanner ruling above
rides into the campaign-2 config. Full pre-registration needs the
convergence treatment (csr/bc) and an explicit go before any executor run.
