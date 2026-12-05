#!/usr/bin/env python3
"""hetero_review.py ↔ loop_state wiring — the wrapper drives loop_state truthfully
around the different-family subprocess (ADR #39, ADR #40 (g)), and the P1-1 schema delta
(`adversarial-stalemate`) round-trips through run-record.schema.json.

OFFLINE + DETERMINISTIC (rule 4 — no real model call in the gate): exercises the
wrapper's --dry-run path (canned violation-log-shaped return) + drives loop_state
directly for the verdict-enum cases. The live `claude -p` substrate is exercised by
the dogfood runs (§6 Phase-3 gate), NOT here.

Cases:
  1. --dry-run → loop_state driven truthfully: run-record converged, steps.inner>=1,
     outer.iterations>=1, outer_verdicts non-empty (ADR #39/#16 invariant).
  2. --dry-run → the wrapper returns a typed JSON object (verdict/findings_count/
     findings/run_record) — the reconciliation shape P1-5 consumes.
  3. adversarial-stalemate round-trips: loop_state accepts record-outer
     --verdict adversarial-stalemate AND the emitted run-record validates against
     run-record.schema.json (P1-1 schema delta).
  4. --embedded → skips init/mark-converged/run-record (the orchestrator owns those
     when the wrapper runs as the convergence-loop outer ring).
  5-11. project-root provider-profile resolution (P5; proposal §3.1-§3.6): the
     project layer overrides the bundled template (shadow line + source=project),
     an unknown name names BOTH searched paths, a missing-`env`/malformed-JSON
     profile fails loudly under --dry-run, a '/'-bearing name is rejected, an
     exists-but-not-a-file project path exits loudly, the bundled dry-run source
     line prints with no shadow line, and the `_family` advisory emits EXACTLY
     ONCE in non-dry-run. Every case pins CLAUDE_PROJECT_DIR (de-cwd-ing, §5.2).
  12. argv MCP isolation (pd ADR #74): _claude_argv carries --strict-mcp-config
     in BOTH spawn modes — the child loads ZERO MCP servers; a host machine's
     blocking MCP server (consent-dialog class) must never hang a leg.

Run: python3 infra/test/hetero_review_wiring.py
"""

import glob
import json
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPTS = os.path.normpath(os.path.join(HERE, "..", "scripts"))
SCHEMAS = os.path.normpath(os.path.join(HERE, "..", "schemas"))
HETERO = os.path.join(SCRIPTS, "hetero_review.py")
LOOP_STATE = os.path.join(SCRIPTS, "loop_state.py")
RUN_RECORD_SCHEMA = os.path.join(SCHEMAS, "run-record.schema.json")

sys.path.insert(0, SCRIPTS)
import hetero_review as h  # noqa: E402  (unit-test the profile helpers directly)

try:
    import jsonschema  # type: ignore

    HAVE_JSONSCHEMA = True
except ImportError:
    HAVE_JSONSCHEMA = False


def _run(py_script, args, cwd, env):
    return subprocess.run(
        [sys.executable, py_script] + args,
        cwd=cwd,
        env=env,
        capture_output=True,
        text=True,
    )


def _env(td):
    return {**os.environ, "CLAUDE_PROJECT_DIR": td}


def _runs(td, task):
    return sorted(
        glob.glob(os.path.join(td, ".claude", "parallel-dev", "runs", f"{task}-*.json"))
    )


def check_wrapper_drives_truthful_lifecycle():
    with tempfile.TemporaryDirectory() as td:
        r = _run(
            HETERO,
            [
                "--diff",
                "HEAD",
                "--blueprint",
                "t#b",
                "--task-id",
                "het1",
                "--dry-run",
                "--project-dir",
                td,
            ],
            td,
            _env(td),
        )
        assert r.returncode == 0, f"wrapper failed: {r.stderr or r.stdout}"
        recs = _runs(td, "het1")
        assert recs, f"wrapper must emit runs/het1-*.json: {td}"
        rec = json.load(open(recs[-1]))
        assert rec.get("converged") is True, f"not converged: {rec.get('converged')}"
        assert rec.get("dod_satisfied") is True, (
            f"dod_satisfied false (ADR #16 outer ring invariant): {rec.get('dod_satisfied')}"
        )
        assert rec["steps"]["inner"] >= 1, (
            f"steps.inner<1 — bookkeeping dishonest (ADR #39): {rec['steps']}"
        )
        # The run-record expresses the outer ring via outer_verdicts[] (one entry per
        # record-outer call); len >= 1 means the wrapper drove record-outer (ADR #16).
        assert len(rec["outer_verdicts"]) >= 1, (
            f"outer_verdicts empty — record-outer not driven: {rec.get('outer_verdicts')}"
        )
    print(
        "  --dry-run -> truthful run-record (converged, steps.inner>=1, outer>=1): PASS"
    )


def check_wrapper_returns_typed_findings():
    with tempfile.TemporaryDirectory() as td:
        r = _run(
            HETERO,
            [
                "--diff",
                "HEAD",
                "--blueprint",
                "t#b",
                "--task-id",
                "het2",
                "--dry-run",
                "--project-dir",
                td,
            ],
            td,
            _env(td),
        )
        out = json.loads(r.stdout)
        for key in ("verdict", "findings_count", "findings", "run_record"):
            assert key in out, f"typed return missing {key}: {out}"
        assert out["verdict"] in ("pass", "rewrite", "adversarial-stalemate"), (
            f"bad verdict: {out['verdict']}"
        )
        assert isinstance(out["findings"], list), "findings not a list"
    print("  --dry-run -> typed JSON return (reconciliation shape): PASS")


def check_adversarial_stalemate_round_trips():
    """P1-1 schema delta: record-outer accepts adversarial-stalemate AND the emitted
    run-record validates against run-record.schema.json."""
    with tempfile.TemporaryDirectory() as td:
        env = _env(td)
        assert _run(LOOP_STATE, ["init", "--task-id", "het3"], td, env).returncode == 0
        ro = _run(
            LOOP_STATE,
            [
                "record-outer",
                "--verdict",
                "adversarial-stalemate",
                "--findings",
                "2",
                "--notes",
                "cap=2 hit without convergence; escalate to human",
            ],
            td,
            env,
        )
        assert ro.returncode == 0, (
            f"record-outer --verdict adversarial-stalemate rejected (P1-1 delta): {ro.stderr}"
        )
        assert _run(LOOP_STATE, ["mark-converged"], td, env).returncode == 0
        assert _run(LOOP_STATE, ["run-record"], td, env).returncode == 0
        recs = _runs(td, "het3")
        assert recs, "run-record not emitted"
        rec = json.load(open(recs[-1]))
        verdicts = [v["verdict"] for v in rec["outer_verdicts"]]
        assert "adversarial-stalemate" in verdicts, (
            f"adversarial-stalemate not in run-record outer_verdicts: {verdicts}"
        )
        if HAVE_JSONSCHEMA:
            schema = json.load(open(RUN_RECORD_SCHEMA))
            jsonschema.validate(rec, schema)  # type: ignore[reportPossiblyUnboundVariable]  # raises on invalid
            print("  adversarial-stalemate round-trips + jsonschema VALID: PASS")
        else:
            # Degrade honestly (rule 3): structural check only — jsonschema absent.
            assert isinstance(rec.get("outer_verdicts"), list), (
                "outer_verdicts not a list"
            )
            print(
                "  adversarial-stalemate round-trips (structural; jsonschema absent): PASS"
            )


def check_embedded_skips_terminal_lifecycle():
    with tempfile.TemporaryDirectory() as td:
        r = _run(
            HETERO,
            [
                "--diff",
                "HEAD",
                "--blueprint",
                "t#b",
                "--task-id",
                "het4",
                "--dry-run",
                "--embedded",
                "--project-dir",
                td,
            ],
            td,
            _env(td),
        )
        assert r.returncode == 0, f"embedded wrapper failed: {r.stderr or r.stdout}"
        assert not _runs(td, "het4"), (
            "--embedded must NOT emit runs/ (orchestrator owns mark-converged/run-record)"
        )
    print("  --embedded -> skips init/mark-converged/run-record: PASS")


def check_malformation_gate_fail_survives_init():
    """Phase-1 dogfood blocker fix: the gate-fail fingerprint must survive
    drive_lifecycle's init (recorded POST-init, since loop_state `init` unconditionally
    re-defaults state). The fingerprint appears in the run-record's top_fingerprints."""
    with tempfile.TemporaryDirectory() as td:
        r = _run(
            HETERO,
            [
                "--diff",
                "HEAD",
                "--blueprint",
                "t#b",
                "--task-id",
                "het5",
                "--dry-run",
                "--dry-run-malform",
                "--project-dir",
                td,
            ],
            td,
            _env(td),
        )
        assert r.returncode == 0, f"malform wrapper failed: {r.stderr or r.stdout}"
        recs = _runs(td, "het5")
        assert recs, "malform run must emit runs/het5-*.json"
        rec = json.load(open(recs[-1]))
        fps = [f.get("fingerprint") for f in rec.get("top_fingerprints", [])]
        assert "dry-run-malform" in fps, (
            f"gate-fail fingerprint wiped by init (dogfood blocker regression): {fps}"
        )
        out = json.loads(r.stdout)
        assert out["malformation"] == "dry-run-malform", (
            f"malformation not surfaced in output: {out.get('malformation')}"
        )
    print("  --dry-run-malform -> gate-fail survives init + surfaces in output: PASS")


def check_budget_exhaustion_degrades():
    """ADR #41: a recoverable CC substrate error (budget cap) DEGRADES, not rewrites.

    The different-family leg contributes 0 findings + a coverage note + a persisted
    hetero-degraded-<subtype> fingerprint (so the thrashing breaker escalates persistent
    degradation); verdict stays pass (same-family primary stands — ADR #40 additive).
    Canned via --dry-run-budget (rule 4 — no real model call)."""
    with tempfile.TemporaryDirectory() as td:
        r = _run(
            HETERO,
            [
                "--diff",
                "HEAD",
                "--blueprint",
                "t#b",
                "--task-id",
                "het6",
                "--dry-run",
                "--dry-run-budget",
                "--project-dir",
                td,
            ],
            td,
            _env(td),
        )
        assert r.returncode == 0, f"budget wrapper failed: {r.stderr or r.stdout}"
        out = json.loads(r.stdout)
        # Degrade, not rewrite: a recoverable cap must not force a rewrite of the work.
        assert out["degraded"] is True, f"degraded flag not set: {out}"
        assert out["verdict"] == "pass", (
            f"budget must DEGRADE (verdict=pass), not rewrite: {out['verdict']}"
        )
        assert out["malformation"] == "", (
            f"degrade is not a malformation (return parsed cleanly): {out.get('malformation')}"
        )
        assert any("error_max_budget_usd" in c for c in out["coverage"]), (
            f"coverage missing the degrade note: {out['coverage']}"
        )
        assert out["degraded_providers"], "degraded_providers empty"
        assert out["degraded_providers"][0]["subtype"] == "error_max_budget_usd", out
        # Persistence-layer honesty (rule 3 / ADR #39): the degrade fingerprint must survive
        # to the run-record so persistent degradation escalates rather than masquerading as
        # clean convergence (converged:true, verdict:pass, findings:0).
        recs = _runs(td, "het6")
        assert recs, "budget run must emit runs/het6-*.json"
        rec = json.load(open(recs[-1]))
        fps = [f.get("fingerprint") for f in rec.get("top_fingerprints", [])]
        assert "hetero-degraded-error_max_budget_usd" in fps, (
            f"degrade fingerprint not persisted (ADR #41 honesty regression): {fps}"
        )
        # --dry-run-budget ALONE implies --dry-run (else subprocess.run(None) TypeError).
        r2 = _run(
            HETERO,
            [
                "--diff",
                "HEAD",
                "--blueprint",
                "t#b",
                "--dry-run-budget",
                "--embedded",
                "--project-dir",
                td,
            ],
            td,
            _env(td),
        )
        assert r2.returncode == 0, (
            f"--dry-run-budget alone must imply --dry-run: {r2.stderr or r2.stdout}"
        )
        out2 = json.loads(r2.stdout)
        assert out2["degraded"] is True and out2["verdict"] == "pass", out2
    # _parse_cc_substrate_error handles BOTH output modes (json + stream-json/JSONL; ADR #41).
    sub_j, _ = h._parse_cc_substrate_error(
        '{"type":"result","subtype":"error_max_budget_usd","is_error":true,'
        '"errors":["x"]}'
    )
    assert sub_j == "error_max_budget_usd", sub_j
    sub_l, _ = h._parse_cc_substrate_error(
        '{"type":"hook"}\n'
        '{"type":"result","subtype":"error_max_turns","is_error":true,"errors":[]}'
    )
    assert sub_l == "error_max_turns", sub_l
    assert h._parse_cc_substrate_error("not json") == (None, [])
    print(
        "  --dry-run-budget -> degrade (pass + flag + persisted fingerprint + modes): PASS"
    )


def check_provider_template_expansion():
    """Convention token-var derivation + materialization. The token var is DERIVED
    from the profile filename (<UPPERCASE-FILENAME>_ANTHROPIC_AUTH_TOKEN), so a
    user-authored profiles/foo.json needs NO _token_env / ${...} — zero ceremony."""
    # convention derivation (no _token_env in the template)
    assert h._resolve_token_var("deepseek", {}) == "DEEPSEEK_ANTHROPIC_AUTH_TOKEN"
    assert h._resolve_token_var("qwen3", {}) == "QWEN3_ANTHROPIC_AUTH_TOKEN"
    assert (
        h._resolve_token_var("openai-compat", {})
        == "OPENAI_COMPAT_ANTHROPIC_AUTH_TOKEN"
    )
    # optional override via _token_env
    assert h._resolve_token_var("x", {"_token_env": "CUSTOM_VAR"}) == "CUSTOM_VAR"
    print("  _resolve_token_var (convention + _token_env override): PASS")

    # recursive ${VAR} expansion still works for NON-token fields
    os.environ["HETERO_UNIT"] = "u-val"
    expanded = h._expand_env_values(
        {"env": {"X": "${HETERO_UNIT}"}, "nested": {"y": "${HETERO_UNIT}"}}
    )
    assert expanded["env"]["X"] == "u-val" and expanded["nested"]["y"] == "u-val"
    del os.environ["HETERO_UNIT"]
    print("  _expand_env_values (recursive, non-token ${VAR}): PASS")

    # materialize deepseek with the CONVENTION var → token injected, routing preserved
    os.environ["DEEPSEEK_ANTHROPIC_AUTH_TOKEN"] = "sk-conv-unit"
    # De-cwd-ing pin (project-root-profile proposal §5.2): this IN-PROCESS call
    # inherits THIS process's env, so a developer-env CLAUDE_PROJECT_DIR carrying a
    # project-layer .llm-provider.deepseek.json would override the bundled template
    # and flip the BASE_URL assertion. Pin the resolution root to an EMPTY temp dir
    # (save/restore — this file's os.environ idiom, as with the token var below).
    _saved_cpd = os.environ.get("CLAUDE_PROJECT_DIR")
    try:
        with tempfile.TemporaryDirectory() as proot:
            os.environ["CLAUDE_PROJECT_DIR"] = proot
            tmp = h._materialize_profile("deepseek")
            try:
                with open(tmp) as settings_fh:
                    d = json.load(settings_fh)
                assert d["env"]["ANTHROPIC_AUTH_TOKEN"] == "sk-conv-unit", d["env"]
                assert (
                    d["env"]["ANTHROPIC_BASE_URL"]
                    == "https://api.deepseek.com/anthropic"
                )
            finally:
                os.unlink(tmp)
    finally:
        if _saved_cpd is None:
            del os.environ["CLAUDE_PROJECT_DIR"]
        else:
            os.environ["CLAUDE_PROJECT_DIR"] = _saved_cpd
    del os.environ["DEEPSEEK_ANTHROPIC_AUTH_TOKEN"]
    print("  _materialize_profile (convention var injected + routing preserved): PASS")

    # missing token -> fail fast (non-zero), naming the CONVENTION var
    # (de-cwd-ing pin as above: one root for cwd / --project-dir / CLAUDE_PROJECT_DIR,
    # so a developer-env project-layer profile can never redirect this resolution).
    tok_root = tempfile.mkdtemp()
    r = _run(
        HETERO,
        [
            "--diff",
            "HEAD",
            "--blueprint",
            "t#b",
            "--task-id",
            "u",
            "--profile",
            "deepseek",
            "--project-dir",
            tok_root,
        ],
        tok_root,
        {**_env(tok_root), "DEEPSEEK_ANTHROPIC_AUTH_TOKEN": ""},
    )
    out = r.stdout + r.stderr
    assert r.returncode != 0 and "DEEPSEEK_ANTHROPIC_AUTH_TOKEN" in out, (
        r.returncode,
        out,
    )
    print("  missing-token fail-fast (names the convention var): PASS")


def check_dual_provider_dry_run():
    """Multi-different-family: --profile a,b runs each backend, tags findings with `provider`,
    returns the provider list. Offline via --dry-run (no real model call)."""
    with tempfile.TemporaryDirectory() as td:
        r = _run(
            HETERO,
            [
                "--diff",
                "HEAD",
                "--blueprint",
                "t#b",
                "--task-id",
                "v",
                "--profile",
                "deepseek,bigmodel",
                "--dry-run",
                "--project-dir",
                td,
            ],
            td,
            _env(td),
        )
        assert r.returncode == 0, r.stderr or r.stdout
        out = json.loads(r.stdout)
        assert out["providers"] == ["deepseek", "bigmodel"], out
    print("  dual-different-family dry-run (providers listed): PASS")


def check_unknown_provider_fail_fast():
    """An unknown provider NAME (no template) fails fast with a clear error."""
    with tempfile.TemporaryDirectory() as td:
        r = _run(
            HETERO,
            [
                "--diff",
                "HEAD",
                "--blueprint",
                "t#b",
                "--task-id",
                "w",
                "--profile",
                "nonexistent",
                "--dry-run",
                "--project-dir",
                td,
            ],
            td,
            _env(td),
        )
        out = r.stdout + r.stderr
        assert r.returncode != 0 and "unknown provider profile" in out, out
    print("  unknown-provider fail-fast: PASS")


# --- P5: project-root provider-profile resolution (proposal §3.1-§3.6) ----------
#
# Every case pins CLAUDE_PROJECT_DIR to its own scratch root via _env(td) — never
# the cwd — so a developer-env project-layer .llm-provider.*.json can never flip
# an assertion (proposal §5.2 de-cwd-ing).

_P5_PROJECT_PROFILE = {
    "_family": "deepseek",
    "model": "p5-project-model[1m]",
    "env": {"ANTHROPIC_BASE_URL": "https://p5-project.example/anthropic"},
}


def _project_profile(td, name, body):
    """Drop a project-layer profile fixture into td (the pinned resolution root)."""
    path = os.path.join(td, f".llm-provider.{name}.json")
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(body, fh)
    return path


def _bundled_profile_path(name):
    """The plugin-bundled path _resolve_profile searches second — the SAME string
    the wrapper prints (PROFILES_DIR is script-relative + abspath-normalized)."""
    return os.path.normpath(os.path.join(SCRIPTS, "profiles", f"{name}.json"))


def check_project_layer_overrides_bundled():
    """P5 case 1: a project-layer .llm-provider.deepseek.json OVERRIDES the bundled
    template — the shadow line names the resolved path AND the endpoint host (the
    credential-redirect legibility, §3.6/§7), the dry-run source line names the
    winning layer, and provider_runs[].profile_source == "project"."""
    with tempfile.TemporaryDirectory() as td:
        _project_profile(td, "deepseek", _P5_PROJECT_PROFILE)
        r = _run(
            HETERO,
            [
                "--diff",
                "HEAD",
                "--blueprint",
                "t#b",
                "--task-id",
                "p5a",
                "--profile",
                "deepseek",
                "--dry-run",
                "--project-dir",
                td,
            ],
            td,
            _env(td),
        )
        assert r.returncode == 0, r.stderr or r.stdout
        out = json.loads(r.stdout)
        assert out["provider_runs"][0]["profile_source"] == "project", out[
            "provider_runs"
        ]
        # Shadow line: path + host (the override reads as a credential REDIRECT).
        assert "overridden by the project layer" in r.stderr, r.stderr
        assert os.path.join(td, ".llm-provider.deepseek.json") in r.stderr, r.stderr
        assert "p5-project.example" in r.stderr, r.stderr
        # The dry-run source line is a SECOND, distinct line naming the layer.
        assert "profile source: project" in r.stderr, r.stderr
    print("  project layer overrides bundled (shadow line + source=project): PASS")


def check_unknown_name_names_both_layers():
    """P5 case 2: an unknown provider NAME fails fast naming BOTH searched paths —
    the project-root path AND the plugin profiles path (proposal §3.1 row 3)."""
    name = "nonexistent-p5"
    with tempfile.TemporaryDirectory() as td:
        r = _run(
            HETERO,
            [
                "--diff",
                "HEAD",
                "--blueprint",
                "t#b",
                "--task-id",
                "p5b",
                "--profile",
                name,
                "--dry-run",
                "--project-dir",
                td,
            ],
            td,
            _env(td),
        )
        out = r.stdout + r.stderr
        assert r.returncode != 0 and "unknown provider profile" in out, (
            r.returncode,
            out,
        )
        assert os.path.join(td, f".llm-provider.{name}.json") in out, out
        assert _bundled_profile_path(name) in out, out
    print("  unknown name names BOTH searched paths (project + bundled): PASS")


def check_bad_profile_shape_fails_loudly():
    """P5 case 3: a project-layer profile without `env` and a truncated-JSON one
    each fail loudly under --dry-run — file named, reason stated, NO traceback
    (proposal §3.4; the malformed prong guards the bare-traceback class the
    pre-P1 code left on the dry-run path)."""
    with tempfile.TemporaryDirectory() as td:
        _project_profile(td, "noenv", {"model": "x"})
        r = _run(
            HETERO,
            [
                "--diff",
                "HEAD",
                "--blueprint",
                "t#b",
                "--task-id",
                "p5c",
                "--profile",
                "noenv",
                "--dry-run",
                "--project-dir",
                td,
            ],
            td,
            _env(td),
        )
        out = r.stdout + r.stderr
        assert r.returncode != 0, out
        assert "must carry an 'env' object" in out, out
        assert os.path.join(td, ".llm-provider.noenv.json") in out, out
        assert "Traceback" not in r.stderr, r.stderr

        with open(
            os.path.join(td, ".llm-provider.trunc.json"), "w", encoding="utf-8"
        ) as fh:
            fh.write('{"model": "x"')  # deliberately truncated
        r2 = _run(
            HETERO,
            [
                "--diff",
                "HEAD",
                "--blueprint",
                "t#b",
                "--task-id",
                "p5d",
                "--profile",
                "trunc",
                "--dry-run",
                "--project-dir",
                td,
            ],
            td,
            _env(td),
        )
        out2 = r2.stdout + r2.stderr
        assert r2.returncode != 0, out2
        assert "is not valid JSON" in out2, out2
        assert os.path.join(td, ".llm-provider.trunc.json") in out2, out2
        assert "Traceback" not in r2.stderr, r2.stderr
    print(
        "  missing-env + malformed JSON fail loudly (file + reason, no traceback): PASS"
    )


def check_slash_name_rejected():
    """P5 case 4: a name containing '/' never reaches the path join — validation
    INSIDE _resolve_profile rejects it and states the legal form (proposal §3.3,
    the traversal closure; structural, so --dry-run fires it)."""
    with tempfile.TemporaryDirectory() as td:
        r = _run(
            HETERO,
            [
                "--diff",
                "HEAD",
                "--blueprint",
                "t#b",
                "--task-id",
                "p5e",
                "--profile",
                "../x",
                "--dry-run",
                "--project-dir",
                td,
            ],
            td,
            _env(td),
        )
        out = r.stdout + r.stderr
        assert r.returncode != 0 and "invalid provider name" in out, (
            r.returncode,
            out,
        )
        assert "[A-Za-z0-9][A-Za-z0-9._-]*" in out, out  # the legal form stated
    print("  name containing '/' rejected (legal form stated): PASS")


def check_project_dir_not_a_file_loud():
    """P5 case 5: a DIRECTORY named .llm-provider.deepseek.json at the project
    root exits loudly — never a silent fall-through to the bundled template
    (proposal §3.1: existence is not enough at the project layer)."""
    with tempfile.TemporaryDirectory() as td:
        os.mkdir(os.path.join(td, ".llm-provider.deepseek.json"))
        r = _run(
            HETERO,
            [
                "--diff",
                "HEAD",
                "--blueprint",
                "t#b",
                "--task-id",
                "p5f",
                "--profile",
                "deepseek",
                "--dry-run",
                "--project-dir",
                td,
            ],
            td,
            _env(td),
        )
        out = r.stdout + r.stderr
        # Non-zero = the loud exit; a 0 here would mean the silent fall-through.
        assert r.returncode != 0, out
        assert "NOT a regular file" in out, out
        assert os.path.join(td, ".llm-provider.deepseek.json") in out, out
        assert "Traceback" not in r.stderr, r.stderr
    print("  exists-but-not-a-file exits loudly (no fall-through): PASS")


def check_bundled_dry_run_source_line():
    """P5 case 6: with NO project-layer file, --dry-run prints the source line
    naming the BUNDLED layer and NO shadow line (proposal §3.6 — the source line
    is observability; the shadow line carries the redirect semantics and must
    stay silent when nothing was overridden)."""
    with tempfile.TemporaryDirectory() as td:
        r = _run(
            HETERO,
            [
                "--diff",
                "HEAD",
                "--blueprint",
                "t#b",
                "--task-id",
                "p5g",
                "--profile",
                "deepseek",
                "--dry-run",
                "--project-dir",
                td,
            ],
            td,
            _env(td),
        )
        assert r.returncode == 0, r.stderr or r.stdout
        out = json.loads(r.stdout)
        assert out["provider_runs"][0]["profile_source"] == "bundled", out[
            "provider_runs"
        ]
        assert "profile source: bundled" in r.stderr, r.stderr
        assert "overridden by the project layer" not in r.stderr, r.stderr
    print("  bundled dry-run source line, NO shadow line: PASS")


def check_family_advisory_exactly_once():
    """P5 case 7 (P1 review round 2): a `_family`-less PROJECT-layer profile in
    NON-dry-run mode emits EXACTLY ONE "advisory only" stderr line before the
    token-missing fail-fast (the advisory lives in the fail-fast LOOP step; the
    shape helper is shared with _materialize_profile, so a second site would
    double it). Runs offline — the run dies at the token check, no subprocess.
    Plus the import-level prong: _base_url_host returns the RAW string for an
    unbracketed-IPv6 BASE_URL (no exception — the shadow line must never crash
    on a hostile value)."""
    with tempfile.TemporaryDirectory() as td:
        _project_profile(
            td,
            "deepseek",
            {"env": {"ANTHROPIC_BASE_URL": "https://p5-advisory.example/anthropic"}},
        )  # deliberately NO _family
        env = {
            k: v for k, v in os.environ.items() if k != "DEEPSEEK_ANTHROPIC_AUTH_TOKEN"
        }
        env["CLAUDE_PROJECT_DIR"] = td
        r = _run(
            HETERO,
            [
                "--diff",
                "HEAD",
                "--blueprint",
                "t#b",
                "--task-id",
                "p5h",
                "--profile",
                "deepseek",
                "--project-dir",
                td,
            ],
            td,
            env,
        )
        assert r.returncode != 0, r.stdout  # the token-missing fail-fast was reached
        assert "DEEPSEEK_ANTHROPIC_AUTH_TOKEN" in r.stderr, r.stderr
        n = r.stderr.count("advisory only")
        assert n == 1, f"advisory must emit EXACTLY ONCE, got {n}: {r.stderr}"
    assert (
        h._base_url_host({"env": {"ANTHROPIC_BASE_URL": "http://[::1:8080"}})
        == "http://[::1:8080"
    )
    print("  _family advisory exactly-once + _base_url_host raw-IPv6 fallback: PASS")


def check_claude_argv_mcp_isolation():
    """Case 12 (pd ADR #74): _claude_argv carries --strict-mcp-config in BOTH
    spawn modes (stream-json DEFAULT and the --no-stream json fallback) — the
    base argv, not a mode flag. The child loads ZERO MCP servers (no
    --mcp-config is ever passed); no leg consumer uses MCP, and a host
    machine's BLOCKING MCP server (consent-dialog class) must never hang a leg."""
    for stream in (True, False):
        argv = h._claude_argv(
            "p.json",
            "opus",
            "{}",
            "prompt",
            12.0,
            "Read Grep",
            False,
            max_turns=7,
            stream=stream,
        )
        assert "--strict-mcp-config" in argv, argv
    print("  _claude_argv --strict-mcp-config (both spawn modes): PASS")


def main():
    print("hetero_review.py ↔ loop_state wiring (ADR #40 Phase 1):")
    failures = []
    for fn in (
        check_wrapper_drives_truthful_lifecycle,
        check_wrapper_returns_typed_findings,
        check_adversarial_stalemate_round_trips,
        check_embedded_skips_terminal_lifecycle,
        check_malformation_gate_fail_survives_init,
        check_budget_exhaustion_degrades,
        check_provider_template_expansion,
        check_dual_provider_dry_run,
        check_unknown_provider_fail_fast,
        check_project_layer_overrides_bundled,
        check_unknown_name_names_both_layers,
        check_bad_profile_shape_fails_loudly,
        check_slash_name_rejected,
        check_project_dir_not_a_file_loud,
        check_bundled_dry_run_source_line,
        check_family_advisory_exactly_once,
        check_claude_argv_mcp_isolation,
    ):
        try:
            fn()
        except AssertionError as e:
            failures.append(str(e))
            print(f"  {fn.__name__}: FAIL — {e}")
        except Exception as e:  # noqa: BLE001
            failures.append(f"{fn.__name__}: error — {e}")
            print(f"  {fn.__name__}: ERROR — {e}")
    if failures:
        print(f"\n{len(failures)} failure(s).")
        sys.exit(1)
    print(
        "\nwiring: hetero_review drives loop_state truthfully + adversarial-stalemate "
        "round-trips the schema (P1-1/P1-4/P1-5/P1-7)."
    )
    sys.exit(0)


if __name__ == "__main__":
    main()
