---
queue_version: v1
frozen_at: 2026-10-07
plan_ref: docs/module-j-proposal.md
authority_chain:
  - docs/module-j-proposal.md
status: frozen
---

# Plan Queue — iteration-plan

FROZEN plan interpretation emitted by blueprint-crafting `freeze`. Read-only for the executor; revise only via the Revision Channel (`status` -> `revising` -> edit + queue_version bump -> `status: frozen`). See parallel-development `references/plan-driven-mode.md`.

## Summary (checkpoint view)

5 item(s). DoD source: docs/module-j-proposal.md.

## Items

```json
[
  {
    "item_id": "MJ1",
    "seq": 1,
    "depends_on": [],
    "dod_ref": "docs/module-j-proposal.md#§2.1, §2.2",
    "title": "spawn_prompts.py — the two builders + self-asserts",
    "scope": "same_family_prompt (variable inputs; the kind vocabulary a module constant; claims from the record when built else C's parse_frame :117 — one parser; the REQUIRED corpus, round-1 vacuous truth) + web_verifier_prompt (four data elements + the mode statement; the field mapping pinned, claim text <- evidence) + the self-asserts (four presences; three absences with named detectors — corpus needles, dispositions note strings, the unambiguous-shapes marker vocabulary; the web set)",
    "source_location": "§2.1, §2.2",
    "parallel_group": "wave-1",
    "blueprint_subset": [],
    "producer": "blueprint-crafting",
    "plan_model_version": 1
  },
  {
    "item_id": "MJ2",
    "seq": 2,
    "depends_on": [],
    "dod_ref": "docs/module-j-proposal.md#§2.3",
    "title": "the wrapper's arm-(a) landing + the divergence log",
    "scope": "adversarial_prompt(): the inlined rules; the declared ambient channel; the whole-surface assert (incl. the IFF-conditioned hunt-targets framing); NO behavioral change; the divergence-log row in hetero_doc_review.divergence.md",
    "source_location": "§2.3",
    "parallel_group": "wave-1",
    "blueprint_subset": [],
    "producer": "blueprint-crafting",
    "plan_model_version": 1
  },
  {
    "item_id": "MJ3",
    "seq": 3,
    "depends_on": [
      "MJ1"
    ],
    "dod_ref": "docs/module-j-proposal.md#§2.4",
    "title": "SKILL.md's two pointers + registrations",
    "scope": ":46/:47 builder pointers (hand-assembly retired) — the gates-file registration rides MJ4 (creator registers)",
    "source_location": "§2.4",
    "parallel_group": "wave-2",
    "blueprint_subset": [],
    "producer": "blueprint-crafting",
    "plan_model_version": 1
  },
  {
    "item_id": "MJ4",
    "seq": 4,
    "depends_on": [
      "MJ1"
    ],
    "dod_ref": "docs/module-j-proposal.md#§4",
    "title": "spawn_prompt_gates.py — the family block",
    "scope": "presence families; THREE poisoning cases; the corpus-emptiness discipline at the gate (run-dir fixture); the wrapper-assert families (both framing branches); the registrations (disconnect_check row + battery list; the creator registers); the parse_frame entry pinned against a known-good claims literal",
    "source_location": "§4",
    "parallel_group": "wave-2",
    "blueprint_subset": [],
    "producer": "blueprint-crafting",
    "plan_model_version": 1
  },
  {
    "item_id": "MJ5",
    "seq": 5,
    "depends_on": [
      "MJ1",
      "MJ2",
      "MJ3",
      "MJ4"
    ],
    "dod_ref": "docs/module-j-proposal.md#§2.5",
    "title": "csr ADR #14 + end-to-end",
    "scope": "ADR #14 per §2.5's payload (the number basis stated); the battery green; ruff both configs",
    "source_location": "§2.5, §4",
    "parallel_group": "wave-3",
    "blueprint_subset": [],
    "producer": "blueprint-crafting",
    "plan_model_version": 1
  }
]
```
