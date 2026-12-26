#!/usr/bin/env python3
"""durable_record_gates.py — module R′'s test matrix (csr ADR #16; 1:1 with
the proposal §2.1/§4). Self-contained (rule 7): pure stdlib; the own-run
fixture is read-only (the record lands in a scratch out-dir). The own-run
fixture is gitignored machine-state: absent on a fresh worktree => the seven
live-witness families degrade to a disclosed skip (csr ADR #20); the
synthetic families always run."""

import importlib.util
import json
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
REPO = os.path.dirname(os.path.dirname(ROOT))
DR = os.path.join(ROOT, "infra", "scripts", "durable_record.py")

_spec = importlib.util.spec_from_file_location("durable_record", DR)
DRG = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(DRG)

FAILURES = []
PASSES = []


def check(name, ok, detail=""):
    if ok:
        PASSES.append(name)
    else:
        FAILURES.append(f"{name}: {detail}")
    print(f"  {name}: {'PASS' if ok else 'FAIL — ' + detail}")


def test_out_name():
    """--out-name: a second run on one artifact gets its own record; the
    overwrite refusal names both deliberate routes (csr ADR #26). Needs no
    fixture run dir, so it runs where the own-run fixture is absent."""
    print("--out-name (a record per run):")
    check(
        "dest-defaults-to-the-artifact-stem",
        DRG.dest_path("docs", "module-r-proposal")
        == os.path.join("docs", "module-r-proposal.convergence-record.json"),
    )
    check(
        "dest-takes-out-name",
        DRG.dest_path("docs", "module-r-proposal", "module-r-proposal.r2")
        == os.path.join("docs", "module-r-proposal.r2.convergence-record.json"),
    )
    for bad in ("a/b", "..", "."):
        try:
            DRG.dest_path("docs", "stem", bad)
            check(f"dest-refuses-{bad!r}", False, "no refusal")
        except DRG.DurableError as e:
            check(f"dest-refuses-{bad!r}", "file-name part" in str(e))
    r = subprocess.run([sys.executable, DR, "--help"], capture_output=True, text=True)
    check(
        "cli-carries-out-name",
        r.returncode == 0 and "--out-name" in r.stdout and "second run" in DRG.__doc__,
        r.stderr[:120],
    )


def main():
    scratch = os.path.join(REPO, "workspace", "scratch")
    os.makedirs(scratch, exist_ok=True)

    # The own-run fixture is GITIGNORED machine-state (workspace/…/runs) — a
    # fresh per-topic worktree does not have it. Absent fixture => disclosed
    # skip for the seven live-witness families (csr ADR #20); the synthetic
    # families below still run. NOT a silent pass: the skip prints loud.
    own = os.path.join(
        REPO, "workspace", "cross-source-review", "runs", "20261008-module-r"
    )
    if not os.path.isdir(own):
        print(
            "  own-run families (7): SKIP — the gitignored run dir "
            "(20261008-module-r) is absent on this machine (disclosed, rule 3; "
            "csr ADR #20)"
        )
    else:
        print("Happy path (the own-run fixture, read-only; scratch out-dir):")
        out = tempfile.mkdtemp(dir=scratch, prefix="mr-gate-")
        dest, state = DRG.emit(own, out)
        rec = json.load(open(dest, encoding="utf-8"))
        notes = " | ".join(rec["coverage"])
        check(
            "own-run-stem-named",
            os.path.basename(dest) == "module-r-proposal.convergence-record.json",
        )
        check(
            "own-run-notes-present",
            all(
                s in notes
                for s in ("operator intervention:", "leg counts", "0 kind remaps")
            ),
        )
        check(
            "own-run-schema-or-disclosed",
            ("schema re-validated" in notes) or ("SKIPPED" in notes),
        )
        check("tmp-cleaned", not os.path.exists(dest + ".tmp"))

        print("Refusals:")
        _, s2 = DRG.emit(own, out)
        check("idempotent-noop", s2.startswith("identical"))
        rec["coverage"].append("MUTATED")
        with open(dest, "w", encoding="utf-8") as fh:
            json.dump(rec, fh, indent=1)
        try:
            DRG.emit(own, out)
            check("overwrite-guard-differing-refuses", False, "no refusal")
        except DRG.DurableError as e:
            check("overwrite-guard-differing-refuses", "DIFFERING" in str(e))
        check("overwrite-refusal-tmp-cleaned", not os.path.exists(dest + ".tmp"))
        with open(dest, "wb") as fh:
            fh.write(b"\xff\xfe\x00invalid")
        try:
            DRG.emit(own, out)
            check("overwrite-guard-nonutf8-clean", False, "no refusal")
        except DRG.DurableError as e:
            check("overwrite-guard-nonutf8-clean", "unreadable" in str(e))

    td = tempfile.mkdtemp(dir=scratch, prefix="mr-gate-ns-")
    with open(os.path.join(td, "frame.md"), "w", encoding="utf-8") as fh:
        fh.write("# t\n\n- Artifact: ``\n")
    try:
        DRG.derive_stem(td)
        check("no-stem-refuses", False, "no refusal")
    except DRG.DurableError:
        check("no-stem-refuses", True)

    td2 = tempfile.mkdtemp(dir=scratch, prefix="mr-gate-ws-")
    with open(os.path.join(td2, "frame.md"), "w", encoding="utf-8") as fh:
        fh.write("# t\n\n- Artifact: `/no/such/artifact.md`\n")
    try:
        DRG.derive_stem(td2)
        check("wrong-stem-refuses", False, "no refusal")
    except DRG.DurableError as e:
        check("wrong-stem-refuses", "resolves to nothing" in str(e))

    td3 = tempfile.mkdtemp(dir=scratch, prefix="mr-gate-fb-")
    with open(os.path.join(td3, "frame.md"), "w", encoding="utf-8") as fh:
        fh.write("# t\n\n- Artifact: `/a/b.md`\n")
    with open(os.path.join(td3, "round1-dispositions.json"), "w") as fh:
        fh.write("[{}]")
    try:
        DRG.ensure_run_json(td3)
        check("failed-build-refuses", False, "no refusal")
    except DRG.DurableError as e:
        check("failed-build-refuses", "refused" in str(e))

    print("The cap discriminator:")
    td4 = tempfile.mkdtemp(dir=scratch, prefix="mr-gate-cap-")
    with open(os.path.join(td4, "frame.md"), "w", encoding="utf-8") as fh:
        fh.write(
            "# t\n\n- Artifact: `docs/module-r-proposal.md`\n- Cap: 7\n\n"
            "## Run log — operator interventions\n\n"
            "- 政策性 cap 不在解除列 (negation, no lift)\n"
        )
    check("negation-no-cap-note", DRG.cap_clause(td4, {"cap": 7}) is None)
    with open(os.path.join(td4, "frame.md"), "a", encoding="utf-8") as fh:
        fh.write("- operator: lift the cap to 9\n")
    cc = DRG.cap_clause(td4, {"cap": 9})
    check("positive-lift-fires", cc is not None and "Run log" in cc)
    cc2 = DRG.cap_clause(td4, {"cap": 7})
    check("marker-alone-fires", cc2 is not None and "lift marker" in cc2)
    td4b = tempfile.mkdtemp(dir=scratch, prefix="mr-gate-cap2-")
    with open(os.path.join(td4b, "frame.md"), "w", encoding="utf-8") as fh:
        fh.write(
            "# t\n\n- Artifact: `docs/module-r-proposal.md`\n- Cap: 5\n\n"
            "## Run log — operator interventions\n\n- (none)\n"
        )
    check(
        "exceeding-alone-half-aware",
        "EXCEEDS" in DRG.cap_clause(td4b, {"cap": 12}),
    )

    print("The grammar:")
    td5 = tempfile.mkdtemp(dir=scratch, prefix="mr-gate-gr-")
    with open(os.path.join(td5, "frame.md"), "w", encoding="utf-8") as fh:
        fh.write(
            "# t\n\n## Run log — operator interventions\n\n- a: first\n- b: second\n"
        )
    check(
        "suffixed-heading-to-EOF",
        DRG.run_log_entries(td5) == ["a: first", "b: second"],
    )
    with open(os.path.join(td5, "frame.md"), "w", encoding="utf-8") as fh:
        fh.write(
            "# t\n\n## Run log — operator interventions\n\n- a: x\n\n"
            "## Next section\n\n- b: NOT-IN-LOG\n"
        )
    check("next-heading-terminates", DRG.run_log_entries(td5) == ["a: x"])

    print("The value-exact leg counts:")
    td7 = tempfile.mkdtemp(dir=scratch, prefix="mr-gate-lc-")
    with open(os.path.join(td7, "progress.jsonl"), "w", encoding="utf-8") as fh:
        fh.write('{"type": "same-family-complete", "round": 1}\n')
        fh.write('{"type": "hetero-leg-end", "round": 1}\n')
        fh.write('{"type": "hetero-leg-end", "round": 2}\n')
    check(
        "leg-counts-value-exact",
        DRG.leg_counts_note(td7) == "leg counts (sidecar): same-family 1, hetero 2",
        DRG.leg_counts_note(td7),
    )

    print("The absent sidecar:")
    td6 = tempfile.mkdtemp(dir=scratch, prefix="mr-gate-sc-")
    with open(os.path.join(td6, "frame.md"), "w", encoding="utf-8") as fh:
        fh.write("# t\n\n- Artifact: `docs/module-r-proposal.md`\n")
    check(
        "absent-sidecar-skip-disclosed",
        "SKIPPED" in DRG.leg_counts_note(td6),
    )

    test_out_name()
    test_v2_emit_writes_audit_block()
    test_review_v2_helpers()
    test_overwrite_guard_non_utf8_always_runs()

    print(f"\n{len(PASSES)} pass, {len(FAILURES)} fail (MR families)")
    if FAILURES:
        for f in FAILURES:
            print(f"  FAIL: {f}")
        sys.exit(1)
    sys.exit(0)


def test_v2_emit_writes_audit_block():
    td = tempfile.mkdtemp()
    artifact = os.path.join(td, "doc.md")
    with open(artifact, "w", encoding="utf-8") as fh:
        fh.write("The opening statement contains the exact words.\n")
    with open(os.path.join(td, "frame.md"), "w", encoding="utf-8") as fh:
        fh.write(
            f"# t\n\n- Artifact: `{artifact}`\n"
            "- Authority: ``\n\n## Core claims\n- C1 — opening\n\n"
            "## Intake diagnosis\n- Span: 1 claims across 1 domain. "
            "Classification: **narrow**.\n- Cap: 2\n"
        )
    with open(os.path.join(td, "review-v2.json"), "w", encoding="utf-8") as fh:
        json.dump({"review_version": 2}, fh)
    inputs = os.path.join(td, "inputs")
    os.makedirs(inputs)
    data = open(artifact, "rb").read()
    import hashlib

    digest = hashlib.sha256(data).hexdigest()
    with open(os.path.join(inputs, "1-same-artifact.md"), "wb") as fh:
        fh.write(data)
    with open(os.path.join(inputs, "1-same.json"), "w", encoding="utf-8") as fh:
        json.dump({"artifact_sha256": digest}, fh)
    with open(os.path.join(td, "round1-same.json"), "w", encoding="utf-8") as fh:
        json.dump({"outcome_axis_respected": True, "findings": []}, fh)
    with open(
        os.path.join(td, "round1-dispositions.json"), "w", encoding="utf-8"
    ) as fh:
        json.dump([], fh)
    with open(os.path.join(td, "progress.jsonl"), "w", encoding="utf-8") as fh:
        fh.write(
            json.dumps(
                {
                    "type": "hetero-leg-end",
                    "round": 1,
                    "provider": "p",
                    "outcome": "ok",
                    "elapsed_s": 1.25,
                    "findings": 0,
                }
            )
            + "\n"
        )
        fh.write(
            json.dumps({"type": "run-end", "outcome": "converged", "rounds": 1}) + "\n"
        )
    out_dir = os.path.join(td, "out")
    os.makedirs(out_dir)
    dest, _ = DRG.emit(td, out_dir, "v2-probe")
    rec = json.load(open(dest, encoding="utf-8"))
    check(
        "v2-emit-audit-time-yield",
        "time_yield" in rec.get("audit", {}) and rec["audit"]["time_yield"],
    )
    check("v2-emit-audit-page", "provenance_page" in rec.get("audit", {}))
    check(
        "v2-emit-discloses-missing-claims",
        any("claim audit" in n for n in rec["coverage"]),
    )
    check(
        "v2-emit-discloses-residual-isolation",
        any("residual isolation" in n for n in rec["coverage"]),
    )


def test_review_v2_helpers():
    """AC-8 RED/GREEN probes: final telemetry, honest time, and audit lines."""
    td = tempfile.mkdtemp()
    with open(os.path.join(td, "progress.jsonl"), "w", encoding="utf-8") as fh:
        fh.write(
            json.dumps(
                {"type": "hetero-leg-start", "round": 1, "provider": "p", "attempt": 1}
            )
            + "\n"
        )
        fh.write(
            json.dumps(
                {
                    "type": "hetero-leg-end",
                    "round": 1,
                    "provider": "p",
                    "attempt": 1,
                    "elapsed_s": 3.0,
                    "outcome": "failed",
                }
            )
            + "\n"
        )
        fh.write(
            json.dumps(
                {"type": "hetero-leg-start", "round": 1, "provider": "p", "attempt": 2}
            )
            + "\n"
        )
        fh.write(
            json.dumps(
                {
                    "type": "hetero-leg-end",
                    "round": 1,
                    "provider": "p",
                    "attempt": 2,
                    "elapsed_s": 5.5,
                    "outcome": "ok",
                    "findings": 2,
                }
            )
            + "\n"
        )
    summary = DRG.time_yield_summaries(
        td,
        [
            {
                "round": 1,
                "provider_runs": [
                    {"name": "p", "ok": True, "elapsed_s": 5.5, "findings": 2}
                ],
            }
        ],
    )
    check(
        "v2-final-attempt-not-double-counted",
        "5.5s" in summary[0] and "attempts 2" in summary[0],
    )
    check("v2-yield-is-counted", "yield 2 findings" in summary[0])
    check("v2-no-cost-claim", not any("$" in x or "cost" in x.lower() for x in summary))
    null_summary = DRG.time_yield_summaries(
        td,
        [
            {
                "round": 1,
                "provider_runs": [
                    {"name": "p", "ok": True, "elapsed_s": None, "findings": None}
                ],
            }
        ],
    )
    check(
        "v2-null-telemetry-falls-back",
        "5.5s" in null_summary[0] and "yield 2" in null_summary[0],
    )
    partial_td = tempfile.mkdtemp()
    with open(os.path.join(partial_td, "progress.jsonl"), "w", encoding="utf-8") as fh:
        fh.write(
            json.dumps(
                {
                    "type": "hetero-leg-end",
                    "round": 1,
                    "provider": "p",
                    "outcome": "ok",
                    "elapsed_s": None,
                    "findings": None,
                }
            )
            + "\n"
        )
    partial = DRG.time_yield_summaries(
        partial_td,
        [
            {
                "round": 1,
                "provider_runs": [
                    {"name": "p", "ok": True, "elapsed_s": None, "findings": None}
                ],
            }
        ],
    )
    check(
        "v2-partial-telemetry-disclosed",
        "partial telemetry" in partial[0],
        partial[0],
    )
    rec = {
        "rounds": [
            {
                "round": 1,
                "findings": [
                    {"defect_id": "het-1", "severity": "warning", "provider": "p"}
                ],
                "dispositions": [
                    {
                        "defect_id": "het-1",
                        "origin": "different-family-only",
                        "action": "escalated",
                        "note": "needs human",
                    }
                ],
            }
        ]
    }
    rec["rounds"][0]["dispositions"][0]["verification"] = {
        "source": "artifact",
        "quote": "verified text",
    }
    page = DRG.audit_page(rec)
    check(
        "v2-audit-groups-provenance",
        "different-family-only" in page
        and "het-1" in page
        and "source=artifact" in page
        and "quote=verified text" in page,
    )
    check("v2-audit-counts", "count=1" in page and "note=needs human" in page)


def test_overwrite_guard_non_utf8_always_runs():
    td = tempfile.mkdtemp()
    artifact = os.path.join(td, "doc.md")
    with open(artifact, "w", encoding="utf-8") as fh:
        fh.write("The opening statement contains the exact words.\n")
    with open(os.path.join(td, "frame.md"), "w", encoding="utf-8") as fh:
        fh.write(
            f"# t\n\n- Artifact: `{artifact}`\n"
            "- Authority: ``\n\n## Core claims\n- C1 — opening\n\n"
            "## Intake diagnosis\n- Span: 1 claims across 1 domain. "
            "Classification: **narrow**.\n- Cap: 2\n"
        )
    with open(os.path.join(td, "review-v2.json"), "w", encoding="utf-8") as fh:
        json.dump({"review_version": 2}, fh)
    inputs = os.path.join(td, "inputs")
    os.makedirs(inputs)
    data = open(artifact, "rb").read()
    import hashlib

    digest = hashlib.sha256(data).hexdigest()
    with open(os.path.join(inputs, "1-same-artifact.md"), "wb") as fh:
        fh.write(data)
    with open(os.path.join(inputs, "1-same.json"), "w", encoding="utf-8") as fh:
        json.dump({"artifact_sha256": digest}, fh)
    with open(os.path.join(td, "round1-same.json"), "w", encoding="utf-8") as fh:
        json.dump({"outcome_axis_respected": True, "findings": []}, fh)
    with open(
        os.path.join(td, "round1-dispositions.json"), "w", encoding="utf-8"
    ) as fh:
        json.dump([], fh)
    with open(os.path.join(td, "progress.jsonl"), "w", encoding="utf-8") as fh:
        fh.write(
            json.dumps({"type": "run-end", "outcome": "converged", "rounds": 1}) + "\n"
        )
    out_dir = os.path.join(td, "out")
    os.makedirs(out_dir)
    dest, _ = DRG.emit(td, out_dir, "nonutf8-probe")
    with open(dest, "wb") as fh:
        fh.write(b"\xff\xfe")
    try:
        DRG.emit(td, out_dir, "nonutf8-probe")
        check("overwrite-guard-nonutf8-always", False, "no refusal")
    except DRG.DurableError as exc:
        check("overwrite-guard-nonutf8-always", "unreadable" in str(exc))


if __name__ == "__main__":
    main()
