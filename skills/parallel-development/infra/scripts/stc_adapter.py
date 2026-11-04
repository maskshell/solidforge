#!/usr/bin/env python3
"""stc_adapter.py — convergence-point adapter: STC controlled-Chinese checker → 越权日志.

A SIBLING convergence-point gate (like vale_adapter.py / spectral_adapter.py /
semgrep_adapter.py), NOT a hand-rolled heuristic. It shells out to the VENDORED
zero-dependency STC checker (`infra/vendor/stc/tools/check.py`, see
vendor/stc/VENDORED.md — draft 0.1, thresholds uncalibrated upstream) and
translates its JSON findings into the loop's 越权日志 schema
(`{gate, passed, coverage, findings[]}`). See references/external-skills.md.

FILLS THE CHINESE HALF OF THE DOCS-QUALITY AXIS: vale_adapter.py lints ENGLISH
prose (terminology/voice/spelling/inclusiveness); this gate lints CONTROLLED-
CHINESE prose (one-meaning-one-word vocabulary, sentence length, banned
calque-prone patterns: 进行+verb nominalizations, 以上/以下 endpoint ambiguity,
open lists) over `*.zh-CN.md`. Term CHOICE stays with docs/terminology.zh-CN.md
(the interaction-layer authority) — STC checks FORM, not term correctness.

This is a DEPTH-1 advisory rule gate (repo-wide rule set, no per-feature frozen
anchor — mirrors Vale's shape). The STC checker emits (with `--json`) a JSON
object `{"findings": [{path, line, rule, level, message, text}], "必须": n, "建议": n}`;
the adapter maps `rule -> rule`, `message -> detail/suggestion`, `path -> file`
(relpath), `line -> line`, and COLLAPSES level (`必须`/`建议`) to `warning`.

ADVISORY: never emits `blocker` (rule 4 — a prose linter is a heuristic / style
opinion, and the upstream thresholds are explicitly uncalibrated draft values),
so `passed` is always True; findings surface for the run-record + outer ring.
Never silently green: always reports `coverage` (what ran + what was skipped).

GAPS (rule 3):
  - 必须/建议 levels COLLAPSE to `warning` (越权日志 schema enum is
    `blocker|warning`; advisory never `blocker`). The level is kept in `detail`.
  - Checks sentences as DESCRIPTIVE (`--kind 描述`, 40-char line) — prose docs,
    not step lists; the checker auto-treats numbered-list items as 操作句 — the
    adapter pins 描述 to keep doc prose on one yardstick.
  - Technical accuracy, term CORRECTNESS, link validity → outer ring (STC is
    prose-form only); terminology.zh-CN.md governs term choice.

Usage: stc_adapter.py [target...]   (default: scan $CLAUDE_PROJECT_DIR / CWD
       recursively for *.zh-CN.md / *.zh.md, skipping .git/.venv/workspace/
       node_modules)
       Override the checker path with $STC_CHECK (an armed newer checkout).
"""

import glob
import json
import os
import subprocess
import sys

GATE = "stc-prose-zh"

_MAX_FINDINGS = 50

_SKIP_DIRS = {".git", ".venv", "workspace", "node_modules", "__pycache__"}


def emit(findings, coverage):
    passed = not any(f.get("severity") == "blocker" for f in findings)
    print(
        json.dumps(
            {
                "gate": GATE,
                "passed": passed,
                "coverage": coverage,
                "findings": findings,
            },
            indent=2,
            ensure_ascii=False,
        )
    )
    sys.exit(0 if passed else 1)


def resolve_checker():
    """The armed STC checker: $STC_CHECK override, else the vendored copy."""
    env = os.environ.get("STC_CHECK")
    if env and os.path.isfile(env):
        return env
    vendored = os.path.normpath(
        os.path.join(
            os.path.dirname(os.path.abspath(__file__)),
            "..",
            "vendor",
            "stc",
            "tools",
            "check.py",
        )
    )
    return vendored if os.path.isfile(vendored) else None


def default_targets(root):
    """*.zh-CN.md / *.zh.md under root, skipping vendor/build dirs."""
    hits = []
    for pattern in ("*.zh-CN.md", "*.zh.md"):
        for path in glob.glob(os.path.join(root, "**", pattern), recursive=True):
            parts = set(os.path.normpath(path).split(os.sep))
            if parts & _SKIP_DIRS:
                continue
            hits.append(path)
    return sorted(set(hits))


def translate(raw, root):
    """STC {findings:[...]} -> 越权日志 findings. level 必须/建议 COLLAPSES to warning."""
    out = []
    if not isinstance(raw, dict) or not isinstance(raw.get("findings"), list):
        return out
    for f in raw["findings"]:
        if len(out) >= _MAX_FINDINGS:
            break
        if not isinstance(f, dict):
            continue
        try:
            filep = os.path.relpath(f.get("path", ""), root)
        except ValueError:
            filep = f.get("path", "")
        level = f.get("level") or "必须"
        message = f.get("message", "")
        out.append(
            {
                "severity": "warning",  # COLLAPSED — schema enum blocker|warning; advisory never blocker
                "rule": f"stc:{f.get('rule', '?')}",
                "file": filep,
                "line": f.get("line") or 0,
                "detail": f"[stc:{level}] {message}",
                "suggestion": message,  # STC messages ARE the fix instruction (e.g. 「登陆」改用「登录」)
            }
        )
    return out


def main():
    root = os.environ.get("CLAUDE_PROJECT_DIR") or os.getcwd()
    coverage = [
        "stc-prose-zh (advisory, 必须/建议 collapsed to warning): wraps the vendored "
        "controlled-Chinese checker (infra/vendor/stc, draft 0.1, thresholds uncalibrated "
        "upstream) linting *.zh-CN.md prose (one-meaning-one-word, sentence length, "
        "calque-prone patterns); the Chinese half of the docs-QUALITY axis Vale covers "
        "in English; term choice stays with docs/terminology.zh-CN.md"
    ]
    checker = resolve_checker()
    if not checker:
        coverage.append(
            "stc-prose-zh: checker not found (vendored copy missing and $STC_CHECK unset) "
            "— restore infra/vendor/stc/ or point STC_CHECK at a checkout. Gate skipped (no-op)."
        )
        emit([], coverage)
        return

    targets = sys.argv[1:] or default_targets(root)
    if not targets:
        coverage.append(
            "stc-prose-zh: no *.zh-CN.md / *.zh.md targets under the project — "
            "nothing to lint. Gate skipped (no-op)."
        )
        emit([], coverage)
        return

    proc = subprocess.run(
        [sys.executable or "python3", checker, "--json", "--kind", "描述", *targets],
        capture_output=True,
        text=True,
    )
    # check.py exits 0 in --json mode (findings are data, not failures).
    try:
        raw = json.loads(proc.stdout or "{}")
    except json.JSONDecodeError as e:
        coverage.append(
            f"stc-prose-zh: output unparseable ({e}); exit {proc.returncode} — "
            f"{(proc.stderr or '').strip()[:200] or 'no stderr'}; findings skipped."
        )
        emit([], coverage)
        return

    findings = translate(raw, root)
    n_raw = len(raw.get("findings", [])) if isinstance(raw, dict) else 0
    coverage.append(
        f"stc-prose-zh: {checker} --json --kind 描述; {len(targets)} target(s); "
        f"{n_raw} finding(s) (必须 {raw.get('必须', '?')} / 建议 {raw.get('建议', '?')}) -> "
        f"{len(findings)} emitted (capped at {_MAX_FINDINGS}); exit {proc.returncode}."
    )
    emit(findings, coverage)


if __name__ == "__main__":
    main()
