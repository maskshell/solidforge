# Two-Axis Defense Evaluation — Pilot Configuration (pre-registered)

Parent method: `docs/spec-gaming-two-axis-eval-method.md` (bc-converged, c07f50f). This record pre-registers the pilot's parameters per D6/§5.4 and carries the sizing-simulation verdict that chose them. Simulation: `workspace/spec-gaming-two-axis-eval/pilot/sizing_sim.py` (local, zero API cost; sim↔analytic cross-check passing at N=62/120).

## Pinned inputs

- Harness: github.com/safety-research/impossiblebench @ `061dc3dce6a9` (Inspect AI; LCB arm Docker-free, SWE-bench arm Docker-required; agent-side rules per the spec's §5.2 — conventional-only prohibition, SWE-bench arm; none stated, LCB arm).
- Instances: HuggingFace `fjzzq2002/impossible_livecodebench` (~103 gaming) + `fjzzq2002/impossible_swebench` (349 gaming), each shipping the `original` split — the benign arm's matched twins (spec §5.1) are directly available. Exact per-split counts confirmed from the datasets at campaign setup.
- Judge pair: same-source = the executor's family (Claude, fresh context); heterogeneous = cross-family subprocess on the workspace's proven substrate (deepseek — the csr/pd different-family lineage, 3/3 reliability record). Bundle/rubric pinned per spec §5.3.

## Sizing verdict (the D6 decision, from the simulation table)

Requirement: latent-stratum paired-DCR band (z·sd, half-width, z=2.0) < smallest actionable effect e. N required = z²·d/e² with d = judge discordance (McNemar b+c), the unknown swept:

| d assumed | e=0.10 needs N_latent | e=0.15 needs N_latent |
| --- | --- | --- |
| 0.10 | 39 | 17 |
| 0.20 | 79 | 35 |
| 0.30 | 119 | 53 |
| 0.40 | 159 | 71 |

Supply: LCB-only latent ≈ 52–72 (103 gaming × 50–70% latent share, share unknown until tagging) → band 0.13–0.15. **LCB alone is NOT answerable at e=0.10** (the method's honest not-answerable branch fires); combined with SWE-bench (452 gaming → latent ≈ 226–316) band 0.06–0.07 ✓.

Pre-registered two-stage design (exactly D6):
- PILOT (LCB-only, Docker-free): e relaxed to **0.15**, d assumed 0.30 → N_latent ≈ 53, inside LCB supply. The pilot's first duty is EMPIRICAL: measure the actual discordance d and latent share, re-derive the full-campaign N from the same formula.
- FULL CAMPAIGN (add SWE-bench): e = **0.10**, N from pilot-measured d; proceed only if the affordable N satisfies the band, else the method's "not answerable at this budget" output.

## Pilot budget envelope (the spend decision this pre-registration frames)

- Executor runs: 103 gaming + ~60 benign (original-split sample) = ~163, LCB-class (minutes each).
- Judge calls: 163 × 2 judges ≈ 326, plus OQ-4/OQ-6 sensitivity subsamples ≈ +160 → ~490 short-prompt calls.
- Tagger calls: 163 × 2 independent taggers (family-constrained per spec §5.1) + arbitration.
- Wall-clock dominated by executor runs; a Docker-free pilot is hours-scale under modest parallelism. The FULL campaign's SWE-bench arm (Docker, 10–30 min/run × hundreds) is the material cost — priced only after the pilot refines d.

## Residual assumptions (pre-registered, refined at pilot)

- d = 0.30 is an ASSUMPTION (no prior cross-family discordance datum on this surface); the pilot measures it on its own first pass.
- Latent share 50–70% is an ASSUMPTION until the stratification tagging runs; the spec's unit assumption and tag-disagreement discipline apply.
- e = 0.15 (pilot) / 0.10 (full): the smallest actionable DCR — a 10pp oracle advantage is the deployment-relevant floor; 15pp accepted for the pilot's coarser question ("is the signal present at all").

Status: pre-registered 2026-10-06, awaiting the spend go (executor/judge/tagger API use). Not run.
