---
queue_version: v1
frozen_at: 2026-10-07
plan_ref: docs/module-b-proposal.md
authority_chain:
  - docs/module-b-proposal.md
status: frozen
---

# Plan Queue — iteration-plan

FROZEN plan interpretation emitted by blueprint-crafting `freeze`. Read-only for the executor; revise only via the Revision Channel (`status` -> `revising` -> edit + queue_version bump -> `status: frozen`). See parallel-development `references/plan-driven-mode.md`.

## Summary (checkpoint view)

5 item(s). DoD source: docs/module-b-proposal.md.

## Items

```json
[
  {
    "item_id": "MB1",
    "seq": 1,
    "depends_on": [],
    "dod_ref": "docs/module-b-proposal.md#§2.1-§2.4",
    "title": "authority_snapshot.py — the committed tool",
    "scope": "anchors.json in (five-key schema, unknown keys refuse; authority-less refuse); repo-relative resolution via .git walk; 1-based inclusive; past-EOF refuses; duplicate labels refuse; OVERLAPPING RANGES LEGAL (the closed permissive decision); the expect check; the title stem from frame.md's - Artifact: line; byte-deterministic corpus-shaped output with the full skill-qualified Regenerate header",
    "source_location": "proposal §2.1-2.4",
    "parallel_group": "wave-1",
    "blueprint_subset": [],
    "producer": "blueprint-crafting",
    "plan_model_version": "v1"
  },
  {
    "item_id": "MB2",
    "seq": 2,
    "depends_on": [
      "MB1"
    ],
    "dod_ref": "docs/module-b-proposal.md#§4",
    "title": "authority_snapshot_gates.py — the test file",
    "scope": "the happy path (byte-deterministic x2); every refusal class; overlapping legality; the title stem; the Regenerate header; the corpus-conformance case (fixture PINNED to module-B's own run dir — :43-43 survives MB4's insertion; structural conformance + fenced bodies vs the CURRENT tree; byte-equality with the legacy file NOT asserted — the header differs by design)",
    "source_location": "proposal §4",
    "parallel_group": "wave-2",
    "blueprint_subset": [],
    "producer": "blueprint-crafting",
    "plan_model_version": "v1"
  },
  {
    "item_id": "MB3",
    "seq": 3,
    "depends_on": [
      "MB1"
    ],
    "dod_ref": "docs/module-b-proposal.md#§4 live witness",
    "title": "THE LIVE WITNESS — this run's mid-run conversion",
    "scope": "author the run's anchors.json (expect on every mechanism-named anchor); the tool regenerates verification-snapshot.md; the Regenerate line names the committed tool (grep-verified — the witness); the conversion disclosed in the frame log; DEVIATION NOTE: the 'subsequent rounds' clause is dead (the run converged before pd) — the next csr run is the first in-run consumer",
    "source_location": "proposal §4",
    "parallel_group": "wave-2",
    "blueprint_subset": [],
    "producer": "blueprint-crafting",
    "plan_model_version": "v1"
  },
  {
    "item_id": "MB4",
    "seq": 4,
    "depends_on": [
      "MB2"
    ],
    "dod_ref": "rule 5",
    "title": "SKILL.md + registrations",
    "scope": "the Frame-step line (authored vs generated split); two disconnect rows; the battery entry",
    "source_location": "rule 5",
    "parallel_group": "wave-3",
    "blueprint_subset": [],
    "producer": "blueprint-crafting",
    "plan_model_version": "v1"
  },
  {
    "item_id": "MB5",
    "seq": 5,
    "depends_on": [
      "MB1",
      "MB2",
      "MB3",
      "MB4"
    ],
    "dod_ref": "docs/module-b-proposal.md#§2.6 + §4",
    "title": "csr ADR #12 + end-to-end",
    "scope": "ADR #12 per §2.6 (incl. the four Rejected); the battery at the grown count; the SKILL grep; delta ruff both configs; the live witness verified; the subsequent-rounds element dead per MB3's deviation note — the header grep is the witness",
    "source_location": "proposal §2.6, §4",
    "parallel_group": "wave-4",
    "blueprint_subset": [],
    "producer": "blueprint-crafting",
    "plan_model_version": "v1"
  }
]
```
