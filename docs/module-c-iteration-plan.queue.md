---
queue_version: v1
frozen_at: 2026-10-07
plan_ref: docs/module-c-proposal.md
authority_chain:
  - docs/module-c-proposal.md
status: frozen
---

# Plan Queue — iteration-plan

FROZEN plan interpretation emitted by blueprint-crafting `freeze`. Read-only for the executor; revise only via the Revision Channel (`status` -> `revising` -> edit + queue_version bump -> `status: frozen`). See parallel-development `references/plan-driven-mode.md`.

## Summary (checkpoint view)

8 item(s). DoD source: docs/module-c-proposal.md.

## Items

```json
[
  {
    "item_id": "MC1",
    "seq": 1,
    "depends_on": [],
    "dod_ref": "docs/module-c-proposal.md#§2.1",
    "title": "assemble_run.py — the builder core",
    "scope": "four grammars (fixpoint tolerance; absent-Authority empty-string); the 4-route scan predicate; the dispositions state machine (merge/lift/seven refuse forms/resolve-then-dedupe/union conflict/merger contract); era validation (the full matrix incl. two skips); the explicit engine keyset; the id namespace; --out/--cap",
    "source_location": "proposal §2.1",
    "parallel_group": "wave-1",
    "blueprint_subset": [],
    "producer": "blueprint-crafting",
    "plan_model_version": "v1"
  },
  {
    "item_id": "MC2",
    "seq": 2,
    "depends_on": [
      "MC1"
    ],
    "dod_ref": "docs/module-c-proposal.md#§2.2 + §4",
    "title": "assemble_run.py — the --validate-only packet mode",
    "scope": "per-round packet check pointing at _validate_findings (or rule-7 duplicate, one locus); the kind-enum half duplicate-pinned stdlib-armed; bad packets fail the round loudly; the module-K NEGATIVE fixture (validate-only over the staged copy runs red naming the six out-of-enum kinds)",
    "source_location": "proposal §2.2",
    "parallel_group": "wave-2",
    "blueprint_subset": [],
    "producer": "blueprint-crafting",
    "plan_model_version": "v1"
  },
  {
    "item_id": "MC3",
    "seq": 3,
    "depends_on": [
      "MC1",
      "MC2"
    ],
    "dod_ref": "docs/module-c-proposal.md#§2.1 + §4",
    "title": "assemble_run_gates.py — the frame/classifier/envelope test file",
    "scope": "~15 enumerated families: the four grammars (incl. fixpoint + the 8/9-prefix heading split + the four refusing layouts); the scan predicate's 4 routes + loud-unknown classes; the merger contract; the envelope extraction; the hetero_degraded/_subtype mapping family; absolute-path enforcement (empty-string for absent Authority); unparseable refuse",
    "source_location": "proposal §2.1, §4",
    "parallel_group": "wave-3",
    "blueprint_subset": [],
    "producer": "blueprint-crafting",
    "plan_model_version": "v1"
  },
  {
    "item_id": "MC4",
    "seq": 4,
    "depends_on": [
      "MC1",
      "MC2"
    ],
    "dod_ref": "docs/module-c-proposal.md#§2.1 + §4",
    "title": "assemble_run_dispositions_gates.py — the dispositions/era/attestation/fixture test file",
    "scope": "~15 enumerated families: merge/lift + the seven refuse forms; conflict + precedence; the era matrix incl. both skips; covered.json (identity/terminal/mid-round/trigger); the namespace (same-family verbatim + het- prefixing + both cross-round collisions — all four sub-cases); round-gap; --out byte-identical; the module-K staged-copy fixture + the psv witness",
    "source_location": "proposal §2.1, §4",
    "parallel_group": "wave-3",
    "blueprint_subset": [],
    "producer": "blueprint-crafting",
    "plan_model_version": "v1"
  },
  {
    "item_id": "MC5",
    "seq": 5,
    "depends_on": [
      "MC1"
    ],
    "dod_ref": "docs/module-c-proposal.md#§2.3 + §2.4",
    "title": "SKILL.md — six edits across four locations",
    "scope": ":46 the ONLY-clause fourth item; :41 the post-edit assembly sentence; :43 the step-1 input-contract line; :54 the Emit pointer + covered.json writer + OMIT-size_tier scoping",
    "source_location": "proposal §2.3, §2.4",
    "parallel_group": "wave-2",
    "blueprint_subset": [],
    "producer": "blueprint-crafting",
    "plan_model_version": "v1"
  },
  {
    "item_id": "MC6",
    "seq": 6,
    "depends_on": [
      "MC3",
      "MC4"
    ],
    "dod_ref": "module-K precedent + rule 5",
    "title": "disconnect_check.py + the SKILL.md battery list — the registrations",
    "scope": "REQUIRED_FILES rows for assemble_run.py + both test files; the SKILL.md Self-Checks battery list re-enumerated 8->10 (the enumeration-sync ripple; not one of the six MC5 edits)",
    "source_location": "rule 5",
    "parallel_group": "wave-4",
    "blueprint_subset": [],
    "producer": "blueprint-crafting",
    "plan_model_version": "v1"
  },
  {
    "item_id": "MC7",
    "seq": 7,
    "depends_on": [
      "MC1",
      "MC2",
      "MC3",
      "MC4",
      "MC5"
    ],
    "dod_ref": "docs/module-c-proposal.md#§2.5",
    "title": "csr ADR #11 — the landing record",
    "scope": "Context/Decision/Why/Rejected per the §2.5 payload incl. the withdrawn-rulings ledger",
    "source_location": "proposal §2.5",
    "parallel_group": "wave-4",
    "blueprint_subset": [],
    "producer": "blueprint-crafting",
    "plan_model_version": "v1"
  },
  {
    "item_id": "MC8",
    "seq": 8,
    "depends_on": [
      "MC1",
      "MC2",
      "MC3",
      "MC4",
      "MC5",
      "MC6",
      "MC7"
    ],
    "dod_ref": "docs/module-c-proposal.md#§4",
    "title": "End-to-end verification",
    "scope": "battery green incl. the new files (re-enumerated); the six greps; the facade disposition stated; records byte-unchanged; delta ruff-clean under both configs",
    "source_location": "proposal §4",
    "parallel_group": "wave-5",
    "blueprint_subset": [],
    "producer": "blueprint-crafting",
    "plan_model_version": "v1"
  }
]
```
