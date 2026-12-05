#!/usr/bin/env python3
"""hetero_round_diff_gates.py — the substrate-determinism ADR's v1 gate: the
per-round artifact snapshot + round-diff injection builder's test matrix,
mirroring authority_snapshot_gates.py's three families (determinism /
refusals / conformance; rule 7). Offline, NO model call (rule 4).

  1. determinism — snapshot: same artifact + round written twice →
     byte-identical files.
  2. conformance (round 1) — no injection block in the prompt; the injection
     needles are absent from the assembled text.
  3. conformance (round ≥ 2) — k-1 snapshot present → the prompt carries the
     diff block: the provenance line, the anti-anchoring clause, and the
     quote-hygiene clause; the assembled text passes the whole-surface assert
     with the injection build-input present.
  4. refusals — round ≥ 2 with a MISSING k-1 snapshot fails LOUD (non-zero,
     message names the missing path — rule 3, never a silent injection-less
     prompt); no run dir (no --progress-file) at round ≥ 2 fails loud; round 1
     with no run dir does NOT fail (no injection is the correct round-1 shape).
  5. size-cap loud fallback — an over-cap diff injects the hunk-header digest
     plus the Read-both-snapshots instruction (never a silent truncation).
  6. assert IFF — the injection needles are present IFF the injection_present
     build input is true (the mirror of the hunt-targets check, csr ADR #14).

Usage:
    python3 infra/test/hetero_round_diff_gates.py
"""

import importlib.util
import os
import shutil
import sys
import tempfile

_TEST_DIR = os.path.dirname(os.path.abspath(__file__))
_WRAPPER = os.path.join(
    _TEST_DIR, os.pardir, os.pardir, "infra", "scripts", "hetero_doc_review.py"
)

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


ANTI_ANCHORING_NEEDLE = "must still read the artifact in full"
PROVENANCE_NEEDLE = "wrapper-computed"
QUOTE_HYGIENE_NEEDLE = "never from the diff rendering"


def mk_run(artifact_text):
    """A scratch run dir with a live artifact + snapshots for `rounds`."""
    td = tempfile.mkdtemp(prefix="rdg-")
    artifact = os.path.join(td, "doc.md")
    with open(artifact, "w", encoding="utf-8") as fh:
        fh.write(artifact_text)
    return td, artifact


def main():
    art_v1 = "# Doc\n\nAlpha.\n"
    art_v2 = "# Doc\n\nAlpha.\n\nBeta.\n"

    # --- family 1: determinism --------------------------------------------
    td1, a1 = mk_run(art_v1)
    try:
        s1 = mod.snapshot_artifact(a1, td1, 2)
        s2 = mod.snapshot_artifact(a1, td1, 2)
        with open(s1, "rb") as f1, open(s2, "rb") as f2:
            check(
                "snapshot determinism: same artifact+round → byte-identical",
                f1.read() == f2.read(),
            )
        check(
            "snapshot name pins the run dir + round",
            os.path.basename(s1) == "artifact-round2.md"
            and os.path.dirname(s1) == os.path.abspath(td1),
        )
    finally:
        shutil.rmtree(td1, ignore_errors=True)

    # --- family 2: round-1 conformance -------------------------------------
    td2, a2 = mk_run(art_v1)
    try:
        diff_block, injected = mod.prepare_round_injection(a2, td2, 1)
        check(
            "round 1: no injection (build input false)",
            diff_block in ("", None) and injected is False,
        )
        text = mod.adversarial_prompt(a2, "", None, 1, diff_block=diff_block)
        mod._assert_adversarial_prompt(text, None, injection_present=injected)
        check(
            "round 1: injection needles absent from the assembled text",
            all(n not in text for n in (ANTI_ANCHORING_NEEDLE, QUOTE_HYGIENE_NEEDLE)),
        )
    finally:
        shutil.rmtree(td2, ignore_errors=True)

    # --- family 3: round-2 conformance -------------------------------------
    td3, a3 = mk_run(art_v1)
    try:
        mod.snapshot_artifact(a3, td3, 1)
        with open(a3, "w", encoding="utf-8") as fh:
            fh.write(art_v2)
        diff_block, injected = mod.prepare_round_injection(a3, td3, 2)
        check(
            "round 2 with k-1 snapshot: injection present",
            injected is True and diff_block and "Beta." in diff_block,
        )
        check(
            "round 2 block carries provenance + anti-anchoring + quote hygiene",
            all(
                n in diff_block
                for n in (
                    PROVENANCE_NEEDLE,
                    ANTI_ANCHORING_NEEDLE,
                    QUOTE_HYGIENE_NEEDLE,
                )
            ),
        )
        text = mod.adversarial_prompt(a3, "", None, 2, diff_block=diff_block)
        mod._assert_adversarial_prompt(text, None, injection_present=injected)
        check(
            "round 2: assembled text carries the injection needles (assert passes)",
            ANTI_ANCHORING_NEEDLE in text and QUOTE_HYGIENE_NEEDLE in text,
        )
    finally:
        shutil.rmtree(td3, ignore_errors=True)

    # --- family 4: refusals -------------------------------------------------
    td4, a4 = mk_run(art_v2)
    try:
        try:
            mod.prepare_round_injection(a4, td4, 2)
            check("missing k-1 at round 2 fails loud", False, "no refusal raised")
        except SystemExit as e:
            msg = str(e)
            check(
                "missing k-1 refusal names the missing snapshot path",
                "artifact-round1.md" in msg,
                msg,
            )
        # no run dir at round ≥ 2: run_dir=None → loud
        try:
            mod.prepare_round_injection(a4, None, 2)
            check("no run dir at round ≥ 2 fails loud", False, "no refusal raised")
        except SystemExit:
            check("no run dir at round ≥ 2 fails loud", True)
        # round 1 with no run dir: no injection, no failure
        diff_block, injected = mod.prepare_round_injection(a4, None, 1)
        check(
            "round 1 with no run dir: no injection, no failure",
            diff_block in ("", None) and injected is False,
        )
    finally:
        shutil.rmtree(td4, ignore_errors=True)

    # --- family 5: size-cap loud fallback ------------------------------------
    td5, a5 = mk_run(art_v1)
    try:
        big_prev = "\n".join(f"line {i}" for i in range(2000))
        prev = os.path.join(td5, "prev.md")
        with open(prev, "w", encoding="utf-8") as fh:
            fh.write(big_prev)
        shutil.copy(prev, os.path.join(td5, "artifact-round1.md"))
        with open(a5, "w", encoding="utf-8") as fh:
            fh.write(big_prev + "\n" + "\n".join(f"new {i}" for i in range(100)) + "\n")
        diff_block, injected = mod.prepare_round_injection(a5, td5, 2, cap_lines=50)
        check(
            "over-cap diff → digest mode, not the raw diff",
            injected is True and "line 1999" not in diff_block,
        )
        check(
            "digest carries hunk headers + the Read-both fallback instruction",
            "@@" in diff_block
            and "artifact-round1.md" in diff_block
            and "artifact-round2.md" in diff_block,
        )
    finally:
        shutil.rmtree(td5, ignore_errors=True)

    # --- family 5b: many-hunk over-cap → the DIGEST ITSELF is bounded --------
    td5b, a5b = mk_run(art_v1)
    try:
        prev_text = "\n".join(f"row {i}" for i in range(600))
        with open(
            os.path.join(td5b, "artifact-round1.md"), "w", encoding="utf-8"
        ) as fh:
            fh.write(prev_text)
        cur_lines = prev_text.splitlines()
        for i in range(0, 600, 10):
            cur_lines[i] = f"row {i} EDITED"
        with open(a5b, "w", encoding="utf-8") as fh:
            fh.write("\n".join(cur_lines) + "\n")
        diff_block, injected = mod.prepare_round_injection(a5b, td5b, 2, cap_lines=50)
        check(
            "many-hunk over-cap → digest mode", injected is True and "@@" in diff_block
        )
        check(
            "digest bounds the hunk list (first-N line present)",
            "first 50 of" in diff_block and "more hunk headers omitted" in diff_block,
        )
        check(
            "digest block itself is bounded (well under the raw size)",
            len(diff_block.splitlines()) < 80,
        )
        # N2 — structural no-leak: no added/removed CONTENT line survives
        body = diff_block.splitlines()[1:]
        check(
            "digest leaks no +/- content lines (structural)",
            not any(ln[:1] in ("+", "-") for ln in body if ln),
        )
    finally:
        shutil.rmtree(td5b, ignore_errors=True)

    # --- family 5c: constants pinned (N1) ------------------------------------
    check(
        "DIFF_CAP_LINES / DIGEST_HUNK_CAP defaults pinned",
        mod.DIFF_CAP_LINES == 400 and mod.DIGEST_HUNK_CAP == 50,
    )

    # --- family 6: assert IFF -------------------------------------------------
    td6, a6 = mk_run(art_v2)
    try:
        text = mod.adversarial_prompt(a6, "", None, 1, diff_block=None)
        try:
            mod._assert_adversarial_prompt(text, None, injection_present=True)
            check(
                "assert refuses injection_present=true with no injected block",
                False,
                "assert passed without the needles",
            )
        except ValueError:
            check(
                "assert refuses injection_present=true with no injected block",
                True,
            )
        mod._assert_adversarial_prompt(text, None, injection_present=False)
        check("assert accepts injection_present=false on a round-1 text", True)
        # N3 — the third direction: block text present + input false → loud
        seeded = text.replace("Round 1.", "Round 1.\n" + mod._DIFF_BLOCK_HEADER + "]\n")
        try:
            mod._assert_adversarial_prompt(seeded, None, injection_present=False)
            check(
                "assert refuses a block in text with injection_present=false",
                False,
                "stale block passed silently",
            )
        except ValueError:
            check(
                "assert refuses a block in text with injection_present=false",
                True,
            )
    finally:
        shutil.rmtree(td6, ignore_errors=True)

    failures = [c for c in _checks if not c[1]]
    print(f"\n{len(_checks) - len(failures)}/{len(_checks)} checks passed")
    if failures:
        sys.exit(1)
    sys.exit(0)


if __name__ == "__main__":
    main()
