---
queue_version: v1
frozen_at: 2026-10-07
plan_ref: docs/module-w-proposal.md
authority_chain:
  - docs/module-w-proposal.md
status: frozen
---

# Plan Queue — iteration-plan

FROZEN plan interpretation emitted by blueprint-crafting `freeze`. Read-only for the executor; revise only via the Revision Channel (`status` -> `revising` -> edit + queue_version bump -> `status: frozen`). See parallel-development `references/plan-driven-mode.md`.

## Summary (checkpoint view)

4 item(s). DoD source: docs/module-w-proposal.md.

## Items

```json
[
  {
    "item_id": "MW1",
    "seq": 1,
    "depends_on": [],
    "dod_ref": "docs/module-w-proposal.md#§2.1, §2.2",
    "title": "ingest_hetero.py — the committed ingest",
    "scope": "read the result path; validate the five keys of the wrapper's nine-key result; kind via the packet check's enum, severity via the schema half (skip-capable, disclosed); write round<k>-hetero.json in the established shape; NO happy-path sidecar append (the wrapper owns leg-end); failure branches append a hetero-leg-end event CARRYING the failure cause (§2.2's pinned type)",
    "source_location": "§2.1",
    "parallel_group": "wave-1",
    "blueprint_subset": [],
    "producer": "blueprint-crafting",
    "plan_model_version": 1
  },
  {
    "item_id": "MW2",
    "seq": 2,
    "depends_on": [
      "MW1"
    ],
    "dod_ref": "docs/module-w-proposal.md#§2.2, §4",
    "title": "SKILL.md:49's clause + the disconnect registration",
    "scope": "the --no-stream clause + the ingest pointer; disconnect_check's row for ingest_hetero.py (MW2's OWN artifact; the gates battery row rides MW3)",
    "source_location": "§2.2, §2.4",
    "parallel_group": "wave-2a",
    "blueprint_subset": [],
    "producer": "blueprint-crafting",
    "plan_model_version": 1
  },
  {
    "item_id": "MW3",
    "seq": 3,
    "depends_on": [
      "MW1"
    ],
    "dod_ref": "docs/module-w-proposal.md#§4",
    "title": "ingest_hetero_gates.py — the family block + the battery registration",
    "scope": "happy path (no-double-append asserted); the fail-fast branch; the sync/--no-stream identical-parse fixtures; the fourth branch (kind refusal pre-write, failure event, round open); the severity-skip disclosure family; the jsonschema-PRESENT bad-severity refusal family; the battery-list registration (creator registers); the truncated-envelope family (§1.3's motivating class)",
    "source_location": "§4",
    "parallel_group": "wave-2b",
    "blueprint_subset": [],
    "producer": "blueprint-crafting",
    "plan_model_version": 1
  },
  {
    "item_id": "MW4",
    "seq": 4,
    "depends_on": [
      "MW1",
      "MW2",
      "MW3"
    ],
    "dod_ref": "docs/module-w-proposal.md#§2.3",
    "title": "csr ADR #15 + end-to-end",
    "scope": "ADR #15 per §2.3 (the number basis stated); the battery green; ruff the repo-root set",
    "source_location": "§2.3, §4",
    "parallel_group": "wave-3",
    "blueprint_subset": [],
    "producer": "blueprint-crafting",
    "plan_model_version": 1
  }
]
```
