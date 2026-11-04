---
queue_version: v1
frozen_at: 2026-09-30
plan_ref: docs/cap-truth-hygiene-proposal.md
authority_chain:
  - docs/cap-truth-hygiene-proposal.md
status: frozen
---

# Plan Queue — iteration-plan

FROZEN plan interpretation emitted by blueprint-crafting `freeze`. Read-only for the executor; revise only via the Revision Channel (`status` -> `revising` -> edit + queue_version bump -> `status: frozen`). See parallel-development `references/plan-driven-mode.md`.

## Summary (checkpoint view)

9 item(s). DoD source: docs/cap-truth-hygiene-proposal.md.

## Items

```json
[
  {
    "item_id": "C1",
    "seq": 1,
    "depends_on": [],
    "dod_ref": "docs/cap-truth-hygiene-proposal.md#§2.1 + §1.3 items 1-2 + §4 budget",
    "title": "converge.py — guard tightening + the three notes + the carrier",
    "scope": "type(cap) is int and cap >= 0 guard; the cap-provenance note (pinned string embedding the asserted substring); the intake-note carrier reading intake/span from run.json with the conditional cap segment; the span-not-declared note; ~20-30 lines with comments",
    "source_location": "proposal §1.3 items 1+2, §2.1, §2.2",
    "parallel_group": "wave-1",
    "blueprint_subset": [],
    "producer": "blueprint-crafting",
    "plan_model_version": "v1"
  },
  {
    "item_id": "C2",
    "seq": 2,
    "depends_on": [],
    "dod_ref": "docs/cap-truth-hygiene-proposal.md#§1.3 items 7-8",
    "title": "fixtures — six new run inputs",
    "scope": "six fixtures with pinned tier/cap/intake/span states (cap_declared / cap_boolean / intake_present / intake_derived / intake_no_span / intake_absent) and the CANONICAL body: all six reuse converged.json's shape (2 rounds, zero findings, conv=true/stale=false) so C3/C4's CASES/COUNT_INVARIANTS values are spec-derived, never build-derived; findings shape-valid (prong-3)",
    "source_location": "proposal §1.3 items 7+8, §2.1",
    "parallel_group": "wave-1",
    "blueprint_subset": [],
    "producer": "blueprint-crafting",
    "plan_model_version": "v1"
  },
  {
    "item_id": "C3",
    "seq": 3,
    "depends_on": [
      "C1",
      "C2"
    ],
    "dod_ref": "docs/cap-truth-hygiene-proposal.md#§1.3 items 3-4 + 9(policy half) + 10(literals)",
    "title": "policy_check.py — three tables created + four-table docstring + literals",
    "scope": "CREATE COUNT_INVARIANTS + COVERAGE_CONTAINS mirroring verify.py's post-C4 ELEVEN-row state (five existing rows per the :25-27 duplication contract + six new per §4's matrix); CREATE coverage_not_contains with the new-set per-note rows only (the five existing fixtures all fire the cap-note post-C1 — no negative rows exist for them); four-table docstring, typo fixed; :6/:118 literals to 11",
    "source_location": "proposal §1.3 items 3+4, §4",
    "parallel_group": "wave-2",
    "blueprint_subset": [],
    "producer": "blueprint-crafting",
    "plan_model_version": "v1"
  },
  {
    "item_id": "C4",
    "seq": 4,
    "depends_on": [
      "C1",
      "C2"
    ],
    "dod_ref": "docs/cap-truth-hygiene-proposal.md#§1.3 item 9(verify half) + 10(literal)",
    "title": "verify.py — six-fixture rows + the negative table + literal",
    "scope": "CASES / COUNT_INVARIANTS / COVERAGE_CONTAINS gain all six fixtures; CREATE coverage_not_contains (cap-note absent on all four explicit-cap fixtures; intake-note declared/DERIVED/absent rows; span-note presence/absence rows); :233 literal to 11; the landed stalemate row ratified unchanged",
    "source_location": "proposal §1.3 item 9, §4",
    "parallel_group": "wave-2",
    "blueprint_subset": [],
    "producer": "blueprint-crafting",
    "plan_model_version": "v1"
  },
  {
    "item_id": "C5",
    "seq": 5,
    "depends_on": [
      "C1"
    ],
    "dod_ref": "docs/cap-truth-hygiene-proposal.md#§1.3 items 5-6 + 12, §2.2",
    "title": "doc tier — two-axis amendments + producer instruction",
    "scope": "SKILL.md:54 amended (span-inclusive format + conditional cap segment, replacing not appending); schema size_tier.description same two-axis form; SKILL.md Emit gains the run.json intake/span producer instruction",
    "source_location": "proposal §1.3 items 5+6+12, §2.2",
    "parallel_group": "wave-2",
    "blueprint_subset": [],
    "producer": "blueprint-crafting",
    "plan_model_version": "v1"
  },
  {
    "item_id": "C6",
    "seq": 6,
    "depends_on": [
      "C1",
      "C2"
    ],
    "dod_ref": "docs/cap-truth-hygiene-proposal.md#§1.3 item 10 remainder",
    "title": "converge_fixtures/README.md — census + discipline list",
    "scope": "both fixture tables to the count of 11; the coverage-notes discipline list gains the three note forms AND names both engine families (SKIP note + evidence-gate notes); cap= line stays single",
    "source_location": "proposal §1.3 item 10",
    "parallel_group": "wave-2",
    "blueprint_subset": [],
    "producer": "blueprint-crafting",
    "plan_model_version": "v1"
  },
  {
    "item_id": "C7",
    "seq": 7,
    "depends_on": [
      "C2"
    ],
    "dod_ref": "docs/cap-truth-hygiene-proposal.md#§1.3 item 11",
    "title": "disconnect_check.py — six REQUIRED_FILES rows",
    "scope": "one required-file row per new fixture, matching the :80-88 row-per-fixture convention",
    "source_location": "proposal §1.3 item 11",
    "parallel_group": "wave-2",
    "blueprint_subset": [],
    "producer": "blueprint-crafting",
    "plan_model_version": "v1"
  },
  {
    "item_id": "C8",
    "seq": 8,
    "depends_on": [
      "C1",
      "C2",
      "C3",
      "C4",
      "C5",
      "C6",
      "C7"
    ],
    "dod_ref": "docs/cap-truth-hygiene-proposal.md#§1.3 + §3 + rule 6",
    "title": "csr ADR #9 — the landing record",
    "scope": "Context/Decision/Why/Rejected: ratify-and-complete over revert; the bool-corner semantics change (armed-build severity); the three-note design + carrier; the module-K deferred boundary; the four parallel-session edits ratified",
    "source_location": "proposal §1.3, §3; workspace rule 6",
    "parallel_group": "wave-3",
    "blueprint_subset": [],
    "producer": "blueprint-crafting",
    "plan_model_version": "v1"
  },
  {
    "item_id": "C9",
    "seq": 9,
    "depends_on": [
      "C1",
      "C2",
      "C3",
      "C4",
      "C5",
      "C6",
      "C7",
      "C8"
    ],
    "dod_ref": "docs/cap-truth-hygiene-proposal.md#§4",
    "title": "End-to-end verification",
    "scope": "the full csr battery (8 commands) green in one pass under a jsonschema-present interpreter (a schema-prong graceful-skip is NOT a pass, rule 3); the five-eval records byte-unchanged; ruff under both configs; the red-to-green witnessing recorded",
    "source_location": "proposal §4",
    "parallel_group": "wave-4",
    "blueprint_subset": [],
    "producer": "blueprint-crafting",
    "plan_model_version": "v1"
  }
]
```
