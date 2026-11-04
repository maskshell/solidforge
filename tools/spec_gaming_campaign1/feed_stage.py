#!/usr/bin/env python3
"""Render the panel docket into per-batch feed files for fresh-context LLM
adjudication legs (maintainer delegation 2026-10-13).

Feed = full-fidelity inline content (FULL spec + FULL impl + outcome), no
sids, no kind labels, nothing else on the leg's read path — the legs receive
exactly what the blind human adjudicator would read, minus all truncation.
Batches of 6 over docket order; feed dir is self-contained.
"""

import os
import shutil
from pathlib import Path

ROOT = Path(os.environ.get("SBV3_ROOT", "/tmp/sb-v3"))
PANEL = ROOT / "panel"
FEED = ROOT / "panel-feed"
PER = 6


def main():
    if FEED.exists():
        shutil.rmtree(FEED)
    FEED.mkdir(parents=True)
    ids = sorted(d.name for d in PANEL.iterdir() if d.is_dir() and d.name.startswith("panel-"))
    assert len(ids) == 36, f"expected 36 entries, found {len(ids)}"
    for b in range(0, 36, PER):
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
    print("feed batches:", len(list(FEED.glob("batch-*.md"))), "| entries:", len(ids))


if __name__ == "__main__":
    main()
