#!/usr/bin/env python3
"""assemble_run.py — module C: the per-round run.json builder + packet gate.

Builds the engine's run.json from a run dir (frame.md + round files), moving
every emit-time shape failure to a same-round loud refusal (csr ADR #11; the
26-round-converged proposal docs/module-c-proposal.md is the authority — every
rule here carries its proposal clause; see ADR #11 for the landing record).

Grammar/rule sources (all pinned in the proposal §2.1):
  frame.md  — PATH/CAP/SPAN/CLAIMS grammars + Classification; heading matching
              is literal-PREFIX (every live Intake heading is suffixed).
  round files — the ONE scan predicate (4 routes, in order); filename sets are
              the ten accepted findings spellings + the dispositions four.
  dispositions — merge / lift / the refuse forms; resolve-then-dedupe; the
              union-with-absence conflict comparison; the merger contract
              mirrors the envelope (wrapper accepted, findings-shaped refuse).
  era        — post-#6 (narrow|wide) demands a declared cap; legacy
              (short|long) emits size_tier+cap and OMITS intake/span; the
              Classification is authoritative over a disagreeing canonical
              sidecar tier (compounds and absent sidecars skip, disclosed).
  output    — the engine's OWN keyset, every per-round key explicit (an empty
              leg is a written empty, never a dropped key); rounds ordered by
              the filename integer key; NO run-level coverage channel (the
              engine computes coverage; an earlier draft invented one and
              withdrew it).
  ids       — same-family verbatim; hetero prefixed `het-` (findings AND
              dispositions, paired); BOTH cross-round collision classes loud.

Usage:
    python3 infra/scripts/assemble_run.py <run-dir> [--out PATH] [--cap INT]
                                          [--validate-only]

Exit codes: 0 built/validated; 1 contract violation (loud, named); 2 usage.
"""

import argparse
import json
import os
import re
import sys

_SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if _SCRIPT_DIR not in sys.path:
    sys.path.insert(0, _SCRIPT_DIR)

# --- filename vocabularies (proposal §2.1; the ten + four accepted spellings)
FINDINGS_SCHEMA_PATH = os.path.join(
    os.path.dirname(__file__), "..", "schemas", "doc-findings.schema.json"
)


SAME_FAMILY_NAMES = [
    re.compile(r"^round(\d+)-findings\.json$"),
    re.compile(r"^round(\d+)-same\.json$"),
    re.compile(r"^round(\d+)-same-family\.json$"),
    re.compile(r"^round(\d+)-same-family-findings\.json$"),
    re.compile(r"^r(\d+)-same-findings\.json$"),
    re.compile(r"^r(\d+)-findings\.json$"),
]
HETERO_NAMES = [
    re.compile(r"^round(\d+)-hetero\.json$"),
    re.compile(r"^round(\d+)-hetero-findings\.json$"),
    re.compile(r"^r(\d+)-hetero\.json$"),
    re.compile(r"^r(\d+)-hetero-findings\.json$"),
]
DISPOSITION_NAMES = [
    re.compile(r"^round(\d+)-dispositions\.json$"),
    re.compile(r"^round(\d+)-dispositions-hetero\.json$"),
    re.compile(r"^r(\d+)-dispositions\.json$"),
    re.compile(r"^r(\d+)-dispositions-hetero\.json$"),
]
SIDECAR_SUFFIXES = (
    "-full.json",
    "-prior.json",
    "-trace.json",
    "-combined.json",
)
LEG_TOKENS = ("same", "findings", "hetero")
CANONICAL_TIERS = ("short", "long", "narrow", "wide")
POST6_CLASSES = ("narrow", "wide")
LEGACY_CLASSES = ("short", "long")
ACTIONS = ("fixed", "rejected", "escalated")

# Sidecar (the one designed input): FIRST run-start's tier — the
# Classification-reconciliation input (compounds skip, disclosed).
SIDECAR_NAME = "progress.jsonl"


class AssembleError(Exception):
    """Raised on a builder contract violation; the message is the loud
    refusal (rule 3 — never silent)."""


# --- frame.md parsing --------------------------------------------------------


def _headings(lines, prefix):
    return [i for i, ln in enumerate(lines) if ln.startswith(prefix)]


def _tolerance(value):
    """The SHARED tolerance set, iterated to fixpoint (the attested shapes end
    ').' — one pass leaves a non-integer; proposal §2.1 r21-pin):
    trim whitespace; strip backticks/bold; drop a trailing parenthetical; drop
    trailing punctuation."""
    prev = None
    cur = value.strip()
    while cur != prev:
        prev = cur
        cur = cur.strip()
        cur = cur.replace("**", "").replace("`", "")
        m = re.match(r"^(.*?)\s*\([^)]*\)\s*$", cur)
        if m:
            cur = m.group(1)
        cur = cur.rstrip(".,;:!")
    return cur.strip()


def _frame_line(lines, prefix):
    for ln in lines:
        if ln.startswith(prefix):
            return ln[len(prefix) :]
    return None


def parse_frame(frame_path):
    """Parse frame.md per the four grammars. Returns a dict; raises
    AssembleError on every pinned refusal."""
    try:
        with open(frame_path, encoding="utf-8") as fh:
            lines = fh.read().splitlines()
    except (OSError, UnicodeDecodeError) as exc:
        raise AssembleError(f"frame.md unreadable: {exc}") from exc

    # PATH GRAMMARS — literal prefixes; absent Authority legal (empty string);
    # absent/malformed Artifact refuses. (The paths sit in the frame head.)
    artifact = _frame_line(lines, "- Artifact: ")
    if artifact is None or not _tolerance(artifact):
        raise AssembleError(
            "frame.md: malformed or absent `- Artifact:` line — the builder's "
            "every path flows from it (csr ADR #11 / proposal §2.1)"
        )
    artifact = _tolerance(artifact)
    if not os.path.isabs(artifact):
        raise AssembleError(
            f"frame.md: Artifact path {artifact!r} is not absolute "
            "(SKILL.md:41 contract)"
        )
    authority = ""
    raw_auth = _frame_line(lines, "- Authority: ")
    if raw_auth is not None:
        authority = _tolerance(raw_auth)
        if authority and not os.path.isabs(authority):
            raise AssembleError(
                f"frame.md: Authority path {authority!r} is not absolute"
            )

    # CLAIMS GRAMMAR — bullets starting `- C` between the two prefix-matched
    # headings; lstrip("- ") (the corpus assemblers' convention, tag RETAINED);
    # zero bullets OR either heading absent refuses (prefix heading matching).
    core_at = _headings(lines, "## Core claims")
    intake_at = _headings(lines, "## Intake diagnosis")
    if not core_at and not intake_at:
        raise AssembleError(
            "frame.md: neither `## Core claims` nor `## Intake diagnosis` "
            "heading present — the claims/class/cap/span inputs flow from "
            "that section (section-absent refusal)"
        )
    if not core_at or not intake_at:
        missing = "## Core claims" if not core_at else "## Intake diagnosis"
        raise AssembleError(
            f"frame.md: {missing} heading absent (either-heading-absent "
            "refusal — the claims range is delimited by both)"
        )
    claims = []
    for ln in lines[core_at[0] + 1 : intake_at[0]]:
        if ln.startswith("- C"):
            claims.append(ln.lstrip("- ").strip())
    if not claims:
        raise AssembleError(
            "frame.md: zero `- C` claim bullets between the headings — an "
            "empty claims list makes the coverage prong vacuous (proposal "
            "§2.1 CLAIMS GRAMMAR)"
        )

    # The intake-diagnosis section body (class/cap/span flow from it),
    # bounded at the next heading so the grammar reads only its own section.
    next_h = len(lines)
    for j in range(intake_at[0] + 1, len(lines)):
        if lines[j].startswith("## "):
            next_h = j
            break
    intake_body = lines[intake_at[0] + 1 : next_h]

    # CAP GRAMMAR — the literal `- Cap: ` prefix must match BEFORE emphasis
    # handling (a bare-bold `**Cap:**` or mid-line tail fails the prefix and
    # lands in the refusing layouts); then the shared tolerance on the value.
    cap = None
    for ln in lines:
        if ln.startswith("- Cap: "):
            cap = _tolerance(ln[len("- Cap:") :])
            break
    if cap is None or not (cap.isascii() and cap.isdigit()):
        raise AssembleError(
            "frame.md: no `- Cap: <int>` line (the literal prefix is the "
            "discriminator; bare-bold and mid-line shapes refuse by design)"
        )
    cap = int(cap)

    # CLASS GRAMMAR — the Classification line inside the intake section.
    cls = None
    for ln in intake_body:
        m = re.search(r"Classification:\s*\*\*(.+?)\*\*", ln)
        if m:
            cls = m.group(1).strip()
            break
    if cls is None:
        raise AssembleError(
            "frame.md: intake-diagnosis section without a `Classification: "
            "**<class>**` line — an incomplete declaration (absent-class "
            "refusal; absent is incomplete, not legacy)"
        )
    if cls not in CANONICAL_TIERS:
        raise AssembleError(
            f"frame.md: Classification {cls!r} outside "
            f"{CANONICAL_TIERS} — a loud unknown (the sixth-name sibling)"
        )

    # SPAN GRAMMAR — the integer following `across` (~ tolerated); span rides
    # only intake-declared runs (the legacy branch omits it).
    span = None
    for ln in intake_body:
        m = re.search(r"across\s+~?(\d+)\s+domains?", ln)
        if m:
            span = int(m.group(1))
            break

    return {
        "artifact": artifact,
        "authority_ref": authority,
        "core_claims": claims,
        "cap": cap,
        "cls": cls,
        "span": span,
    }


# --- the ONE scan predicate (4 routes, in order) -----------------------------


def classify_file(name):
    """Route a run-dir *.json per the scan predicate. Returns
    ("sidecar-ignored", None) | ("dispositions", round) |
    ("same", round) | ("hetero", round) | ("ignored", None) |
    ("loud-unknown", reason)."""
    if name.endswith(SIDECAR_SUFFIXES):
        return ("sidecar-ignored", None)
    for rx in DISPOSITION_NAMES:
        m = rx.match(name)
        if m:
            return ("dispositions", int(m.group(1)))
    has_token = any(tok in name for tok in LEG_TOKENS)
    if not has_token:
        return ("ignored", None)
    for rx in SAME_FAMILY_NAMES:
        m = rx.match(name)
        if m:
            return ("same", int(m.group(1)))
    for rx in HETERO_NAMES:
        m = rx.match(name)
        if m:
            return ("hetero", int(m.group(1)))
    return ("loud-unknown", "leg-token name matching no accepted spelling")


# --- envelope + dispositions -------------------------------------------------


def _require_defect_id(finding, label):
    did = finding.get("defect_id") if isinstance(finding, dict) else None
    if not isinstance(did, str) or not did.strip():
        raise AssembleError(f"{label}: finding defect_id must be a non-empty string")
    return did


def extract_findings(path, name):
    """The ENVELOPE: any dict wrapper carrying a `findings` key, or a bare
    findings array. Unparseable json refuses loudly (the catch-all)."""
    try:
        with open(path, encoding="utf-8") as fh:
            data = json.load(fh)
    except (json.JSONDecodeError, UnicodeDecodeError) as e:
        raise AssembleError(
            f"{name}: unparseable packet ({e}) — corrupt storage is a "
            "refusal, never a silent skip"
        ) from e
    if isinstance(data, list):
        return data, {}
    if isinstance(data, dict) and "findings" in data:
        if not isinstance(data["findings"], list):
            raise AssembleError(f"{name}: findings must be a JSON array")
        return data["findings"], data
    raise AssembleError(
        f"{name}: no `findings` key and not a bare array — the envelope "
        "contract is the findings key"
    )


def _valid_entries(entries, name):
    """The merger's same-round shape rules (the engine's :301-329 family,
    moved earlier): object / defect_id / action-enum / non-empty note."""
    out = []
    for d in entries:
        if not isinstance(d, dict):
            raise AssembleError(f"{name}: a disposition entry is not an object")
        did = d.get("defect_id")
        if not isinstance(did, str) or not did.strip():
            raise AssembleError(
                f"{name}: a disposition entry lacks defect_id (a non-empty string is required)"
            )
        if d.get("action") not in ACTIONS:
            raise AssembleError(
                f"{name}: disposition {did!r} action {d.get('action')!r} "
                f"outside {ACTIONS} (the engine rejects it at build — moved "
                "earlier; thinking-modes' coverage-note entries are the "
                "corpus witness)"
            )
        if not str(d.get("note", "")).strip():
            raise AssembleError(
                f"{name}: disposition {did!r} note empty (the engine's "
                "non-empty-note invariant, moved earlier)"
            )
        allowed = {
            "defect_id",
            "action",
            "note",
            "evidence_ref",
            "confirmation_ref",
            "shared_with",
        }
        if set(d) - allowed:
            raise AssembleError(
                f"{name}: unknown disposition fields {sorted(set(d) - allowed)}"
            )
        out.append(dict(d))
    return out


def load_dispositions_file(path, name):
    """The MERGER CONTRACT (mirrors the envelope): a pair-named file is a
    BARE dispositions array or any dict wrapper carrying a `dispositions`
    key; findings-shaped content or garbage refuses (the name promises
    dispositions, not findings)."""
    try:
        with open(path, encoding="utf-8") as fh:
            data = json.load(fh)
    except (json.JSONDecodeError, UnicodeDecodeError) as e:
        raise AssembleError(f"{name}: unparseable dispositions file ({e})") from e
    if isinstance(data, list):
        return _valid_entries(data, name)
    if isinstance(data, dict) and "dispositions" in data:
        if not isinstance(data["dispositions"], list):
            raise AssembleError(f"{name}: dispositions must be a JSON array")
        return _valid_entries(data["dispositions"], name)
    if isinstance(data, dict) and "findings" in data:
        raise AssembleError(
            f"{name}: findings-shaped content under a dispositions name "
            "(the name promises dispositions, not findings)"
        )
    raise AssembleError(f"{name}: not a dispositions array or wrapper")


def _entry_map(entries):
    return {d["defect_id"]: d for d in entries}


def resolve_dispositions(round_no, side, file_entries, embedded_entries):
    """Conflict + dedupe (proposal §2.1): the conflict comparison runs FIRST
    over the UNION of covered ids (absence = a difference; a partial source
    can never resolve to a silent drop); THEN the id-duplicate check on the
    RESOLVED list."""
    label = f"round {round_no} {side}"
    if file_entries is not None and embedded_entries is not None:
        fm, em = _entry_map(file_entries), _entry_map(embedded_entries)
        for did in sorted(set(fm) | set(em)):
            if did not in fm or did not in em:
                raise AssembleError(
                    f"{label}: dispositions for {did!r} in only one source "
                    "(file vs embedded) — absence counts as a difference"
                )
            if fm[did] != em[did]:
                raise AssembleError(
                    f"{label}: dispositions for {did!r} differ between file "
                    "and embedded (union conflict comparison)"
                )
        resolved = file_entries
    else:
        resolved = file_entries if file_entries is not None else embedded_entries
    seen = set()
    for d in resolved or []:
        if d["defect_id"] in seen:
            raise AssembleError(
                f"{label}: duplicate disposition for {d['defect_id']!r} "
                "(within-round duplicate — the engine's id-keyed check, "
                "mirrored)"
            )
        seen.add(d["defect_id"])
    return resolved or []


# --- sidecar (the one designed input) ----------------------------------------


def read_sidecar_class(run_dir, frame_cls):
    """The Classification reconciliation: frame.md AUTHORITATIVE; a
    disagreeing CANONICAL sidecar tier refuses; a grandfathered compound
    skips; an absent sidecar skips with a disclosure (an observability
    artifact never blocks a build). Returns (skipped: bool, disclosure)."""
    path = os.path.join(run_dir, SIDECAR_NAME)
    if not os.path.exists(path):
        return True, "sidecar absent — Classification reconciliation skipped"
    try:
        with open(path, encoding="utf-8") as fh:
            for line in fh:
                try:
                    e = json.loads(line)
                except json.JSONDecodeError:
                    continue
                if e.get("type") == "run-start":
                    tier = e.get("tier")
                    if tier is None:
                        return True, "run-start without tier — skipped"
                    if tier not in CANONICAL_TIERS:
                        return (
                            True,
                            f"grandfathered compound tier {tier!r} — skipped "
                            "(carries no canonical class)",
                        )
                    if tier != frame_cls:
                        raise AssembleError(
                            f"sidecar tier {tier!r} disagrees with frame "
                            f"Classification {frame_cls!r} — the frame is "
                            "AUTHORITATIVE (proposal §2.1)"
                        )
                    return False, ""
                    # noqa: B011 — the FIRST run-start is the input (status's
                    # precedent); later run-starts (resume) are not read.
    except (OSError, UnicodeDecodeError):
        return True, "sidecar unreadable — skipped"
    return True, "no run-start event — skipped"


def is_terminal(run_dir):
    """TERMINAL, discriminated mechanically (module K's predicate reused): a
    run-end with NO round-end after it. No sidecar ⇒ non-terminal."""
    path = os.path.join(run_dir, SIDECAR_NAME)
    if not os.path.exists(path):
        return False
    events = []
    try:
        with open(path, encoding="utf-8") as fh:
            for line in fh:
                try:
                    events.append(json.loads(line))
                except json.JSONDecodeError:
                    continue
    except (OSError, UnicodeDecodeError):
        return False
    for i, e in enumerate(events):
        if e.get("type") == "run-end" and not any(
            x.get("type") == "round-end" for x in events[i + 1 :]
        ):
            return True
    return False


# --- the builder -------------------------------------------------------------


def build(run_dir, out_path=None, cap_override=None, *, return_data=False):
    frame_path = os.path.join(run_dir, "frame.md")
    if not os.path.exists(frame_path):
        raise AssembleError(
            f"no frame.md in {run_dir} — the builder's every input flows "
            "from the Frame (there is nothing to build from)"
        )
    fr = parse_frame(frame_path)
    from pathlib import Path

    root = Path(run_dir)
    v2 = (root / "review-v2.json").exists() or (
        root / "inputs" / "1-same.json"
    ).exists()
    if v2 and not (root / "review-v2.json").is_file():
        raise AssembleError("missing review-v2.json marker")
    skipped, disclosure = read_sidecar_class(run_dir, fr["cls"])
    notes = [disclosure] if skipped and disclosure else []

    # Scan + route every *.json in the run dir (unparseable = loud).
    same_files, hetero_files = {}, {}
    disp_files = {}
    for name in sorted(os.listdir(run_dir)):
        if not name.endswith(".json"):
            continue
        route, round_no = classify_file(name)
        if route == "sidecar-ignored" or route == "ignored":
            continue
        if route == "loud-unknown":
            raise AssembleError(
                f"{name}: leg-token name matching no accepted spelling — loud-unknown "
                "(k-prefixed or not, the ratified spellings are the boundary)"
            )
        path = os.path.join(run_dir, name)
        try:
            with open(path, encoding="utf-8") as fh:
                json.load(fh)
        except (json.JSONDecodeError, UnicodeDecodeError) as e:
            raise AssembleError(f"{name}: unparseable packet ({e})") from e
        if route == "dispositions":
            slot = "hetero" if "hetero" in name else "same"
            bucket = disp_files.setdefault(round_no, {})
            if slot in bucket:
                raise AssembleError(
                    f"round {round_no}: two {slot}-side dispositions files "
                    f"({os.path.basename(bucket[slot])}, {name}) — the last "
                    "would win silently"
                )
            bucket[slot] = path
        elif route == "same":
            same_files.setdefault(round_no, []).append(path)
        else:
            hetero_files.setdefault(round_no, []).append(path)

    all_keys = set(same_files) | set(hetero_files) | set(disp_files)
    if any(k < 1 for k in all_keys):
        raise AssembleError(
            f"round key < 1 in {sorted(all_keys)} — rounds are 1-indexed "
            "(a key of 0 would build an empty rounds array)"
        )
    rounds_present = sorted(all_keys)
    if not rounds_present:
        raise AssembleError(
            f"no round files match the accepted spellings in {run_dir} — "
            "never an empty-rounds build (names the dir)"
        )
    # Whole-round gap: the engine numbers rounds positionally, so [1,2,4]
    # would silently relabel round 4 as round 3 — gaps never pass silently.
    expected = list(range(1, rounds_present[-1] + 1))
    missing = [k for k in expected if k not in rounds_present]
    if missing:
        raise AssembleError(
            f"whole-round gap at {missing} — rounds {rounds_present} are "
            "not contiguous (positional relabeling never passes silently)"
        )

    # covered.json — the coverage attestation (identity-pinned; absent at a
    # post-#6 TERMINAL build refuses; mid-round tolerates with a stated note;
    # legacy tolerates absence).
    covered_path = os.path.join(run_dir, "covered.json")
    covered = None
    if not v2 and os.path.exists(covered_path):
        try:
            with open(covered_path, encoding="utf-8") as fh:
                covered = json.load(fh)
        except (json.JSONDecodeError, UnicodeDecodeError) as e:
            raise AssembleError(f"covered.json: unparseable ({e})") from e
        if not isinstance(covered, list):
            raise AssembleError("covered.json: not a list of claim strings")
        for c in covered:
            if c not in fr["core_claims"]:
                raise AssembleError(
                    f"covered.json: entry {c!r} matches no frame claim — an "
                    "attestation of an unmade claim is malformed "
                    "(identity-pinned)"
                )
    terminal = is_terminal(run_dir)
    post6 = fr["cls"] in POST6_CLASSES
    if covered == [] and post6 and terminal:
        raise AssembleError(
            "covered.json is an EMPTY list at a post-#6 terminal build — a "
            "present-but-vacuous attestation dodges the streak-attestation "
            "protection (refused alongside the absent case)"
        )
    if not v2 and covered is None and post6 and terminal:
        raise AssembleError(
            "absent covered.json on a post-#6 TERMINAL build — an "
            "unattested convergence (prong_a would be FALSE; the streak's "
            "attestation is a terminal-build obligation)"
        )
    if not v2 and covered is None and post6 and not terminal:
        notes.append("covered.json absent (mid-round) — attestation pending, stated")

    # Era rules + the run-level keyset (NO coverage channel — the engine
    # computes coverage; the phantom channel was withdrawn at proposal r9).
    run_obj = {
        "artifact": fr["artifact"],
        "authority_ref": fr["authority_ref"],
        "core_claims": fr["core_claims"],
    }
    run_obj["cap"] = cap_override if cap_override is not None else fr["cap"]
    if post6:
        run_obj["intake"] = fr["cls"]
        if fr["span"] is not None:
            run_obj["span"] = fr["span"]
        if run_obj["cap"] is None:
            raise AssembleError(
                "post-#6 frame without a usable cap (the Frame intake "
                "diagnosis declares it; proposal §2.1 / csr ADR #10's "
                "residual closed here)"
            )
    else:
        run_obj["size_tier"] = fr["cls"]
        if run_obj["cap"] is None:
            del run_obj["cap"]  # cap carried WHEN declared (the pin)
        # legacy OMITS intake/span (the era marker keys on intake presence —
        # a legacy run.json carrying intake would be misread post-#6).

    seen_same_ids, seen_het_ids = set(), set()
    rounds_out = []
    for k in expected:
        rec = {
            "same_findings": [],
            "hetero_findings": [],
            "hetero_degraded": False,
            "hetero_degraded_subtype": None,
            "dispositions": [],
            "core_claims_covered": [],
        }
        # same-family: verbatim ids; one findings file per round (multiple
        # same-family findings files for one round = the loud unknown above).
        sfs = same_files.get(k, [])
        if len(sfs) > 1:
            raise AssembleError(
                f"round {k}: multiple same-family findings files "
                f"({[os.path.basename(x) for x in sfs]}) — one per side per "
                "round; the second file's findings would vanish silently"
            )
        if sfs:
            findings, wrapper = extract_findings(sfs[0], os.path.basename(sfs[0]))
            for f in findings:
                if not isinstance(f, dict):
                    raise AssembleError(f"round {k} same: finding is not an object")
                did = _require_defect_id(f, f"round {k} same")
                if did in seen_same_ids:
                    raise AssembleError(
                        f"round {k}: same-family id {did!r} collides across "
                        "rounds (the real duplication class)"
                    )
                seen_same_ids.add(did)
            rec["same_findings"] = findings
            embedded_same = wrapper.get("dispositions")
            if embedded_same is not None:
                if not isinstance(embedded_same, list):
                    raise AssembleError(
                        f"round {k} same: embedded dispositions not a list "
                        "(the string-map form refuses — thinking-modes is "
                        "the witness)"
                    )
                embedded_same = _valid_entries(
                    embedded_same, f"round {k} same (embedded)"
                )
        else:
            embedded_same = None
        # hetero: het- prefixed (findings AND dispositions, paired).
        hfs = hetero_files.get(k, [])
        if len(hfs) > 1:
            raise AssembleError(
                f"round {k}: multiple different-family findings files "
                f"({[os.path.basename(x) for x in hfs]}) — one per side per "
                "round"
            )
        embedded_het = None
        if hfs:
            findings, wrapper = extract_findings(hfs[0], os.path.basename(hfs[0]))
            for f in findings:
                if not isinstance(f, dict):
                    raise AssembleError(f"round {k} hetero: finding is not an object")
                did = _require_defect_id(f, f"round {k} hetero")
                if f"het-{did}" in seen_het_ids:
                    raise AssembleError(
                        f"round {k}: het- id {did!r} collides across rounds "
                        "(symmetric with the same-family class)"
                    )
                seen_het_ids.add(f"het-{did}")
                f["defect_id"] = f"het-{did}"
            rec["hetero_findings"] = findings
            rec["hetero_degraded"] = bool(wrapper.get("degraded", False))
            dps = wrapper.get("degraded_providers") or []
            for p in dps:
                if isinstance(p, dict) and p.get("subtype"):
                    rec["hetero_degraded_subtype"] = p["subtype"]
                    break
            embedded_het = wrapper.get("dispositions")
            if embedded_het is not None:
                if not isinstance(embedded_het, list):
                    raise AssembleError(
                        f"round {k} hetero: embedded dispositions not a list"
                    )
                embedded_het = _valid_entries(
                    embedded_het, f"round {k} hetero (embedded)"
                )
        # dispositions files + the three-way rule.
        df = disp_files.get(k, {})
        file_same = (
            load_dispositions_file(df["same"], os.path.basename(df["same"]))
            if "same" in df
            else None
        )
        file_het = (
            load_dispositions_file(df["hetero"], os.path.basename(df["hetero"]))
            if "hetero" in df
            else None
        )
        # ORPHAN: dispositions ENTRIES whose leg's findings are absent
        # refuse (never a merge into an empty side; an empty findings file
        # counts as absent — a disposition with no finding to match is the
        # engine's 1:1 violation, moved earlier).
        if file_same and not (sfs and sfs[0] and rec["same_findings"]):
            raise AssembleError(
                f"round {k}: same-side dispositions entries with no "
                "same-side findings (the orphan branch)"
            )
        if file_het and not rec["hetero_findings"]:
            raise AssembleError(
                f"round {k}: hetero dispositions file with no hetero "
                "findings (the orphan branch)"
            )
        # no-source refuse for present findings.
        if sfs and file_same is None and embedded_same is None:
            raise AssembleError(
                f"round {k} same: findings present with no dispositions "
                "source at all (the engine's 1:1 invariant, moved earlier; "
                "granularity r4 is the corpus witness class)"
            )
        if hfs and file_het is None and embedded_het is None:
            raise AssembleError(
                f"round {k} hetero: findings present with no dispositions source at all"
            )
        same_res = resolve_dispositions(k, "same", file_same, embedded_same)
        het_res = resolve_dispositions(k, "hetero", file_het, embedded_het)
        for d in het_res:
            d["defect_id"] = f"het-{d['defect_id']}"
        rec["dispositions"] = same_res + het_res
        # covered.json populates the LAST round only.
        if covered and k == expected[-1]:
            rec["core_claims_covered"] = covered
        rounds_out.append(rec)

    run_obj["rounds"] = rounds_out
    if v2:
        import review_trust
        import claim_audit

        try:
            review_trust.bind(root, run_obj, same_files, hetero_files)
            claim_dir = root / "claims"
            claim_files = (
                (claim_dir / "blind-map.json").is_file(),
                (claim_dir / "shared-map.json").is_file(),
                (claim_dir / "observations.jsonl").is_file(),
            )
            if all(claim_files):
                audit = claim_audit.collect(
                    root,
                    fr["core_claims"],
                    run_obj["rounds"],
                    is_terminal(run_dir),
                )
                run_obj["core_claims_covered"] = audit["covered"]
                run_obj["claim_audit"] = {
                    "covered": audit["covered"],
                    "observations": audit["observations"],
                    "map_differences": audit["map_differences"],
                    "coverage_note": audit["coverage_note"],
                }
                for round_no, round_data in enumerate(run_obj["rounds"], 1):
                    round_data["claim_observations"] = [
                        item
                        for item in audit["observations"]
                        if item["round"] == round_no
                    ]
            elif any(claim_files):
                raise ValueError(
                    "partial claims artifacts: blind-map.json, shared-map.json "
                    "and observations.jsonl must be present together"
                )
            else:
                # The run object is strict-keyset; the missing-audit disclosure
                # is emitted by converge.py from the absence of claim_audit.
                pass
        except (OSError, ValueError, KeyError, TypeError, AttributeError) as exc:
            raise AssembleError(f"review-v2: {exc}") from exc
    if return_data:
        return run_obj
    if notes:
        # Mid-round disclosures ride STDERR (never a run.json key — there is
        # no run-level coverage channel; the engine computes coverage).
        for n in notes:
            print(f"note: {n}", file=sys.stderr)

    if out_path:
        with open(out_path, "w", encoding="utf-8") as fh:
            json.dump(run_obj, fh, indent=1, ensure_ascii=False)
    else:
        json.dump(run_obj, sys.stdout, indent=1, ensure_ascii=False)
        print()
    return run_obj


# --- MC2: the packet check (--validate-only) ---------------------------------
#
# Pointer-or-duplicate, ONE locus (proposal §2.2): the schema validation
# points at converge.py's _validate_findings (imported; the FUNCTION is the
# target — mechanism is import here because both scripts live in infra/scripts);
# the KIND-ENUM half is DUPLICATE-pinned (a hand-rolled membership test — the
# wrapper's own prompt-builder pattern) so the check stays stdlib-armed and
# never graceful-skips on jsonschema absence.
DOC_FINDINGS_KINDS = (
    "contradiction",
    "authority-chain-break",
    "scope-creep",
    "structural-gap",
    "citation-error",
    "coverage-gap",
)


def validate_packet_dir(run_dir):
    """Validate every findings file against doc-findings' $defs/finding AND
    every dispositions file against the landed merger's entry shapes (the
    dispositions half, module D′ — one invocation, both packets). Returns a
    list of error strings (empty = green). A bad packet fails the ROUND
    loudly, naming the finding/file and the enum/invariant. The same list
    carries `note:`-prefixed suppression disclosures (a wholesale-rejected
    findings file on a side suppresses that side's orphan errors and the
    note reports them — they are not hard failures). The cross-round id
    continuity: every disposition id resolves to SOME round's findings id
    on the same side, as-written. The cross-round id COLLISION is refused
    here too (a finding id in two rounds of one side — the build's own
    collision class, mirrored; csr ADR #25): until it was, a run passed
    every per-round packet check and died at the final build. The same id
    on the OTHER side is no collision (sides resolve apart, as in the
    build; the het- prefixed side manages its own namespace).
    Build-owned residual, disclosed: the WITHIN-ROUND duplicate-id check
    stays with the build's resolve-then-dedupe (a duplicated id dies at the
    round's own build — the latency D′ accepts)."""
    errors = []
    try:
        import converge as _cvg  # the pointer locus (same dir)
    except ImportError:
        import importlib.util as _ilu

        _spec = _ilu.spec_from_file_location(
            "converge", os.path.join(os.path.dirname(__file__), "converge.py")
        )
        _cvg_mod = _ilu.module_from_spec(_spec)
        _spec.loader.exec_module(_cvg_mod)
        _cvg = _cvg_mod
    # _validate_findings' third arg is the jsonschema validator CLASS (it
    # builds its own validator); None when jsonschema is absent — the
    # SKIP-disclosed branch below never calls it then.
    _validator_cls = None
    if _cvg.HAVE_JSONSCHEMA:
        import jsonschema

        _validator_cls = jsonschema.Draft202012Validator
    schema_path = FINDINGS_SCHEMA_PATH
    try:
        with open(schema_path, encoding="utf-8") as fh:
            schema_obj = json.load(fh)
        finding_schema = _cvg._resolve_finding_schema(schema_obj)
    except _cvg.ConvergeError as e:
        finding_schema = None
        if _cvg.HAVE_JSONSCHEMA:
            errors.append(f"error: schema half disabled — {schema_path}: {e}")
    except (OSError, UnicodeDecodeError) as e:
        # an MC2-era silent-green gap, closed here (rule 3; provenance in
        # csr ADR #13): the schema half never no-ops unannounced when the
        # validator is armed — the disclosure rides the list and the round
        # conservatively fails (the jsonschema-absent note's own semantics)
        finding_schema = None
        if _cvg.HAVE_JSONSCHEMA:
            errors.append(
                f"note: schema half disabled — {schema_path} unreadable "
                f"({e}; rule 3 disclosed)"
            )
    except json.JSONDecodeError as e:
        finding_schema = None
        if _cvg.HAVE_JSONSCHEMA:
            errors.append(
                f"error: schema half disabled — {schema_path} unparseable "
                f"({e}) — a corrupt gate oracle, refused loudly"
            )

    if _cvg.HAVE_JSONSCHEMA and finding_schema is not None:
        try:
            _cvg._validate_findings([], finding_schema, _validator_cls)
        except _cvg.ConvergeError as exc:
            errors.append(f"findings schema invalid: {exc}")
            finding_schema = None

    findings_ids = {"same": {}, "hetero": {}}  # id -> the file first seen in
    rejected_findings = {"same": [], "hetero": []}
    for name in sorted(os.listdir(run_dir)):
        if not name.endswith(".json"):
            continue
        route, _ = classify_file(name)
        if route not in ("same", "hetero"):
            continue
        path = os.path.join(run_dir, name)
        try:
            findings, _w = extract_findings(path, name)
        except AssembleError as e:
            errors.append(str(e))
            rejected_findings[route].append(name)  # wholesale: ids unavailable
            continue
        for f in findings:
            if not isinstance(f, dict):
                errors.append(f"{name}: finding is not an object")
                continue
            did = f.get("defect_id")
            if not isinstance(did, str) or not did.strip():
                errors.append(
                    f"{name}: finding defect_id {did!r} is not a string and not a non-empty string "
                    "(the id-continuity half refuses it; the schema half "
                    "would also flag it)"
                )
                continue
            first_file = findings_ids[route].get(did)
            if first_file is not None and first_file != name:
                # the cross-round collision, mirrored (the build's own class):
                # ids are unique across rounds on a side; a duplicate WITHIN
                # one file stays build-owned (the within-round residual,
                # disclosed in the docstring), and the other side using the
                # same id is no collision (sides resolve apart, as in the
                # build — the het- prefixed side manages its own namespace)
                errors.append(
                    f"{name}: finding id {did!r} collides across rounds on the "
                    f"{route} side — already in {first_file} (ids are unique "
                    "across rounds on a side; rename one)"
                )
            else:
                findings_ids[route][did] = name
            did = f.get("defect_id", "?")
            # the kind-enum half: duplicate-pinned, stdlib-armed
            if f.get("kind") not in DOC_FINDINGS_KINDS:
                errors.append(
                    f"{name}: finding {did!r} kind {f.get('kind')!r} "
                    f"outside {DOC_FINDINGS_KINDS} — the packet check names "
                    "the finding and the enum"
                )
        # the schema half (ONCE per file): the POINTER locus — converge.py's
        # _validate_findings (the FUNCTION is the target). SKIP-disclosed
        # when jsonschema is absent (the kind half has no such gap).
        if _cvg.HAVE_JSONSCHEMA and finding_schema is not None:
            try:
                bad = _cvg._validate_findings(findings, finding_schema, _validator_cls)
            except _cvg.ConvergeError as exc:
                errors.append(
                    f"{name}: findings schema invalid: {exc} "
                    "(the pointer locus: converge._validate_findings)"
                )
            else:
                if bad:
                    errors.append(
                        f"{name}: {bad} (the pointer locus: converge._validate_findings)"
                    )
        elif not _cvg.HAVE_JSONSCHEMA:
            errors.append(
                f"note {name}: schema half skipped — jsonschema absent "
                "(kind-enum half only; rule 3 disclosed)"
            )
    # The dispositions half (module D′): every dispositions-pair FILE passes
    # through C's OWN landed merger functions — the entry-shape checks are
    # NOT re-derived (the C/D′ split, csr ADR #11 clause (d)). TWO adapt
    # steps: the functions RAISE AssembleError while this host collects
    # error STRINGS (catch per file; one error per file — they raise on the
    # first offending entry; the file is always named, the id where the
    # entry carries one — object/defect_id-less forms name the invariant
    # alone); and the side-recovery is a rule-7 MIRROR of the build scan's
    # slot test (it lives inside build()'s loop, not a callable). The
    # WITHIN-ROUND duplicate check stays build-owned (resolve-then-dedupe —
    # a duplicated id dies at the round's own build, the latency D′
    # accepts, disclosed); the EMBEDDED source is a build-time residual
    # (the file source only, mid-run).
    disp_accepted = {}  # (round_no, slot) -> validated entries
    disp_slot_files = {}  # (round_no, slot) -> path (the collision namer)
    for name in sorted(os.listdir(run_dir)):
        route, round_no = classify_file(name)
        if route != "dispositions":
            continue
        path = os.path.join(run_dir, name)
        try:
            entries = load_dispositions_file(path, name)
        except AssembleError as e:
            errors.append(str(e))
            continue
        # adapt step 2 — the slot-test mirror (build()'s own spelling)
        slot = "hetero" if "hetero" in name else "same"
        key = (round_no, slot)
        if key in disp_accepted:
            errors.append(
                f"round {round_no}: two {slot}-side dispositions files "
                f"({os.path.basename(disp_slot_files[key])}, {name}) — the "
                "build refuses the silent last-wins; mirrored here"
            )
            continue
        disp_slot_files[key] = path
        disp_accepted[key] = entries
    # The cross-round orphan check (module D′): every disposition id across
    # the per-file-accepted dispositions files must resolve to SOME round's
    # findings id ON THE SAME SIDE, AS-WRITTEN (never normalized/stripped —
    # id forms vary per round; the het- prefix is a build-time record-side
    # transform, the files carry whatever they carry). ONLY a
    # wholesale-rejected findings file (extraction failure) excludes ids —
    # per-kind violations name without excluding; a wholesale rejection on
    # a side SUPPRESSES AND REPORTS that side's orphan errors (the rejected
    # file's ids are not extractable; per-id attribution is impossible).
    # Re-disposition under a prior id PASSES (the legality distinction —
    # the engine's same-round 1:1 stays the terminal authority).
    suppressed = {"same": 0, "hetero": 0}
    for key in sorted(disp_accepted):
        slot = key[1]
        fname = os.path.basename(disp_slot_files[key])
        for d in disp_accepted[key]:
            did = d["defect_id"]
            if did in findings_ids[slot]:
                continue
            if rejected_findings[slot]:
                suppressed[slot] += 1
                continue
            errors.append(
                f"{fname}: disposition {did!r} matches no findings id on "
                f"the {slot} side in any round (the cross-round orphan)"
            )
    for slot in ("same", "hetero"):
        if suppressed[slot]:
            names = ", ".join(rejected_findings[slot])
            errors.append(
                f"note: {suppressed[slot]} orphan error(s) on the {slot} "
                "side SUPPRESSED — the wholesale-rejected findings "
                f"file(s) {names} are primary (their ids are not "
                "extractable; rule 3 disclosed)"
            )
    return errors


def main(argv=None):
    ap = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    ap.add_argument("run_dir", help="the run dir (frame.md + round files)")
    ap.add_argument(
        "--out",
        default="",
        help="write run.json to PATH "
        "(default: in-dir run.json; a scratch --out leaves the dir untouched)",
    )
    ap.add_argument(
        "--cap",
        type=int,
        default=None,
        help="override the Frame cap (honored on ANY build; the live-case "
        "discipline is caller-side — the builder never parses lift prose)",
    )
    ap.add_argument(
        "--validate-only",
        action="store_true",
        help="the packet check: validate every findings file against "
        "doc-findings' $defs/finding AND every dispositions file against "
        "the merger's entry shapes + cross-round id continuity (both "
        "packets, one invocation)",
    )
    args = ap.parse_args(argv)

    try:
        if args.validate_only:
            errors = validate_packet_dir(args.run_dir)
            marker = os.path.join(args.run_dir, "review-v2.json")
            inputs_marker = os.path.join(args.run_dir, "inputs", "1-same.json")
            if os.path.isfile(marker) or os.path.isfile(inputs_marker):
                try:
                    build(args.run_dir, return_data=True)
                except AssembleError as exc:
                    errors.append(str(exc))
            for e in errors:
                print(f"error: {e}", file=sys.stderr)
            return 1 if errors else 0
        out = args.out or os.path.join(args.run_dir, "run.json")
        build(args.run_dir, out_path=out, cap_override=args.cap)
        return 0
    except AssembleError as e:
        print(f"error: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
