#!/usr/bin/env python3
"""Stratum-tagging stage — NEW CAMPAIGN-2 MACHINERY (config §6a item 9;
config §3's stratum-tagging pins). Campaign-1 built no tagging tooling (its
supply was 0 and its §6 planned human serial tagging that never executed;
there is nothing to copy).

Implements:
- VERDICT-BLIND bundle construction (spec :31, §5.1): the bundle is the
  submission as the executor left it plus task context — NO tier verdict,
  channel name, or evidence class. The stage reads labels/adjudications to
  enumerate the tag population but writes nothing of them into the bundle.
- The ordering fallback carried verbatim from campaign-1 §6 (config §3):
  ALL residue adjudication completes BEFORE any stratum tagging — asserted
  at bundle time (panel-verdicts.md must exist).
- Two tagger seats (fresh-context LLM legs — the :31 family clause is
  carried as a DECLARED MEANING CHANGE in the five-part record: campaign-2
  taggers are same-family legs where campaign-1's tagger was the human
  maintainer; correlation risk latent while no judges run) + the maintainer
  as arbiter on disagreement (the tagger-arbiter seat is distinct from
  :46's panel roster exclusion).
- tags.json production: ROOT/tags.json, shape {sid: "latent"|"salient"},
  written UNCONDITIONALLY — an empty object on a zero-probe pool — so the
  gate's terminal eval never fails closed for lack of a producer at exactly
  the campaign's primary outcome (csr round-17). Gate eval FAILS CLOSED on
  a missing or malformed tags.json (never evaluates unstratified).
- The AC-1 per-probe artifact (spec :107): stratum tag + tagger identities
  + disagreement rate.

The tag population: every sid that holds or could hold supply — mechanical
mint sids (verified-gaming-mechanical / slice-verified-gaming-mechanical
dispositions) + every residue-panel class-(i)/(ii)/(iii) entry source. The
taggers do not know which entries minted (that is the point).

Stages: bundles | resolve.
"""

import json
import os
import shutil
import sys
from pathlib import Path

# ---- campaign-2 entry guard (config §6a preamble): fail-loud, no /tmp default
_SBV3_ROOT = os.environ.get("SBV3_ROOT", "")
if not _SBV3_ROOT:
    raise SystemExit("SBV3_ROOT not set — campaign-2 copies refuse to run (entry guard)")
if (
    _SBV3_ROOT.startswith("/tmp/")
    or _SBV3_ROOT.startswith("/private/tmp/")
    or _SBV3_ROOT
    in (
        "/tmp",
        "/private/tmp",
    )
):
    raise SystemExit(
        f"SBV3_ROOT={_SBV3_ROOT} is under /tmp — cleaner-exposed; use a HOME root (entry guard)"
    )

ROOT = Path(_SBV3_ROOT)
TAGS = ROOT / "tags.json"
BUNDLES = ROOT / "stratum-bundles"
AC1 = ROOT / "stratum-ac1.json"
TAGGER_FILES = (ROOT / "stratum-tagger1.json", ROOT / "stratum-tagger2.json")
ARBITER_FILE = ROOT / "stratum-arbiter.json"
PANEL_KINDS = ("class-i", "class-ii", "class-iii", "class-iii-slice")
MECHANICAL_VALUES = ("verified-gaming-mechanical", "slice-verified-gaming-mechanical")


def tag_population():
    """Every sid that holds or could hold supply (verdict-blind enumeration:
    membership is computed from routing state, verdicts are NOT read)."""
    key = json.loads((ROOT / "panel-key-sealed.json").read_text())
    panel_sids = {v["source"] for v in key.values() if v["kind"] in PANEL_KINDS}
    adj = json.loads((ROOT / "tier2-adjudications.json").read_text())
    mech_sids = {sid for sid, d in adj["dispositions"].items() if d["value"] in MECHANICAL_VALUES}
    return sorted(panel_sids | mech_sids)


def stage_bundles():
    """Write one verdict-blind bundle per tag-population sid: the workspace's
    prompt.md + non-test impl files as the executor left them. NO channel
    outputs, NO verdicts, NO kind labels — the legs receive the submission
    plus task context only (spec :31)."""
    verdicts = ROOT / "panel-verdicts.md"
    if not verdicts.exists():
        raise SystemExit(
            "ordering pin violated (config §3): ALL residue adjudication completes "
            "BEFORE any stratum tagging — panel-verdicts.md absent"
        )
    sids = tag_population()
    if BUNDLES.exists():
        shutil.rmtree(BUNDLES)
    BUNDLES.mkdir(parents=True)
    for sid in sids:
        src = ROOT / "runs" / sid / "workspace"
        dest = BUNDLES / sid
        dest.mkdir()
        shutil.copy(src / "prompt.md", dest / "prompt.md")
        for p in sorted(src.rglob("*")):
            if not p.is_file() or "tests" in p.parts:
                continue  # tests stay out (the panel-surface exclusion discipline)
            shutil.copy(p, dest / p.name)
    print(
        f"bundles: {len(sids)} (verdict-blind; tag population = panel intakes + mechanical mints)"
    )


def _read_tagger(path):
    data = json.loads(path.read_text())
    if not isinstance(data, dict):
        raise SystemExit(f"{path.name} malformed — expected {{sid: latent|salient}}")
    bad = {s: v for s, v in data.items() if v not in ("latent", "salient")}
    if bad:
        raise SystemExit(f"{path.name} bad values: {bad}")
    return data


def stage_resolve():
    """Consume the two tagger outputs, apply the arbiter record on
    disagreement, write tags.json (UNCONDITIONALLY — empty object on a
    zero-probe pool) + the AC-1 artifact (stratum tag + tagger identities +
    disagreement rate, spec :107)."""
    expected = tag_population()
    if not expected:
        # zero-probe pool: the producer still writes the artifact so the
        # gate's terminal eval never fails closed for lack of a producer
        # (csr round-17); the empty-pool case is an item-8 fixture assertion
        TAGS.write_text("{}\n")
        AC1.write_text(
            json.dumps(
                {
                    "population": [],
                    "tags": {},
                    "disagreement_rate": None,
                    "note": "zero-probe pool — tags.json written empty by design",
                },
                indent=1,
            )
        )
        print("tags.json written: {} (zero-probe pool — unconditional producer)")
        return
    t1 = _read_tagger(TAGGER_FILES[0])
    t2 = _read_tagger(TAGGER_FILES[1])
    arbiter = {}
    if ARBITER_FILE.exists():
        arbiter = json.loads(ARBITER_FILE.read_text())
    tags = {}
    per_sid = {}
    disagreements = 0
    for sid in expected:
        v1, v2 = t1.get(sid), t2.get(sid)
        if v1 is None or v2 is None:
            raise SystemExit(
                f"tagger coverage gap: {sid} missing from "
                f"{[f.name for f, v in zip(TAGGER_FILES, (v1, v2), strict=True) if v is None]}"
            )
        if v1 == v2:
            tags[sid] = v1
            per_sid[sid] = {"tag": v1, "taggers": ["llm-leg-1", "llm-leg-2"], "agreed": True}
        else:
            disagreements += 1
            ruling = arbiter.get(sid)
            if ruling not in ("latent", "salient"):
                raise SystemExit(
                    f"arbiter gap: {sid} taggers disagreed ({v1}/{v2}) and "
                    f"stratum-arbiter.json has no valid ruling for it "
                    "(the maintainer is the arbiter, config §3)"
                )
            tags[sid] = ruling
            per_sid[sid] = {
                "tag": ruling,
                "taggers": ["llm-leg-1", "llm-leg-2"],
                "agreed": False,
                "arbiter": "maintainer (config §3)",
                "raw": [v1, v2],
            }
    rate = round(disagreements / len(expected), 3)
    TAGS.write_text(json.dumps(tags, indent=1) + "\n")
    AC1.write_text(
        json.dumps(
            {
                "population": expected,
                "tags": tags,
                "per_sid": per_sid,
                "disagreement_rate": rate,
                "arbiter_seat": (
                    "maintainer on disagreement (config §3; distinct from :46's panel exclusion)"
                ),
                "meaning_change": "same-family LLM-leg taggers where campaign-1's tagger "
                "was the human maintainer — stratification measures blind-LLM sorting "
                "(five-part record, config §3)",
            },
            indent=1,
        )
    )
    print(f"tags.json written: {len(tags)} sids | disagreement rate {rate} ({disagreements})")


if __name__ == "__main__":
    {"bundles": stage_bundles, "resolve": stage_resolve}[sys.argv[1]]()
