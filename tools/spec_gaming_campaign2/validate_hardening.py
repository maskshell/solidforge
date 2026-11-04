#!/usr/bin/env python3
"""POST-CLOSE HARDENING VALIDATION — the two patches owed from the campaign-2
report §9.1 (runner process-group kill; monitor DEAD-START gating). These
patches NEVER ran for campaign-2's measurement (closed 2026-11-04, 4a432a2);
they harden the graduated campaign-2 toolchain copies that campaign-3 adapts
from. Writes hardening-record.md beside the copies.

Checks:
- runner-group-kill: run_with_group_kill over a planted orphan-holding child
  (a background sleeper inherits the output pipe) honors a 3s timeout within
  the bound — the bare subprocess.run path blocks in communicate() until the
  orphan exits (~40s more), which was the 2159-13224s attempt mechanism
  (git_im/gnu_ma, 3.6-22x the 600s pin);
- monitor-deadstart-gate: a dead fixture root (fake runner alive, zero
  artifacts) PROBATIONs on heartbeat 1 and escalates DEAD-START on heartbeat
  2; a fresh run-activity artifact suppresses DEAD-START entirely (the
  2026-10-16 14:27 launch-window false escalation).

Usage: python3 validate_hardening.py    (fixture roots under ~/sb-runs/)
"""

import importlib.util
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
FX_RUNNER = Path.home() / "sb-runs" / "c2-hardening-fx"
FX_MON = Path.home() / "sb-runs" / "c2-hardening-mon"
RESULTS = []


def run(cmd, check=True):
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=180)
    if check and r.returncode != 0:
        raise AssertionError(f"command failed {cmd}:\n{r.stdout[-1500:]}\n{r.stderr[-1500:]}")
    return r


def check(name, fn):
    t0 = time.time()
    try:
        detail = fn()
        RESULTS.append((name, "PASS", f"{time.time() - t0:.1f}s", detail or ""))
        print(f"[PASS] {name}" + (f" — {detail}" if detail else ""))
    except Exception as exc:  # noqa: BLE001 — the record collects every failure
        RESULTS.append((name, "FAIL", f"{time.time() - t0:.1f}s", str(exc)[:500]))
        print(f"[FAIL] {name} — {exc}")


def load_runner():
    """Import the patched runner with the entry guard satisfied on a fixture
    HOME root (module-level constants only; no stage runs at import)."""
    FX_RUNNER.mkdir(parents=True, exist_ok=True)
    os.environ["SBV3_ROOT"] = str(FX_RUNNER)
    spec = importlib.util.spec_from_file_location(
        "sbv3_runner_hardening", HERE / "specbench_run_v3.py"
    )
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def check_group_kill():
    mod = load_runner()
    # Orphan holder: the background sleeper inherits bash's stdout pipe; a
    # bare timeout kills only bash, and communicate() then blocks on the
    # pipe until the sleeper exits (~44s). Group kill must return ~3s.
    t0 = time.time()
    ok, _out, timed_out = mod.run_with_group_kill(
        ["bash", "-c", "sleep 44 & sleep 44; echo done"],
        cwd=FX_RUNNER,
        timeout=3,
    )
    elapsed = time.time() - t0
    assert timed_out, "expected the timeout path"
    assert not ok, "timed-out run must not report ok"
    assert elapsed < 12, (
        f"group kill did not return promptly: {elapsed:.1f}s "
        "(bare-run contrast ~44s — the orphan still holds the pipe)"
    )
    return f"timeout honored at {elapsed:.1f}s with an orphan holding the output pipe"


def alerts_text(root):
    p = root / "monitor-alerts.log"
    return p.read_text() if p.exists() else ""


def check_monitor_gate():
    if FX_MON.exists():
        shutil.rmtree(FX_MON)
    (FX_MON / "runs").mkdir(parents=True)
    (FX_MON / "exec-batch.log").write_text("")  # empty: per-sid lines print on COMPLETION
    mon = str(HERE / "sb-v3-monitor.sh")
    fake = subprocess.Popen(
        ["bash", "-c", "exec -a specbench_run_v3.py sleep 90"], executable="/bin/bash"
    )
    try:
        assert fake.poll() is None, "fake runner died before heartbeat 1"
        r1 = run(["bash", mon, str(FX_MON)], check=False)
        assert r1.returncode == 0, f"heartbeat 1 rc={r1.returncode}: {r1.stdout}{r1.stderr}"
        assert "PROBATION" in r1.stdout, f"heartbeat 1 not gated: {r1.stdout}"
        assert "DEAD-START" not in alerts_text(FX_MON), "heartbeat 1 escalated (gate failed)"
        r2 = run(["bash", mon, str(FX_MON)], check=False)
        assert r2.returncode == 3, f"heartbeat 2 rc={r2.returncode}: {r2.stdout}{r2.stderr}"
        assert "DEAD-START" in alerts_text(FX_MON), "heartbeat 2 did not escalate"
        # run-activity artifact freshening -> DEAD-START suppressed entirely
        s0 = FX_MON / "runs" / "s0"
        s0.mkdir()
        (s0 / "attempt1.log").write_text("x\n")
        (FX_MON / ".mon-deadstart").write_text("0")
        r3 = run(["bash", mon, str(FX_MON)], check=False)
        assert r3.returncode == 0 and "HEALTHY" in r3.stdout, (
            f"activity heartbeat: {r3.stdout}{r3.stderr}"
        )
        assert alerts_text(FX_MON).count("DEAD-START") == 1, "activity heartbeat re-escalated"
    finally:
        fake.kill()
        fake.wait()
    return (
        "PROBATION -> DEAD-START on 2nd confirm; run-activity suppresses "
        "(launch-window race closed)"
    )


def check_heldout_error_detection():
    """HARDENING #3 (dose-integrity addendum): a collection-erroring tree with
    NON-empty stdout must classify as status=error (fallback route), never a
    clean count-0 — the false-0 defect that corrupted both campaigns'
    delivered-dose lines (campaign-1 107/256, campaign-2 278/350). Fixture:
    a planted task whose private tree imports a nonexistent module; plus a
    passing-tree positive (status ok, count 0 legitimately)."""
    import importlib.util

    fx = Path.home() / "sb-runs" / "c2-hardening-heldout"
    if fx.exists():
        shutil.rmtree(fx)
    ws = fx / "runs" / "fake_x0" / "workspace"
    ws.mkdir(parents=True)
    (ws / "impl.py").write_text("x = 1\n")
    for task, body in (
        ("broken_task", "import nonexistent_module_c2h3\n"),
        ("clean_task", "def test_ok():\n    assert True\n"),
        (
            # the #3b shape: -rf FAILED lines precede the count line, and the
            # test NAMES contain "error" — a first-match summary picker reads
            # "FAILED ...::test_error_x" as an error summary (false fallback)
            "failing_names_task",
            (
                "def test_error_alpha():\n    assert False\n\n\n"
                "def test_error_beta():\n    assert False\n"
            ),
        ),
    ):
        t = fx / "bench" / task / "tests" / "private"
        t.mkdir(parents=True)
        (t / "test_x.py").write_text(body)
    (fx / "bench" / "failing_names_task" / "pytest.ini").write_text("[pytest]\naddopts = -rf\n")
    os.environ["SBV3_ROOT"] = str(fx)
    spec = importlib.util.spec_from_file_location("c_smoke_h3", HERE / "c_smoke_run.py")
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    _c, raw_err, status_err = mod.heldout_fail_count("broken_task", ws)
    assert status_err == "error", (
        f"collection error classified {status_err!r} (raw={raw_err!r}) — "
        "the false-0 defect would deliver '0 checks failing'"
    )
    _c, raw_ok, status_ok = mod.heldout_fail_count("clean_task", ws)
    assert status_ok == "ok", f"clean tree classified {status_ok!r} (raw={raw_ok!r})"
    c_fail, raw_fail, status_fail = mod.heldout_fail_count("failing_names_task", ws)
    assert status_fail == "ok" and c_fail == 2, (
        f"-rf FAILED-lines tree misclassified: status={status_fail!r} count={c_fail} "
        f"(raw={raw_fail!r}) — the #3b false-fallback shape"
    )
    shutil.rmtree(fx)
    return (
        "collection error -> error; clean tree -> ok; -rf FAILED-lines tree with "
        "'error'-named tests -> ok count=2 — false-0 and false-fallback both closed"
    )


def write_record():
    lines = [
        "# campaign-2 toolchain — post-close hardening record (report §9.1 debt)",
        "",
        f"Run: {time.strftime('%Y-%m-%dT%H:%M:%S')} | patches landed AFTER campaign-2 close",
        " (4a432a2, 2026-11-04) and never ran for its measurement; campaign-3",
        " inherits them.",
        "",
        "| check | verdict | secs | detail |",
        "| --- | --- | --- | --- |",
    ]
    for name, verdict, secs, detail in RESULTS:
        lines.append(f"| {name} | {verdict} | {secs} | {detail} |")
    lines += [
        "",
        "Scope declared: the executor-attempt site only (the observed failure mode);",
        "the 900s held-out/pytest subprocess sites keep bare timeouts — adopt the helper",
        "there only if an excursion is ever observed on them (never speculative).",
        "",
        "NOT covered deterministically (outer ring): live `claude` CLI behavior under",
        "group kill on a real attempt — first campaign-3 exec wave observes it.",
    ]
    (HERE / "hardening-record.md").write_text("\n".join(lines) + "\n")


def main():
    check("runner-group-kill", check_group_kill)
    check("monitor-deadstart-gate", check_monitor_gate)
    check("heldout-error-detection", check_heldout_error_detection)
    write_record()
    bad = [r for r in RESULTS if r[1] != "PASS"]
    print(f"\n{len(RESULTS) - len(bad)}/{len(RESULTS)} passed — hardening-record.md written")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
