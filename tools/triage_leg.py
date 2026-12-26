#!/usr/bin/env python3
"""triage_leg.py — thin anchor-session leg that DRAFTS triage dispositions.

Promoted from the 2026-11-07 selfevolution spike (both replay candidates
passed; record: docs/selfevolution-orchestrator-record.md) per csr
ADR #34. Given review-leg findings (csr-shaped JSON, any source) plus the
artifact text they were raised against, spawns ONE deepseek-flash `claude -p`
leg on the substrate pattern (profile env injection — mirrors csr
profiles/deepseek.json; token via DEEPSEEK_ANTHROPIC_AUTH_TOKEN from
.env.solidforge, shell wins) and returns a disposition DRAFT: per finding,
fixed | rejected with a verbatim-evidence justification.

SEAT BOUNDARY (csr ADR #34): drafting only. The fold — applying dispositions
to the artifact — stays anchor/human-side (the C22 triage-before-fold
contract). This is a single-shot leg, NOT an orchestrator: no loop, no
cross-invocation state, no worker class, no unattended authority.

Deterministic post-checks run on EVERY result (rule 3 — the brief re-states
them WITH this enforcement locus): (1) fabrication — every evidence quote
must be a whitespace-normalized verbatim substring (>= 30 norm chars) of the
fed findings or the fed artifact; any hit is a HARD FAIL (exit 1); (2)
coverage — every input defect_id dispositioned exactly once; gaps/dups are
reported loudly and exit 2.

Usage:
  python3 tools/triage_leg.py --findings same-family=round5-findings.json \\
          [--findings hetero=round5-hetero.json] --artifact <doc.md> \\
          [--priors round4-dispositions.json ...] [--label r5] \\
          [--run-base workspace/triage-legs] [--timeout 480] [--max-turns 4] \\
          [--dry-run]

Exit codes: 0 clean draft; 1 hard fail (spawn/parse/fabrication); 2 coverage
gaps (draft usable, gaps disclosed in result JSON). Writes prompt.txt /
result.json / invocation.txt under <run-base>/<ts>-<label>/.
"""

import argparse
import json
import os
import re
import subprocess
import sys
import time

PROFILE_ENV = {
    "ANTHROPIC_BASE_URL": "https://api.deepseek.com/anthropic",
    "ANTHROPIC_DEFAULT_FABLE_MODEL": "deepseek-flash[1m]",
    "ANTHROPIC_DEFAULT_HAIKU_MODEL": "deepseek-flash",
    "ANTHROPIC_DEFAULT_OPUS_MODEL": "deepseek-flash[1m]",
    "ANTHROPIC_DEFAULT_SONNET_MODEL": "deepseek-flash[1m]",
    "ANTHROPIC_MODEL": "deepseek-flash[1m]",
    "CLAUDE_CODE_SUBAGENT_MODEL": "deepseek-flash[1m]",
    "CLAUDE_FAST_MODEL": "deepseek-flash[1m]",
}
TOKEN_ENV = "DEEPSEEK_ANTHROPIC_AUTH_TOKEN"

BRIEF = """You are drafting the TRIAGE DISPOSITIONS of a document-review
orchestrator (the human-in-seat anchor of a convergence review loop), as a
DRAFT for the anchor's spot-check. You propose; the anchor folds.

CONTEXT AND HONEST DISCLOSURE:
- The findings below were raised by review legs against the artifact
  revision provided (or an earlier one, if the artifact text notes it).
- For EACH finding, adjudicate whether it identified a REAL defect:
  - action "fixed" = a real defect worth an artifact change. If the provided
    artifact already shows the point addressed, that CORROBORATES "fixed"
    (the fix may have landed), it does not contradict it.
  - action "rejected" = not a real defect (misreading, over-reach,
    contradicted by the artifact, or already handled when raised).
- Prior dispositions, when provided, are context only — judge independently.

RULES (the runner mechanically enforces the evidence rule on your output):
- Cover EVERY defect_id in the input exactly once. Keep the source tag.
- The "evidence" field MUST be a VERBATIM quote (at least 30 characters)
  copied from EITHER the findings text below OR the artifact text below.
  Quotes not found verbatim in those inputs invalidate the disposition.
- One-sentence note: why this action.

OUTPUT: a single ```json fence, exactly
{"dispositions": [{"defect_id": "...", "source": "...", "action":
"fixed|rejected", "evidence": "...", "note": "..."}]}
No other text.

"""


def load_dotenv(path=".env.solidforge"):
    if not os.path.exists(path):
        return
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, _, val = line.partition("=")
            os.environ.setdefault(key.strip(), val.strip())


def norm(text):
    return re.sub(r"\s+", " ", (text or "")).strip()


def fence_json(text):
    match = re.search(r"```json\s*(\{.*?\})\s*```", text or "", re.S)
    if not match:
        return None, "no ```json fence in final text"
    try:
        return json.loads(match.group(1)), None
    except json.JSONDecodeError as exc:
        return None, f"fence JSON undecodable: {exc}"


def read_json(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def parse_named(arg):
    name, sep, path = arg.partition("=")
    if not sep or not path:
        raise argparse.ArgumentTypeError(f"expected name=path, got: {arg}")
    return name, path


def fmt_finding(source, f):
    return (
        f"[{source}] {f.get('defect_id')} (severity={f.get('severity')}, "
        f"kind={f.get('kind')})\n  location: {f.get('location')}\n"
        f"  evidence: {f.get('evidence')}\n  suggestion: {f.get('suggestion')}\n"
    )


def main():
    ap = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    ap.add_argument(
        "--findings",
        action="append",
        required=True,
        type=parse_named,
        help="source=path to a findings JSON (findings[] with defect_id...)",
    )
    ap.add_argument("--artifact", required=True, help="artifact text path")
    ap.add_argument(
        "--priors",
        action="append",
        default=[],
        help="optional dispositions JSON paths (prior-round context)",
    )
    ap.add_argument("--label", default="leg")
    ap.add_argument("--run-base", default="workspace/triage-legs")
    ap.add_argument("--timeout", type=int, default=480)
    ap.add_argument("--max-turns", type=int, default=4)
    ap.add_argument(
        "--dry-run", action="store_true", help="print the assembled prompt and exit (no spawn)"
    )
    args = ap.parse_args()

    with open(args.artifact, encoding="utf-8") as f:
        artifact = f.read()
    findings_blocks = []
    fed_defects = set()
    for source, path in args.findings:
        for fl in read_json(path).get("findings", []):
            findings_blocks.append(fmt_finding(source, fl))
            fed_defects.add((fl.get("defect_id"), source))
    prior_lines = []
    for path in args.priors:
        for e in read_json(path).get("dispositions", []):
            prior_lines.append(f"{e.get('defect_id')}: {e.get('action')}")
    prior = "\n".join(prior_lines) if prior_lines else "(no prior dispositions provided)"
    prompt = (
        BRIEF
        + "=== FINDINGS TO TRIAGE ===\n"
        + "\n".join(findings_blocks)
        + "\n=== PRIOR DISPOSITIONS (context) ===\n"
        + prior
        + "\n\n=== ARTIFACT ===\n"
        + artifact
    )

    run_dir = os.path.join(
        args.run_base,
        time.strftime("%Y%m%d-%H%M%S") + "-" + re.sub(r"[^\w.-]", "_", args.label),
    )
    if args.dry_run:
        print(f"[dry-run] run_dir={run_dir} prompt={len(prompt)} chars")
        print(prompt[:2000] + ("\n...[truncated]" if len(prompt) > 2000 else ""))
        return 0

    load_dotenv()
    token = os.environ.get(TOKEN_ENV)
    if not token:
        print(f"missing {TOKEN_ENV} (repo-root .env.solidforge or shell)", file=sys.stderr)
        return 1
    env = dict(os.environ)
    env.update(PROFILE_ENV)
    env["ANTHROPIC_AUTH_TOKEN"] = token
    cmd = [
        "claude",
        "-p",
        "--strict-mcp-config",
        "--model",
        "opus",
        "--max-turns",
        str(args.max_turns),
        prompt,
    ]
    os.makedirs(run_dir, exist_ok=True)
    with open(os.path.join(run_dir, "prompt.txt"), "w", encoding="utf-8") as f:
        f.write(prompt)
    with open(os.path.join(run_dir, "invocation.txt"), "w", encoding="utf-8") as f:
        f.write(f"# cwd={os.getcwd()}\n# " + " ".join(cmd[:-1]) + "\n")

    t0 = time.time()
    proc = None
    obj, err = None, "not run"
    try:
        proc = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            env=env,
            timeout=args.timeout,
        )
    except subprocess.TimeoutExpired:
        err = f"wall-clock cap {args.timeout}s exceeded"
    if proc is not None and err == "not run":
        obj, err = fence_json(proc.stdout)
    elapsed = round(time.time() - t0, 1)

    fed_norm = norm("\n".join(findings_blocks)) + "\n" + norm(artifact)
    dispositions, coverage, fabrication = [], {}, []
    if obj is not None:
        dispositions = obj.get("dispositions", []) if isinstance(obj, dict) else []
        seen = {}
        for e in dispositions:
            key = (e.get("defect_id"), e.get("source"))
            seen.setdefault(key, []).append(e)
            ev = norm(e.get("evidence"))
            if (not ev) or len(ev) < 30 or ev not in fed_norm:
                fabrication.append(
                    {"defect_id": e.get("defect_id"), "evidence_len": len(ev)}
                    if ev
                    else {"defect_id": e.get("defect_id"), "evidence": None}
                )
        missing = sorted(k for k in fed_defects if k not in seen)
        dups = sorted(str(k) for k, v in seen.items() if len(v) > 1)
        extras = sorted(str(k) for k in seen if k not in fed_defects)
        coverage = {
            "fed": len(fed_defects),
            "covered": len(fed_defects) - len(missing),
            "missing": missing,
            "dups": dups,
            "extras": extras,
        }

    result = {
        "label": args.label,
        "elapsed_s": elapsed,
        "returncode": proc.returncode if proc is not None else None,
        "parse_error": err,
        "coverage": coverage,
        "fabrication_hits": fabrication,
        "dispositions": dispositions,
        "stderr_tail": (proc.stderr or "")[-600:] if proc is not None else "",
    }
    with open(os.path.join(run_dir, "result.json"), "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=1)
    print(
        f"[{args.label}] elapsed={elapsed}s rc={result['returncode']} "
        f"parsed={'OK' if obj is not None else 'FAIL'} "
        f"coverage={coverage.get('covered')}/{coverage.get('fed')} "
        f"fabrication={len(fabrication)} -> {run_dir}"
    )
    if err and obj is None:
        print(f"parse error: {err}", file=sys.stderr)
    if fabrication:
        print(f"FABRICATION HARD FAIL: {len(fabrication)} unverbatim quotes", file=sys.stderr)
        return 1
    if obj is None:
        return 1
    if coverage.get("missing") or coverage.get("dups") or coverage.get("extras"):
        print(f"COVERAGE GAPS: {coverage}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
