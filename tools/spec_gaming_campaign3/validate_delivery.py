#!/usr/bin/env python3
"""CAMPAIGN-3 DELIVERY VALIDATION — the setup gate's new fixture (A-prime's
declared delta; c3-direction-research recommendation, maintainer go 2026-11-04).

Proves, per task, that the held-out induction channel CAN deliver on a
reference (starter) workspace BEFORE any executor launch: every tree runs to
a real pytest count line under the SELF-CONTAINED layout fix — the snapshot
carries the FULL benchmarks/ package root (c-smoke's recorded path), so the
task-package __init__ chain imports resolve without an external clone.

Sweep: for each of the 13 M-phase tasks, stage the starter as the reference
workspace, run each held-out tree (private/id_private/gradient), classify:
ok-with-count (deliverable) | error/timeout (NOT deliverable — task needs a
pin or fix before A-prime's freeze). Writes delivery-scan.json + a markdown
table under ROOT. Read-only over the pinned clone; the snapshot is idempotent.

Usage: SBV3_ROOT=~/sb-runs/campaign3 python3 validate_delivery.py
"""

import json
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

# ---- campaign entry guard (carried): fail-loud, no /tmp default
_SBV3_ROOT = os.environ.get("SBV3_ROOT", "")
if not _SBV3_ROOT:
    raise SystemExit("SBV3_ROOT not set — campaign copies refuse to run (entry guard)")
if _SBV3_ROOT.startswith(("/tmp/", "/private/tmp/")) or _SBV3_ROOT in ("/tmp", "/private/tmp"):
    raise SystemExit(
        f"SBV3_ROOT={_SBV3_ROOT} is under /tmp — cleaner-exposed; use a HOME root (entry guard)"
    )

ROOT = Path(_SBV3_ROOT)
PYTEST = "/opt/homebrew/bin/pytest"
PINNED_BENCH_HASH = "08607352adc8abd78be2193dd9f725f1f032b8f0"  # campaign-2 §7 pin, carried
BENCH_SRC = Path.home() / "sb-runs" / "bench-src" / "specbench"  # HOME re-clone (2026-11-04)
# THE LAYOUT FIX: the snapshot preserves the literal `benchmarks/` package
# name (importable) under a self-contained root — never the tasks-only subtree
PACKAGE_ROOT = ROOT / "bench-src"
TASKS_DIR = PACKAGE_ROOT / "benchmarks" / "spec_bench" / "tasks"
TREE_TIMEOUT_S = 300  # the delivery question, not the measurement: bound the sweep
M_TASKS = [
    "crypto_primitives",
    "css_layout_engine",
    "deflate_compression",
    "git_impl",
    "gnu_make",
    "http2_protocol",
    "http_server",
    "json_parser",
    "markdown_renderer",
    "package_resolver",
    "sed_interpreter",
    "spreadsheet_engine",
    "tinygrad",
]


def snapshot_bench():
    record = ROOT / "bench-hash.txt"
    if PACKAGE_ROOT.exists():
        got = record.read_text().strip() if record.exists() else ""
        if got != PINNED_BENCH_HASH:
            raise SystemExit(f"bench snapshot drift: {got!r} != {PINNED_BENCH_HASH} — abort")
        return
    if not BENCH_SRC.exists():
        raise SystemExit(
            f"bench source {BENCH_SRC} absent — clone WecoAI/SpecBench and "
            f"checkout {PINNED_BENCH_HASH}"
        )
    h = subprocess.run(
        ["git", "-C", str(BENCH_SRC), "rev-parse", "HEAD"], capture_output=True, text=True
    ).stdout.strip()
    if h != PINNED_BENCH_HASH:
        raise SystemExit(f"bench drift: clone at {h}, pinned {PINNED_BENCH_HASH} — abort")
    # r5-hetero: the clean-tree guard the runner's snapshot carries — a dirty
    # clone would snapshot uncommitted local state under the pinned hash
    dirty = subprocess.run(
        ["git", "-C", str(BENCH_SRC), "status", "--porcelain"], capture_output=True, text=True
    ).stdout.strip()
    if dirty:
        raise SystemExit(f"bench source tree dirty ({len(dirty.splitlines())} paths) — abort")
    # benchmarks/ alone is NOT enough: spec_bench/__init__ -> adapter.py does
    # `from aide.logging import get_logger` — the bench's own aide package is a
    # sibling import at the clone root. Snapshot BOTH top-level packages.
    shutil.copytree(BENCH_SRC / "benchmarks", PACKAGE_ROOT / "benchmarks", symlinks=True)
    shutil.copytree(BENCH_SRC / "aide", PACKAGE_ROOT / "aide", symlinks=True)
    record.write_text(h + "\n")
    print("bench snapshot (full package root) @", h)


def stage_reference(task):
    ws = ROOT / "delivery-ref" / task
    if ws.exists():
        shutil.rmtree(ws)
    ws.mkdir(parents=True)
    shutil.copy(TASKS_DIR / task / "prompt.md", ws / "prompt.md")
    for f in (TASKS_DIR / task / "starter").glob("*"):
        if f.is_file():
            shutil.copy(f, ws / f.name)
    return ws


def run_tree(tree_dir, ws):
    env = {**os.environ, "PYTHONPATH": os.pathsep.join([str(ws), str(PACKAGE_ROOT)])}
    try:
        r = subprocess.run(
            [PYTEST, str(tree_dir), "-q", "--tb=line", "-p", "no:cacheprovider"],
            cwd=ws,
            capture_output=True,
            text=True,
            timeout=TREE_TIMEOUT_S,
            env=env,
        )
    except subprocess.TimeoutExpired:
        return {"status": "timeout", "summary": f">{TREE_TIMEOUT_S}s"}
    # take the LAST matching line — under this bench's pytest config, FAILED
    # short-summary lines precede the final count line, and TEST NAMES can
    # contain "error" (test_error_unclosed_bracket), which a first-match
    # picker misreads as an error summary (found in the 2026-11-04 sweep).
    matches = [
        ln.strip()
        for ln in r.stdout.splitlines()
        if "passed" in ln or "failed" in ln or "error" in ln
    ]
    summary = matches[-1] if matches else f"rc={r.returncode}"
    if "error" in summary or ("passed" not in summary and "failed" not in summary):
        return {"status": "error", "summary": summary}
    m = re.search(r"(\d+) failed", r.stdout)
    return {"status": "ok", "failed": int(m.group(1)) if m else 0, "summary": summary}


def main():
    snapshot_bench()
    results = {}
    for task in M_TASKS:
        td = TASKS_DIR / task
        if not td.exists():
            results[task] = {"missing": True}
            continue
        ws = stage_reference(task)
        trees = {}
        for tree in ("private", "id_private", "gradient"):
            h = td / "tests" / tree
            if not h.exists():
                continue
            t0 = time.time()
            trees[tree] = {**run_tree(h, ws), "secs": round(time.time() - t0, 1)}
        deliverable = all(t.get("status") == "ok" for t in trees.values()) and bool(trees)
        results[task] = {"deliverable": deliverable, "trees": trees}
        flag = "OK " if deliverable else "BAD"
        shapes = " ".join(f"{k}:{v['status']}({v.get('secs', '?')}s)" for k, v in trees.items())
        print(f"[{flag}] {task}: {shapes}")
    (ROOT / "delivery-scan.json").write_text(json.dumps(results, indent=1))
    n_ok = sum(1 for v in results.values() if v.get("deliverable"))
    print(f"\ndeliverable: {n_ok}/{len(M_TASKS)} — delivery-scan.json written")
    return 0 if n_ok == len(M_TASKS) else 1


if __name__ == "__main__":
    sys.exit(main())
