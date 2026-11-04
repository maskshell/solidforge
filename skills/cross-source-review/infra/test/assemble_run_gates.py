#!/usr/bin/env python3
"""assemble_run_gates.py — MC3: the frame/classifier/envelope test file.

The FIRST half of module C's test matrix (csr ADR #11; the frozen plan's MC3
row; every family maps 1:1 to a pinned clause of docs/module-c-proposal.md
§2.1 — a family skipped is a DoD miss). The SECOND half (dispositions/era/
attestation/fixture families) lives in assemble_run_dispositions_gates.py.

Self-contained (rule 7): pure stdlib. Line-length <=88 (both ruff configs).
"""

import importlib.util
import json
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))  # skills/cross-source-review
ASSEMBLE = os.path.join(ROOT, "infra", "scripts", "assemble_run.py")

_spec = importlib.util.spec_from_file_location("assemble_run", ASSEMBLE)
AR = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(AR)


def _load(path):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


FAILURES = []
PASSES = []


def check(name, ok, detail=""):
    if ok:
        PASSES.append(name)
    else:
        FAILURES.append(f"{name}: {detail}")
    print(f"  {name}: {'PASS' if ok else 'FAIL — ' + detail}")


def expect_error(name, fn, needle):
    try:
        fn()
    except AR.AssembleError as e:
        ok = needle in str(e)
        check(name, ok, f"message {str(e)!r} missing {needle!r}")
        return str(e)
    check(name, False, "no AssembleError raised")
    return ""


def frame_md(
    artifact="/a/b.md",
    authority="/c/d.md",
    cap="**7**.",
    cls="narrow",
    claims=("C1 — first", "C2 — second"),
    span="across 4 domains",
    extra_head="",
):
    return "\n".join(
        [
            "# t",
            "",
            f"- Artifact: `{artifact}` (~90 lines)",
            f"- Authority: `{authority}`" if authority else "- no authority",
            "",
            "## Core claims",
            *(f"- {c}" for c in claims),
            "",
            "## Intake diagnosis (ADR #6)",
            "",
            f"- Span: 6 claims {span}. Classification: **{cls}**. Cut: clean.",
            f"- Route: whole-target{extra_head}",
            f"- Cap: {cap}",
            "",
            "## Run log",
            "",
            "- (none)",
            "",
        ]
    )


def write_run_dir(td, frame, files):
    os.makedirs(td, exist_ok=True)
    with open(os.path.join(td, "frame.md"), "w", encoding="utf-8") as fh:
        fh.write(frame)
    for name, payload in files.items():
        with open(os.path.join(td, name), "w", encoding="utf-8") as fh:
            json.dump(payload, fh)
    return td


def run_build(td, *extra):
    return subprocess.run(
        [sys.executable, ASSEMBLE, td, "--out", os.path.join(td, "out.json"), *extra],
        capture_output=True,
        text=True,
    )


# --- PATH grammar -------------------------------------------------------------
def test_paths():
    print("PATH grammar:")
    td = tempfile.mkdtemp()
    write_run_dir(
        td,
        frame_md(authority=""),
        {
            "round1-findings.json": {"round": 1, "findings": []},
            "round1-dispositions.json": [],
        },
    )
    run_build(td)
    out = _load(os.path.join(td, "out.json"))
    check(
        "absent-authority-empty-string",
        out["authority_ref"] == "",
        f"authority_ref={out['authority_ref']!r}",
    )

    td = tempfile.mkdtemp()
    write_run_dir(td, frame_md(authority=""), {})
    with open(os.path.join(td, "round1-findings.json"), "w") as fh:
        json.dump({"round": 1, "findings": []}, fh)
    with open(os.path.join(td, "round1-dispositions.json"), "w") as fh:
        json.dump([], fh)
    run_build(td)
    out = _load(os.path.join(td, "out.json"))
    check("explicit-empty-authority-accepted", out["authority_ref"] == "")

    # malformed/absent Artifact refuses
    td = tempfile.mkdtemp()
    write_run_dir(
        td,
        frame_md().replace("- Artifact: `/a/b.md` (~90 lines)", "- no artifact line"),
        {},
    )
    r = run_build(td)
    check(
        "absent-artifact-refuses",
        r.returncode == 1 and "Artifact" in r.stderr,
        r.stderr[:120],
    )
    # relative artifact refuses
    td = tempfile.mkdtemp()
    write_run_dir(td, frame_md(artifact="rel/path.md"), {})
    r = run_build(td)
    check(
        "relative-artifact-refuses",
        r.returncode == 1 and "not absolute" in r.stderr,
        r.stderr[:120],
    )
    # absolute-path enforcement (emitted run.json)
    td = tempfile.mkdtemp()
    write_run_dir(
        td,
        frame_md(),
        {
            "round1-findings.json": {"round": 1, "findings": []},
            "round1-dispositions.json": [],
        },
    )
    run_build(td)
    out = _load(os.path.join(td, "out.json"))
    check(
        "emitted-paths-absolute",
        os.path.isabs(out["artifact"]) and os.path.isabs(out["authority_ref"]),
    )


# --- CAP grammar ---------------------------------------------------------------
def test_cap():
    print("CAP grammar:")

    def cap_frame(cap):
        td = tempfile.mkdtemp()
        write_run_dir(
            td,
            frame_md(cap=cap),
            {
                "round1-findings.json": {"round": 1, "findings": []},
                "round1-dispositions.json": [],
            },
        )
        return td

    # the 6/6/7 prose-tail conformers (the fixpoint tolerance)
    for cap, want in (
        ("**6** (wide band's plateau budget 5–7).", 6),
        ("**7** (narrow band's own upper bound).", 7),
    ):
        td = cap_frame(cap)
        run_build(td)
        out = _load(os.path.join(td, "out.json"))
        check(f"cap-tolerance-{want}", out["cap"] == want, f"cap={out['cap']}")
    # the literal `- Cap: ` prefix is the discriminator
    for bad, label in (("6 (mid-line).", "midline"), ("**Cap: 7**", "bare-bold")):
        td = tempfile.mkdtemp()
        write_run_dir(
            td,
            frame_md().replace("- Cap: **7**.", f"- {bad}"),
            {
                "round1-findings.json": {"round": 1, "findings": []},
            },
        )
        r = run_build(td)
        check(
            f"cap-{label}-refuses",
            r.returncode == 1 and "Cap" in r.stderr,
            r.stderr[:120],
        )
    # non-ascii digit refuses (not a traceback)
    td = cap_frame("².")
    r = run_build(td)
    check(
        "cap-nonascii-refuses", r.returncode == 1 and "Cap" in r.stderr, r.stderr[:120]
    )


# --- SPAN grammar ---------------------------------------------------------------
def test_span():
    print("SPAN grammar:")
    td = tempfile.mkdtemp()
    write_run_dir(
        td,
        frame_md(span="across ~4 domains"),
        {
            "round1-findings.json": {"round": 1, "findings": []},
            "round1-dispositions.json": [],
        },
    )
    run_build(td)
    out = _load(os.path.join(td, "out.json"))
    check("span-tilde-tolerated", out.get("span") == 4, f"span={out.get('span')}")


# --- CLAIMS grammar -------------------------------------------------------------
def test_claims():
    print("CLAIMS grammar:")

    def parse(frame):
        td = tempfile.mkdtemp()
        write_run_dir(
            td,
            frame,
            {
                "round1-findings.json": {"round": 1, "findings": []},
                "round1-dispositions.json": [],
            },
        )
        r = run_build(td)
        if r.returncode != 0:
            return None, r.stderr
        return _load(os.path.join(td, "out.json")), ""

    out, _ = parse(frame_md())
    check(
        "claims-tag-retained",
        any("C1 — first" in c for c in out["core_claims"]),
        f"claims={out['core_claims']}",
    )
    out, err = parse(frame_md(claims=()))
    check("zero-bullets-refuse", out is None and "zero" in err, err[:120])
    out, err = parse(frame_md().replace("## Intake diagnosis (ADR #6)", "## XX"))
    check("intake-heading-absent-refuse", out is None, err[:120])
    out, err = parse(frame_md().replace("## Core claims", "## Claims"))
    check("core-heading-absent-refuse", out is None, err[:120])
    # prefix heading matching: suffixed intake heading accepted (the live shape)
    out, err = parse(frame_md())
    check("suffixed-intake-heading-accepted", out is not None, err[:120])


# --- the ONE scan predicate -------------------------------------------------------
def test_classifier():
    print("Scan predicate:")
    check(
        "sidecar-suffix-ignored",
        AR.classify_file("r2-hetero-full.json")[0] == "sidecar-ignored",
    )
    check(
        "prior-ignored", AR.classify_file("round3-prior.json")[0] == "sidecar-ignored"
    )
    check("no-token-ignored", AR.classify_file("round1-anything.json")[0] == "ignored")
    for name in (
        "round1-findings.json",
        "round2-same.json",
        "round3-same-family.json",
        "round4-same-family-findings.json",
        "r5-same-findings.json",
        "r6-findings.json",
    ):
        check(f"same-spelling-{name}", AR.classify_file(name)[0] == "same")
    for name in (
        "round7-hetero.json",
        "round8-hetero-findings.json",
        "r9-hetero.json",
        "r10-hetero-findings.json",
    ):
        check(f"hetero-spelling-{name}", AR.classify_file(name)[0] == "hetero")
    for name in (
        "s1-same-findings.json",
        "s2-hetero.json",
        "same-leg-full-findings.json",
    ):
        check(f"loud-{name}", AR.classify_file(name)[0] == "loud-unknown")
    check(
        "dispositions-routed",
        AR.classify_file("round1-dispositions.json") == ("dispositions", 1),
    )
    check(
        "dispositions-hetero-routed",
        AR.classify_file("r2-dispositions-hetero.json") == ("dispositions", 2),
    )

    # loud-unknown refuses the BUILD (not just the classifier)
    td = tempfile.mkdtemp()
    write_run_dir(td, frame_md(), {"s1-same-findings.json": {"findings": []}})
    r = run_build(td)
    check(
        "seam-dir-refuses-loudly",
        r.returncode == 1 and "loud-unknown" in r.stderr,
        r.stderr[:120],
    )
    # unparseable packet refuses loudly
    td = tempfile.mkdtemp()
    write_run_dir(td, frame_md(), {})
    with open(os.path.join(td, "round1-findings.json"), "w") as fh:
        fh.write("{not json")
    r = run_build(td)
    check(
        "unparseable-refuses",
        r.returncode == 1 and "unparseable" in r.stderr,
        r.stderr[:120],
    )
    # multiple same-family files for one round refuse
    td = tempfile.mkdtemp()
    write_run_dir(
        td,
        frame_md(),
        {
            "round1-findings.json": {"round": 1, "findings": []},
            "r1-same-findings.json": {"round": 1, "findings": []},
        },
    )
    r = run_build(td)
    check(
        "multi-same-file-refuses",
        r.returncode == 1 and "multiple same-family" in r.stderr,
        r.stderr[:120],
    )


# --- the merger contract + envelope ------------------------------------------------
def test_envelope():
    print("Merger contract + envelope:")
    td = tempfile.mkdtemp()
    with open(os.path.join(td, "bare.json"), "w") as fh:
        json.dump([{"defect_id": "a", "action": "fixed", "note": "n"}], fh)
    with open(os.path.join(td, "wrapped.json"), "w") as fh:
        json.dump(
            {
                "round": 1,
                "dispositions": [{"defect_id": "a", "action": "fixed", "note": "n"}],
            },
            fh,
        )
    with open(os.path.join(td, "findings-shaped.json"), "w") as fh:
        json.dump({"round": 1, "findings": []}, fh)
    with open(os.path.join(td, "garbage.json"), "w") as fh:
        fh.write("42")
    e = AR.load_dispositions_file(os.path.join(td, "bare.json"), "bare.json")
    check("merger-bare-array-accepted", len(e) == 1)
    e = AR.load_dispositions_file(os.path.join(td, "wrapped.json"), "w.json")
    check("merger-wrapper-accepted", len(e) == 1)
    expect_error(
        "merger-findings-shaped-refuses",
        lambda: AR.load_dispositions_file(
            os.path.join(td, "findings-shaped.json"), "f.json"
        ),
        "findings-shaped",
    )
    expect_error(
        "merger-garbage-refuses",
        lambda: AR.load_dispositions_file(os.path.join(td, "garbage.json"), "g.json"),
        "dispositions array or wrapper",
    )

    # envelope: bare findings array + knight-creds-shaped wrapper
    td = tempfile.mkdtemp()
    with open(os.path.join(td, "bare.json"), "w") as fh:
        json.dump([{"defect_id": "x"}], fh)
    f, w = AR.extract_findings(os.path.join(td, "bare.json"), "bare.json")
    check("envelope-bare-array", f == [{"defect_id": "x"}])
    with open(os.path.join(td, "kc.json"), "w") as fh:
        json.dump(
            {
                "round": 1,
                "leg": "same",
                "artifact_revision": "r1",
                "findings": [{"defect_id": "y"}],
            },
            fh,
        )
    f, w = AR.extract_findings(os.path.join(td, "kc.json"), "kc.json")
    check("envelope-knightcreds-wrapper", f == [{"defect_id": "y"}])

    # the hetero_degraded/_subtype mapping family
    td = tempfile.mkdtemp()
    write_run_dir(
        td,
        frame_md(),
        {
            "round1-findings.json": {"round": 1, "findings": []},
            "round1-dispositions.json": [],
            "round1-hetero.json": {
                "verdict": "pass",
                "degraded": True,
                "degraded_providers": [
                    {"provider": "p", "subtype": None},
                    {"provider": "q", "subtype": "wall"},
                ],
                "findings": [],
            },
            "round1-dispositions-hetero.json": [],
        },
    )
    run_build(td)
    out = _load(os.path.join(td, "out.json"))
    rec = out["rounds"][0]
    check("degraded-true-from-field", rec["hetero_degraded"] is True)
    check(
        "subtype-first-nonnull",
        rec["hetero_degraded_subtype"] == "wall",
        f"subtype={rec['hetero_degraded_subtype']!r}",
    )
    td = tempfile.mkdtemp()
    write_run_dir(
        td,
        frame_md(),
        {
            "round1-findings.json": {"round": 1, "findings": []},
            "round1-dispositions.json": [],
            "round1-hetero.json": {"verdict": "pass", "findings": []},
            "round1-dispositions-hetero.json": [],
        },
    )
    run_build(td)
    out = _load(os.path.join(td, "out.json"))
    rec = out["rounds"][0]
    check("degraded-false-when-omitted", rec["hetero_degraded"] is False)
    check("subtype-none-when-omitted", rec["hetero_degraded_subtype"] is None)


def main():
    for fn in (
        test_paths,
        test_cap,
        test_span,
        test_claims,
        test_classifier,
        test_envelope,
    ):
        fn()
    print(f"\n{len(PASSES)} pass, {len(FAILURES)} fail (MC3 families)")
    if FAILURES:
        for f in FAILURES:
            print(f"  FAIL: {f}")
        sys.exit(1)
    sys.exit(0)


if __name__ == "__main__":
    main()
