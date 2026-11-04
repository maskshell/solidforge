#!/usr/bin/env python3
"""hetero_doc_guards.py — different-family substrate guard gate (BLOCKER; rule 4).

Mirrors the workspace's per-gate self-containment convention (rule 7 — duplicate
the helper, do NOT import a shared lib): offline checks for the ADR #52
bounded-turns + streamed-observability extension on hetero_doc_review.py. NO
real model call (rule 4) — the "claude" child is faked by sys.executable -c
scripts:

  1. argv guards — _claude_argv carries --max-turns; the DEFAULT spawn is
     stream-json + --verbose + --include-partial-messages; --observe-hooks adds
     --include-hook-events; stream=False restores the legacy json output.
  2. streamed telemetry — a faked JSONL stream yields the resolved model (first
     assistant event's message.model), the turn count (partial deltas excluded),
     the byte count, and a stderr heartbeat while it runs.
  3. byte-cap breaker — a runaway faked stream trips hetero-stream-bytes-cap
     (malformation, NOT a degrade) well before the wall-clock cap.
  4. wall-clock kill — a hung faked child trips hetero-subprocess-timeout at
     the cap with telemetry attached.
  5. CLI conflict — --no-stream + --observe-hooks fails fast (exit 2).
  6. result telemetry — the result envelope carries provider_runs[] (the
     post-hoc "which model actually ran" record), including profile_source.
  7-13. project-root provider-profile resolution (P5; proposal §3.1-§3.6) —
     the project layer overrides bundled (shadow line path+host, dry-run
     source line, profile_source=project); an unknown name names BOTH
     searched paths; a missing-`env` / malformed-JSON profile fails loudly
     under --dry-run with no traceback; a '/'-bearing name is rejected; an
     exists-but-not-a-file project path exits loudly (no fall-through); the
     bundled dry-run source line prints with NO shadow line; a `_family`-less
     project-layer profile emits EXACTLY ONE advisory line in non-dry-run,
     and _base_url_host returns the raw string on an unbracketed-IPv6 URL.
     Every subprocess case pins CLAUDE_PROJECT_DIR to its own empty scratch
     root (proposal §5.2 de-cwd-ing — a developer-env project-layer profile
     can never flip a check).

Usage:
    python3 infra/test/hetero_doc_guards.py
"""

import contextlib
import importlib.util
import io
import json
import os
import subprocess
import sys
import tempfile

GATE = "hetero-doc-guards"
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))  # skills/cross-source-review
HETERO = os.path.join(ROOT, "infra", "scripts", "hetero_doc_review.py")

# Faked claude children (argv[0] is sys.executable; the code rides `-c`).
_FAKE_STREAM_OK = r"""
import json, sys, time
print(json.dumps({"type": "system", "subtype": "init"}), flush=True)
print('{"type":"stream_event","delta":"tok"}', flush=True)
print('{"type":"stream_event","delta":"tok"}', flush=True)
time.sleep(1.2)  # span >1 heartbeat tick at the patched 0.3s interval
msg = {"type": "assistant", "message": {"model": "fake-model-x", "content": []}}
print(json.dumps(msg), flush=True)
print(json.dumps(msg), flush=True)
"""

_FAKE_STREAM_RUNAWAY = r"""
import time
blob = '{"type":"stream_event","delta":"' + ("x" * 2000) + '"}'
while True:
    print(blob, flush=True)
    time.sleep(0.05)
"""

_FAKE_HUNG = r"""
import time
time.sleep(60)
"""


def _load_module():
    spec = importlib.util.spec_from_file_location("hetero_doc_review", HETERO)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _finding(detail, suggestion):
    return {
        "severity": "blocker",
        "rule": "substrate-guards",
        "file": "infra/scripts/hetero_doc_review.py",
        "line": 0,
        "detail": detail,
        "suggestion": suggestion,
    }


def _check(name, ok, detail, suggestion, findings, coverage):
    if ok:
        coverage.append(f"{name}: PASS")
    else:
        findings.append(_finding(f"{name}: {detail}", suggestion))
        coverage.append(f"{name}: FAIL")


def _flag_value(argv, flag):
    return argv[argv.index(flag) + 1] if flag in argv else None


# P5 fixtures + helpers (project-root-profile proposal §3.1-§3.6 / §5.2).
_P5_PROJECT_PROFILE = {
    "_family": "deepseek",
    "model": "p5-project-model[1m]",
    "env": {"ANTHROPIC_BASE_URL": "https://p5-project.example/anthropic"},
}


def _pinned_env(project_dir, drop=None):
    """os.environ copy with CLAUDE_PROJECT_DIR pinned to project_dir (the
    project-root-profile de-cwd-ing, proposal §5.2): a developer-env
    project-layer .llm-provider.*.json must never flip a subprocess check.
    `drop` removes one var entirely — the non-dry-run advisory check needs the
    token ABSENT, not empty (an empty shell value survives the wrapper's
    .env setdefault and still fails the token check; absence is cleaner)."""
    env = {k: v for k, v in os.environ.items() if k != drop}
    env["CLAUDE_PROJECT_DIR"] = project_dir
    return env


def _project_profile(root, name, body):
    """Write a project-layer profile fixture into root (the pinned resolution
    root). Deliberately NOT in the plugin profiles dir — the file must be
    picked up from the PROJECT ROOT for the check to mean anything."""
    path = os.path.join(root, f".runtime-{name}.json.tmp")
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(body, fh)
    os.replace(path, os.path.join(root, f".llm-provider.{name}.json"))
    return os.path.join(root, f".llm-provider.{name}.json")


def _run_hetero(args, cwd, env):
    """Run hetero_doc_review.py as a subprocess; return CompletedProcess."""
    return subprocess.run(
        [sys.executable, HETERO] + args,
        capture_output=True,
        text=True,
        cwd=cwd,
        env=env,
    )


def run():
    """Thirteen checks. Returns (findings, coverage)."""
    coverage = [
        "hetero-doc-guards (BLOCKER, rule 4 codifiable): the ADR #52 substrate "
        "guards — argv surface, streamed telemetry + heartbeat, byte-cap "
        "breaker, wall-clock kill, CLI conflict, provider_runs telemetry + "
        "profile_source — AND the project-root provider-profile resolution "
        "checks (P5, proposal §3.1-§3.6): layer override + shadow line, "
        "both-paths error, loud shape/parse failures, name validation, "
        "no-fall-through, bundled source line, advisory exactly-once."
    ]
    findings = []
    mod = _load_module()

    # --- check 1: argv guards -------------------------------------------
    argv_stream = mod._claude_argv(
        "p.json",
        "opus",
        "{}",
        "prompt",
        12.0,
        "Read Grep",
        False,
        max_turns=7,
        stream=True,
    )
    argv_hooks = mod._claude_argv(
        "p.json",
        "opus",
        "{}",
        "prompt",
        12.0,
        "Read Grep",
        True,
        max_turns=7,
        stream=True,
    )
    argv_json = mod._claude_argv(
        "p.json",
        "opus",
        "{}",
        "prompt",
        12.0,
        "Read Grep",
        False,
        max_turns=7,
        stream=False,
    )
    ok1 = (
        _flag_value(argv_stream, "--max-turns") == "7"
        and _flag_value(argv_stream, "--output-format") == "stream-json"
        and "--verbose" in argv_stream
        and "--include-partial-messages" in argv_stream
        and "--include-hook-events" not in argv_stream
        and "--include-hook-events" in argv_hooks
        and "--verbose" in argv_hooks
        and _flag_value(argv_json, "--output-format") == "json"
        and "--verbose" not in argv_json
        and "--include-partial-messages" not in argv_json
    )
    _check(
        "argv-guards",
        ok1,
        "stream argv missing --max-turns/--verbose/--include-partial-messages, "
        "hook-events routing wrong, or json fallback carries stream flags",
        "restore the ADR #52 flag surface in _claude_argv (manifest: CC v2.1.238)",
        findings,
        coverage,
    )

    # --- check 2: streamed telemetry + heartbeat ------------------------
    mod.HEARTBEAT_INTERVAL_S = 0.3
    err_buf = io.StringIO()
    with contextlib.redirect_stderr(err_buf):
        raw, rc2, tele, _tail = mod._run_streamed(
            [sys.executable, "-c", _FAKE_STREAM_OK],
            30,
            10 * 1024 * 1024,
            "fake",
        )
    beats = [ln for ln in err_buf.getvalue().splitlines() if "hetero-heartbeat" in ln]
    ok2 = (
        rc2 == 0
        and tele["model"] == "fake-model-x"
        and tele["assistant_events"] == 2
        and tele["events"] == 5
        and tele["stream_bytes"] > 0
        and tele["killed"] is None
        and len(beats) >= 2
        and '"model": "fake-model-x"' in err_buf.getvalue()
    )
    _check(
        "streamed-telemetry",
        ok2,
        f"tele={tele} beats={len(beats)} rc={rc2}",
        "the stream reader must capture resolved model / assistant events / bytes "
        "and emit "
        "stderr heartbeats (ADR #52)",
        findings,
        coverage,
    )

    # --- check 3: byte-cap breaker ---------------------------------------
    rc3 = mod._run_claude_once(
        [sys.executable, "-c", _FAKE_STREAM_RUNAWAY],
        25,
        False,
        None,
        guards={"provider": "fake", "max_stream_bytes": 4000},
    )
    ok3 = (
        rc3["ok"] is False
        and rc3["fingerprint"] == "hetero-stream-bytes-cap"
        and rc3["error_subtype"] is None
        and rc3["stream_bytes"] > 4000
        and rc3["elapsed_s"] is not None
        and rc3["elapsed_s"] < 20
    )
    _check(
        "bytes-cap-breaker",
        ok3,
        f"rc3={rc3.get('fingerprint')} bytes={rc3.get('stream_bytes')}",
        "a runaway stream must die at --max-stream-bytes with the "
        "hetero-stream-bytes-cap malformation, NOT burn the wall-clock cap",
        findings,
        coverage,
    )

    # --- check 4: wall-clock kill ----------------------------------------
    rc4 = mod._run_claude_once(
        [sys.executable, "-c", _FAKE_HUNG],
        1,
        False,
        None,
        guards={"provider": "fake", "max_stream_bytes": 10 * 1024 * 1024},
    )
    ok4 = (
        rc4["ok"] is False
        and rc4["fingerprint"] == "hetero-subprocess-timeout"
        and rc4.get("elapsed_s") is not None
        and rc4["elapsed_s"] < 10
    )
    _check(
        "wall-clock-kill",
        ok4,
        f"rc4={rc4.get('fingerprint')} elapsed={rc4.get('elapsed_s')}",
        "a hung child must die at the wall-clock cap with telemetry attached",
        findings,
        coverage,
    )

    # --- check 5: CLI conflict -------------------------------------------
    # De-cwd-ing pin (proposal §5.2): CLAUDE_PROJECT_DIR points at an EMPTY
    # scratch root, so a developer-env project-layer .llm-provider.*.json can
    # never flip these subprocess checks. DISCLOSED BLIND SPOT (proposal §7,
    # annotated NOT gated — rule 3): checks 5/6 assert the profile ARGUMENT
    # ("deepseek") and the telemetry shape, never WHICH path resolved — the
    # pin removes the developer-env hazard here; the layer semantics are
    # covered by the dedicated checks 7-13 below.
    with tempfile.TemporaryDirectory() as scratch5:
        p5 = subprocess.run(
            [
                sys.executable,
                HETERO,
                "--dry-run",
                "--artifact",
                "SKILL.md",
                "--profile",
                "deepseek",
                "--no-stream",
                "--observe-hooks",
            ],
            capture_output=True,
            text=True,
            cwd=ROOT,
            env=_pinned_env(scratch5),
        )
    _check(
        "cli-conflict",
        p5.returncode == 2,
        f"--no-stream + --observe-hooks exited {p5.returncode} (expected 2)",
        "the json fallback cannot serve hook events — fail fast (rule 3)",
        findings,
        coverage,
    )

    # --- check 6: provider_runs telemetry --------------------------------
    # Same de-cwd-ing pin as check 5 (proposal §5.2); same disclosed blind spot
    # (asserts the argument + shape, not the resolved path — §7 annotation above).
    with tempfile.TemporaryDirectory() as scratch6:
        p6 = subprocess.run(
            [
                sys.executable,
                HETERO,
                "--dry-run",
                "--artifact",
                "SKILL.md",
                "--profile",
                "deepseek",
            ],
            capture_output=True,
            text=True,
            cwd=ROOT,
            env=_pinned_env(scratch6),
        )
    runs = None
    try:
        runs = json.loads(p6.stdout).get("provider_runs")
    except json.JSONDecodeError:
        pass
    ok6 = (
        p6.returncode == 0
        and isinstance(runs, list)
        and len(runs) == 1
        and runs[0].get("name") == "deepseek"
        and {
            "name",
            "model",
            "assistant_events",
            "stream_bytes",
            "elapsed_s",
            "profile_source",
        }
        <= set(runs[0])
    )
    _check(
        "provider-runs-telemetry",
        ok6,
        f"runs={runs}",
        "the result envelope must carry provider_runs[] (ADR #52 post-hoc "
        "observability: resolved model / assistant events / bytes / elapsed)",
        findings,
        coverage,
    )

    # --- checks 7-13: project-root provider-profile resolution (P5; proposal
    # --- §3.1-§3.6). Every subprocess case pins CLAUDE_PROJECT_DIR to its own
    # --- empty scratch root (de-cwd-ing, §5.2); cwd stays ROOT for --artifact.

    # --- check 7: project layer overrides bundled ------------------------
    with tempfile.TemporaryDirectory() as s7:
        _project_profile(s7, "deepseek", _P5_PROJECT_PROFILE)
        p7 = _run_hetero(
            ["--dry-run", "--artifact", "SKILL.md", "--profile", "deepseek"],
            ROOT,
            _pinned_env(s7),
        )
        runs7 = None
        with contextlib.suppress(json.JSONDecodeError):
            runs7 = json.loads(p7.stdout).get("provider_runs")
        ok7 = (
            p7.returncode == 0
            and isinstance(runs7, list)
            and len(runs7) == 1
            and runs7[0].get("profile_source") == "project"
            and "overridden by the project layer" in p7.stderr
            and os.path.join(s7, ".llm-provider.deepseek.json") in p7.stderr
            and "p5-project.example" in p7.stderr
            and "profile source: project" in p7.stderr
        )
        _check(
            "profile-project-wins",
            ok7,
            f"rc={p7.returncode} runs={runs7} err={p7.stderr[:240]!r}",
            "a project-layer profile must override the bundled template: the "
            "shadow line names path + endpoint host, the dry-run source line "
            "names the layer, and provider_runs[0].profile_source == project "
            "(proposal §3.1/§3.6)",
            findings,
            coverage,
        )

    # --- check 8: unknown name names BOTH searched paths -----------------
    name8 = "nonexistent-p5"
    with tempfile.TemporaryDirectory() as s8:
        p8 = _run_hetero(
            ["--dry-run", "--artifact", "SKILL.md", "--profile", name8],
            ROOT,
            _pinned_env(s8),
        )
        out8 = p8.stdout + p8.stderr
        ok8 = (
            p8.returncode != 0
            and "unknown provider profile" in out8
            and os.path.join(s8, f".llm-provider.{name8}.json") in out8
            and os.path.normpath(
                os.path.join(os.path.dirname(HETERO), "profiles", f"{name8}.json")
            )
            in out8
        )
        _check(
            "profile-unknown-both-paths",
            ok8,
            f"rc={p8.returncode} err={out8[:240]!r}",
            "an unknown provider name must fail fast naming BOTH searched "
            "paths: the project-root path AND the plugin profiles path "
            "(proposal §3.1 row 3)",
            findings,
            coverage,
        )

    # --- check 9: missing `env` + malformed JSON fail loudly --------------
    with tempfile.TemporaryDirectory() as s9:
        _project_profile(s9, "noenv", {"model": "x"})
        p9a = _run_hetero(
            ["--dry-run", "--artifact", "SKILL.md", "--profile", "noenv"],
            ROOT,
            _pinned_env(s9),
        )
        out9a = p9a.stdout + p9a.stderr
        shape_ok = (
            p9a.returncode != 0
            and "must carry an 'env' object" in out9a
            and os.path.join(s9, ".llm-provider.noenv.json") in out9a
            and "Traceback" not in p9a.stderr
        )
        trunc_path = os.path.join(s9, ".llm-provider.trunc.json")
        with open(trunc_path, "w", encoding="utf-8") as fh9:
            fh9.write('{"model": "x"')
        p9b = _run_hetero(
            ["--dry-run", "--artifact", "SKILL.md", "--profile", "trunc"],
            ROOT,
            _pinned_env(s9),
        )
        out9b = p9b.stdout + p9b.stderr
        shape_ok = shape_ok and (
            p9b.returncode != 0
            and "is not valid JSON" in out9b
            and trunc_path in out9b
            and "Traceback" not in p9b.stderr
        )
        _check(
            "profile-shape-loud",
            shape_ok,
            f"rc=({p9a.returncode},{p9b.returncode}) err=({out9a[:160]!r}, "
            f"{out9b[:160]!r})",
            "a project-layer profile without an env object and a truncated-JSON "
            "one must each fail loudly under --dry-run: file named, reason "
            "stated, NO traceback (proposal §3.4)",
            findings,
            coverage,
        )

    # --- check 10: a '/'-bearing name never reaches the path join ---------
    with tempfile.TemporaryDirectory() as s10:
        p10 = _run_hetero(
            ["--dry-run", "--artifact", "SKILL.md", "--profile", "../x"],
            ROOT,
            _pinned_env(s10),
        )
        out10 = p10.stdout + p10.stderr
        ok10 = (
            p10.returncode != 0
            and "invalid provider name" in out10
            and "[A-Za-z0-9][A-Za-z0-9._-]*" in out10
        )
        _check(
            "profile-name-validation",
            ok10,
            f"rc={p10.returncode} err={out10[:240]!r}",
            "a name containing / must be rejected by the validation INSIDE "
            "_resolve_profile, stating the legal form (proposal §3.3, the "
            "traversal closure)",
            findings,
            coverage,
        )

    # --- check 11: exists-but-not-a-file exits loudly ---------------------
    with tempfile.TemporaryDirectory() as s11:
        os.mkdir(os.path.join(s11, ".llm-provider.deepseek.json"))
        p11 = _run_hetero(
            ["--dry-run", "--artifact", "SKILL.md", "--profile", "deepseek"],
            ROOT,
            _pinned_env(s11),
        )
        out11 = p11.stdout + p11.stderr
        ok11 = (
            p11.returncode != 0
            and "NOT a regular file" in out11
            and os.path.join(s11, ".llm-provider.deepseek.json") in out11
            and "Traceback" not in p11.stderr
        )
        _check(
            "profile-exists-not-file",
            ok11,
            f"rc={p11.returncode} err={out11[:240]!r}",
            "a DIRECTORY at the project profile path must exit loudly, never "
            "silently fall through to the bundled template (proposal §3.1: "
            "existence is not enough at the project layer)",
            findings,
            coverage,
        )

    # --- check 12: bundled dry-run source line, NO shadow line ------------
    with tempfile.TemporaryDirectory() as s12:
        p12 = _run_hetero(
            ["--dry-run", "--artifact", "SKILL.md", "--profile", "deepseek"],
            ROOT,
            _pinned_env(s12),
        )
        runs12 = None
        with contextlib.suppress(json.JSONDecodeError):
            runs12 = json.loads(p12.stdout).get("provider_runs")
        ok12 = (
            p12.returncode == 0
            and isinstance(runs12, list)
            and len(runs12) == 1
            and runs12[0].get("profile_source") == "bundled"
            and "profile source: bundled" in p12.stderr
            and "overridden by the project layer" not in p12.stderr
        )
        _check(
            "profile-bundled-source-line",
            ok12,
            f"rc={p12.returncode} runs={runs12} err={p12.stderr[:240]!r}",
            "with NO project-layer file the dry-run source line must name the "
            "BUNDLED layer and NO shadow line may print (proposal §3.6: the "
            "source line is observability; the shadow line is override "
            "semantics)",
            findings,
            coverage,
        )

    # --- check 13: _family advisory EXACTLY-ONCE + _base_url_host fallback -
    with tempfile.TemporaryDirectory() as s13:
        _project_profile(
            s13,
            "deepseek",
            {"env": {"ANTHROPIC_BASE_URL": "https://p5-advisory.example/anthropic"}},
        )  # deliberately NO _family
        p13 = _run_hetero(
            ["--artifact", "SKILL.md", "--profile", "deepseek"],  # NON-dry-run
            ROOT,
            _pinned_env(s13, drop="DEEPSEEK_ANTHROPIC_AUTH_TOKEN"),
        )
        host13 = mod._base_url_host({"env": {"ANTHROPIC_BASE_URL": "http://[::1:8080"}})
        ok13 = (
            p13.returncode != 0
            and "DEEPSEEK_ANTHROPIC_AUTH_TOKEN" in p13.stderr
            and p13.stderr.count("advisory only") == 1
            and host13 == "http://[::1:8080"
        )
        _check(
            "profile-family-advisory-once",
            ok13,
            f"rc={p13.returncode} err={p13.stderr[:240]!r} host13={host13!r}",
            "a _family-less project-layer profile in NON-dry-run must emit "
            "EXACTLY ONE advisory line before the token-missing fail-fast "
            "(the advisory lives in the loop step, not the shared shape "
            "helper), and _base_url_host must return the raw string on an "
            "unbracketed-IPv6 BASE_URL without raising (P1 review round 2)",
            findings,
            coverage,
        )

    return findings, coverage


def emit(findings, coverage):
    """Codifiable contract: blocker on violation -> exit non-zero (rule 4)."""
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


def main():
    findings, coverage = run()
    emit(findings, coverage)


if __name__ == "__main__":
    main()
