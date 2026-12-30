#!/usr/bin/env python3
"""hetero_doc_guards.py — different-family substrate guard gate (BLOCKER; rule 4).

Mirrors the workspace's per-gate self-containment convention (rule 7 — duplicate
the helper, do NOT import a shared lib): offline checks for the ADR #52
bounded-turns + streamed-observability extension on hetero_doc_review.py. NO
real model call (rule 4) — the "claude" child is faked by sys.executable -c
scripts:

  1. argv guards — _claude_argv carries --max-turns (and --strict-mcp-config,
     the ADR #74 MCP-isolation base flag, in BOTH spawn modes); the DEFAULT spawn is
     stream-json + --verbose + --include-partial-messages; --observe-hooks adds
     --include-hook-events; stream=False restores the legacy json output.
  2. streamed telemetry — a faked JSONL stream yields the resolved model (first
     assistant event's message.model), the turn count (partial deltas excluded),
     the byte count, and a stderr heartbeat while it runs.
  3. byte-cap breaker — a runaway faked stream trips hetero-stream-bytes-cap
     (malformation, NOT a degrade) well before the wall-clock cap.
  4. wall-clock kill — a hung faked child trips hetero-subprocess-timeout at
     the cap with telemetry attached.
  4b. connect-stall breaker (pd ADR #78) — a ZERO-byte hung child trips
     hetero-connect-stall at the stall threshold, well before the wall-clock
     cap; the CONTROL proves a byte-producing child is EXEMPT (it survives
     the threshold and dies at a different breaker instead).
  4c. events-cap breaker (csr ADR #22) — a child emitting assistant events
     past the cap trips hetero-events-cap (the turn axis CC's --max-turns
     proved NOT to enforce in print mode); the CONTROL proves a normal
     2-event child survives the same cap; the declared CC turn cap rides
     the record (`declared_turn_cap` — binding visibility).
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
  14. guards-dict construction pin — main()'s guards literal must name all
     five keys with argparse-backed values and the per-provider dict must
     forward declared_turn_cap (the ADR #78 disclosed residual's fired
     revisit trigger, closed by csr ADR #22).
  15. profile-env WHOLESALE pass-through (csr ADR #23) — a sentinel key and a
     ${VAR} value in a fixture profile's env block reach the materialized
     settings verbatim (token injected, NOTHING wrapper-invented, the model
     rides), and a key ABSENT from the profile is absent from the settings
     (absent = not passed = route default applies — the MAX_THINKING_TOKENS-
     shaped half). Closes the silent-filter refactor path that checks 7-13
     cannot see.
  16. adversarial-prompt base-needle mutation probes (spec L6 AC-7 arm (a); ODP-2 gate, csr ADR #36) — the csr wrapper's adversarial_prompt self-asserts its base needles (rules 3/4 in full, declared ambient channel, repo-state routing paragraph, hunt-targets framing IFF prior findings, round token); stripping ANY needle must make the assert raise (a needle in the list alone does not observe the raise — the csr ADR #21/#23 mutation-probe pattern).
  17. built-in tool-surface restriction (csr ADR #37) — _claude_argv emits the allowed-tools list as `--tools <list>` (a real tool-set restriction; empty string = zero built-in tools, None = neither flag) and NEVER `--allowedTools`, whose effect under `--permission-mode bypassPermissions` is only a permission allow-list (measured CC v2.1.358: the request still advertises Bash/Edit/Write/Agent).

Usage:
    python3 infra/test/hetero_doc_guards.py
"""

import contextlib
import importlib.util
import io
import json
import os
import re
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

# The outer-ring W4 pin: CC's stream-json init preamble (tools/plugins
# inventory) can exceed 1KB BEFORE the first provider call — an init-then-hang
# leg holds static bytes ABOVE any small byte ceiling, so the breaker must key
# on NO GROWTH + zero assistant events, never on a byte-count ceiling.
_FAKE_INIT_THEN_HUNG = r"""
import sys, time
sys.stdout.write('{"type":"system","subtype":"init","tools":["' + ("x" * 4000) + '"]}\n')
sys.stdout.flush()
time.sleep(60)
"""

# The csr ADR #22 kill probe: many SMALL assistant events (the runaway-loop
# shape — event count grows, bytes stay tiny, so only the events axis sees it).
_FAKE_EVENT_LOOP = r"""
import json, time
print(json.dumps({"type": "system", "subtype": "init"}), flush=True)
msg = {"type": "assistant", "message": {"model": "fake-model-x", "content": []}}
for _ in range(25):
    print(json.dumps(msg), flush=True)
    time.sleep(0.1)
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


_CLAIMS_FIXTURE_DIR = tempfile.mkdtemp(prefix="guards-claims-")
_CLAIMS_FIXTURE = os.path.join(_CLAIMS_FIXTURE_DIR, "claims.txt")
with open(_CLAIMS_FIXTURE, "w", encoding="utf-8") as _fh:
    _fh.write(
        "C1 — guards fixture claim (the REQUIRED --claims-file ripple, csr ADR #32).\n"
    )


def _run_hetero(args, cwd, env):
    """Run hetero_doc_review.py as a subprocess; return CompletedProcess.

    csr ADR #32: the REQUIRED --claims-file rides every invocation (the
    fixture + the run dir its snapshot attests into are module-level — the
    profile-failure checks exit before claims loading, so the fixture only
    arms the paths that reach it)."""
    return subprocess.run(
        [sys.executable, HETERO]
        + args
        + [
            "--claims-file",
            _CLAIMS_FIXTURE,
            "--progress-file",
            os.path.join(_CLAIMS_FIXTURE_DIR, "progress.jsonl"),
        ],
        capture_output=True,
        text=True,
        cwd=cwd,
        env=env,
    )


def run():
    """Twenty-two checks. Returns (findings, coverage)."""
    coverage = [
        "hetero-doc-guards (BLOCKER, rule 4 codifiable): the ADR #52 substrate "
        "guards — argv surface, streamed telemetry + heartbeat, byte-cap "
        "breaker, wall-clock kill, connect-stall breaker (pd ADR #78), "
        "events-cap breaker (csr ADR #22), CLI "
        "conflict, provider_runs telemetry + "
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
        and "--strict-mcp-config" in argv_stream
        and "--strict-mcp-config" in argv_json
    )
    _check(
        "argv-guards",
        ok1,
        "stream argv missing --max-turns/--verbose/--include-partial-messages/"
        "--strict-mcp-config, hook-events routing wrong, or json fallback "
        "carries stream flags",
        "restore the ADR #52 flag surface + the ADR #74 MCP-isolation flag in "
        "_claude_argv (manifest: CC v2.1.238; strict-mcp verified v2.1.318)",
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

    # --- check 4b: connect-stall breaker (pd ADR #78) ---------------------
    # A leg with zero assistant events and NO byte growth dies at the stall
    # threshold in seconds, NOT at the wall-clock cap. TWO kill probes pin the
    # class: a bare hung child (zero bytes) AND an init-then-hang child whose
    # static preamble exceeds 1KB (the outer-ring W4 scenario — a byte-count
    # ceiling would free exactly these legs, so the predicate keys on no
    # growth, size-independent). The CONTROL runs a byte-producing child past
    # the same threshold: bytes flowing => exempt (dies at a different
    # breaker), which is what exempts cold large-doc starts whose
    # line-silence is legitimate (the idle-kill rejection, kept).
    rc4b = mod._run_claude_once(
        [sys.executable, "-c", _FAKE_HUNG],
        60,
        False,
        None,
        guards={
            "provider": "fake",
            "max_stream_bytes": 10 * 1024 * 1024,
            "connect_stall_s": 1.0,
        },
    )
    ok4b = (
        rc4b["ok"] is False
        and rc4b["fingerprint"] == "hetero-connect-stall"
        and rc4b.get("assistant_events") == 0
        and rc4b.get("elapsed_s") is not None
        and rc4b["elapsed_s"] < 30
    )
    _check(
        "connect-stall-breaker",
        ok4b,
        f"rc4b={rc4b.get('fingerprint')} events={rc4b.get('assistant_events')} "
        f"elapsed={rc4b.get('elapsed_s')}",
        "a bare hung child must die at the connect-stall threshold with the "
        "hetero-connect-stall malformation and zero assistant events, NOT burn "
        "the wall-clock cap (pd ADR #78)",
        findings,
        coverage,
    )
    rc4b_init = mod._run_claude_once(
        [sys.executable, "-c", _FAKE_INIT_THEN_HUNG],
        60,
        False,
        None,
        guards={
            "provider": "fake",
            "max_stream_bytes": 10 * 1024 * 1024,
            "connect_stall_s": 1.0,
        },
    )
    ok4b_init = (
        rc4b_init["ok"] is False
        and rc4b_init["fingerprint"] == "hetero-connect-stall"
        and rc4b_init.get("stream_bytes") is not None
        and rc4b_init["stream_bytes"] >= 1024
        and rc4b_init.get("assistant_events") == 0
        and rc4b_init.get("elapsed_s") is not None
        and rc4b_init["elapsed_s"] < 30
    )
    _check(
        "connect-stall-init-preamble",
        ok4b_init,
        f"rc4b_init={rc4b_init.get('fingerprint')} bytes={rc4b_init.get('stream_bytes')} "
        f"elapsed={rc4b_init.get('elapsed_s')}",
        "an init-then-hang child (static preamble >1KB, zero assistant events) must "
        "STILL be stall-killed — the breaker keys on no byte growth, never on a "
        "byte-count ceiling (pd ADR #78, outer-ring W4)",
        findings,
        coverage,
    )
    rc4b_ctl = mod._run_claude_once(
        [sys.executable, "-c", _FAKE_STREAM_RUNAWAY],
        2,
        False,
        None,
        guards={
            "provider": "fake",
            "max_stream_bytes": 10 * 1024 * 1024,
            "connect_stall_s": 1.0,
        },
    )
    ok4b_ctl = (
        rc4b_ctl["fingerprint"] == "hetero-subprocess-timeout"
        and rc4b_ctl.get("stream_bytes") is not None
        and rc4b_ctl["stream_bytes"] >= 1024
    )
    _check(
        "connect-stall-bytes-exempt",
        ok4b_ctl,
        f"rc4b_ctl={rc4b_ctl.get('fingerprint')} bytes={rc4b_ctl.get('stream_bytes')}",
        "a byte-producing child must SURVIVE the connect-stall threshold (bytes "
        "flowing = alive) and die at a different breaker — the stall kill keys on "
        "no growth + zero assistant events, never on idle or a byte ceiling "
        "(pd ADR #78)",
        findings,
        coverage,
    )

    # --- check 4c: events-cap breaker (csr ADR #22) ------------------------
    # CC's --max-turns proved NOT binding in print mode (the 2026-12-03 docket
    # datum: declared 30, 73 events ran) — the turn axis is enforced on the
    # wrapper's OWN telemetry unit (assistant events). The kill probe runs a
    # child emitting SMALL assistant events past a low cap (runaway-loop shape:
    # count grows, bytes stay tiny). The CONTROL runs the normal 2-event child
    # under the SAME cap and proves it survives — the cap bounds runaway loops
    # only (generous-by-default; mid-flight counts do not separate doomed legs
    # from productive ones, so wall/bytes stay the primary axes). The probe
    # also pins binding visibility: the declared CC turn cap rides the record
    # (`declared_turn_cap`), so "declared 30, 73 events ran" is
    # machine-readable instead of forensic.
    rc4c = mod._run_claude_once(
        [sys.executable, "-c", _FAKE_EVENT_LOOP],
        15,
        False,
        None,
        guards={
            "provider": "fake",
            "max_stream_bytes": 10 * 1024 * 1024,
            "max_events": 10,
            "declared_turn_cap": 30,
        },
    )
    ok4c = (
        rc4c["ok"] is False
        and rc4c["fingerprint"] == "hetero-events-cap"
        and rc4c.get("assistant_events") is not None
        and 10 < rc4c.get("assistant_events") <= 20
        and rc4c.get("declared_turn_cap") == 30
        and rc4c.get("elapsed_s") is not None
        and rc4c["elapsed_s"] < 10
    )
    _check(
        "events-cap-breaker",
        ok4c,
        f"rc4c={rc4c.get('fingerprint')} events={rc4c.get('assistant_events')} "
        f"declared={rc4c.get('declared_turn_cap')} elapsed={rc4c.get('elapsed_s')}",
        "a child emitting assistant events past the cap must die just past the "
        "cap (overshoot bounded by the 0.5s poll granularity, asserted "
        "cap < count <= 2*cap) with the hetero-events-cap malformation and the "
        "declared CC turn cap riding the record, NOT burn the wall-clock "
        "timeout (csr ADR #22)",
        findings,
        coverage,
    )
    rc4c_ctl = mod._run_streamed(
        [sys.executable, "-c", _FAKE_STREAM_OK],
        30,
        10 * 1024 * 1024,
        "fake",
        0,
        5,
    )
    ok4c_ctl = rc4c_ctl[2]["killed"] is None and rc4c_ctl[2]["assistant_events"] == 2
    _check(
        "events-cap-normal-leg-exempt",
        ok4c_ctl,
        f"rc4c_ctl killed={rc4c_ctl[2]['killed']} events={rc4c_ctl[2]['assistant_events']}",
        "a normal 2-event leg must SURVIVE a cap of 5 — the cap bounds "
        "runaway loops, it does not straitjacket ordinary legs (csr ADR #22, "
        "generous-by-default)",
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
                "--claims-file",
                _CLAIMS_FIXTURE,
                "--progress-file",
                os.path.join(_CLAIMS_FIXTURE_DIR, "progress.jsonl"),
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
                "--claims-file",
                _CLAIMS_FIXTURE,
                "--progress-file",
                os.path.join(_CLAIMS_FIXTURE_DIR, "progress.jsonl"),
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
            "declared_turn_cap",
            "stream_bytes",
            "elapsed_s",
            "profile_source",
            "ok",
            "error_subtype",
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

    # --- check 14: guards-dict construction pin (the ADR #78 residual's fired
    # revisit trigger) -------------------------------------------------------
    # ADR #78 disclosed a residual: the guard probes hand-build their guards
    # dicts, so a typo in main()'s CONSTRUCTION would disable a breaker in
    # production with every probe green (`guards.get(key, default)` silently
    # defaults); the residual declared "revisit if the dict grows" — csr ADR
    # #22 grew it from 3 to 5 keys, firing the revisit. This pin closes the
    # residual deterministically WITHOUT a main()-level harness: the wrapper
    # source's guards-dict literal must name all five keys with the
    # argparse-backed values, and the per-provider copy site must forward
    # declared_turn_cap (check 6 pins presence under --dry-run, where the
    # value is None — a wrong-constant mutation there would pass green
    # without this half).
    with open(HETERO, encoding="utf-8") as fh:
        src14 = fh.read()
    m14 = re.search(
        r"guards = \(\s*None\s*if args\.no_stream\s*else \{(.*?)\}", src14, re.S
    )
    ok14 = bool(m14)
    if ok14:
        body14 = m14.group(1)
        ok14 = (
            '"provider": name' in body14
            and '"max_stream_bytes": args.max_stream_bytes' in body14
            and '"connect_stall_s": args.connect_stall_s' in body14
            and '"max_events": args.max_assistant_events' in body14
            and '"declared_turn_cap": args.max_turns' in body14
        )
    ok14 = ok14 and '"declared_turn_cap": rc.get("declared_turn_cap")' in src14
    _check(
        "guards-dict-construction-pinned",
        ok14,
        f"guards-dict literal found={bool(m14)} body-has-5-keys+arg-refs={ok14}",
        "main()'s guards-dict CONSTRUCTION must name all five keys "
        "(provider, max_stream_bytes, connect_stall_s, max_events, "
        "declared_turn_cap) with their argparse-backed values, and the "
        "per-provider dict must forward declared_turn_cap — a typo'd key "
        "here silently disables a breaker with every probe green (ADR #78 "
        "residual, revisit fired by csr ADR #22)",
        findings,
        coverage,
    )

    # --- check 15: profile env WHOLESALE pass-through (csr ADR #23) ---------
    # The 2026-12-05 ruling: the resolved profile's env block reaches the
    # child settings file WHOLESALE — the wrapper judges NO key and injects
    # nothing beyond the profile env + the token; a key ABSENT from the
    # profile is absent from the settings (absent = not passed = route
    # default applies). Checks 7-13 pin the resolution LAYERS; none of them
    # would catch a future filter/allowlist silently dropping operator
    # dials — this pin closes that refactor path at the materialize layer.
    with tempfile.TemporaryDirectory() as s15:
        sentinel_body = {
            "_family": "deepseek",
            "model": "p5-sentinel-model[1m]",
            "env": {
                "ANTHROPIC_BASE_URL": "https://p5-sentinel.example/anthropic",
                "PROBE_SENTINEL_KEY": "sentinel-value",
                "PROBE_EXPAND_KEY": "${PROBE_SENTIN_VAR}-expanded",
            },
        }  # deliberately NO EFFORT/MAX_THINKING key — the absent-key half below
        fixture15 = os.path.join(s15, "profile.json")
        with open(fixture15, "w", encoding="utf-8") as fh:
            json.dump(sentinel_body, fh)
        saved_var = os.environ.get("PROBE_SENTIN_VAR")
        saved_tok = os.environ.get("P5_PROBE_SENTINEL_ANTHROPIC_AUTH_TOKEN")
        os.environ["PROBE_SENTIN_VAR"] = "sentinel"
        os.environ["P5_PROBE_SENTINEL_ANTHROPIC_AUTH_TOKEN"] = "sentinel-token"
        tmp15 = None
        parts15 = {}
        try:
            tmp15 = mod._materialize_profile(
                "p5-probe-sentinel", resolved=(fixture15, "test")
            )
            with open(tmp15, encoding="utf-8") as fh:
                settings15 = json.load(fh)
            env15 = settings15.get("env", {})
            parts15 = {
                "sentinel-present": (
                    env15.get("PROBE_SENTINEL_KEY") == "sentinel-value"
                ),
                "var-expanded": (env15.get("PROBE_EXPAND_KEY") == "sentinel-expanded"),
                "token-injected": (
                    env15.get("ANTHROPIC_AUTH_TOKEN") == "sentinel-token"
                ),
                "absent-key-absent": "MAX_THINKING_TOKENS" not in env15,
                "no-wrapper-invented-keys": (
                    set(env15) == set(sentinel_body["env"]) | {"ANTHROPIC_AUTH_TOKEN"}
                ),
                "model-rides-payload": (
                    settings15.get("model") == "p5-sentinel-model[1m]"
                ),
            }
        except SystemExit as exc15:  # _materialize_profile sys.exits loudly
            parts15 = {"materialize-exited": str(exc15)}
        finally:
            if saved_var is None:
                os.environ.pop("PROBE_SENTIN_VAR", None)
            else:
                os.environ["PROBE_SENTIN_VAR"] = saved_var
            if saved_tok is None:
                os.environ.pop("P5_PROBE_SENTINEL_ANTHROPIC_AUTH_TOKEN", None)
            else:
                os.environ["P5_PROBE_SENTINEL_ANTHROPIC_AUTH_TOKEN"] = saved_tok
            if tmp15 is not None:
                with contextlib.suppress(OSError):
                    os.unlink(tmp15)
        ok15 = bool(parts15) and all(parts15.values())
        _check(
            "profile-env-wholesale-passthrough",
            ok15,
            f"parts={parts15}",
            "the resolved profile's env block must reach the materialized "
            "settings WHOLESALE (sentinel key present, ${VAR} expanded, "
            "token injected, NO wrapper-invented keys, an absent profile "
            "key absent from the settings) — a filter/allowlist here "
            "silently drops operator dials while every resolution check "
            "stays green (csr ADR #23: acceptance is provider-side, never "
            "judged in the wrapper)",
            findings,
            coverage,
        )

    # --- check 16: adversarial-prompt base-needle mutation probes ----------
    # (spec L6 AC-7 arm (a); ODP-2 gate landed 2026-12-28, csr ADR #36): the
    # csr wrapper's adversarial_prompt self-asserts its base needles; stripping
    # any one must trip the assert.
    p16 = mod.adversarial_prompt("doc.md", "auth", round_no=1)
    p16_prior = mod.adversarial_prompt("doc.md", "auth", [{"a": 1}], round_no=2)
    base16 = [
        "rule 3 — never silent",
        "rule 4 — heuristics are advisory",
        "declared ambient channel",
        "Repo-state routing (csr ADR #21)",
    ]
    parts16 = {
        "needles-present": all(n in p16 for n in base16),
        "no-bare-34": "rule 3/4" not in p16,
        "framing-iff": ("already found:" in p16_prior)
        and ("already found:" not in p16),
        "round-token": "Round 1." in p16,
    }
    for n16 in base16:
        try:
            mod._assert_adversarial_prompt(p16.replace(n16, "STRIPPED"), None)
            parts16[f"mut-{n16[:16]}"] = False
        except ValueError:
            parts16[f"mut-{n16[:16]}"] = True
    try:
        mod._assert_adversarial_prompt(p16_prior, None)
        parts16["mut-framing"] = False
    except ValueError:
        parts16["mut-framing"] = True
    try:
        mod._assert_adversarial_prompt(p16_prior, [{"a": 1}])
        parts16["valid-prior-passes"] = True
    except ValueError:
        parts16["valid-prior-passes"] = False
    ok16 = all(parts16.values())
    _check(
        "adversarial-prompt-assert-mutation",
        ok16,
        f"parts={parts16}",
        "adversarial_prompt must self-assert its base needles (rules in full, "
        "declared ambient channel, repo-state routing, framing IFF prior, round "
        "token); a needle-stripped prompt must raise (spec L6 AC-7 arm (a), "
        "ODP-2 gate, csr ADR #36)",
        findings,
        coverage,
    )

    # --- check 17: built-in tool-surface restriction (csr ADR #37) ----------
    # --allowedTools under --permission-mode bypassPermissions is only a
    # permission allow-list: the child request still advertises every built-in
    # tool (measured CC v2.1.358 against a local mock endpoint). --tools is the
    # flag that actually restricts the built-in tool set. Pin the emission
    # shape so a silent regression back to --allowedTools fails loud.
    parts17 = {}
    for stream17 in (True, False):
        for label17, tools17 in (
            ("list", "Read Grep Glob Bash"),
            ("empty", ""),
            ("none", None),
        ):
            argv17 = mod._claude_argv(
                "p.json",
                "opus",
                "{}",
                "prompt",
                12.0,
                tools17,
                False,
                max_turns=7,
                stream=stream17,
            )
            parts17[f"{stream17}-{label17}-no-allowedTools"] = (
                "--allowedTools" not in argv17
            )
            if tools17 is None:
                parts17[f"{stream17}-{label17}-no-tools"] = "--tools" not in argv17
            else:
                parts17[f"{stream17}-{label17}-tools-value"] = (
                    _flag_value(argv17, "--tools") == tools17
                )
    ok17 = all(parts17.values())
    _check(
        "tool-surface-restriction",
        ok17,
        f"parts={parts17}",
        "_claude_argv must emit the allowed-tools list as `--tools <list>` "
        "(a real built-in tool-set restriction; empty string = zero tools, "
        "None = emit nothing) and never `--allowedTools` (only a permission "
        "allow-list under bypassPermissions; csr ADR #37)",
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
