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

    print(f"\n{len(PASSES)} pass, {len(FAILURES)} fail (MR families)")
    if FAILURES:
        for f in FAILURES:
            print(f"  FAIL: {f}")
        sys.exit(1)
    sys.exit(0)


if __name__ == "__main__":
    main()
