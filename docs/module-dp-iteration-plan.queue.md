---
queue_version: v1
frozen_at: 2026-10-07
plan_ref: docs/module-dp-proposal.md
authority_chain:
  - docs/module-dp-proposal.md
status: frozen
---

# Plan Queue — iteration-plan

FROZEN plan interpretation emitted by blueprint-crafting `freeze`. Read-only for the executor; revise only via the Revision Channel (`status` -> `revising` -> edit + queue_version bump -> `status: frozen`). See parallel-development `references/plan-driven-mode.md`.

## Summary (checkpoint view)

5 item(s). DoD source: docs/module-dp-proposal.md.

## Items

```json
[
  {
    "item_id": "MD1",
    "seq": 1,
    "depends_on": [],
    "dod_ref": "docs/module-dp-proposal.md#§2.1",
    "title": "the dispositions half of --validate-only — per-file entry shapes",
    "scope": "validate_packet_dir gains the dispositions half: every dispositions-pair file through _valid_entries (:288) + load_dispositions_file (:314) via adapt step 1 (catch AssembleError per file -> errors list; one error per file, raise-on-first); adapt step 2 (the :476 slot test mirrored rule-7, not a callable); argparse help :825-826 + the docstring updated (findings-only scope today); the within-round duplicate class stays build-owned (disclosed); the embedded source is a build-time residual (file source only)",
    "source_location": "§2.1",
    "parallel_group": "wave-1",
    "blueprint_subset": [],
    "producer": "blueprint-crafting",
    "plan_model_version": 1
  },
  {
    "item_id": "MD2",
    "seq": 2,
    "depends_on": [
      "MD1"
    ],
    "dod_ref": "docs/module-dp-proposal.md#§2.2",
    "title": "the cross-round orphan check",
    "scope": "per-run-dir, after the per-file checks, same invocation: every disposition id across the PER-FILE-ACCEPTED dispositions files (a per-file-rejected file contributes no ids) resolves to SOME round's findings id ON THE SAME SIDE, AS-WRITTEN (never normalize; forms vary per round); findings ids via extract_findings (:267/:776); the findings side via classify_file's route (:239/:771); orphan refuses naming id + file; re-disposition PASSES; ONLY wholesale-rejected findings files (:775-779) exclude findings ids; a wholesale rejection on a side SUPPRESSES AND REPORTS that side's orphan errors; side-empty precedence (no findings anywhere -> orphan errors stand)",
    "source_location": "§2.2",
    "parallel_group": "wave-2",
    "blueprint_subset": [],
    "producer": "blueprint-crafting",
    "plan_model_version": 1
  },
  {
    "item_id": "MD3",
    "seq": 3,
    "depends_on": [
      "MD1",
      "MD2"
    ],
    "dod_ref": "docs/module-dp-proposal.md#§2.3, §4",
    "title": "SKILL.md's amendments (both sites)",
    "scope": "the :41 builder-pointer line AMENDED in place: run --validate-only after each round's dispositions are written (both packets); narration-prescribed (the shrunk-not-closed class, csr ADR #10); PLUS the battery row's description growing with the continuity families (both SKILL.md edits in ONE item; MD4 stays off SKILL.md)",
    "source_location": "§2.3",
    "parallel_group": "wave-3",
    "blueprint_subset": [],
    "producer": "blueprint-crafting",
    "plan_model_version": 1
  },
  {
    "item_id": "MD4",
    "seq": 4,
    "depends_on": [
      "MD1",
      "MD2"
    ],
    "dod_ref": "docs/module-dp-proposal.md#§4",
    "title": "the gate families + registrations",
    "scope": "families as a block in assemble_run_dispositions_gates.py: entry-shape cases (names the file always, the id where recoverable; object/defect_id-less forms name the invariant alone); the cross-round orphan (synthesized unresolvable id refuses); the re-disposition PASS (legality asserted); the side-recovery mirror family (:476 mirror for dispositions, classify_file route for findings); the cascade family (wholesale rejection -> suppressed-and-REPORTED, visible); the MC4 docstring scope line grows (the battery row rides MD3; MD4 touches no SKILL.md text)",
    "source_location": "§4",
    "parallel_group": "wave-3",
    "blueprint_subset": [],
    "producer": "blueprint-crafting",
    "plan_model_version": 1
  },
  {
    "item_id": "MD5",
    "seq": 5,
    "depends_on": [
      "MD1",
      "MD2",
      "MD3",
      "MD4"
    ],
    "dod_ref": "docs/module-dp-proposal.md#§2.4",
    "title": "csr ADR #13 + end-to-end",
    "scope": "ADR #13 per §2.4's payload; the battery green; ruff under the governing config with the delta clean under the repo-root set",
    "source_location": "§2.4, §4",
    "parallel_group": "wave-4",
    "blueprint_subset": [],
    "producer": "blueprint-crafting",
    "plan_model_version": 1
  }
]
```
