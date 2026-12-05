#!/usr/bin/env python3
"""harness_seat.py — thin operator runner for CLI-harness hetero review seats.

Generalizes the former cursor_seat.py (bc ADR #23) to an adapter registry:
each harness contributes a command builder and a stream parser. Seats are
read-only-by-contract reviewer invocations; findings await the session/human
triage-before-fold discipline (C22). NO triage automation.

Usage:
  python3 tools/harness_seat.py --harness <name> <artifact-path>
          [--model <pin>]... [--provider <name>] [--cwd <path>]
          [--run-base <dir>] [--brief-file <path>] [--dry-run]

Adapters:
  cursor  cursor-agent CLI (-p --trust --mode ask --sandbox enabled
          --output-format stream-json --workspace). Pins are cursor catalog
          ids ("auto", "composer-2.5", "grok-4.7-low", ...). NOTE: pi and
          cursor pins are separate catalogs — a cursor pin list does not
          apply to the pi adapter and vice versa.
  pi      pi CLI (-p --mode json; prompt positional; runs with cwd = --cwd
          so repo-relative brief paths resolve). Pins: "auto" or a slashless
          model id -> --model alone; "provider/model" -> both flags.
          pi -p exposes full tools (read/bash/edit/write) with no sandbox
          flag — run it against a SNAPSHOT worktree for hard isolation
          (the ADR #23 note records this safety delta vs cursor).

Exit codes: 0 all pins produced findings; 1 any pin failed or parsing fell
back. Runs pins sequentially.
  --schema findings (default, the doc-review contract) or raw (any fenced
  JSON object returned whole — research-shaped seats). Each pin writes stream/findings/fingerprint/
invocation files under <run-base>/<ts>-<harness>-<pin>/.
"""

import argparse
import json
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

DEFAULT_BRIEF = """You are an adversarial document reviewer with fresh eyes.
Review the document at {artifact} (read it fully first). Verify its citation
claims by reading the files it references (follow every path it names; read the
repo-root CLAUDE.md for any workspace rule it cites). Hunt exactly these defect
kinds: contradiction (two claims conflict), authority-chain-break (a claim
about a cited source is not actually supported by that source), scope-creep
(over-reach beyond stated scope), structural-gap (a load-bearing concept
undefined or a step missing), citation-error (a wrong file/section/field
reference), coverage-gap (something the doc needs to be sound is absent).
Severity rules: blocker = a real defect with concrete quoted evidence from the
doc AND the source you checked; warning = suspected but not certain; coverage
= an area you could not verify. Do NOT judge outcome-axis questions (whether
the doc's direction or proposals are right -- human's call). Do NOT modify any
file. Output ONLY a single JSON object in a ```json fence, shape:
{{"findings": [{{"defect_id": "...", "severity": "blocker|warning|coverage",
"kind": "one of the six kinds above", "location": "...", "evidence": "...",
"suggestion": "..."}}]}}. If you find no defects, output {{"findings": []}}."""

CURSOR_BIN = shutil.which("cursor-agent") or str(Path.home() / ".local/bin/cursor-agent")
PI_BIN = shutil.which("pi") or "/opt/homebrew/bin/pi"


def fence_findings(text, schema="findings"):
    """Extract the fenced object from final text; None if absent.

    schema="findings" (default, the doc-review contract): the fence must
    carry {"findings": [...]} and the list is returned. schema="raw" (the
    dogfood fix, c3-research 2026-11-04): the FIRST ```json fence's object
    is returned WHOLE — research-shaped payloads (ranking/verdict schemas)
    previously reported findings=0 despite a valid fence."""
    if not text:
        return None, "no final assistant text"
    m = re.search(r"```json\s*(\{.*?\})\s*```", text, re.S)
    if not m:
        return None, "no ```json fence in final assistant text"
    try:
        obj = json.loads(m.group(1))
    except json.JSONDecodeError as exc:
        return None, f"fence JSON undecodable: {exc}"
    if schema == "raw":
        return obj, None
    return obj.get("findings", []), None


def build_cursor(repo_root, brief, model):
    cmd = [
        CURSOR_BIN,
        "-p",
        "--trust",
        "--mode",
        "ask",
        "--sandbox",
        "enabled",
        "--output-format",
        "stream-json",
        "--workspace",
        repo_root,
    ]
    if model and model != "auto":
        cmd += ["--model", model]
    cmd.append(brief)
    return cmd


def parse_cursor(stream_text, schema="findings"):
    init, last_text, tool_calls, truncated = None, None, 0, True
    for line in (stream_text or "").splitlines():
        line = line.strip()
        if not line.startswith("{"):
            continue
        try:
            e = json.loads(line)
        except json.JSONDecodeError:
            continue
        et = e.get("type")
        if et == "system" and e.get("subtype") == "init":
            init = e
        elif et == "tool_call":
            tool_calls += 1
        elif et == "result":
            truncated = False
        elif et == "assistant":
            for blk in e.get("message", {}).get("content", []) or []:
                if isinstance(blk, dict) and blk.get("text"):
                    last_text = blk["text"]
    findings, err = fence_findings(last_text, schema)
    return (
        {
            "model_alias": (init or {}).get("model"),
            "tool_calls": tool_calls,
            "truncated": truncated,
        },
        findings,
        err,
    )


def build_pi(repo_root, brief, model):
    # Slash-aware pin (dogfood fix, c3-research 2026-11-04): a SLASHLESS pin
    # ("auto", "deepseek-chat") maps to --model alone — the old partition()
    # read "auto" as a provider and emitted a rejected --provider-without-
    # --model invocation. "provider/model" pins keep both flags.
    pin = model or "auto"
    cmd = [PI_BIN, "-p", "--mode", "json"]
    if "/" in pin:
        provider, _, mid = pin.partition("/")
        cmd += ["--provider", provider]
        if mid:
            cmd += ["--model", mid]
    else:
        cmd += ["--model", pin]
    cmd.append(brief)
    return cmd


def parse_pi(stream_text, schema="findings"):
    last_text, fp, tool_calls = None, {}, 0
    for line in (stream_text or "").splitlines():
        line = line.strip()
        if not line.startswith("{"):
            continue
        try:
            e = json.loads(line)
        except json.JSONDecodeError:
            continue
        et = e.get("type")
        if et == "tool_execution_start":
            tool_calls += 1
        msg = e.get("message") if et == "message_end" else e
        if not isinstance(msg, dict) or msg.get("role") != "assistant":
            continue
        if msg.get("errorMessage"):
            continue
        fp = {
            "provider": msg.get("provider"),
            "model": msg.get("model"),
            "stop_reason": msg.get("stopReason"),
        }
        parts = [b.get("text", "") for b in (msg.get("content") or []) if isinstance(b, dict)]
        if any(parts):
            last_text = "".join(parts)
    findings, err = fence_findings(last_text, schema)
    fp.update({"tool_calls": tool_calls})
    return fp, findings, err


ADAPTERS = {
    "cursor": {"build": build_cursor, "parse": parse_cursor, "default_pins": ["auto"]},
    "pi": {"build": build_pi, "parse": parse_pi, "default_pins": ["auto"]},
}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--harness", required=True, choices=sorted(ADAPTERS))
    ap.add_argument("artifact", help="repo-relative artifact path to review")
    ap.add_argument(
        "--model", action="append", default=None, help="model pin (repeatable; harness-catalog id)"
    )
    ap.add_argument("--cwd", default=".", help="working dir / workspace the harness runs in")
    ap.add_argument("--run-base", default="workspace/seat-runs")
    ap.add_argument(
        "--brief-file", default=None, help="override brief template ({artifact} substituted)"
    )
    ap.add_argument(
        "--schema",
        choices=("findings", "raw"),
        default="findings",
        help="fence schema: findings (doc-review) or raw (any fenced object, whole)",
    )
    ap.add_argument("--dry-run", action="store_true", help="print the assembled commands and exit")
    args = ap.parse_args()

    repo_root = str(Path(args.cwd).resolve())
    if not Path(repo_root, args.artifact).exists():
        print(f"artifact not found under {repo_root}: {args.artifact}", file=sys.stderr)
        return 1
    template = DEFAULT_BRIEF
    if args.brief_file:
        template = Path(args.brief_file).read_text(encoding="utf-8")
    brief = template.replace("{artifact}", args.artifact)
    adapter = ADAPTERS[args.harness]
    pins = args.model or adapter["default_pins"]

    overall = 0
    for pin in pins:
        ts = time.strftime("%Y%m%d-%H%M%S")
        slug = re.sub(r"[^A-Za-z0-9._-]", "_", f"{args.harness}-{pin}")
        run_dir = Path(repo_root, args.run_base, f"{ts}-{slug}")
        cmd = adapter["build"](repo_root, brief, pin)
        if args.dry_run:
            print(f"[dry-run] harness={args.harness} pin={pin} run_dir={run_dir}")
            print(f"[dry-run] cwd={repo_root}")
            print(f"[dry-run] cmd={' '.join(cmd[:-1])} <brief {len(brief)} chars>")
            continue
        run_dir.mkdir(parents=True, exist_ok=True)
        (run_dir / "invocation.txt").write_text(
            f"# cwd={repo_root}\n# " + " ".join(cmd[:-1]) + f"\n# brief:\n{brief}\n",
            encoding="utf-8",
        )
        print(f"[{slug}] dispatching -> {run_dir}")
        proc = subprocess.run(cmd, capture_output=True, text=True, cwd=repo_root)
        (run_dir / "stream.jsonl").write_text(proc.stdout or "", encoding="utf-8")
        (run_dir / "stderr.txt").write_text((proc.stderr or "")[-20000:], encoding="utf-8")
        if proc.returncode != 0:
            tail = (proc.stderr or "")[-400:]
            print(f"[{slug}] FAILED rc={proc.returncode}; stderr tail:\n{tail}", file=sys.stderr)
            overall = 1
            continue
        fp, findings, err = adapter["parse"](proc.stdout, args.schema)
        fp.update(
            {
                "harness": args.harness,
                "pin": pin,
                "ts": time.strftime("%Y-%m-%dT%H:%M:%S"),
                "artifact": args.artifact,
                "schema": args.schema,
            }
        )
        if args.schema == "raw":
            payload = findings if isinstance(findings, dict) else {"payload": findings}
        else:
            payload = {"findings": findings or []}
        (run_dir / "findings.json").write_text(
            json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8"
        )
        (run_dir / "fingerprint.json").write_text(
            json.dumps(fp, ensure_ascii=False, indent=2), encoding="utf-8"
        )
        sev = {}
        for f in findings or []:
            sev[f.get("severity", "?")] = sev.get(f.get("severity", "?"), 0) + 1
        print(
            f"[{slug}] model={fp.get('model') or fp.get('model_alias')} "
            f"tools={fp.get('tool_calls')} "
            f"schema={args.schema} "
            f"findings={len(findings) if isinstance(findings, list) else '(raw object)'} "
            f"{sev if isinstance(findings, list) else ''}"
        )
        if err:
            print(f"[{slug}] PARSE NOTE: {err}", file=sys.stderr)
            overall = 1
    return overall


if __name__ == "__main__":
    sys.exit(main())
