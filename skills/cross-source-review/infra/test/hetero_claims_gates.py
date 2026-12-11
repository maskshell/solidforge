#!/usr/bin/env python3
"""hetero_claims_gates.py — the claims-injection gate (csr ADR #32): the
REQUIRED --claims-file surface + the CORE-CLAIMS ENUMERATION block builder
+ the assert's claims conditioning, mirroring hetero_round_diff_gates.py's
families (determinism / conformance / refusals / truncation / assert-IFF;
rule 7). Offline, NO model call (rule 4). The CLI checks (absent-flag /
missing-file / empty-file refusals) live here beside the prompt families —
ONE gate home for the claims mechanism (the converged proposal §3.4).

  1. determinism — build_claims_block: same claims + authority →
     byte-identical block; adversarial_prompt: same inputs → byte-identical
     text.
  2. conformance (no claims) — claims_lines=None → no CORE-CLAIMS header in
     the assembled text; the whole-surface assert passes with the claims
     build input absent.
  3. conformance (claims) — with claims_lines → the three needles (header /
     floor / quote) present; every claim line verbatim ("- <line>" form);
     the assert passes with the build input true; the block sits AFTER the
     routing paragraph and BEFORE the prior-findings framing (the order
     constraint).
  4. refusals (library) — prepare_claims: missing file raises SystemExit
     naming the path; empty file raises (frame-authoring bug, not a legal
     no-block); no run dir raises (the snapshot attestation obligation).
  5. snapshot — snapshot_claims writes claims-round<k>.md byte-identical to
     the source.
  6. truncation loud fallback — an over-cap enumeration injects the bounded
     first-N digest naming the claims file (never silent); the assert passes
     with claims_truncated=True and RAISES with claims_truncated=False when
     lines are missing from the text.
  7. assert IFF both directions — claims needles in the text with
     claims_lines=None raises; claims_lines given but needles absent raises.
  8. CLI absent-flag refusal — invoking the wrapper WITHOUT --claims-file
     fails non-zero naming the flag (argparse's loud pre-build refusal).

Usage:
    python3 infra/test/hetero_claims_gates.py
"""

import importlib.util
import os
import subprocess
import sys
import tempfile

_TEST_DIR = os.path.dirname(os.path.abspath(__file__))
_SCRIPTS = os.path.join(_TEST_DIR, os.pardir, "scripts")
_WRAPPER = os.path.join(_SCRIPTS, "hetero_doc_review.py")
_SPAWN_PROMPTS = os.path.join(_SCRIPTS, "spawn_prompts.py")

_spec = importlib.util.spec_from_file_location("hetero_doc_review_", _WRAPPER)
mod = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(mod)

_checks = []


def check(name, ok, detail=""):
    _checks.append((name, ok, detail))
    mark = "PASS" if ok else "FAIL"
    line = f"[{mark}] {name}"
    if detail and not ok:
        line += f" — {detail}"
    print(line)


HEADER_NEEDLE = "CORE-CLAIMS ENUMERATION"
FLOOR_NEEDLE = "the FLOOR, not the ceiling"
QUOTE_NEEDLE = "never from the claims block"

CLAIMS = [
    "C1 — the wrapper has no claims parameter today (a content claim).",
    "C2 — the ledger transcribes the ADR (a content claim).",
    "C3 — the flag design mirrors the CLI contract (a content claim).",
]


def write_claims(text_lines):
    td = tempfile.mkdtemp(prefix="cg-")
    path = os.path.join(td, "claims.txt")
    with open(path, "w", encoding="utf-8") as fh:
        fh.write("\n".join(text_lines) + "\n")
    return td, path


def routing_and_prior_positions(text):
    return text.find("Repo-state routing"), text.find("already found")


def main():
    art = "/tmp/nonexistent-artifact-for-gates.md"

    # Family 1 — determinism.
    b1 = mod.build_claims_block(CLAIMS, "some authority ref")
    b2 = mod.build_claims_block(CLAIMS, "some authority ref")
    check(
        "determinism: build_claims_block byte-identical",
        b1 == b2,
        "same inputs produced different blocks",
    )
    p1 = mod.adversarial_prompt(art, "auth", round_no=1, claims_lines=CLAIMS)
    p2 = mod.adversarial_prompt(art, "auth", round_no=1, claims_lines=CLAIMS)
    check(
        "determinism: adversarial_prompt byte-identical",
        p1 == p2,
        "same inputs produced different prompts",
    )

    # Family 2 — conformance (no claims).
    p_none = mod.adversarial_prompt(art, "auth", round_no=1)
    check(
        "conformance: no claims → no header needle",
        HEADER_NEEDLE not in p_none,
        "claims block leaked into a claim-less prompt",
    )
    try:
        mod._assert_adversarial_prompt(p_none, None, claims_lines=None)
        check("conformance: assert passes with claims absent", True)
    except ValueError as e:
        check("conformance: assert passes with claims absent", False, str(e))

    # Family 3 — conformance (claims): needles + verbatim + order.
    p_claims = mod.adversarial_prompt(
        art, "auth", round_no=1, claims_lines=CLAIMS, prior_findings=[{"a": 1}]
    )
    ok = all(n in p_claims for n in (HEADER_NEEDLE, FLOOR_NEEDLE, QUOTE_NEEDLE))
    check("conformance: three claims needles present", ok)
    ok = all(f"- {ln}" in p_claims for ln in CLAIMS)
    check("conformance: every claim line verbatim", ok)
    r_pos, p_pos = routing_and_prior_positions(p_claims)
    h_pos = p_claims.find(HEADER_NEEDLE)
    check(
        "conformance: order routing < claims < prior-findings",
        0 <= r_pos < h_pos < p_pos,
        f"routing@{r_pos} claims@{h_pos} prior@{p_pos}",
    )
    check(
        "conformance: empty-authority branch",
        "no authority declared" in mod.build_claims_block(CLAIMS, ""),
        "empty authority did not take the self-contained arm",
    )
    try:
        mod._assert_adversarial_prompt(
            p_claims, [{"a": 1}], claims_lines=CLAIMS, claims_truncated=False
        )
        check("conformance: assert passes with claims present", True)
    except ValueError as e:
        check("conformance: assert passes with claims present", False, str(e))

    # Family 4 — refusals (library).
    td_missing = tempfile.mkdtemp(prefix="cg-miss-")
    try:
        mod.prepare_claims(os.path.join(td_missing, "not-there.txt"), td_missing, 1)
        check("refusal: missing file", False, "no SystemExit raised")
    except SystemExit as e:
        check(
            "refusal: missing file",
            "not-there.txt" in str(e) and "--claims-file" in str(e),
            str(e)[:120],
        )
    td_empty, empty_path = write_claims([])
    try:
        mod.prepare_claims(empty_path, td_empty, 1)
        check("refusal: empty file", False, "no SystemExit raised")
    except SystemExit as e:
        check("refusal: empty file", "empty" in str(e), str(e)[:120])
    td_rundir, rundir_path = write_claims(CLAIMS)
    try:
        mod.prepare_claims(rundir_path, "", 1)
        check(
            "refusal: no run dir (snapshot attestation)", False, "no SystemExit raised"
        )
    except SystemExit as e:
        check(
            "refusal: no run dir (snapshot attestation)",
            "run dir" in str(e) and "rule 3" in str(e),
            str(e)[:120],
        )

    # Family 5 — snapshot.
    td_snap, snap_path = write_claims(CLAIMS)
    dst = mod.snapshot_claims(snap_path, td_snap, 2)
    with open(snap_path, "rb") as a, open(dst, "rb") as b:
        check(
            "snapshot: claims-round<k>.md byte-identical",
            os.path.basename(dst) == "claims-round2.md" and a.read() == b.read(),
        )

    # Family 6 — truncation loud fallback.
    big = [f"C{i} — filler claim line {i} for the cap test." for i in range(60)]
    p_big = mod.adversarial_prompt(art, "auth", round_no=1, claims_lines=big)
    check(
        "truncation: over-cap digest names the claims file",
        "more claim lines omitted" in p_big and "Read the claims file" in p_big,
    )
    shown = [ln for ln in big if f"- {ln}" in p_big]
    check(
        "truncation: bounded first-N digest",
        len(shown) == mod.CLAIMS_CAP_LINES and mod.CLAIMS_CAP_LINES < len(big),
        f"shown {len(shown)} vs cap {mod.CLAIMS_CAP_LINES}",
    )
    p_real = mod.adversarial_prompt(
        art, "auth", round_no=1, claims_lines=big, claims_path="/tmp/real-claims.txt"
    )
    check(
        "truncation: digest names the REAL claims file path (H6 fold)",
        "/tmp/real-claims.txt" in p_real,
        "the live path did not reach the digest",
    )
    try:
        mod._assert_adversarial_prompt(
            p_big, None, claims_lines=big, claims_truncated=True
        )
        check("truncation: assert passes with truncated=True", True)
    except ValueError as e:
        check("truncation: assert passes with truncated=True", False, str(e)[:120])
    try:
        mod._assert_adversarial_prompt(
            p_big, None, claims_lines=big, claims_truncated=False
        )
        check(
            "truncation: assert RAISES with truncated=False",
            False,
            "stale build input passed silently",
        )
    except ValueError:
        check("truncation: assert RAISES with truncated=False", True)

    # Family 7 — assert IFF both directions. The forged text carries the
    # module's own FULL needles (a prefix alone is not the needle — the
    # header needle includes its provenance suffix).
    try:
        mod._assert_adversarial_prompt(p_none, None, claims_lines=CLAIMS)
        check("iff: needles absent + claims input → raises", False, "passed silently")
    except ValueError:
        check("iff: needles absent + claims input → raises", True)
    forged = (
        p_none
        + "\n"
        + mod._CLAIMS_BLOCK_HEADER
        + "\n"
        + mod._CLAIMS_FLOOR_PHRASE
        + "\n"
        + mod._CLAIMS_QUOTE_PHRASE
        + "\n"
    )
    try:
        mod._assert_adversarial_prompt(forged, None, claims_lines=None)
        check(
            "iff: needles present + claims input absent → raises",
            False,
            "a block without the build input passed",
        )
    except ValueError:
        check("iff: needles present + claims input absent → raises", True)

    # Family 8 — CLI absent-flag refusal. The artifact must EXIST (the
    # round-1 artifact snapshot reads its bytes even on a dry-run).
    td_cli, cli_claims = write_claims(CLAIMS)
    cli_art = os.path.join(td_cli, "doc.md")
    with open(cli_art, "w", encoding="utf-8") as fh:
        fh.write("# Doc\n\nAlpha.\n")
    argv = [
        sys.executable,
        _WRAPPER,
        "--artifact",
        cli_art,
        "--dry-run",
        "--round-index",
        "1",
        "--progress-file",
        os.path.join(td_cli, "progress.jsonl"),
    ]
    with_claims = subprocess.run(
        argv + ["--claims-file", cli_claims],
        capture_output=True,
        text=True,
        timeout=60,
    )
    without = subprocess.run(argv, capture_output=True, text=True, timeout=60)
    check(
        "cli: without --claims-file fails naming the flag",
        without.returncode != 0
        and "--claims-file" in (without.stderr + without.stdout),
        without.stderr[:120] or without.stdout[:120],
    )
    check(
        "cli: with --claims-file the dry-run passes refusal-free",
        with_claims.returncode == 0,
        (with_claims.stderr[:160] or with_claims.stdout[:160]),
    )

    # Writer flag — spawn_prompts.py --claims-out (module J's committed writer).
    # The synthetic frame must satisfy parse_frame's EITHER-heading refusal:
    # both ## Core claims and ## Intake diagnosis are required.
    with tempfile.TemporaryDirectory(prefix="cg-writer-") as wd:
        frame = os.path.join(wd, "frame.md")
        with open(frame, "w", encoding="utf-8") as fh:
            fh.write(
                "- Artifact: /tmp/x.md\n- Authority: /tmp/y.md\n"
                "- Cap: 7\n\n"
                "## Core claims\n- C1 — writer claim one.\n- C2 — writer claim two.\n\n"
                "## Intake diagnosis (ADR #6)\n\n"
                "- Span: 2 claims across 1 domain. Classification: **narrow**.\n"
            )
        out_path = os.path.join(wd, "claims.txt")
        w = subprocess.run(
            [
                sys.executable,
                _SPAWN_PROMPTS,
                wd,
                "--claims-out",
                out_path,
            ],
            capture_output=True,
            text=True,
            timeout=60,
        )
        wrote = (
            w.returncode == 0
            and os.path.exists(out_path)
            and open(out_path, encoding="utf-8").read()
            == "C1 — writer claim one.\nC2 — writer claim two.\n"
        )
        check("writer: --claims-out emits one claim per line", wrote, w.stderr[:160])

    failed = [name for name, ok, _ in _checks if not ok]
    print(f"\n{len(_checks) - len(failed)}/{len(_checks)} checks passed")
    if failed:
        print("FAILED: " + "; ".join(failed))
        sys.exit(1)


if __name__ == "__main__":
    main()
