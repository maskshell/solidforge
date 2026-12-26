---
blueprint_version: v1
frozen_at: 2026-12-22
task: review-trust
status: frozen
---
# Review trust

## Core Use Cases
- UC-1 Replay a review without rewriting history or conflating unsuccessful attempts with clean reviews.
- UC-2 Audit why a defect was fixed, rejected or escalated in document or code review.
- UC-3 Expose missing claims, attested coverage and time spent without claiming correctness.

## Acceptance Criteria
Batch 1
- AC-1 Given a new review, when text changes, verify each finding against the captured leg inputs. Preserve old record readability. — seam: assemble_run / converge build-record
- AC-2 Given multiple providers or an invalid attempt, when ingesting results, preserve provider attribution and distinguish absent, failed, degraded and successful legs. Same-family convergence remains possible and is labelled honestly. — seam: wrapper through record
- AC-3 Given prior context, when spawning, pass only current same-family findings. Reject malformed context. Limit access to judgment material and disclose residual isolation limits. — seam: hetero_doc_review

Batch 2
- AC-4 Given a new different-family-only defect, when fixing require recorded verification; when rejecting require independent refutation; escalate persistent disagreement or authority changes to the human. Exempt coverage disclosures. Preserve sources through durable output. — seam: CSR disposition packet to record
- AC-5 Given an opted-in code review, when adjudicating, apply the same obligations with code-shaped evidence and persist per-finding dispositions. — seam: PD wrapper and loop state to run record

Batch 3
- AC-6 Given a fixed different-family-only Blocker, when closing require independent targeted confirmation of the revision, separate from fresh discovery. Warnings on demand. — seam: CSR/PD validation
- AC-7 Given a fresh claim mapping before shared claims, when comparing, disclose differences as advisory. Derive coverage from attributed observations, not an unbound list. — seam: CSR framing and terminal assembly
- AC-8 Given attempts and dispositions, when emitting, summarize measured time and provenance for human audit, disclose partial data without invented USD or correctness. — seam: durable CSR record / audit report

## Non-Functional Requirements
- Offline deterministic checks. No live provider calls during development. No edits to historical records. Preserve domain separation and document enforcement limits.

## Acceptance-Criteria -> Test Mapping
- AC-1 -> CSR `review_trust_gates.py` snapshot/immutability cases; `convergence_policy_check.py` legacy fixtures.
- AC-2 -> CSR `review_trust_gates.py::test_outcomes` and provider attribution cases; `hetero_doc_guards.py` provider-runs telemetry assertion.
- AC-3 -> CSR `review_trust_gates.py` prior/context closure and canonical-packet cases; `review_trust_gates.py::test_residual_isolation_coverage_note_emitted`; `durable_record_gates.py` residual coverage propagation.
- AC-4 -> CSR `review_trust_gates.py` verification/refutation/evidence cases; `durable_record_gates.py` durable provenance checks.
- AC-5 -> PD `hetero_review_wiring.py` opted-in code-review, pending/apply, schema and convergence-block cases.
- AC-6 -> CSR `review_trust_gates.py::test_blocker_confirmation` and web-verifier confirmation case; PD confirmation digest-separation and revised-artifact cases.
- AC-7 -> CSR `spawn_prompt_gates.py` claim-audit contract/unbound-observation cases and `review_trust_gates.py` claim-map/observation coverage cases.
- AC-8 -> CSR `durable_record_gates.py` audit/time-yield/provenance cases.
