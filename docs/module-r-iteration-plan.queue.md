---
queue_version: v1
frozen_at: 2026-10-07
plan_ref: docs/module-r-proposal.md
authority_chain:
  - docs/module-r-proposal.md
status: frozen
---

# Plan Queue — iteration-plan

FROZEN plan interpretation emitted by blueprint-crafting `freeze`. Read-only for the executor; revise only via the Revision Channel (`status` -> `revising` -> edit + queue_version bump -> `status: frozen`). See parallel-development `references/plan-driven-mode.md`.

## Summary (checkpoint view)

4 item(s). DoD source: docs/module-r-proposal.md.

## Items

```json
[
  {
    "item_id": "MR1",
    "seq": 1,
    "depends_on": [],
    "dod_ref": "docs/module-r-proposal.md#§2.1",
    "title": "durable_record.py — the committed run-end",
    "scope": "stem per B's convention (refusals); assemble_run first when run.json absent; build-record as the library; the shaped notes (operator log via prefix-matched grammar to heading-or-EOF; cap clause marker-or-exceeding; leg counts absent-sidecar-disclosed; the unconditional transcription note); re-validation with the jsonschema degrade; writes docs/<stem>.convergence-record.json (a differing existing file refused); the overwrite guard (a differing existing target refuses; identical content proceeds idempotently); the overwrite guard (differing refuses, identical proceeds); the present-but-stale stance (used-as-is, coverage-disclosed); the overwrite guard (differing refuses, identical proceeds); the present-but-stale stance (used-as-is, disclosed)",
    "source_location": "§2.1",
    "parallel_group": "wave-1",
    "blueprint_subset": [],
    "producer": "blueprint-crafting",
    "plan_model_version": 1
  },
  {
    "item_id": "MR2",
    "seq": 2,
    "depends_on": [
      "MR1",
      "MR3"
    ],
    "dod_ref": "docs/module-r-proposal.md#§2.1 (+ §5's :54 anchor)",
    "title": "SKILL.md's Emit pointer + the disconnect registration",
    "scope": ":54's clause (the committed run-end; the era-marker reject locus retained, grep-verified); MR1's disconnect row (MR2's own artifact; the gates battery row rides MR3, the creator)",
    "source_location": "§2.1",
    "parallel_group": "wave-2",
    "blueprint_subset": [],
    "producer": "blueprint-crafting",
    "plan_model_version": 1
  },
  {
    "item_id": "MR3",
    "seq": 3,
    "depends_on": [
      "MR1"
    ],
    "dod_ref": "docs/module-r-proposal.md#§4",
    "title": "durable_record_gates.py — the family block + the battery registration",
    "scope": "the own-run happy path; the no-stem/wrong-stem refusals; the absent-sidecar skip-disclosure; the prefix-match + EOF-boundary grammar families; the battery row (the creator registers); the unexercised-discriminator fixtures (a crafted cap-lift run + an absent-sidecar run); the battery-list registration (creator registers); the jsonschema-absent degrade fixture + the failed-build family + the overwrite-guard family; the overwrite-guard family + the jsonschema-absent degrade fixture + the failed-build family (all in the item rows this time); the overwrite-guard family + the jsonschema-absent degrade fixture + the failed-build family",
    "source_location": "§4",
    "parallel_group": "wave-2",
    "blueprint_subset": [],
    "producer": "blueprint-crafting",
    "plan_model_version": 1
  },
  {
    "item_id": "MR4",
    "seq": 4,
    "depends_on": [
      "MR1",
      "MR2",
      "MR3"
    ],
    "dod_ref": "docs/module-r-proposal.md#§2.2",
    "title": "csr ADR #16 + end-to-end",
    "scope": "ADR #16 per §2.2 (the number basis with the heading-scan verification); the battery green; ruff the repo-root set",
    "source_location": "§2.2, §4",
    "parallel_group": "wave-3",
    "blueprint_subset": [],
    "producer": "blueprint-crafting",
    "plan_model_version": 1
  }
]
```
