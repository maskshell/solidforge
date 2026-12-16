---
description: Advance a task via a flow pattern — read the flow-pattern catalog, match the task shape, narrate the pick, then run the pattern's first move through the owning skills. Explicit-invocation routing aid; advisory (the catalog raises the prior, the skills' own Scope Guards still govern).
argument-hint: "[task description, or a pattern name FP1-FP7]"
---

# advance — route a task through a named flow pattern

Invocation arguments (substituted by Claude Code — the typed argument string; empty when invoked bare) — the task description or a pattern name on this line is authoritative:

`$ARGUMENTS`

This command is a THIN dispatch shim. It reads the catalog, picks a pattern, narrates the choice, and hands off to the owning skills — it does NOT restate any skill's protocol (the catalog's entries point at the owning skills; their SKILL.md machinery governs from the first instance onward). Routing here is ADVISORY: a mismatched pick is a narrated judgment, not a violation, and an explicit skill invocation by the user always wins over this shim.

## Step 1 — read the catalog

Read `${CLAUDE_PLUGIN_ROOT}/skills/parallel-development/references/flow-patterns.md` in full before picking. It carries the task-shape selection table, the seven pattern entries (FP1–FP7) with per-node decision rights, and the posture section.

## Step 2 — pick and narrate

- If `$ARGUMENTS` names a pattern (FP1–FP7), use it; treat the rest of the argument string as the task description.
- Otherwise pick by the catalog's task-shape table: match the trigger, not the surface wording. When two patterns plausibly fit, prefer the one whose entry conditions are ALL satisfied; if none fits cleanly, say so and proceed with the nearest fit — a narrated nearest-fit beats a silent guess.
- Narrate BEFORE executing: the picked pattern, the runner-up considered, and the one-line reason (the dispatch honesty line — e.g. "FP3 over FP4: citations present but mostly local, so no psv-gate"). This narration is the human's chance to redirect before any skill runs.

## Step 3 — execute the first move

Run the pattern's first instance through the OWNING SKILL's own entry (the Skill tool for the named skill, or the pattern's first move as the catalog entry states). From the first instance onward, the owning skill's SKILL.md protocol governs the loop; this command's job is done — do not re-derive or restate convergence machinery (caps, streaks, gate behavior live in the skills and are enforced there).

- FP6 (ODP 深研自决) requires the posture check FIRST: auto-follow is OFF unless the project declares the posture (project CLAUDE.md or project env, e.g. `FLOW_PATTERN_AUTO_FOLLOW=1`). With the posture absent, run FP6's triage and escalate every decision packet to the human — the pattern still applies, only its auto-follow instances degrade to human review.

## Step 4 — report the handoff

One line: pattern chosen → first skill invoked → where the run's state will be visible (the owning skill's run-progress sidecar or run dir, per that skill's protocol).
