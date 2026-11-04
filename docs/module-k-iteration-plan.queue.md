---
queue_version: v1
frozen_at: 2026-10-06
plan_ref: docs/module-k-proposal.md
authority_chain:
  - docs/module-k-proposal.md
status: frozen
---

# Plan Queue — iteration-plan

FROZEN plan interpretation emitted by blueprint-crafting `freeze`. Read-only for the executor; revise only via the Revision Channel (`status` -> `revising` -> edit + queue_version bump -> `status: frozen`). See parallel-development `references/plan-driven-mode.md`.

## Summary (checkpoint view)

8 item(s). DoD source: docs/module-k-proposal.md.

## Items

```json
[
  {
    "item_id": "K1",
    "seq": 1,
    "depends_on": [],
    "dod_ref": "docs/module-k-proposal.md#§2.2 amendment 1 + §1.2",
    "title": "converge.py — the reject branch + the DERIVED collapse",
    "scope": "reject added at the _reconcile_run consumption site (intake FIELD-present + guard-fail -> exit non-zero, pinned message); _resolve_cap guard untouched; the carrier's conditional cap segment collapses to always-declared <M> (DERIVED branch deletes); span-conditional unchanged",
    "source_location": "proposal §2.2 amendment 1, §1.2",
    "parallel_group": "wave-1",
    "blueprint_subset": [],
    "producer": "blueprint-crafting",
    "plan_model_version": "v1"
  },
  {
    "item_id": "K2",
    "seq": 2,
    "depends_on": [],
    "dod_ref": "docs/module-k-proposal.md#§2.1 + §2.3",
    "title": "csr_progress.py — checkpoint subcommand + tier split",
    "scope": "checkpoint <run-dir> pure-reader (FIRST run-start; per-round LAST-WINS dedup; TERMINAL-POSITION run-end; the full pinned output contract incl. five pinned degenerate renders); VALUE_ENUMS; optional note field + registry line; status renders tier <t> (<note>)",
    "source_location": "proposal §2.1, §2.3",
    "parallel_group": "wave-1",
    "blueprint_subset": [],
    "producer": "blueprint-crafting",
    "plan_model_version": "v1"
  },
  {
    "item_id": "K3",
    "seq": 3,
    "depends_on": [
      "K1",
      "K2"
    ],
    "dod_ref": "docs/module-k-proposal.md#§2.1 PARITY + §4",
    "title": "csr_progress_gates.py — the test host",
    "scope": "the ~10-family checkpoint test check; the parity gate (record round k -> one round-end; prong_a-passing fixtures assert (streak>=2)==substantive_converged); registry tests (enum rejection, note acceptance, status note-render)",
    "source_location": "proposal §2.1 PARITY, §2.3, §4",
    "parallel_group": "wave-2",
    "blueprint_subset": [],
    "producer": "blueprint-crafting",
    "plan_model_version": "v1"
  },
  {
    "item_id": "K4",
    "seq": 4,
    "depends_on": [
      "K1"
    ],
    "dod_ref": "docs/module-k-proposal.md#§2.2 amendments 2+4",
    "title": "both harnesses — intake_derived's four-table disposition + the literals",
    "scope": "CASES row deletes; COUNT_INVARIANTS entry deletes; whole COVERAGE_CONTAINS row deletes; coverage_not_contains moves to the reject-path check; three count literals to true referents; the two stale '# the six cap-hygiene fixtures' comments above the CASES tables update (five remain)",
    "source_location": "proposal §2.2 amendments 2+4",
    "parallel_group": "wave-2",
    "blueprint_subset": [],
    "producer": "blueprint-crafting",
    "plan_model_version": "v1"
  },
  {
    "item_id": "K5",
    "seq": 5,
    "depends_on": [
      "K1"
    ],
    "dod_ref": "docs/module-k-proposal.md#§2.2 amendment 3 + §2.1/§2.3 anchors",
    "title": "SKILL.md + schema — four text amendments + the description",
    "scope": ":52 locus line + call narration (iff preconditions carried; the RECONCILE-at-emit sentence lands here); :43 enum+note; :64 row; :54 Emit two-branch clause; the schema description's BOTH clauses",
    "source_location": "proposal §2.2 amendment 3",
    "parallel_group": "wave-2",
    "blueprint_subset": [],
    "producer": "blueprint-crafting",
    "plan_model_version": "v1"
  },
  {
    "item_id": "K6",
    "seq": 6,
    "depends_on": [
      "K1"
    ],
    "dod_ref": "docs/module-k-proposal.md#§2.2 amendments 6+7+9",
    "title": "README + disconnect — census rows + registration",
    "scope": "fixtures README: intake_derived's two table rows flip + the discipline bullet's trigger flips to truthy; disconnect_check's registration description flips (row stays)",
    "source_location": "proposal §2.2 amendments 6+7+9",
    "parallel_group": "wave-2",
    "blueprint_subset": [],
    "producer": "blueprint-crafting",
    "plan_model_version": "v1"
  },
  {
    "item_id": "K7",
    "seq": 7,
    "depends_on": [
      "K1",
      "K2",
      "K3",
      "K4",
      "K5",
      "K6"
    ],
    "dod_ref": "docs/module-k-proposal.md#§2.5 + §2.2 amendment 8",
    "title": "ADR #10 + the four annotation loci",
    "scope": "ADR #10 per the §2.5 payload (incl. the three-locus debt + the census shape count); annotations: ADR #9, ADR #7 both loci, sibling proposal status header, granularity :114; terminal records named, unedited",
    "source_location": "proposal §2.5",
    "parallel_group": "wave-3",
    "blueprint_subset": [],
    "producer": "blueprint-crafting",
    "plan_model_version": "v1"
  },
  {
    "item_id": "K8",
    "seq": 8,
    "depends_on": [
      "K1",
      "K2",
      "K3",
      "K4",
      "K5",
      "K6",
      "K7"
    ],
    "dod_ref": "docs/module-k-proposal.md#§4",
    "title": "End-to-end verification",
    "scope": "battery green; the four-amendment + RECONCILE-sentence grep set; the facade advisory disposition (README/USER_GUIDE/install.md gains checkpoint); records byte-unchanged; delta ruff-clean under BOTH configs; the census shape count re-derived into ADR #10's Context",
    "source_location": "proposal §4",
    "parallel_group": "wave-4",
    "blueprint_subset": [],
    "producer": "blueprint-crafting",
    "plan_model_version": "v1"
  }
]
```
