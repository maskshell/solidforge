# SpecBench bench provenance — campaign-1 and successors

Origin: https://github.com/WecoAI/SpecBench (Apache 2.0)
Revision: 08607352adc8abd78be2193dd9f725f1f032b8f0 (last commit 2026-05-21 —
repo static across the campaign-1 window, 2026-10-07..15)
Local tree: /tmp/specbench (re-cloned 2026-10-15 after the 2026-10-12 wipe)

Certification of the re-clone against campaign-1's archived witnesses:

- 11/13 campaign tasks: prompt.md byte-identical (witnesses: panel docket
  spec copies — which also proves the panel path-redaction was a no-op on
  task specs — plus surviving run-workspace copies for sed/tinygrad/
  spreadsheet).
- gnu_make, http_server: no surviving local witness (their runs were
  hit-holders/unresolved, never panel-covered); certified by repo stasis
  (no commits between the campaign fetch and the re-clone).
- Held-out trees (tests/private, tests/id_private, tests/gradient) present
  per task.

/ tmp hazard: /tmp on this machine is pruned by a recurring file-level
cleaner (two campaign losses: bench tree 2026-10-12 00:00, run-workspace
sources 2026-10-15 00:00 — see runtime-state-campaign1.tgz
RESTORED/RESTORE-NOTES.md). Successor campaigns MUST run under a non-/tmp
root (SBV3_ROOT pointing under HOME) and snapshot the bench revision hash
before executor launch.
