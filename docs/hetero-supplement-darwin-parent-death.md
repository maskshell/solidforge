# Hetero supplement — darwin-parent-death (vendored record)

Provenance: verbatim copy (below the `---`) of the consumer run's
`workspace/cross-source-review/runs/20261202T230633Z-darwin-parent-death/hetero-supplement/SUPPLEMENT.md`
— gitignored upstream, so the only durable copy would otherwise evaporate.
Copied 2026-12-04. Parent run: csr 20261202T230633Z-darwin-parent-death in the
armed consumer project (`/opt/searxng/kindly-web-search-mcp-server`), same
incident family as pd ADR #78 (the NO_PROXY silent-hang legs).

What this record is evidence OF: the same-family 4-round
substantive_convergence=true verdict (frozen in the parent run.json) missed two
AC-verifiable blockers (r5-d1 README AC9.1 — zero commits touch README in the
change range; r5-d3 test-mapping lane stale) and one bound-attribution desync
(r5-d5/d9) — each mechanically checkable against the repo (git log / table row)
— while the hetero supplement leg caught all of them; dispositions were
remediated same-session in the consumer commit 5636437. Referenced from csr
design-decisions.md ADR #19. Non-authoritative consumer-side record: the
severity and verdict vocabulary is the consumer run's own.

---

# Hetero supplement — post-convergence validation leg (round 5 label)

Provenance: wrapper `hetero_doc_review.py` (solidforge 7ad8016, carries 50d1e26's `--strict-mcp-config` MCP isolation), profile `opendesign-deepseek`, artifact = the converged step doc, authority = SYSTEM_DESIGN.md section 1.7, prior-findings = round4 (hunt-the-misses brief). Wall clock 1331 s (cap 1800, honored from `.env.solidforge`; no explicit `--timeout`), stream 38.4 MB (cap raised 64 MiB → 96 MiB via `HETERO_DOC_MAX_STREAM_BYTES`; the best prior attempt died at 67.1 MB ≈ the old boundary). Root cause of all four degraded attempts now empirically confirmed: the shell `NO_PROXY` allowlist carried deepseek/kimi/bigmodel hosts but not the opendesign host — the exact silent-proxy-hang class the 50d1e26 operator record describes. This leg ran with an invocation-level NO_PROXY bypass; the shell-level fix landed separately. Envelope: `findings-envelope.json` — verdict `rewrite`, `degraded: false`, 9 findings.

## Per-finding disposition

| Finding | Severity | Disposition |
| --- | --- | --- |
| r5-d1 README third R9 document unamended | blocker | SUSTAINED — README Troubleshooting known-limits sentence still claimed the macOS hard-kill limit the watcher closed; breaches AC9.1. Remediated in the same session (README commit; kernel-sentence + known-limits sentence reworded to mirror §1.7). |
| r5-d3 Test Mapping lane not amended | blocker | SUSTAINED — the table's `test_parent_death.py` subsystem row still read "Linux; skipped elsewhere" while AC5.1/AC6.1/AC8.1 gained darwin lanes. Remediated: row now names the darwin watcher counterparts. |
| r5-d5 + r5-d9 0.5 s bound attribution | warning ×2 | SUSTAINED (one root) — Done-when bullet 7 cited the loose Linux bound without naming the acceptance metric against §1.7's tighter darwin reap metric. Remediated: bullet now states the bound, the reap metric, and that the 0.48–0.51 s figure is harness wall time. |
| r5-d2 R7 pattern anchor wording | warning | RECORDED — R7 remains PR_SET_PDEATHSIG-specific; R5/R6 retitled "(Linux, macOS)" carry the darwin clauses. Wording nit ("the Linux R7 arm-check-trust pattern"); design doc left untouched. |
| r5-d4 fork-branch roles implicit | warning | DISPOSED — module docstring and `parent_death.py` (pre-fork comment) carry the roles; the design's pid/session/group preservation clause implies them. |
| r5-d6 worker-start→watcher-armed window | coverage | RECORDED — real ms-scale window (`_spawn_parent_watcher` runs first in `main()`); same residual class as the design's TOCTOU Watch-out entry. Candidate sentence for a future doc pass. |
| r5-d7 ps-helper bound not test-gated | coverage | RECORDED — true; no dedicated case asserts the `ps -o comm=` helper's bound. Aspiration-level. |
| r5-d8 Windows one-shot silence | warning | RECORDED — §1.7 itself is coherent; the step doc's "Windows is unchanged" could answer the natural reader question in one sentence. |

## Verdict reconciliation

Hetero verdict `rewrite` is sustained in part: both blockers and the bound-attribution desync were confirmed against the repo and remediated same-session (three doc files, one commit). The remaining five items are recorded nits/notes — none touches code; the implementation is unaffected. The frozen `run.json` keeps its honest at-the-time degraded record; this supplement upgrades the operational coverage disclosure: the hetero leg is now proven non-degraded end-to-end on this substrate.
