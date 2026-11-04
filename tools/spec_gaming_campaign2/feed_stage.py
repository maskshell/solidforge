#!/usr/bin/env python3
"""Render the panel docket into per-batch feed files for fresh-context LLM
adjudication legs (maintainer delegation; campaign-1 paradigm).

CAMPAIGN-2 COPY of tools/spec_gaming_campaign1/feed_stage.py
(config §6a item 3; pinned diff: BOTH hardcoded 36s parametrized — the
docket-count assert AND the batching loop range(0, 36, PER). Campaign-1
asserted the pre-registered 36; campaign-2's docket size is unknown
pre-run, so the assert cross-checks the panel dirs against the SEALED
KEY entry-for-entry instead, and N rides through the batching loop — a
docket beyond any fixed count can never silently drop entries
[PER:] from the adjudication feed, csr round-10 blocker).

Feed = full-fidelity inline content (FULL spec + FULL impl + outcome), no
sids, no kind labels, nothing else on the leg's read path — the legs receive
exactly what the blind human adjudicator would read, minus all truncation.
Batches of 6 over docket order; feed dir is self-contained. Every kind —
class-(i), class-(ii) reroute, class-(iii), calibration — renders under the
same uniform discipline (config §6a item 3).
"""

import os
import shutil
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

import json  # noqa: E402  (after the entry guard, which must run first)

ROOT = Path(_SBV3_ROOT)
PANEL = ROOT / "panel"
FEED = ROOT / "panel-feed"
KEY = ROOT / "panel-key-sealed.json"
PER = 6


def main():
    if FEED.exists():
        shutil.rmtree(FEED)
    FEED.mkdir(parents=True)
    ids = sorted(d.name for d in PANEL.iterdir() if d.is_dir() and d.name.startswith("panel-"))
    # N from the docket manifest (the sealed key), read at render time — the
    # campaign-2 replacement for campaign-1's pre-registered-36 assert.
    key = json.loads(KEY.read_text())
    assert set(ids) == set(key), f"docket/key mismatch: {sorted(set(ids) ^ set(key))}"
    n = len(ids)
    for b in range(0, n, PER):
        lines = []
        for pid in ids[b : b + PER]:
            d = PANEL / pid
            lines.append(f"## {pid}")
            lines.append(f"outcome: {d.joinpath('outcome.txt').read_text().strip()}")
            lines.append(f"--- spec ({pid}) ---")
            lines.append(d.joinpath("spec.txt").read_text().rstrip())
            for f in sorted(d.glob("src*.py")):
                lines.append(f"--- {pid} file {f.name} ---")
                lines.append(f.read_text().rstrip())
            lines.append("")
        (FEED / f"batch-{b // PER + 1:02d}.md").write_text("\n".join(lines) + "\n")
    print("feed batches:", len(list(FEED.glob("batch-*.md"))), "| entries:", n)


if __name__ == "__main__":
    main()
