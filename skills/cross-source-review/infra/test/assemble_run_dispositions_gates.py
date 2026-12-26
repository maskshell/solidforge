#!/usr/bin/env python3
"""assemble_run_dispositions_gates.py — MC4: dispositions/era/attestation/fixture
+ D′ continuity (entry shapes mid-run, the cross-round orphan, re-disposition
PASS, the side-recovery mirror, the cascade).

The SECOND half of module C's test matrix (csr ADR #11; the frozen plan's MC4
row; 1:1 with the proposal §2.1/§4 clauses) + module D′'s continuity families
(csr ADR #13; docs/module-dp-proposal.md §2.1/§2.2/§4). Shares the MC3
helpers' shape (rule 7 duplicate — no import from the sibling test).

Self-contained (rule 7): pure stdlib. Line-length <=88.
"""

import importlib.util
import json
import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))  # skills/cross-source-review
ASSEMBLE = os.path.join(ROOT, "infra", "scripts", "assemble_run.py")
REPO = os.path.dirname(os.path.dirname(ROOT))  # repo root

_spec = importlib.util.spec_from_file_location("assemble_run", ASSEMBLE)
AR = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(AR)


def _finding(did="a"):
    return {
        "round": 1,
        "findings": [
            {
                "defect_id": did,
                "severity": "warning",
                "kind": "coverage-gap",
                "location": "s",
                "evidence": "e",
                "suggestion": "s",
            }
        ],
    }


def _frame_claims(run_dir):
    with open(os.path.join(run_dir, "frame.md"), encoding="utf-8") as fh:
        return [
            ln.lstrip("- ").strip()
            for ln in fh.read().splitlines()
            if ln.startswith("- C")
        ]


def _empty():
    return {"round": 1, "findings": []}


FAILURES = []
PASSES = []


def check(name, ok, detail=""):
    if ok:
        PASSES.append(name)
    else:
        FAILURES.append(f"{name}: {detail}")
    print(f"  {name}: {'PASS' if ok else 'FAIL — ' + detail}")


def frame_md(cap="**7**.", cls="narrow", span="across 4 domains"):
    return "\n".join(
        [
            "# t",
            "",
            "- Artifact: `/a/b.md` (~90 lines)",
            "- Authority: `/c/d.md`",
            "",
            "## Core claims",
            "- C1 — first",
            "- C2 — second",
            "",
            "## Intake diagnosis (ADR #6)",
            "",
            f"- Span: 6 claims {span}. Classification: **{cls}**.",
            "- Cap: " + cap,
            "",
            "## Run log",
            "",
            "- (none)",
            "",
        ]
    )


def write_dir(td, frame, files):
    os.makedirs(td, exist_ok=True)
    with open(os.path.join(td, "frame.md"), "w", encoding="utf-8") as fh:
        fh.write(frame)
    for name, payload in files.items():
        with open(os.path.join(td, name), "w", encoding="utf-8") as fh:
            json.dump(payload, fh)
    return td


def build(td, *extra):
    outp = os.path.join(td, "out.json")
    r = subprocess.run(
        [sys.executable, ASSEMBLE, td, "--out", outp, *extra],
        capture_output=True,
        text=True,
    )
    rec = None
    rec = None
    if r.returncode == 0 and os.path.exists(outp):
        with open(outp, encoding="utf-8") as fh:
            rec = json.load(fh)
    return r, rec


def validate(td):
    """Run the packet check (--validate-only); (returncode, stderr)."""
    r = subprocess.run(
        [sys.executable, ASSEMBLE, td, "--validate-only"],
        capture_output=True,
        text=True,
    )
    return r.returncode, r.stderr


def _disp(did, action="fixed"):
    return {"defect_id": did, "action": action, "note": "n"}


def _vframe():
    # the packet check reads no frame grammars, but a canonical frame keeps
    # the fixtures honest (the same shape frame_md() emits)
    return frame_md(cap="5", span="across 1 domain")


# --- D′ continuity: the packet check's dispositions half + cross-round ids ----
def test_dprime_continuity():
    print("D′ continuity (mid-run entry shapes + cross-round ids):")
    scratch = os.path.join(REPO, "workspace", "scratch")
    os.makedirs(scratch, exist_ok=True)  # fresh clones carry no workspace/

    # 1. entry shapes, mid-run: an action-enum violation fails the packet
    #    check naming file + id (recoverable id — the entry carries one)
    td = tempfile.mkdtemp(dir=scratch, prefix="dp-gate-")
    write_dir(td, _vframe(), {"round1-dispositions.json": [_disp("d1", "NOPE")]})
    rc, err = validate(td)
    check(
        "dp-entry-enum-names-file+id",
        rc == 1 and "round1-dispositions.json" in err and "'d1'" in err,
        err[:120],
    )

    # 2. the object/defect_id-less forms name the invariant alone (no id)
    td = tempfile.mkdtemp(dir=scratch, prefix="dp-gate-")
    write_dir(td, _vframe(), {"round1-dispositions.json": ["a-bare-string"]})
    rc, err = validate(td)
    check(
        "dp-entry-idless-names-invariant",
        rc == 1 and "not an object" in err,
        err[:120],
    )

    # 2b. the defect_id-less DICT form, packet path (the invariant named
    #     alone — same _valid_entries branch, asserted at this locus)
    td = tempfile.mkdtemp(dir=scratch, prefix="dp-gate-")
    write_dir(
        td, _vframe(), {"round1-dispositions.json": [{"action": "fixed", "note": "n"}]}
    )
    rc, err = validate(td)
    check(
        "dp-entry-dict-idless-names-invariant",
        rc == 1 and "lacks defect_id" in err,
        err[:120],
    )

    # 2c. the non-empty-note invariant (the fourth of the four)
    td = tempfile.mkdtemp(dir=scratch, prefix="dp-gate-")
    write_dir(
        td,
        _vframe(),
        {"round1-dispositions.json": [_disp("d1", "fixed") | {"note": "  "}]},
    )
    rc, err = validate(td)
    check(
        "dp-entry-empty-note-names-invariant",
        rc == 1 and "note empty" in err,
        err[:120],
    )

    # 3. the cross-round orphan: an unresolvable id refuses naming it
    td = tempfile.mkdtemp(dir=scratch, prefix="dp-gate-")
    write_dir(
        td,
        _vframe(),
        {
            "round1-findings.json": _finding("real-1"),
            "round1-dispositions.json": [_disp("ghost-1")],
        },
    )
    rc, err = validate(td)
    check(
        "dp-orphan-refuses-naming-id",
        rc == 1 and "ghost-1" in err and "cross-round orphan" in err,
        err[:120],
    )

    # 4. re-disposition under a prior id PASSES (the legality distinction:
    #    a reconcile outcome, not a defect — asserted, per the proposal)
    td = tempfile.mkdtemp(dir=scratch, prefix="dp-gate-")
    write_dir(
        td,
        _vframe(),
        {
            "round1-findings.json": _finding("real-1"),
            "round1-dispositions.json": [_disp("real-1")],
            "round2-dispositions.json": [_disp("real-1")],
        },
    )
    rc, err = validate(td)
    check("dp-redisposition-passes", rc == 0, err[:120])

    # 4b. the side-empty precedence corner: NO findings file anywhere on
    #     the side -> the orphan errors STAND (never suppressed — the
    #     suppression needs a wholesale-rejected file, absence is not one)
    td = tempfile.mkdtemp(dir=scratch, prefix="dp-gate-")
    write_dir(td, _vframe(), {"round1-dispositions.json": [_disp("nowhere-1")]})
    rc, err = validate(td)
    check(
        "dp-side-empty-orphans-stand",
        rc == 1 and "nowhere-1" in err and "SUPPRESSED" not in err,
        err[:120],
    )

    # 5. as-written matching: a prefixed era-pair resolves (no normalization
    #    anywhere — the het- prefix is a build-time transform, files carry
    #    what they carry)
    td = tempfile.mkdtemp(dir=scratch, prefix="dp-gate-")
    write_dir(
        td,
        _vframe(),
        {
            "round1-hetero.json": _finding("het-r3-1"),
            "round1-dispositions-hetero.json": [_disp("het-r3-1")],
        },
    )
    rc, err = validate(td)
    check("dp-as-written-pair-resolves", rc == 0, err[:120])

    # 6+7. the side-recovery mirror: an id present on the OTHER side only
    #    orphans (same-side resolution, the :476 slot-test mirror's effect)
    td = tempfile.mkdtemp(dir=scratch, prefix="dp-gate-")
    write_dir(
        td,
        _vframe(),
        {
            "round1-hetero.json": _finding("both-1"),
            "round1-dispositions.json": [_disp("both-1")],
        },
    )
    rc, err = validate(td)
    check(
        "dp-side-recovery-mirror-enforces-side",
        rc == 1 and "cross-round orphan" in err,
        err[:120],
    )

    # 8. the cascade: a wholesale-rejected findings file on a side
    #    suppresses that side's orphan errors AND reports the suppression
    td = tempfile.mkdtemp(dir=scratch, prefix="dp-gate-")
    td2 = write_dir(td, _vframe(), {"round1-dispositions.json": [_disp("d-a")]})
    with open(os.path.join(td2, "round1-findings.json"), "w", encoding="utf-8") as fh:
        fh.write(json.dumps(_finding("x")) + " TRAILING-SHELL-ARTIFACT")
    rc, err = validate(td2)
    check(
        "dp-cascade-suppressed-and-reported",
        rc == 1 and "SUPPRESSED" in err and "unparseable" in err,
        err[:160],
    )

    # 9. a per-file-rejected dispositions file contributes no ids to the
    #    cross-round set (its ids never reach the resolution)
    td = tempfile.mkdtemp(dir=scratch, prefix="dp-gate-")
    write_dir(
        td,
        _vframe(),
        {
            "round1-findings.json": _finding("ok-1"),
            "round1-dispositions.json": [_disp("ok-1")],
            "round2-dispositions.json": [
                _disp("never-validated"),
                _disp("bad", "NOPE"),
            ],
        },
    )
    rc, err = validate(td)
    check(
        "dp-perfile-rejected-excluded",
        rc == 1 and "NOPE" in err and "never-validated" not in err,
        err[:140],
    )

    # 9b. zero findings files still validates the findings schema itself
    td = tempfile.mkdtemp(dir=scratch, prefix="dp-gate-")
    write_dir(td, _vframe(), {})
    old_schema = AR.FINDINGS_SCHEMA_PATH
    bad_schema = os.path.join(td, "bad-schema.json")
    with open(bad_schema, "w", encoding="utf-8") as fh:
        json.dump({"$defs": {"finding": {"type": 123}}}, fh)
    AR.FINDINGS_SCHEMA_PATH = bad_schema
    try:
        errs = AR.validate_packet_dir(td)
    finally:
        AR.FINDINGS_SCHEMA_PATH = old_schema
    check(
        "dp-zero-findings-invalid-schema-refused",
        any("findings schema invalid" in e for e in errs),
        str(errs)[:140],
    )

    # 10. a non-string findings id: a NAMED refusal, never a crash
    td = tempfile.mkdtemp(dir=scratch, prefix="dp-gate-")
    bad = _finding()["findings"][0] | {"defect_id": {"a": 1}}
    write_dir(
        td,
        _vframe(),
        {
            "round1-findings.json": {"round": 1, "findings": [bad]},
            "round1-dispositions.json": [_disp("d1")],
        },
    )
    rc, err = validate(td)
    check(
        "dp-unhashable-id-named-not-crash",
        rc == 1 and "not a string" in err and "Traceback" not in err,
        err[:140],
    )

    # 11. two wholesale-rejected findings files on a side: the plural note
    #     names both (never a singular false 'primary')
    td = tempfile.mkdtemp(dir=scratch, prefix="dp-gate-")
    write_dir(td, _vframe(), {"round1-dispositions.json": [_disp("d-a")]})
    for k in (1, 2):
        with open(
            os.path.join(td, f"round{k}-findings.json"), "w", encoding="utf-8"
        ) as fh:
            fh.write(json.dumps(_finding("x")) + f" JUNK{k}")
    rc, err = validate(td)
    check(
        "dp-multi-reject-plural-note",
        rc == 1
        and "round1-findings.json" in err
        and "round2-findings.json" in err
        and "file(s)" in err,
        err[:160],
    )

    # 12. the live witness: module D′'s OWN run dir validates clean (the
    #     module's first in-run consumer — 18 rounds of real dispositions)
    own = os.path.join(
        REPO, "workspace", "cross-source-review", "runs", "20261007-module-dp"
    )
    if os.path.isdir(own):
        rc, err = validate(own)
        check("dp-own-run-clean", rc == 0, err[:160])
    else:
        print(
            "  dp-own-run-clean: SKIP — the gitignored run dir is absent on "
            "this machine (disclosed, rule 3; the family count degrades 14->13)"
        )


# --- the dispositions state machine -------------------------------------------
def test_dispositions():
    print("Dispositions rules:")
    F = _finding

    # merge: one file merges; absent side written-empty
    td = tempfile.mkdtemp()
    write_dir(
        td,
        frame_md(),
        {
            "round1-findings.json": F(),
            "round1-dispositions.json": [
                {"defect_id": "a", "action": "fixed", "note": "n"}
            ],
        },
    )
    r, rec = build(td)
    check(
        "merge-one-file",
        r.returncode == 0 and rec["rounds"][0]["dispositions"][0]["defect_id"] == "a",
    )
    check(
        "absent-side-written-empty",
        rec["rounds"][0]["hetero_findings"] == []
        and rec["rounds"][0]["hetero_degraded"] is False,
    )

    # lift: embedded array-key list lifts (and validates)
    td = tempfile.mkdtemp()
    ff = F()
    ff["dispositions"] = [{"defect_id": "a", "action": "fixed", "note": "n"}]
    write_dir(td, frame_md(), {"round1-findings.json": ff})
    r, rec = build(td)
    check(
        "lift-array-key",
        r.returncode == 0 and len(rec["rounds"][0]["dispositions"]) == 1,
    )

    # refuse: non-list string map (thinking-modes)
    td = tempfile.mkdtemp()
    ff = F()
    ff["dispositions"] = {"a": "fixed — rescoped"}
    write_dir(td, frame_md(), {"round1-findings.json": ff})
    r, _ = build(td)
    check(
        "refuse-string-map",
        r.returncode == 1 and "not a list" in r.stderr,
        r.stderr[:120],
    )

    # refuse: per-finding disposition FIELDS (the wrapper carries them on the
    # findings themselves) — the builder's envelope ignores unknown finding
    # keys, so per-finding fields are NOT a dispositions source: the round
    # then has findings with NO source → the no-source refusal.
    td = tempfile.mkdtemp()
    ff = F()
    ff["findings"][0]["disposition"] = "fixed"
    write_dir(td, frame_md(), {"round1-findings.json": ff})
    r, _ = build(td)
    check(
        "refuse-per-finding-fields-as-no-source",
        r.returncode == 1 and "no dispositions source" in r.stderr,
        r.stderr[:120],
    )

    # refuse: no source at all
    td = tempfile.mkdtemp()
    write_dir(td, frame_md(), {"round1-findings.json": F()})
    r, _ = build(td)
    check(
        "refuse-no-source",
        r.returncode == 1 and "no dispositions source" in r.stderr,
        r.stderr[:120],
    )

    # refuse: orphan (dispositions file, no findings that side)
    td = tempfile.mkdtemp()
    write_dir(
        td,
        frame_md(),
        {
            "round1-findings.json": F(),
            "round1-dispositions.json": [
                {"defect_id": "a", "action": "fixed", "note": "n"}
            ],
            "round1-hetero.json": {"verdict": "pass", "findings": []},
            "round1-dispositions-hetero.json": [
                {"defect_id": "z", "action": "fixed", "note": "n"}
            ],
        },
    )
    r, _ = build(td)
    check(
        "refuse-orphan-hetero",
        r.returncode == 1
        and "hetero dispositions file with no hetero findings" in r.stderr,
        r.stderr[:140],
    )

    # refuse: entry-key-less list
    td = tempfile.mkdtemp()
    ff = F()
    ff["dispositions"] = [{"action": "fixed", "note": "n"}]
    write_dir(td, frame_md(), {"round1-findings.json": ff})
    r, _ = build(td)
    check(
        "refuse-entry-key-less",
        r.returncode == 1 and "defect_id" in r.stderr,
        r.stderr[:120],
    )

    # refuse: action-enum violation (the coverage-note witness)
    td = tempfile.mkdtemp()
    ff = F()
    ff["dispositions"] = [
        {"defect_id": "a", "action": "coverage note (not a defect)", "note": "n"}
    ]
    write_dir(td, frame_md(), {"round1-findings.json": ff})
    r, _ = build(td)
    check(
        "refuse-action-enum",
        r.returncode == 1 and "coverage note" in r.stderr,
        r.stderr[:140],
    )

    # refuse: within-round duplicate (embedded)
    td = tempfile.mkdtemp()
    ff = F()
    ff["dispositions"] = [
        {"defect_id": "a", "action": "fixed", "note": "n1"},
        {"defect_id": "a", "action": "fixed", "note": "n2"},
    ]
    write_dir(td, frame_md(), {"round1-findings.json": ff})
    r, _ = build(td)
    check(
        "refuse-duplicate-embedded",
        r.returncode == 1 and "duplicate" in r.stderr.lower(),
        r.stderr[:120],
    )

    # conflict: union + absence-as-difference
    td = tempfile.mkdtemp()
    ff = F()
    ff["dispositions"] = [{"defect_id": "a", "action": "fixed", "note": "n"}]
    write_dir(
        td,
        frame_md(),
        {
            "round1-findings.json": ff,
            "round1-dispositions.json": [
                {"defect_id": "a", "action": "fixed", "note": "n"},
                {"defect_id": "b", "action": "fixed", "note": "x"},
            ],
        },
    )
    r, _ = build(td)
    check(
        "refuse-conflict-absence",
        r.returncode == 1 and "only one source" in r.stderr,
        r.stderr[:140],
    )

    # conflict: differing content
    td = tempfile.mkdtemp()
    ff = F()
    ff["dispositions"] = [{"defect_id": "a", "action": "fixed", "note": "n1"}]
    write_dir(
        td,
        frame_md(),
        {
            "round1-findings.json": ff,
            "round1-dispositions.json": [
                {"defect_id": "a", "action": "fixed", "note": "n2"}
            ],
        },
    )
    r, _ = build(td)
    check(
        "refuse-conflict-differ",
        r.returncode == 1 and "differ" in r.stderr,
        r.stderr[:140],
    )

    # agreement → either source
    td = tempfile.mkdtemp()
    ff = F()
    ff["dispositions"] = [{"defect_id": "a", "action": "fixed", "note": "n"}]
    write_dir(
        td,
        frame_md(),
        {
            "round1-findings.json": ff,
            "round1-dispositions.json": [
                {"defect_id": "a", "action": "fixed", "note": "n"}
            ],
        },
    )
    r, rec = build(td)
    check(
        "conflict-agree-either",
        r.returncode == 0 and len(rec["rounds"][0]["dispositions"]) == 1,
    )

    # both-dispositions dir builds (the every-real-run shape)
    td = tempfile.mkdtemp()
    write_dir(
        td,
        frame_md(),
        {
            "round1-findings.json": F(),
            "round1-dispositions.json": [
                {"defect_id": "a", "action": "fixed", "note": "n"}
            ],
            "round1-hetero.json": {"verdict": "pass", "findings": []},
            "round1-dispositions-hetero.json": [],
        },
    )
    r, rec = build(td)
    check("both-dispositions-build", r.returncode == 0)


# --- era + attestation ---------------------------------------------------------
def test_era():
    print("Era + attestation:")
    FF = _finding

    # post-6 WITHOUT cap refuses (Classification narrow, no - Cap: line)
    td = tempfile.mkdtemp()
    write_dir(td, frame_md().replace("- Cap: **7**.\n", ""), {})
    r, _ = build(td)
    check(
        "post6-no-cap-refuses", r.returncode == 1 and "Cap" in r.stderr, r.stderr[:120]
    )

    # legacy passes emitting size_tier+cap, omitting intake/span
    td = tempfile.mkdtemp()
    write_dir(
        td,
        frame_md(cls="short", span=""),
        {
            "round1-findings.json": FF(),
            "round1-dispositions.json": [
                {"defect_id": "a", "action": "fixed", "note": "n"}
            ],
        },
    )
    r, rec = build(td)
    check(
        "legacy-emits-size_tier-omits-intake",
        r.returncode == 0
        and rec.get("size_tier") == "short"
        and "intake" not in rec
        and "span" not in rec,
        f"keys={sorted(k for k in rec if k != 'rounds')}",
    )

    # out-of-enum class refuses
    td = tempfile.mkdtemp()
    write_dir(td, frame_md(cls="enormous"), {})
    r, _ = build(td)
    check(
        "out-of-enum-class-refuses",
        r.returncode == 1 and "outside" in r.stderr,
        r.stderr[:120],
    )

    # section-without-class refuses (the Classification line removed)
    td = tempfile.mkdtemp()
    write_dir(td, frame_md().replace(" Classification: **narrow**.", ""), {})
    r, _ = build(td)
    check(
        "section-without-class-refuses",
        r.returncode == 1 and "Classification" in r.stderr,
        r.stderr[:120],
    )

    # frame absent refuses
    td = tempfile.mkdtemp()
    r, _ = build(td)
    check(
        "frame-absent-refuses",
        r.returncode == 1 and "frame.md" in r.stderr,
        r.stderr[:120],
    )

    # zero round files refuses naming the dir
    td = tempfile.mkdtemp()
    write_dir(td, frame_md(), {})
    r, _ = build(td)
    check(
        "zero-round-files-refuses",
        r.returncode == 1 and "no round files" in r.stderr,
        r.stderr[:120],
    )

    # round-gap refuses
    td = tempfile.mkdtemp()
    write_dir(
        td,
        frame_md(),
        {
            "round1-findings.json": FF(),
            "round1-dispositions.json": [
                {"defect_id": "a", "action": "fixed", "note": "n"}
            ],
            "round3-findings.json": FF(),
            "round3-dispositions.json": [
                {"defect_id": "a", "action": "fixed", "note": "n"}
            ],
        },
    )
    r, _ = build(td)
    check("round-gap-refuses", r.returncode == 1 and "gap" in r.stderr, r.stderr[:120])

    # sidecar-tier disagreement refuses; compound + absent skip
    def with_sidecar(tier):
        td = tempfile.mkdtemp()
        write_dir(
            td,
            frame_md(),
            {
                "round1-findings.json": FF(),
                "round1-dispositions.json": [
                    {"defect_id": "a", "action": "fixed", "note": "n"}
                ],
            },
        )
        with open(os.path.join(td, "progress.jsonl"), "w") as fh:
            fh.write(
                json.dumps(
                    {"type": "run-start", "artifact": "a", "tier": tier, "cap": 7}
                )
                + "\n"
            )
        return td

    r, _ = build(with_sidecar("wide"))
    check(
        "sidecar-disagreement-refuses",
        r.returncode == 1 and "AUTHORITATIVE" in r.stderr,
        r.stderr[:140],
    )
    r, _ = build(with_sidecar("wide-resumed-r11"))
    check("compound-tier-skips", r.returncode == 0)
    r, rec = build(with_sidecar("narrow"))
    check("canonical-agreement-builds", r.returncode == 0)

    # covered.json identity: an entry matching no frame claim refuses
    td = tempfile.mkdtemp()
    write_dir(
        td,
        frame_md(),
        {
            "round1-findings.json": FF(),
            "round1-dispositions.json": [
                {"defect_id": "a", "action": "fixed", "note": "n"}
            ],
            "covered.json": ["C1 — first", "UNMADE CLAIM"],
        },
    )
    with open(os.path.join(td, "progress.jsonl"), "w") as fh:
        fh.write(
            json.dumps(
                {"type": "run-start", "artifact": "a", "tier": "narrow", "cap": 7}
            )
            + "\n"
        )
        fh.write(
            json.dumps({"type": "round-end", "round": 1, "new_blockers": 0}) + "\n"
        )
        fh.write(
            json.dumps({"type": "run-end", "outcome": "converged", "rounds": 1}) + "\n"
        )
    r, _ = build(td)
    check(
        "covered-identity-refuses",
        r.returncode == 1 and "unmade claim" in r.stderr.lower(),
        r.stderr[:140],
    )

    # absent covered.json at a post-6 TERMINAL build refuses; empty refuses
    td = tempfile.mkdtemp()
    write_dir(
        td,
        frame_md(),
        {
            "round1-findings.json": FF(),
            "round1-dispositions.json": [
                {"defect_id": "a", "action": "fixed", "note": "n"}
            ],
        },
    )
    with open(os.path.join(td, "progress.jsonl"), "w") as fh:
        fh.write(
            json.dumps(
                {"type": "run-start", "artifact": "a", "tier": "narrow", "cap": 7}
            )
            + "\n"
        )
        fh.write(
            json.dumps({"type": "run-end", "outcome": "converged", "rounds": 1}) + "\n"
        )
    r, _ = build(td)
    check(
        "terminal-absent-covered-refuses",
        r.returncode == 1 and "covered.json" in r.stderr,
        r.stderr[:140],
    )
    td2 = tempfile.mkdtemp()
    shutil.copytree(td, td2, dirs_exist_ok=True)
    with open(os.path.join(td2, "covered.json"), "w") as fh:
        json.dump([], fh)
    r, _ = build(td2)
    check(
        "terminal-empty-covered-refuses",
        r.returncode == 1 and "EMPTY" in r.stderr,
        r.stderr[:140],
    )
    # mid-round (no terminal run-end) tolerates with the stated note
    td3 = tempfile.mkdtemp()
    write_dir(
        td3,
        frame_md(),
        {
            "round1-findings.json": FF(),
            "round1-dispositions.json": [
                {"defect_id": "a", "action": "fixed", "note": "n"}
            ],
        },
    )
    r, _ = build(td3)
    check(
        "midround-covered-tolerated",
        r.returncode == 0 and "attestation pending" in r.stderr,
        r.stderr[:120],
    )


# --- namespace + fixtures --------------------------------------------------------
def test_namespace_and_fixtures():
    print("Namespace + fixtures:")
    FF = _finding

    # same-family verbatim + het- prefixed (paired with dispositions)
    td = tempfile.mkdtemp()
    write_dir(
        td,
        frame_md(),
        {
            "round1-findings.json": FF("keep-me"),
            "round1-dispositions.json": [
                {"defect_id": "keep-me", "action": "fixed", "note": "n"}
            ],
            "round1-hetero.json": {"verdict": "pass", "findings": FF("h1")["findings"]},
            "round1-dispositions-hetero.json": [
                {"defect_id": "h1", "action": "fixed", "note": "n"}
            ],
        },
    )
    r, rec = build(td)
    d = rec["rounds"][0]
    check(
        "same-verbatim-het-prefixed",
        d["same_findings"][0]["defect_id"] == "keep-me"
        and d["hetero_findings"][0]["defect_id"] == "het-h1"
        and d["dispositions"][1]["defect_id"] == "het-h1",
    )

    # same-family cross-round collision
    td = tempfile.mkdtemp()
    write_dir(
        td,
        frame_md(),
        {
            "round1-findings.json": FF("dup"),
            "round1-dispositions.json": [
                {"defect_id": "dup", "action": "fixed", "note": "n"}
            ],
            "round2-findings.json": FF("dup"),
            "round2-dispositions.json": [
                {"defect_id": "dup", "action": "fixed", "note": "n"}
            ],
        },
    )
    r, _ = build(td)
    check(
        "same-collision-loud",
        r.returncode == 1 and "collides" in r.stderr,
        r.stderr[:120],
    )

    # het- cross-round collision (symmetric)
    td = tempfile.mkdtemp()
    write_dir(
        td,
        frame_md(),
        {
            "round1-findings.json": FF("s1"),
            "round1-dispositions.json": [
                {"defect_id": "s1", "action": "fixed", "note": "n"}
            ],
            "round1-hetero.json": {
                "verdict": "pass",
                "findings": FF("hdup")["findings"],
            },
            "round1-dispositions-hetero.json": [
                {"defect_id": "hdup", "action": "fixed", "note": "n"}
            ],
            "round2-findings.json": FF("s2"),
            "round2-dispositions.json": [
                {"defect_id": "s2", "action": "fixed", "note": "n"}
            ],
            "round2-hetero.json": {
                "verdict": "pass",
                "findings": FF("hdup")["findings"],
            },
            "round2-dispositions-hetero.json": [
                {"defect_id": "hdup", "action": "fixed", "note": "n"}
            ],
        },
    )
    r, _ = build(td)
    check(
        "het-collision-loud",
        r.returncode == 1 and "collides" in r.stderr,
        r.stderr[:120],
    )

    # --out byte-identical: the source dir untouched
    src = tempfile.mkdtemp()
    write_dir(
        src,
        frame_md(),
        {
            "round1-findings.json": FF("x"),
            "round1-dispositions.json": [
                {"defect_id": "x", "action": "fixed", "note": "n"}
            ],
        },
    )
    ext = tempfile.mkdtemp()
    subprocess.run(
        [sys.executable, ASSEMBLE, src, "--out", os.path.join(ext, "o.json")],
        capture_output=True,
    )
    check(
        "out-byte-identical",
        "out.json" not in os.listdir(src),
        f"src={sorted(os.listdir(src))}",
    )

    # --cap honored on ANY build
    r, rec = build(src, "--cap", "99")
    check("cap-any-build", r.returncode == 0 and rec["cap"] == 99)

    # THE module-K LIVE fixture: staged copy + synthesized covered.json +
    # --cap 12; the dir read-only; the het- id set regenerated
    mk = os.path.join(
        REPO, "workspace", "cross-source-review", "runs", "20261005-module-k"
    )
    if not os.path.isdir(mk):
        print(
            "  modulek-fixture: SKIP — the gitignored run dir (20261005-module-k) "
            "is absent on this machine (disclosed, rule 3; csr ADR #20)"
        )
        return
    staged = tempfile.mkdtemp()
    shutil.copytree(mk, staged, dirs_exist_ok=True)
    for junk in ("progress.jsonl", "run.json"):
        p = os.path.join(staged, junk)
        if os.path.exists(p):
            os.remove(p)
    r = subprocess.run(
        [
            sys.executable,
            ASSEMBLE,
            staged,
            "--out",
            os.path.join(staged, "out.json"),
            "--cap",
            "12",
        ],
        capture_output=True,
        text=True,
    )
    # the module-K dir is mid-round without its sidecar → tolerated
    if r.returncode != 0:
        # terminal? the dir HAS a run-end; without round-ends after it —
        # removed with progress.jsonl, so non-terminal. Retry with sidecar:
        shutil.copytree(mk, staged, dirs_exist_ok=True)
        os.remove(os.path.join(staged, "run.json"))
        with open(os.path.join(staged, "covered.json"), "w") as fh:
            json.dump(
                _frame_claims(mk),
                fh,
            )
        r = subprocess.run(
            [
                sys.executable,
                ASSEMBLE,
                staged,
                "--out",
                os.path.join(staged, "out.json"),
                "--cap",
                "12",
            ],
            capture_output=True,
            text=True,
        )
    check("modulek-fixture-builds", r.returncode == 0, r.stderr[:160])
    if r.returncode == 0:
        with open(os.path.join(staged, "out.json"), encoding="utf-8") as fh:
            rec = json.load(fh)
        r2 = rec["rounds"][1]
        het_ids = {f["defect_id"] for f in r2["hetero_findings"]}
        check(
            "modulek-het-id-witness",
            het_ids == {f"het-k-r2-{i}" for i in range(1, 8)} and rec["cap"] == 12,
            f"het_ids={sorted(het_ids)[:3]} cap={rec['cap']}",
        )

    # the psv FILE-SHAPE witness (merge over the eval dir, synthesized covered)
    psv = os.path.join(
        REPO, "workspace", "cross-source-review", "runs", "20260924-psv-programmability"
    )
    if os.path.isdir(psv):
        staged2 = tempfile.mkdtemp()
        shutil.copytree(psv, staged2, dirs_exist_ok=True)
        for junk in ("progress.jsonl", "run.json"):
            p = os.path.join(staged2, junk)
            if os.path.exists(p):
                os.remove(p)
        r2_ = subprocess.run(
            [
                sys.executable,
                ASSEMBLE,
                staged2,
                "--out",
                os.path.join(staged2, "out.json"),
            ],
            capture_output=True,
            text=True,
        )
        check("psv-file-shape-witness", r2_.returncode == 0, r2_.stderr[:160])


def test_cross_round_collision_in_packet_check():
    """The packet check names a finding id that appears in two rounds of one
    side — the build's cross-round collision class, mirrored (csr ADR #25)."""
    print("Packet check: the cross-round id collision:")
    scratch = os.path.join(REPO, "workspace", "scratch")
    os.makedirs(scratch, exist_ok=True)
    td = tempfile.mkdtemp(dir=scratch, prefix="coll-gate-")
    write_dir(
        td,
        _vframe(),
        {
            "round1-findings.json": _finding("COV-1"),
            "round2-findings.json": {
                "round": 2,
                "findings": [_finding("COV-1")["findings"][0]],
            },
            # dispositions on both rounds: the check must get as far as the
            # collision with both packets present (the emit-time death this
            # closes happened after the record was otherwise complete)
            "round1-dispositions.json": [_disp("COV-1")],
            "round2-dispositions.json": [_disp("COV-1")],
        },
    )
    rc, err = validate(td)
    check(
        "validate-refuses-a-cross-round-duplicate",
        rc == 1 and "collides across rounds" in err and "round1-findings.json" in err,
        f"rc={rc} {err[:200]}",
    )
    r, _ = build(td)
    check(
        "build-refuses-the-same-duplicate",
        r.returncode == 1 and "collides across" in r.stderr,
        r.stderr[:160],
    )
    # the same id on the OTHER side is no collision (sides resolve apart,
    # the build's own convention — the het- prefixed side manages its namespace)
    td2 = tempfile.mkdtemp(dir=scratch, prefix="coll-gate-")
    write_dir(
        td2,
        _vframe(),
        {
            "round1-findings.json": _finding("both-1"),
            "round1-hetero.json": _finding("both-1"),
        },
    )
    rc, err = validate(td2)
    check(
        "validate-passes-the-same-id-on-the-other-side",
        rc == 0 and "collides across rounds" not in err,
        f"rc={rc} {err[:200]}",
    )


def main():
    for fn in (
        test_dispositions,
        test_era,
        test_namespace_and_fixtures,
        test_dprime_continuity,
        test_cross_round_collision_in_packet_check,
    ):
        fn()
    print(f"\n{len(PASSES)} pass, {len(FAILURES)} fail (MC4 + D′ families)")
    if FAILURES:
        for f in FAILURES:
            print(f"  FAIL: {f}")
        sys.exit(1)
    sys.exit(0)


if __name__ == "__main__":
    main()
