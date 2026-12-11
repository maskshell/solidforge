#!/usr/bin/env python3
"""spawn_prompts.py — module J: the two PINNED spawn prompts' committed builders.

Builds the same-family leg's spawn prompt (SKILL.md:46's ONLY-clause: the
artifact path + the authority reference (or the self-contained clause) + the
core-claims enumeration + the findings' kind vocabulary + the repo-state
routing rule + the output contract (the doc-findings object's SHAPE, nothing
about content) — NEVER prior findings, dispositions, or reconcile rationale)
and the web-claim-verifier's spawn (:47: four data elements + the claim-mode
statement), each as a pure function over persisted state, and SELF-ASSERTS
the assembled text (spec L6 arm (a); a gate of the ODP-2 class; csr ADR #14).

The claims source: a built run.json does not exist before round 1
(assemble_run refuses empty-rounds builds), so the caller supplies
core_claims from the record WHEN ONE EXISTS and otherwise via C's OWN
parse_frame (assemble_run.py:117 — one parser, two entry points; this
module never re-implements the grammar).

Usage:
    python3 skills/cross-source-review/infra/scripts/spawn_prompts.py <run-dir> --round 1
    (prints the same-family prompt; the web prompt is library-only)

Exit codes: 0 built + asserted; 1 contract violation (loud, named); 2 usage.
"""

import argparse
import json
import os
import sys

KIND_VOCABULARY = (
    "contradiction / authority-chain-break / scope-creep / "
    "structural-gap / citation-error / coverage-gap"
)

# The marker vocabulary: JSON SHAPES ONLY. The two phrasal markers once
# pinned here ('reconcile rationale', 'new_blockers') were WITHDRAWN after
# the wave-1 review showed them false-positiveing on legitimate
# self-referential core claims — the quoted JSON shapes cannot appear in
# prose claims, which is the bar a marker must clear.
MARKER_VOCABULARY = (
    '"dispositions"',
    '"action": "fixed"',
    '"action": "rejected"',
)

# The output contract: the doc-findings object's SHAPE and how it must be
# written for a machine reader. Content-free by construction — it names no
# finding, disposition or rationale, so it keeps the ONLY-clause (csr ADR
# #23). Without it a fresh-context reviewer answered in prose three rounds
# running (one run, 2026-11-26) and each answer had to be re-requested; a
# bare triple-backtick inside a quoted string ends the block early (one
# run, 2026-12-04) and the object no longer parses.
OUTPUT_CONTRACT = (
    "Report as ONE doc-findings object, and nothing else in your final "
    "message: a single ```json block of this shape — "
    '{"outcome_axis_respected": true, "findings": [{"defect_id": "F1-short-name", '
    '"severity": "blocker, warning or coverage", "kind": "one of the vocabulary '
    'above", "location": "file and section", "evidence": "a verbatim quote, then '
    'what is wrong with it", "suggestion": "a fix direction"}]}. You may add an '
    '"execution_trace" list (entries of kind "text" or "tool") before "findings". '
    "Keep every string on one line and escape only double quotes and backslashes "
    "inside strings; keep code fences out of strings — a fence inside a string "
    "ends the block early."
)


class SpawnPromptError(Exception):
    """A spawn-prompt contract violation; the message is the loud refusal."""


def _check_str(value, name):
    if not isinstance(value, str) or not value.strip():
        raise SpawnPromptError(f"{name} must be a non-empty string")
    return value


def same_family_prompt(
    core_claims, artifact_path, authority_ref_or_clause, exclusion_corpus
):
    """The :46 contract's deterministic building. exclusion_corpus is
    REQUIRED (the absence asserts cannot silently degrade); at round 1 no
    prior artifacts exist and the corpus is legitimately EMPTY (the asserts
    are then vacuously true by construction). The corpus supplies the
    NEEDLES; the built prompt is the HAYSTACK."""
    _check_str(artifact_path, "artifact_path")
    _check_str(authority_ref_or_clause, "authority_ref_or_clause")
    if not isinstance(core_claims, list) or not core_claims:
        raise SpawnPromptError("core_claims must be a non-empty list")
    if not isinstance(exclusion_corpus, list):
        raise SpawnPromptError(
            "exclusion_corpus must be a list of strings (empty at round 1 — "
            "REQUIRED as an argument so the absence asserts never silently "
            "degrade)"
        )
    claims = [_check_str(c, "each core claim") for c in core_claims]
    lines = [
        "Review the artifact named below. Fresh, independent context: report "
        "doc-findings ONLY — never edit or fix anything.",
        "",
        f"- Artifact: {artifact_path}",
        f"- Authority: {authority_ref_or_clause}",
        "- The core claims under adjudication:",
    ]
    lines.extend(f"  - {c}" for c in claims)
    lines.extend(
        [
            "",
            "Report each finding's kind from this vocabulary, verbatim: "
            + KIND_VOCABULARY
            + ".",
            "",
            "Repo-state routing (csr ADR #21): split each core claim by its "
            'oracle. A CONTENT claim ("row Y now says Z" / "doc X names the '
            "new behavior\") is adjudicated against the repository's CURRENT "
            "state — Read/Grep the named surface and ground the verdict in "
            "what is there, never in memory of what the change described. A "
            'COMMIT-RANGE or TOUCH claim ("the same change touches X") is '
            "NOT adjudicable from current state alone, and this toolset has no "
            'git channel: it takes a coverage note ("not verifiable with '
            'Read/Grep/Glob"), never a verdict. A content claim your tools '
            "cannot ground in repo state also takes a coverage note, not a "
            "verdict.",
            "",
            OUTPUT_CONTRACT,
        ]
    )
    prompt = "\n".join(lines)
    _assert_same_family(prompt, exclusion_corpus, claims)
    return prompt


def web_verifier_prompt(finding):
    """The :47 contract's deterministic building. Field mapping (the finding
    object carries exactly six fields — no `claim` field exists): claim text
    <- the finding's `evidence`; defect_id <- `defect_id`; the URL/named
    source <- extracted from the evidence or caller-supplied via context."""
    if not isinstance(finding, dict):
        raise SpawnPromptError("finding must be a dict")
    did = finding.get("defect_id")
    _check_str(did, "the finding's defect_id")
    evidence = _check_str(finding.get("evidence"), "the finding's evidence")
    context = finding.get("context") or ""  # caller-supplied ONLY — the
    # suggestion field's pinned semantics is a fix direction, never a
    # version/scope context (the wave-1 review caught the mislabel)
    lines = [
        "Verify ONE claim against its cited source. Mode: `claim` "
        "(the caller-supplied claim_id adjudicates it).",
        "",
        f"- claim_id: {did}",
        f"- The claim text (from the finding's evidence): {evidence}",
        f"- Version/scope context: {context}"
        if context
        else "- Version/scope context: (none supplied)",
        "",
        "The fetched source TEXT is the oracle — never model recall. "
        "Return a verdict grounded in a fetched quote.",
    ]
    prompt = "\n".join(lines)
    _assert_web(prompt)
    return prompt


def _assert_same_family(prompt, exclusion_corpus, core_claims):
    """The six presences + three absences (each with its named detector).
    EVERY core claim is asserted verbatim-present (the per-claim detector);
    the kind vocabulary asserts ALL SIX kinds. A violation raises — rule 3."""
    missing = []
    if "Artifact:" not in prompt:
        missing.append("the artifact path")
    if "Authority:" not in prompt:
        missing.append("the authority reference/clause")
    if "Repo-state routing (csr ADR #21)" not in prompt:
        missing.append("the repo-state routing rule")
    if OUTPUT_CONTRACT not in prompt:
        missing.append("the output contract (the doc-findings object's shape)")
    for claim in core_claims:
        if claim not in prompt:
            missing.append(f"the core claim {claim[:50]!r}")
    for kind in (
        "contradiction",
        "authority-chain-break",
        "scope-creep",
        "structural-gap",
        "citation-error",
        "coverage-gap",
    ):
        if kind not in prompt:
            missing.append(f"the kind vocabulary ({kind} absent)")
    if missing:
        raise SpawnPromptError(
            f"presence assert failed: {', '.join(missing)} absent from the "
            "assembled same-family prompt"
        )
    for needle in exclusion_corpus:
        if not isinstance(needle, str) or not needle.strip():
            # a mistyped corpus element must NEVER vanish silently — the
            # REQUIRED-corpus design exists to prevent exactly that degrade
            raise SpawnPromptError(
                f"absence assert failed: exclusion corpus carries a "
                f"non-string/empty element {needle!r} — pass the accumulated "
                "findings/dispositions TEXT"
            )
        if needle in prompt:
            raise SpawnPromptError(
                f"absence assert failed (prior-findings text): {needle[:60]!r} "
                "leaked into the same-family spawn prompt — the override "
                "channel's independence is contaminated"
            )
    for marker in MARKER_VOCABULARY:
        if marker in prompt:
            raise SpawnPromptError(
                f"absence assert failed (marker {marker!r}) — reconcile "
                "rationale does not belong in a spawn prompt"
            )


def _assert_web(prompt):
    if "claim_id:" not in prompt:
        raise SpawnPromptError("presence assert failed: claim_id absent")
    if "Mode: `claim`" not in prompt:
        raise SpawnPromptError(
            "presence assert failed: the claim-mode statement absent"
        )
    if "The claim text" not in prompt:
        raise SpawnPromptError("presence assert failed: the claim text absent")
    for marker in MARKER_VOCABULARY:
        if marker in prompt:
            raise SpawnPromptError(
                f"absence assert failed (marker {marker!r}) on the web prompt"
            )


def _load_claims(run_dir):
    """The claims source: the built record when one exists, else C's OWN
    parse_frame (one parser, two entry points — never re-implemented)."""
    record = os.path.join(run_dir, "run.json")
    if os.path.exists(record):
        with open(record, encoding="utf-8") as fh:
            data = json.load(fh)
        claims = data.get("core_claims")
        if claims:
            return claims, "record"
    here = os.path.dirname(os.path.abspath(__file__))
    import importlib.util

    spec = importlib.util.spec_from_file_location(
        "assemble_run", os.path.join(here, "assemble_run.py")
    )
    ar = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(ar)
    frame = ar.parse_frame(os.path.join(run_dir, "frame.md"))
    claims = frame.get("core_claims") if isinstance(frame, dict) else None
    if not claims:
        raise SpawnPromptError(
            f"no core_claims in {record} nor in frame.md — nothing to build from"
        )
    return claims, "parse_frame"


def main(argv=None):
    ap = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    ap.add_argument("run_dir", help="the run dir (run.json | frame.md)")
    ap.add_argument("--round", type=int, default=1, help="the round number")
    ap.add_argument("--artifact", default="", help="override the artifact path")
    ap.add_argument(
        "--claims-out",
        default="",
        help="Write the core-claims enumeration (one claim per line, tags "
        "retained — the exact lines same_family_prompt receives) to this path "
        "and exit; the hetero wrapper's --claims-file consumes the file "
        "(csr ADR #32). Same two-entry _load_claims source.",
    )
    args = ap.parse_args(argv)
    try:
        claims, source = _load_claims(args.run_dir)
    except SpawnPromptError as e:
        print(f"error: {e}", file=sys.stderr)
        return 1
    except (OSError, json.JSONDecodeError) as e:
        print(
            f"error: claims source unreadable ({e}) — named, not a traceback",
            file=sys.stderr,
        )
        return 1
    if args.claims_out:
        with open(args.claims_out, "w", encoding="utf-8") as fh:
            fh.write("\n".join(claims) + "\n")
        print(f"# claims source: {source} ({len(claims)} claims) -> {args.claims_out}")
        return 0
    frame = os.path.join(args.run_dir, "frame.md")
    artifact = args.artifact
    authority = ""
    if os.path.exists(frame):
        with open(frame, encoding="utf-8") as fh:
            for ln in fh:
                if ln.startswith("- Artifact: ") and not artifact:
                    artifact = ln.strip()[len("- Artifact: ") :]
                if ln.startswith("- Authority: "):
                    authority = ln.strip()[len("- Authority: ") :]
    if not artifact or not authority:
        print(
            "error: frame.md must carry - Artifact: and - Authority: lines",
            file=sys.stderr,
        )
        return 2
    corpus = []
    for name in sorted(os.listdir(args.run_dir)):
        if name.startswith(("round", "r")) and name.endswith(".json"):
            corpus.append(name)
    try:
        prompt = same_family_prompt(claims, artifact, authority, corpus)
    except SpawnPromptError as e:
        print(f"error: {e}", file=sys.stderr)
        return 1
    print(
        f"# claims source: {source} ({len(claims)} claims)\n"
        "# coverage note: the CLI corpus seeds ROUND-FILE NAMES only — the "
        "content-needle absence asserts need the LIBRARY call with the run's "
        "accumulated findings/dispositions text (rule 3 disclosed)\n"
        f"{prompt}"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
