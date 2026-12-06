#!/usr/bin/env python3
"""authority_snapshot_gates.py — MB2: module B's test matrix.

Every family maps 1:1 to a pinned clause of docs/module-b-proposal.md §2/§4
(a family skipped for any reason OTHER than an absent gitignored live-witness
fixture is a DoD miss; an absent fixture degrades to a disclosed skip — csr
ADR #20). Self-contained (rule 7): pure stdlib.
"""

import importlib.util
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))  # skills/cross-source-review
REPO = os.path.dirname(os.path.dirname(ROOT))  # the repo root
TOOL = os.path.join(ROOT, "infra", "scripts", "authority_snapshot.py")

_spec = importlib.util.spec_from_file_location("authority_snapshot", TOOL)
AS = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(AS)

FAILURES = []
PASSES = []


def check(name, ok, detail=""):
    if ok:
        PASSES.append(name)
    else:
        FAILURES.append(f"{name}: {detail}")
    print(f"  {name}: {'PASS' if ok else 'FAIL — ' + detail}")


def run_tool(td, *extra):
    return subprocess.run(
        [sys.executable, TOOL, td, *extra], capture_output=True, text=True
    )


def mk_run(registry_rows, artifact="module-x", parent=None):
    td = tempfile.mkdtemp(dir=parent or os.path.join(REPO, "workspace", "scratch"))
    os.makedirs(os.path.join(td, "authority"), exist_ok=True)
    with open(os.path.join(td, "frame.md"), "w", encoding="utf-8") as fh:
        fh.write(
            f"# t\n\n- Artifact: `/a/b/{artifact}.md` (~40 lines)\n\n"
            "## Core claims\n- C1 — first\n\n## Intake diagnosis\n"
        )
    if registry_rows is not None:
        with open(os.path.join(td, "authority", "anchors.json"), "w") as fh:
            json.dump(registry_rows, fh)
    return td


FRAME = "skills/cross-source-review/SKILL.md"


def main():
    os.makedirs(os.path.join(REPO, "workspace", "scratch"), exist_ok=True)

    # --- happy path + byte-determinism x2 ---
    print("Happy path + determinism:")
    td = mk_run(
        [
            {
                "label": "the Frame step",
                "file": FRAME,
                "start": 43,
                "end": 43,
                "expect": "Frame",
            }
        ]
    )
    r = run_tool(td)
    snap = os.path.join(td, "authority", "verification-snapshot.md")
    check("happy-writes", r.returncode == 0 and os.path.exists(snap), r.stderr[:120])
    with open(snap, encoding="utf-8") as fh:
        text1 = fh.read()
    run_tool(td)
    with open(snap, encoding="utf-8") as fh:
        text2 = fh.read()
    check("byte-deterministic-x2", text1 == text2)
    check("title-stem-derived", text1.startswith("# Verification snapshot — module-x"))
    check(
        "regenerate-header-full",
        "Regenerate: python3 skills/cross-source-review/infra/scripts/"
        "authority_snapshot.py"
        in text1
        and os.path.abspath(td) in text1,
    )
    check(
        "region-shape", "## the Frame step" in text1 and f"### {FRAME}:43-43" in text1
    )

    # --- the refusal classes ---
    print("Refusal classes:")
    cases = [
        ("refuse-absent-registry", None, "SELF-CONTAINED"),
        (
            "refuse-unresolvable-file",
            [{"label": "bad", "file": "no/such.md", "start": 1, "end": 2}],
            "does not resolve",
        ),
        (
            "refuse-past-eof",
            [{"label": "eof", "file": FRAME, "start": 99999, "end": 99999}],
            "past the file's EOF",
        ),
        (
            "refuse-start-inversion",
            [{"label": "inv", "file": FRAME, "start": 10, "end": 5}],
            "end>=start",
        ),
        (
            "refuse-zero-start",
            [{"label": "z", "file": FRAME, "start": 0, "end": 5}],
            "start>=1",
        ),
        (
            "refuse-duplicate-label",
            [
                {"label": "dup", "file": FRAME, "start": 43, "end": 43},
                {"label": "dup", "file": FRAME, "start": 52, "end": 52},
            ],
            "duplicate label",
        ),
        (
            "refuse-unknown-key",
            [{"label": "u", "file": FRAME, "start": 43, "end": 43, "bogus": 1}],
            "unknown key",
        ),
        (
            "refuse-missing-key",
            [{"label": "m"}],
            "missing required key",
        ),
        (
            "refuse-expect-fail",
            [
                {
                    "label": "e",
                    "file": FRAME,
                    "start": 43,
                    "end": 43,
                    "expect": "NOT_THERE",
                }
            ],
            "label fidelity",
        ),
    ]
    for name, rows, needle in cases:
        td = mk_run(rows)
        r = run_tool(td)
        check(name, r.returncode == 1 and needle in r.stderr, r.stderr[:120])

    # --- overlapping ranges legal ---
    print("Overlap legality + corpus conformance:")
    td = mk_run(
        [
            {"label": "A", "file": FRAME, "start": 43, "end": 49},
            {"label": "B", "file": FRAME, "start": 46, "end": 52},
        ]
    )
    r = run_tool(td)
    snap = os.path.join(td, "authority", "verification-snapshot.md")
    ok = r.returncode == 0 and os.path.exists(snap)
    if ok:
        with open(snap, encoding="utf-8") as fh:
            txt = fh.read()
        ok = "## A" in txt and "## B" in txt
    check("overlapping-ranges-legal", ok, r.stderr[:120])

    # --- the corpus-conformance case (fixture PINNED to module-B's own dir:
    # its only SKILL.md region is :43-43, which survives MB4's insertion).
    # The fixture is GITIGNORED machine-state — absent on a fresh worktree =>
    # disclosed skip, not a crash (csr ADR #20) ---
    src = os.path.join(
        REPO, "workspace", "cross-source-review", "runs", "20261007-module-b"
    )
    if not os.path.isdir(src):
        print(
            "  corpus-conformance (4 families): SKIP — the gitignored run dir "
            "(20261007-module-b) is absent on this machine (disclosed, rule 3; "
            "csr ADR #20)"
        )
    else:
        staged = mk_run(None)
        shutil.rmtree(staged)
        shutil.copytree(src, staged)
        os.remove(os.path.join(staged, "run.json")) if os.path.exists(
            os.path.join(staged, "run.json")
        ) else None
        # derive the registry from the HAND COPY's REGIONS (the conversion, MB3)
        regions = []
        with open(
            os.path.join(staged, "authority", "gen_snapshot.py"), encoding="utf-8"
        ) as fh:
            body = fh.read()
        import re as _re

        for m in _re.finditer(
            r'\("([^"]+)",\s*(?:"[^"]*"|f"[^"]*"),\s*(\d+),\s*(\d+)\)', body
        ):
            regions.append(
                {
                    "label": m.group(1),
                    "file": _re.search(
                        rf'{m.group(1)}[^"]*"\s*,\s*f?"([^"]+)"', body
                    ).group(1)
                    if False
                    else None,
                    "start": int(m.group(2)),
                    "end": int(m.group(3)),
                }
            )
        # the file column: parse the tuples' second field properly
        tuples = _re.findall(
            r'\("([^"]+)",\s*(?:f"([^"]+)"|"([^"]+)"),\s*(\d+),\s*(\d+)\)', body
        )
        regions = []
        for label, fpath, path, a, b in tuples:
            rel = fpath or path
            if rel is None:
                continue
            rel = rel.replace("{CSR}", "skills/cross-source-review")
            row = {"label": label, "file": rel, "start": int(a), "end": int(b)}
            if "csr-eval" in label:
                row["expect"] = "authority-snapshot"
            regions.append(row)
        with open(os.path.join(staged, "authority", "anchors.json"), "w") as fh:
            json.dump(regions, fh, indent=1)
        r = run_tool(staged)
        snap = os.path.join(staged, "authority", "verification-snapshot.md")
        check("corpus-conformance-structural", r.returncode == 0, r.stderr[:160])
        if r.returncode == 0:
            with open(snap, encoding="utf-8") as fh:
                new = fh.read()
            same_labels = all(f"## {row['label']}" in new for row in regions)
            same_heads = all(
                f"### {row['file']}:{row['start']}-{row['end']}" in new
                for row in regions
            )
            check("conformance-structural-labels+heads", same_labels and same_heads)
            check(
                "conformance-header-differs-by-design",
                "authority_snapshot.py" in new
                and "gen_snapshot.py" not in new.split("\n")[3],
            )
            # fenced bodies vs the CURRENT tree
            bodies_ok = "Frame" in new  # :43-43 still carries the Frame step
            check("conformance-bodies-vs-current-tree", bodies_ok)

    # --- --root: anchored files outside any git repository (csr ADR #24).
    # Inline at main()'s top level — no early return may precede the checks
    # (the earlier draft stranded a group behind one), and the witness below
    # asserts the group EXECUTED, so a future strand fails loudly instead of
    # silently shrinking the battery. ---
    print("--root (no repository):")
    root_before = len(PASSES) + len(FAILURES)
    outside = tempfile.mkdtemp()  # the system temp dir: no repo root above it
    skill_like = os.path.join(outside, "a-skill")
    os.makedirs(os.path.join(skill_like, "references"), exist_ok=True)
    with open(
        os.path.join(skill_like, "references", "theory.md"), "w", encoding="utf-8"
    ) as fh:
        fh.write("axiom one\naxiom two\n")
    td = mk_run(
        [
            {
                "label": "the axioms",
                "file": "references/theory.md",
                "start": 1,
                "end": 2,
                "expect": "axiom two",
            }
        ],
        artifact="no-repo",
        parent=outside,  # outside every repository: no repo root above it
    )
    r = run_tool(td)
    check(
        "without-root-still-refuses-outside-a-repo",
        r.returncode == 2 and "--root" in r.stderr,
        f"rc={r.returncode} {r.stderr[:120]}",
    )
    r = run_tool(td, "--root", skill_like)
    snap = os.path.join(td, "authority", "verification-snapshot.md")
    check("root-writes", r.returncode == 0 and os.path.exists(snap), r.stderr[:160])
    with open(snap, encoding="utf-8") as fh:
        txt = fh.read()
    digest = hashlib.sha256(b"axiom one\naxiom two\n").hexdigest()
    check(
        "root-records-digest-and-regenerate-line",
        f"sha256 {digest}  references/theory.md" in txt
        and f"--root {skill_like}" in txt
        and "## the axioms" in txt
        and "axiom one" in txt,
        txt[:300],
    )
    r2 = run_tool(td, "--root", skill_like)
    with open(snap, encoding="utf-8") as fh:
        check("root-byte-deterministic", r2.returncode == 0 and fh.read() == txt)
    bad = mk_run(
        [{"label": "escape", "file": "../../etc/passwd", "start": 1, "end": 1}],
        artifact="no-repo",
    )
    r = run_tool(bad, "--root", skill_like)
    check(
        "root-refuses-a-path-outside-the-root",
        r.returncode == 1 and "outside the root" in r.stderr,
        f"rc={r.returncode} {r.stderr[:120]}",
    )
    r = run_tool(td, "--root", os.path.join(outside, "no-such-dir"))
    check("root-refuses-a-missing-dir", r.returncode == 2, r.stderr[:120])
    executed = (len(PASSES) + len(FAILURES)) - root_before
    check(
        "root-group-executed",
        executed >= 6,
        f"only {executed} of the six --root families ran (a strand "
        "silently shrank the battery)",
    )
    shutil.rmtree(outside, ignore_errors=True)

    print(f"\n{len(PASSES)} pass, {len(FAILURES)} fail (MB2 families)")
    if FAILURES:
        for f in FAILURES:
            print(f"  FAIL: {f}")
        sys.exit(1)
    sys.exit(0)


if __name__ == "__main__":
    main()
