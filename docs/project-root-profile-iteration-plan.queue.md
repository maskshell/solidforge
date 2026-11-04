---
queue_version: v1
frozen_at: 2026-09-23
plan_ref: docs/project-root-profile-proposal.md
authority_chain:
  - docs/project-root-profile-proposal.md
status: frozen
---

# Plan Queue — iteration-plan

FROZEN plan interpretation emitted by blueprint-crafting `freeze`. Read-only for the executor; revise only via the Revision Channel (`status` -> `revising` -> edit + queue_version bump -> `status: frozen`). See parallel-development `references/plan-driven-mode.md`.

## Summary (checkpoint view)

9 item(s). DoD source: docs/project-root-profile-proposal.md.

## Items

```json
[
  {
    "item_id": "P1",
    "seq": 1,
    "depends_on": [],
    "dod_ref": "docs/project-root-profile-proposal.md#§6 intro + §5.1",
    "title": "Wrapper substrate, both wrappers mirrored",
    "scope": "Two-layer resolution, name validation, shape check, shadowing, provider_runs.profile_source, ~14-site text surface — in BOTH wrappers per rule 7",
    "source_location": "proposal §5.1",
    "parallel_group": "wave-1",
    "blueprint_subset": [],
    "producer": "blueprint-crafting",
    "plan_model_version": "v1"
  },
  {
    "item_id": "P2",
    "seq": 2,
    "depends_on": [],
    "dod_ref": "docs/project-root-profile-proposal.md#§3.9 + §6 item 8",
    "title": "arm gitignore entry + repo-root dogfood line",
    "scope": "GITIGNORE_ENTRIES constant gains the entry; repo-root .gitignore dogfood line (git check-ignore -v verifiable); revert path unchanged (C8 verified)",
    "source_location": "proposal §3.9, §5.3",
    "parallel_group": "wave-1",
    "blueprint_subset": [],
    "producer": "blueprint-crafting",
    "plan_model_version": "v1"
  },
  {
    "item_id": "P3",
    "seq": 3,
    "depends_on": [],
    "dod_ref": "docs/project-root-profile-proposal.md#§3.7 + §6 before-run clause",
    "title": "Parity gate in csr disconnect_check.py + fixture matrix",
    "scope": "Seven-step algorithm (tracked-only, structured fields incl. _token_env, pinned .md token regex, degrade paths) + hardcode-guard alignment + one fixture per defect class",
    "source_location": "proposal §3.7, §5.2",
    "parallel_group": "wave-1",
    "blueprint_subset": [],
    "producer": "blueprint-crafting",
    "plan_model_version": "v1"
  },
  {
    "item_id": "P4",
    "seq": 4,
    "depends_on": [
      "P3"
    ],
    "dod_ref": "docs/project-root-profile-proposal.md#§5.3 + §6 green re-run",
    "title": "Data remediation — 8 profile files",
    "scope": "Strip trailer pd x3, add csr qwen-bailian trailer, repoint model-routing.md to install.md in all five csr copies",
    "source_location": "proposal §5.3",
    "parallel_group": "wave-2",
    "blueprint_subset": [],
    "producer": "blueprint-crafting",
    "plan_model_version": "v1"
  },
  {
    "item_id": "P5",
    "seq": 5,
    "depends_on": [
      "P1"
    ],
    "dod_ref": "docs/project-root-profile-proposal.md#§5.2 de-cwd-ing + new cases",
    "title": "Test de-cwd-ing + new wrapper-path cases",
    "scope": "Pin CLAUDE_PROJECT_DIR at the five named csr/pd sites; add the §5.2 case list incl. dry-run source line on bundled",
    "source_location": "proposal §5.2",
    "parallel_group": "wave-2",
    "blueprint_subset": [],
    "producer": "blueprint-crafting",
    "plan_model_version": "v1"
  },
  {
    "item_id": "P6",
    "seq": 6,
    "depends_on": [
      "P1",
      "P3",
      "P4"
    ],
    "dod_ref": "docs/project-root-profile-proposal.md#§5.4",
    "title": "Documentation ripple",
    "scope": "Every §5.4 site incl. both .env.solidforge.example files together, zh hand-edits, divergence.md contract rows, drive-bys (qwen3 successor per 5b06dd3; ADR #5 annotation)",
    "source_location": "proposal §5.4",
    "parallel_group": "wave-3",
    "blueprint_subset": [],
    "producer": "blueprint-crafting",
    "plan_model_version": "v1"
  },
  {
    "item_id": "P7",
    "seq": 7,
    "depends_on": [
      "P6"
    ],
    "dod_ref": "docs/project-root-profile-proposal.md#§5.5",
    "title": "ADRs — pd #72 + csr #8 (dual log)",
    "scope": "Both records per the §5.5 enumeration, cross-referenced; csr #8 lands in csr's own log per the 2026-09-23 dual-log ruling",
    "source_location": "proposal §5.5",
    "parallel_group": "wave-4",
    "blueprint_subset": [],
    "producer": "blueprint-crafting",
    "plan_model_version": "v1"
  },
  {
    "item_id": "P8",
    "seq": 8,
    "depends_on": [
      "P2",
      "P4",
      "P5",
      "P6"
    ],
    "dod_ref": "docs/project-root-profile-proposal.md#§6 items 1-8 + battery clause",
    "title": "End-to-end verification",
    "scope": "Execute §6 items 1-8 (dry-run matrix, live-token materialisation, real arm round-trip) + both batteries + ruff both configs",
    "source_location": "proposal §6",
    "parallel_group": "wave-5",
    "blueprint_subset": [],
    "producer": "blueprint-crafting",
    "plan_model_version": "v1"
  },
  {
    "item_id": "P9",
    "seq": 9,
    "depends_on": [
      "P8"
    ],
    "dod_ref": "docs/project-root-profile-proposal.md#§6 item 9",
    "title": "Dogfood — operator-executed fixture move",
    "scope": "Move qwen-incoai-splash.json to repo root as .llm-provider.qwen-incoai-splash.json, delete both untracked plugin-dir copies, verify both wrappers resolve it",
    "source_location": "proposal §6 item 9, §2.2",
    "parallel_group": "wave-6",
    "blueprint_subset": [],
    "producer": "blueprint-crafting",
    "plan_model_version": "v1"
  }
]
```
