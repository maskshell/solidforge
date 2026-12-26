#!/usr/bin/env python3
"""Offline public CLI round trips for the review-v2 contract."""

import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
ORIGINAL = "The opening statement contains the exact words in the original review."
REVISED = "The revised statement is deliberately different."


def save(path, obj):
    path.write_text(json.dumps(obj), encoding="utf-8")


def finding(key, severity="blocker"):
    return dict(
        defect_id=key,
        severity=severity,
        kind="contradiction",
        location="intro",
        evidence=ORIGINAL,
    )


class ReviewTrust(unittest.TestCase):
    def cli(self, script, *args, error=None):
        p = subprocess.run(
            [sys.executable, SCRIPTS / (script + ".py"), *args],
            text=True,
            capture_output=True,
        )
        if error is None:
            self.assertEqual(p.returncode, 0, p.stderr)
        else:
            self.assertNotEqual(p.returncode, 0, p.stdout)
            self.assertNotIn("Traceback", p.stderr)
            self.assertIn(error, p.stderr)
        return p.stdout

    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = r = Path(temp.name)
        self.doc = r / "doc.md"
        self.doc.write_text(ORIGINAL)
        self.auth = r / "source.md"
        self.auth.write_text(
            "Opening authority text with a completely separate allegation."
        )
        (r / "claims.txt").write_text("C1 Opening\n", encoding="utf-8")
        (r / "frame.md").write_text(
            f"- Artifact: {self.doc}\n- Authority: {self.auth}\n## Core claims\n- C1 Opening\n## Intake diagnosis\nClassification: **narrow** across 1 domain\n- Cap: 7\n"
        )
        self.cli(
            "csr_progress",
            "append",
            "--file",
            r / "progress.jsonl",
            "--type",
            "run-start",
            "--field",
            "tier=narrow",
            "--field",
            "cap=7",
            "--field",
            "artifact=doc.md",
        )
        self.assertTrue((r / "review-v2.json").is_file())
        self.capture("same")
        save(
            r / "round1-same.json",
            dict(round=1, outcome_axis_respected=True, findings=[]),
        )
        save(r / "round1-dispositions.json", [])

    def capture(self, side, k=1, **kwargs):
        self.cli("review_trust", self.root, "capture", str(k), side, **kwargs)

    def ingest(self, findings, **more):
        data = dict(
            verdict="pass",
            degraded=False,
            coverage=[],
            provider_runs=[dict(name="one", ok=True)],
            findings=findings,
        )
        save(self.root / "result.json", {**data, **more})
        self.cli("ingest_hetero", self.root, self.root / "result.json", "--round", "1")
        save(self.root / "round1-dispositions-hetero.json", [])

    def record(self, **kwargs):
        return self.cli(
            "converge", "build-record", "--input", self.root / "run.json", **kwargs
        )

    def build(self):
        self.cli("assemble_run", self.root)
        return json.loads(self.record())

    def test_snapshot_replay(self):
        save(
            self.root / "round1-same.json",
            dict(round=1, outcome_axis_respected=True, findings=[finding("s")]),
        )
        save(
            self.root / "round1-dispositions.json",
            [dict(defect_id="s", action="fixed", note="revised")],
        )
        self.doc.write_text(REVISED)
        self.capture("same", error="immutable")
        self.capture("hetero")
        self.ingest(
            [dict(finding("a", "coverage"), provider="two")],
            provider_runs=[dict(name="one", ok=True), dict(name="two", ok=True)],
        )
        save(
            self.root / "round1-dispositions-hetero.json",
            [dict(defect_id="a", action="rejected", note="checked coverage")],
        )
        rr = self.build()["rounds"][0]
        self.assertEqual(rr["blockers"], 1)
        self.assertEqual(rr["findings"][1]["provider"], "two")
        self.assertEqual(
            rr["inputs"]["same"]["artifact_sha256"],
            hashlib.sha256(ORIGINAL.encode()).hexdigest(),
        )
        self.assertEqual(rr["hetero_status"], "ok")
        (self.root / "inputs/1-same-artifact.md").write_text(REVISED)
        self.record(error="digest")

    def test_outcomes(self):
        self.assertEqual(self.build()["rounds"][0]["hetero_status"], "not-run")
        self.capture("hetero")
        self.ingest(
            [],
            malformation="no-result",
            verdict="rewrite",
            provider_runs=[dict(name="one", ok=False)],
        )
        rr = self.build()["rounds"][0]
        self.assertEqual(rr["hetero_status"], "failed")
        self.assertIn("no-result", rr["hetero_issue"])
        self.ingest(
            [],
            degraded=True,
            provider_runs=[dict(name="one", ok=False, error_subtype="cap")],
        )
        self.assertEqual(self.build()["rounds"][0]["hetero_status"], "degraded")
        self.ingest(
            [],
            degraded=True,
            provider_runs=[
                dict(name="one", ok=False, error_subtype="cap"),
                dict(name="two", ok=True),
            ],
        )
        self.assertEqual(self.build()["rounds"][0]["hetero_status"], "partial")

    def defect(self, severity="warning"):
        self.capture("hetero")
        self.ingest([finding("d", severity)])
        self.disp = dict(defect_id="d", action="fixed", note="source checked")
        self.packet = self.root / "round1-dispositions-hetero.json"
        save(self.packet, [self.disp])

    def verify(self, method, result, quote=ORIGINAL):
        ref = self.cli(
            "review_trust",
            self.root,
            "evidence",
            "1",
            "d",
            method,
            result,
            "--source",
            "artifact",
            "--quote",
            quote,
        ).strip()
        self.disp["confirmation_ref" if result == "resolved" else "evidence_ref"] = ref
        save(self.packet, [self.disp])

    def test_verification_chain(self):
        self.defect()
        self.cli("assemble_run", self.root, error="evidence_ref")
        self.verify("orchestrator", "holds")
        d = self.build()["rounds"][0]["dispositions"][0]
        self.assertEqual(d["origin"], "different-family-only")
        self.assertEqual(d["verification"]["quote"], ORIGINAL)
        self.disp["action"] = "rejected"
        save(self.packet, [self.disp])
        self.cli("assemble_run", self.root, error="refutation")
        self.verify("second-reader", "refuted")
        self.assertEqual(
            self.build()["rounds"][0]["dispositions"][0]["action"], "rejected"
        )
        self.disp["evidence_ref"] = "../result.json"
        save(self.packet, [self.disp])
        self.cli("assemble_run", self.root, error="evidence/")

    def test_blocker_confirmation(self):
        self.defect("blocker")
        self.verify("orchestrator", "holds")
        self.cli("assemble_run", self.root, error="confirmation_ref")
        self.doc.write_text(REVISED)
        self.capture("revised")
        self.cli(
            "review_trust",
            self.root,
            "evidence",
            "1",
            "d",
            "orchestrator",
            "resolved",
            "--source",
            "artifact",
            "--quote",
            REVISED,
            error="independent",
        )
        self.verify("second-reader", "resolved", REVISED)
        d = self.build()["rounds"][0]["dispositions"][0]
        self.assertNotEqual(
            d["verification"]["artifact_sha256"], d["confirmation"]["artifact_sha256"]
        )
        (self.root / self.disp["confirmation_ref"]).unlink()
        self.record(error="evidence/")

    def test_disclosure_is_not_a_defect(self):
        self.defect("coverage")
        self.cli("assemble_run", self.root, error="disclosure")
        self.disp["action"] = "rejected"
        save(self.packet, [self.disp])
        self.assertNotIn("verification", self.build()["rounds"][0]["dispositions"][0])

    def test_primary_packet_without_round_is_schema_valid(self):
        save(
            self.root / "round1-same.json",
            dict(
                outcome_axis_respected=True,
                execution_trace=[{"kind": "text", "text": "checked claims"}],
                findings=[],
            ),
        )
        result = self.build()
        self.assertEqual(
            result["rounds"][0]["inputs"]["same"]["artifact_sha256"],
            hashlib.sha256(ORIGINAL.encode()).hexdigest(),
        )

    def test_provider_field_in_prior_is_accepted(self):
        save(
            self.root / "round1-same.json",
            dict(
                round=1,
                outcome_axis_respected=True,
                findings=[
                    {
                        **finding("s"),
                        "provider": "same-provider",
                    }
                ],
            ),
        )
        save(
            self.root / "round1-dispositions.json",
            [dict(defect_id="s", action="escalated", note="reviewed")],
        )
        self.assertEqual(self.build()["rounds"][0]["same_source_findings"], 1)

    def test_prior_wrapper_accepts_execution_trace_and_rejects_malformed(self):
        sys.path.insert(0, str(SCRIPTS))
        import hetero_doc_review as wrapper

        value = {
            "round": 1,
            "findings": [],
            "execution_trace": [
                {"kind": "text", "text": "step"},
                {"kind": "tool", "tool": "read", "input_head": "doc"},
            ],
        }
        normalized = wrapper._strict_prior_findings(value)
        self.assertEqual(normalized["round"], 1)
        bad = dict(value)
        bad["execution_trace"] = [{"kind": "text"}]
        with self.assertRaises(ValueError):
            wrapper._strict_prior_findings(bad)

    def test_terminal_v2_requires_or_discloses_claim_audit(self):
        # A v2 record without claims artifacts builds and emits disclosure;
        # once supplied, observations drive coverage.
        save(
            self.root / "round1-same.json",
            dict(round=1, outcome_axis_respected=True, findings=[]),
        )
        self.build()
        audit = json.loads(self.record())
        self.assertIn("claim audit", " ".join(audit["coverage"]).lower())

    def test_claim_audit_record_fields_and_differences_disclosed(self):
        save(
            self.root / "round1-same.json",
            dict(round=1, outcome_axis_respected=True, findings=[]),
        )
        claims = self.root / "claims"
        claims.mkdir()
        ah = hashlib.sha256(ORIGINAL.encode()).hexdigest()
        uh = hashlib.sha256(
            "Opening authority text with a completely separate allegation.".encode()
        ).hexdigest()
        save(
            claims / "blind-map.json",
            {"opening_artifact_sha256": ah, "claims": ["C1 Opening"]},
        )
        save(claims / "shared-map.json", {"claims": ["C1 Opening", "C2 Shared-only"]})
        with open(claims / "observations.jsonl", "w", encoding="utf-8") as fh:
            fh.write(
                json.dumps(
                    {
                        "claim": "C1 Opening",
                        "round": 1,
                        "side": "same",
                        "quote": ORIGINAL,
                        "artifact_sha256": ah,
                        "authority_sha256": uh,
                    }
                )
                + "\n"
            )
        rec = self.build()
        self.assertEqual(rec["claim_audit"]["covered"], ["C1 Opening"])
        self.assertEqual(
            rec["claim_audit"]["map_differences"]["only_shared"], ["C2 Shared-only"]
        )
        self.assertTrue(
            any("claim-map advisory differences" in note for note in rec["coverage"])
        )

    def test_canonical_same_packet_uses_assembler_spellings(self):
        save(
            self.root / "r1-findings.json",
            {"outcome_axis_respected": True, "findings": []},
        )
        (self.root / "round1-same.json").unlink()
        save(self.root / "round1-dispositions.json", [])
        claims = self.root / "claims.txt"
        claims.write_text("C1 Opening\n", encoding="utf-8")
        result = subprocess.run(
            [
                sys.executable,
                str(SCRIPTS / "hetero_doc_review.py"),
                "--artifact",
                str(self.doc),
                "--authority",
                str(self.auth),
                "--claims-file",
                str(claims),
                "--prior-findings",
                "@" + str(self.root / "r1-findings.json"),
                "--run-dir",
                str(self.root),
                "--round-index",
                "1",
                "--dry-run",
            ],
            text=True,
            capture_output=True,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertNotIn("Traceback", result.stderr)
        self.assertTrue((self.root / "round1-prior.json").is_file())

    def test_raw_prior_malformed_is_clean_error(self):
        result = subprocess.run(
            [
                sys.executable,
                str(SCRIPTS / "hetero_doc_review.py"),
                "--artifact",
                str(self.doc),
                "--authority",
                str(self.auth),
                "--claims-file",
                str(self.root / "claims.txt"),
                "--prior-findings",
                "[]",
                "--dry-run",
            ],
            text=True,
            capture_output=True,
        )
        self.assertNotEqual(result.returncode, 0)
        self.assertNotIn("Traceback", result.stderr)
        self.assertIn("error:", result.stderr)

    def test_claim_cli_shared_map_and_observation(self):
        import hashlib as _h

        artifact = (self.root / "inputs/1-same-artifact.md").read_bytes()
        ah = _h.sha256(artifact).hexdigest()
        self.cli(
            "claim_audit",
            "blind-map",
            str(self.root),
            "--claims",
            '["C1 Opening"]',
        )
        self.cli(
            "claim_audit",
            "shared-map",
            str(self.root),
            "--claims",
            '["C1 Opening", "C2 Missing"]',
        )
        uh = _h.sha256(
            "Opening authority text with a completely separate allegation.".encode()
        ).hexdigest()
        self.cli(
            "claim_audit",
            "observation",
            str(self.root),
            "--claim",
            "C1 Opening",
            "--round",
            "1",
            "--side",
            "same",
            "--quote",
            ORIGINAL,
            "--artifact-sha256",
            ah,
            "--authority-sha256",
            uh,
        )
        rec = self.build()
        self.assertEqual(rec["claim_audit"]["covered"], ["C1 Opening"])
        self.assertEqual(
            rec["claim_audit"]["map_differences"]["only_shared"], ["C2 Missing"]
        )

    def test_two_round_v2_claim_coverage_converges_from_observations(self):
        # Round 2 clean + one attributed observation per core claim yields
        # substantive convergence without a hand-authored covered.json.
        self.doc.write_text(ORIGINAL + "\nSecond round text.\n")
        # Keep snapshot definitions immutable by adding round 2 inputs directly.
        r2 = self.root / "inputs"
        (r2 / "2-same-artifact.md").write_text(self.doc.read_text(), encoding="utf-8")
        (r2 / "2-same-authority.md").write_text(self.auth.read_text(), encoding="utf-8")
        (r2 / "2-same.json").write_text(
            json.dumps(
                {
                    "artifact_sha256": hashlib.sha256(
                        self.doc.read_bytes()
                    ).hexdigest(),
                    "authority_sha256": hashlib.sha256(
                        self.auth.read_bytes()
                    ).hexdigest(),
                }
            ),
            encoding="utf-8",
        )
        save(
            self.root / "round2-same.json",
            {"outcome_axis_respected": True, "findings": []},
        )
        save(self.root / "round2-dispositions.json", [])
        # Extend the opening blind map / observations for both rounds.
        claims_dir = self.root / "claims"
        claims_dir.mkdir()
        ah = hashlib.sha256(ORIGINAL.encode()).hexdigest()
        save(
            claims_dir / "blind-map.json",
            {"opening_artifact_sha256": ah, "claims": ["C1 Opening"]},
        )
        save(claims_dir / "shared-map.json", {"claims": ["C1 Opening"]})
        with open(claims_dir / "observations.jsonl", "w", encoding="utf-8") as fh:
            fh.write(
                json.dumps(
                    {
                        "claim": "C1 Opening",
                        "round": 1,
                        "side": "same",
                        "quote": ORIGINAL,
                        "artifact_sha256": ah,
                        "authority_sha256": hashlib.sha256(
                            "Opening authority text with a completely separate allegation.".encode()
                        ).hexdigest(),
                    }
                )
                + "\n"
            )
        check = self.build()
        self.assertIn("C1 Opening", check["claim_audit"]["covered"])
        self.assertTrue(check["substantive_converged"])

    def test_malformed_claim_map_refuses_cleanly(self):
        self.build()
        claims = self.root / "claims"
        claims.mkdir()
        (claims / "blind-map.json").write_text("[]", encoding="utf-8")
        (claims / "shared-map.json").write_text(
            json.dumps({"claims": ["C1 Opening"]}), encoding="utf-8"
        )
        (claims / "observations.jsonl").write_text("", encoding="utf-8")
        self.cli("assemble_run", self.root, error="expected JSON object")

    def test_web_verifier_confirmation_points_to_revised_artifact(self):
        self.defect("blocker")
        self.verify("orchestrator", "holds")
        self.cli("assemble_run", self.root, error="confirmation_ref")
        self.doc.write_text(REVISED)
        self.capture("revised")
        ref = self.cli(
            "review_trust",
            self.root,
            "evidence",
            "1",
            "d",
            "web-verifier",
            "resolved",
            "--source",
            "artifact",
            "--quote",
            REVISED,
            "--fetched-at",
            "2026-12-22T00:00:00Z",
        ).strip()
        self.disp["confirmation_ref"] = ref
        save(self.packet, [self.disp])
        result = self.build()
        self.assertEqual(
            result["rounds"][0]["dispositions"][0]["confirmation"]["method"],
            "web-verifier",
        )

    def test_malformed_v2_finding_refuses_without_traceback(self):
        save(
            self.root / "round1-same.json",
            {
                "outcome_axis_respected": True,
                "findings": [
                    {
                        "severity": "blocker",
                        "kind": "contradiction",
                        "location": "intro",
                        "evidence": ORIGINAL,
                    }
                ],
            },
        )
        self.cli("assemble_run", self.root, error="finding defect_id")

    def test_prior_suggestion_must_be_string(self):
        sys.path.insert(0, str(SCRIPTS))
        import hetero_doc_review as wrapper

        bad = {
            "round": 1,
            "findings": [
                {
                    **finding("s"),
                    "suggestion": 123,
                }
            ],
        }
        with self.assertRaises(ValueError):
            wrapper._strict_prior_findings(bad)

    def test_non_dict_v2_finding_and_corrupt_digest_refuse_cleanly(self):
        save(
            self.root / "round1-same.json",
            {"outcome_axis_respected": True, "findings": ["bad"]},
        )
        self.cli("assemble_run", self.root, error="not an object")
        save(
            self.root / "round1-same.json",
            {"outcome_axis_respected": True, "findings": []},
        )
        (self.root / "inputs/1-same.json").write_text("[]", encoding="utf-8")
        self.cli("assemble_run", self.root, error="invalid input snapshot")

    def test_validate_only_checks_v2_evidence(self):
        self.defect("blocker")
        # Remove evidence while keeping reference in dispositions; validate-only
        # must refuse rather than approving the packet.
        self.disp = dict(
            defect_id="d",
            action="fixed",
            note="stale",
            evidence_ref="evidence/" + "0" * 64 + ".json",
        )
        save(self.packet, [self.disp])
        result = subprocess.run(
            [
                sys.executable,
                str(SCRIPTS / "assemble_run.py"),
                str(self.root),
                "--validate-only",
            ],
            text=True,
            capture_output=True,
        )
        self.assertNotEqual(result.returncode, 0)
        self.assertNotIn("Traceback", result.stderr)

    def test_validate_only_enforces_marker_when_inputs_exist(self):
        (self.root / "review-v2.json").unlink()
        result = subprocess.run(
            [
                sys.executable,
                str(SCRIPTS / "assemble_run.py"),
                str(self.root),
                "--validate-only",
            ],
            text=True,
            capture_output=True,
        )
        self.assertNotEqual(result.returncode, 0)
        self.assertNotIn("Traceback", result.stderr)

    def test_residual_isolation_coverage_note_emitted(self):
        result = subprocess.run(
            [
                sys.executable,
                str(SCRIPTS / "hetero_doc_review.py"),
                "--artifact",
                str(self.doc),
                "--authority",
                str(self.auth),
                "--claims-file",
                str(self.root / "claims.txt"),
                "--profile",
                "deepseek",
                "--progress-file",
                str(self.root / "progress.jsonl"),
                "--prior-findings",
                "@" + str(self.root / "round1-same.json"),
                "--round-index",
                "1",
                "--dry-run",
            ],
            text=True,
            capture_output=True,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        data = json.loads(result.stdout)
        self.assertTrue(
            any("residual isolation" in note for note in data.get("coverage", []))
        )

    def test_null_findings_envelope_refuses_cleanly(self):
        (self.root / "round1-same.json").write_text(
            json.dumps({"outcome_axis_respected": True, "findings": None}),
            encoding="utf-8",
        )
        self.cli("assemble_run", self.root, error="findings must be a JSON array")

    def test_null_dispositions_envelope_refuses_cleanly(self):
        (self.root / "round1-dispositions.json").write_text(
            json.dumps({"dispositions": None}), encoding="utf-8"
        )
        self.cli("assemble_run", self.root, error="dispositions must be a JSON array")

    def test_non_string_id_and_invalid_utf8_refuse_cleanly(self):
        save(
            self.root / "round1-same.json",
            {
                "outcome_axis_respected": True,
                "findings": [
                    {
                        "defect_id": [],
                        "severity": "warning",
                        "kind": "contradiction",
                        "location": "intro",
                        "evidence": ORIGINAL,
                    }
                ],
            },
        )
        self.cli("assemble_run", self.root, error="finding defect_id")
        (self.root / "round1-same.json").write_bytes(b"{\xff}")
        self.cli("assemble_run", self.root, error="unparseable")

    def test_canonical_packet_round_mismatch_refuses(self):
        save(
            self.root / "prior.json",
            {"round": 1, "outcome_axis_respected": True, "findings": []},
        )
        save(
            self.root / "round1-same.json",
            {
                "round": 99,
                "outcome_axis_respected": True,
                "findings": [],
            },
        )
        result = subprocess.run(
            [
                sys.executable,
                str(SCRIPTS / "hetero_doc_review.py"),
                "--artifact",
                str(self.doc),
                "--authority",
                str(self.auth),
                "--claims-file",
                str(self.root / "claims.txt"),
                "--prior-findings",
                "@" + str(self.root / "prior.json"),
                "--run-dir",
                str(self.root),
                "--round-index",
                "1",
                "--dry-run",
            ],
            text=True,
            capture_output=True,
        )
        self.assertNotEqual(result.returncode, 0)
        self.assertNotIn("Traceback", result.stderr)
        self.assertTrue("round" in result.stderr.lower())

    def test_coverage_disposition_rejects_evidence_ref_and_escalation_requires_unresolved_proof(
        self,
    ):
        self.defect("coverage")
        self.disp = dict(
            defect_id="d",
            action="rejected",
            note="disclosure",
            evidence_ref="evidence/" + "0" * 64 + ".json",
        )
        save(self.packet, [self.disp])
        self.cli("assemble_run", self.root, error="disclosure")
        # escalated different-family defect needs unresolved evidence proof
        self.disp = dict(defect_id="d", action="escalated", note="unresolved")
        save(self.packet, [self.disp])
        # coverage cannot be escalated; use warning finding otherwise.
        self.ingest([finding("d", "warning")])
        save(self.packet, [self.disp])
        self.cli("assemble_run", self.root, error="missing evidence_ref")

    def test_claim_observation_bool_round_rejected(self):
        self.build()
        claims = self.root / "claims"
        claims.mkdir()
        ah = hashlib.sha256(ORIGINAL.encode()).hexdigest()
        save(
            claims / "blind-map.json",
            {"opening_artifact_sha256": ah, "claims": ["C1 Opening"]},
        )
        save(claims / "shared-map.json", {"claims": ["C1 Opening"]})
        (claims / "observations.jsonl").write_text(
            json.dumps(
                {
                    "claim": "C1 Opening",
                    "round": True,
                    "side": "same",
                    "quote": ORIGINAL,
                    "artifact_sha256": ah,
                    "authority_sha256": hashlib.sha256(
                        "Opening authority text with a completely separate allegation.".encode()
                    ).hexdigest(),
                }
            )
            + "\n",
            encoding="utf-8",
        )
        self.cli("assemble_run", self.root, error="invalid claim or round")

    def test_prior_rejects_disallowed_envelope_and_canonical_outcome_false(self):
        sys.path.insert(0, str(SCRIPTS))
        import hetero_doc_review as wrapper

        with self.assertRaises(ValueError):
            wrapper._strict_prior_findings(
                {
                    "findings": [],
                    "dispositions": [],
                }
            )
        save(
            self.root / "prior.json",
            {"round": 1, "outcome_axis_respected": True, "findings": []},
        )
        save(
            self.root / "round1-same.json",
            {"round": 1, "outcome_axis_respected": False, "findings": []},
        )
        result = subprocess.run(
            [
                sys.executable,
                str(SCRIPTS / "hetero_doc_review.py"),
                "--artifact",
                str(self.doc),
                "--authority",
                str(self.auth),
                "--claims-file",
                str(self.root / "claims.txt"),
                "--prior-findings",
                "@" + str(self.root / "prior.json"),
                "--run-dir",
                str(self.root),
                "--round-index",
                "1",
                "--dry-run",
            ],
            text=True,
            capture_output=True,
        )
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("outcome_axis_respected", result.stderr)

    def test_malformed_record_and_findings_schema_refuse_cleanly(self):
        self.build()
        run = self.root / "run.json"
        bad_record_schema = self.root / "bad-record-schema.json"
        save(bad_record_schema, {"type": 123})
        r = subprocess.run(
            [
                sys.executable,
                str(SCRIPTS / "converge.py"),
                "build-record",
                "--input",
                str(run),
                "--record-schema",
                str(bad_record_schema),
                "--findings-schema",
                str(
                    Path(__file__).resolve().parents[1]
                    / "schemas"
                    / "doc-findings.schema.json"
                ),
            ],
            capture_output=True,
            text=True,
        )
        self.assertNotEqual(r.returncode, 0)
        self.assertNotIn("Traceback", r.stderr)
        self.assertIn("record schema unreadable", r.stderr)
        bad_findings_schema = self.root / "bad-findings-schema.json"
        bad_findings_schema.write_text("{bad", encoding="utf-8")
        r2 = subprocess.run(
            [
                sys.executable,
                str(SCRIPTS / "converge.py"),
                "build-record",
                "--input",
                str(run),
                "--findings-schema",
                str(bad_findings_schema),
            ],
            capture_output=True,
            text=True,
        )
        self.assertEqual(r2.returncode, 2)
        self.assertNotIn("Traceback", r2.stderr)
        self.assertIn("findings schema not found or unreadable", r2.stderr)

    def test_invalid_findings_schema_semantics_refused(self):
        self.build()
        run = self.root / "run.json"
        bad = self.root / "bad-semantic-schema.json"
        save(bad, [])
        r = subprocess.run(
            [
                sys.executable,
                str(SCRIPTS / "converge.py"),
                "build-record",
                "--input",
                str(run),
                "--findings-schema",
                str(bad),
            ],
            capture_output=True,
            text=True,
        )
        self.assertNotEqual(r.returncode, 0)
        self.assertNotIn("Traceback", r.stderr)
        self.assertIn("findings schema", r.stderr)
        save(bad, {"type": 123})
        r2 = subprocess.run(
            [
                sys.executable,
                str(SCRIPTS / "converge.py"),
                "build-record",
                "--input",
                str(run),
                "--findings-schema",
                str(bad),
            ],
            capture_output=True,
            text=True,
        )
        self.assertNotIn("Traceback", r2.stderr)
        self.assertTrue("invalid" in r2.stderr.lower() or "schema" in r2.stderr.lower())
        save(bad, {"$defs": ["finding"]})
        r3 = subprocess.run(
            [
                sys.executable,
                str(SCRIPTS / "converge.py"),
                "build-record",
                "--input",
                str(run),
                "--findings-schema",
                str(bad),
            ],
            capture_output=True,
            text=True,
        )
        self.assertEqual(r3.returncode, 2)
        self.assertNotIn("Traceback", r3.stderr)
        self.assertIn("$defs", r3.stderr)
        save(bad, {"$defs": {"finding": {"$ref": "#/$defs/nope"}}})
        r4 = subprocess.run(
            [
                sys.executable,
                str(SCRIPTS / "converge.py"),
                "build-record",
                "--input",
                str(run),
                "--findings-schema",
                str(bad),
            ],
            capture_output=True,
            text=True,
        )
        self.assertNotEqual(r4.returncode, 0)
        self.assertNotIn("Traceback", r4.stderr)
        self.assertIn("findings schema invalid", r4.stderr)

    def test_nested_unresolved_ref_rejected_without_findings(self):
        import importlib.util
        import jsonschema

        spec = importlib.util.spec_from_file_location(
            "converge_mod", SCRIPTS / "converge.py"
        )
        cvg = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(cvg)
        schema = {
            "$defs": {
                "finding": {
                    "type": "object",
                    "properties": {"evidence": {"$ref": "#/$defs/missing"}},
                }
            }
        }
        with self.assertRaises(cvg.ConvergeError):
            cvg._validate_findings(
                [],
                cvg._resolve_finding_schema(schema),
                jsonschema.Draft202012Validator,
            )

    def test_walk_refs_skips_literals_and_supports_nested_ids(self):
        import importlib.util
        import jsonschema

        spec = importlib.util.spec_from_file_location(
            "converge_mod", SCRIPTS / "converge.py"
        )
        cvg = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(cvg)
        for schema in (
            {"const": {"$ref": "#/$defs/missing"}},
            {"enum": [{"$ref": "#/$defs/missing"}]},
            {
                "$id": "root.json",
                "properties": {
                    "x": {
                        "$id": "sub.json",
                        "$defs": {"other": {"type": "object"}},
                        "$ref": "#/$defs/other",
                    }
                },
            },
        ):
            cvg._validate_findings(
                [],
                cvg._resolve_finding_schema(schema),
                jsonschema.Draft202012Validator,
            )

    def test_v2_ignores_unbound_covered_json(self):
        covered = ["C1 Opening"]
        (self.root / "covered.json").write_text(json.dumps(covered), encoding="utf-8")
        result = self.build()
        self.assertFalse(result["substantive_converged"])
        self.assertNotIn("core_claims_covered", result)

    def test_failed_hetero_leg_observation_does_not_cover_claim(self):
        # A failed leg may not attest coverage even if its captured snapshot is sound.
        self.capture("hetero")
        self.ingest(
            [],
            malformation="no-result",
            verdict="rewrite",
            provider_runs=[dict(name="one", ok=False)],
        )
        claims = self.root / "claims"
        claims.mkdir()
        ah = hashlib.sha256(ORIGINAL.encode()).hexdigest()
        save(
            claims / "blind-map.json",
            {"opening_artifact_sha256": ah, "claims": ["C1 Opening"]},
        )
        save(claims / "shared-map.json", {"claims": ["C1 Opening"]})
        (claims / "observations.jsonl").write_text(
            json.dumps(
                {
                    "claim": "C1 Opening",
                    "round": 1,
                    "side": "hetero",
                    "quote": ORIGINAL,
                    "artifact_sha256": ah,
                    "authority_sha256": hashlib.sha256(
                        "Opening authority text with a completely separate allegation.".encode()
                    ).hexdigest(),
                }
            )
            + "\n",
            encoding="utf-8",
        )
        self.cli("assemble_run", self.root, error="not successful")

    def test_primary_packet_requires_outcome_axis_true(self):
        save(
            self.root / "round1-same.json",
            {"outcome_axis_respected": False, "findings": []},
        )
        self.cli("assemble_run", self.root, error="outcome_axis_respected")

    def test_durable_preserves_explicit_cap_on_v2_reemit(self):
        from importlib.util import spec_from_file_location, module_from_spec

        path = Path(SCRIPTS) / "durable_record.py"
        spec = spec_from_file_location("durable_record", path)
        module = module_from_spec(spec)
        spec.loader.exec_module(module)
        save(
            self.root / "round1-same.json",
            {"outcome_axis_respected": True, "findings": []},
        )
        self.cli(
            "assemble_run",
            self.root,
            "--cap",
            "12",
        )
        out_dir = self.root / "out"
        out_dir.mkdir()
        dest, _ = module.emit(self.root, str(out_dir), "cap-probe")
        rec = json.loads(Path(dest).read_text(encoding="utf-8"))
        self.assertEqual(rec["cap"], 12)

    def test_missing_primary_and_version(self):
        (self.root / "round1-same.json").unlink()
        self.cli("assemble_run", self.root, error="primary")
        (self.root / "review-v2.json").unlink()
        self.cli("assemble_run", self.root, error="marker")


if __name__ == "__main__":
    unittest.main()
