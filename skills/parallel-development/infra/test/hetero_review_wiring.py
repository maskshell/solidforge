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
  13. adversarial_prompt whole-surface assert (PD ADR #92; spec L6 arm (a)): the rules cited in full, the declared ambient channel NOTE, the repo-state routing paragraph, the hunt-targets framing IFF prior findings, the round token; a needle-stripped prompt is REFUSED by the wrapper's own assert (mutation probes).
  14. built-in tool-surface restriction (csr ADR #37): _claude_argv emits the allowed-tools list as `--tools <list>` (a real tool-set restriction; empty string = zero built-in tools, None = neither flag) and NEVER `--allowedTools`, whose effect under `--permission-mode bypassPermissions` is only a permission allow-list (measured CC v2.1.358).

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


def check_claude_argv_tool_surface_restriction():
    """Case 14 (csr ADR #37): the allowed-tools list rides the child as
    `--tools <list>` (a real built-in tool-set restriction) — NEVER
    `--allowedTools`, which under `--permission-mode bypassPermissions` is
    only a permission allow-list while every built-in tool stays visible in
    the request (measured CC v2.1.358 against a local mock endpoint). Empty
    string = zero built-in tools; None = neither flag."""
    for stream in (True, False):
        for tools, expect_value in (
            ("Read Grep Glob Bash", "Read Grep Glob Bash"),
            ("Read Grep", "Read Grep"),
            ("", ""),
        ):
            argv = h._claude_argv(
                "p.json",
                "opus",
                "{}",
                "prompt",
                12.0,
                tools,
                False,
                max_turns=7,
                stream=stream,
            )
            assert "--allowedTools" not in argv, argv
            assert "--tools" in argv, argv
            assert argv[argv.index("--tools") + 1] == expect_value, argv
        argv_none = h._claude_argv(
            "p.json",
            "opus",
            "{}",
            "prompt",
            12.0,
            None,
            False,
            max_turns=7,
            stream=stream,
        )
        assert "--tools" not in argv_none and "--allowedTools" not in argv_none, (
            argv_none
        )
    print("  _claude_argv --tools restriction (both spawn modes): PASS")


def check_live_code_review_rejects_circular_verification():
    with tempfile.TemporaryDirectory() as td:
        verification = os.path.join(td, "verification.json")
        with open(verification, "w", encoding="utf-8") as fh:
            json.dump({"findings": []}, fh)
        r = _run(
            HETERO,
            [
                "--diff",
                "HEAD",
                "--blueprint",
                "t#b",
                "--task-id",
                "live-circular",
                "--code-review",
                "--verification",
                "@" + verification,
                "--project-dir",
                td,
            ],
            td,
            _env(td),
        )
        assert r.returncode != 0 and "without --verification" in (r.stderr + r.stdout)
    print(
        "  live --code-review rejects precomputed verification (two-step fixup): PASS"
    )


def check_repeated_apply_and_git_ref_digest_and_malformed_pending():
    with tempfile.TemporaryDirectory() as td:
        pending = os.path.join(td, ".claude/parallel-dev/review-pending.json")
        os.makedirs(os.path.dirname(pending), exist_ok=True)
        with open(pending, "w", encoding="utf-8") as fh:
            fh.write("{bad")
        p = _run(
            HETERO,
            ["--apply-verification", "@x.json", "--project-dir", td],
            td,
            _env(td),
        )
        assert p.returncode != 0 and "Traceback" not in p.stderr
        # git ref digest is available when diff is a ref in a repo
        repo = os.path.join(td, "repo")
        os.makedirs(repo)
        subprocess.run(["git", "init", "-q"], cwd=repo, check=True)
        subprocess.run(["git", "config", "user.email", "a@b.c"], cwd=repo, check=True)
        subprocess.run(["git", "config", "user.name", "a"], cwd=repo, check=True)
        with open(os.path.join(repo, "x"), "w") as fh:
            fh.write("one\n")
        subprocess.run(["git", "add", "x"], cwd=repo, check=True)
        subprocess.run(["git", "commit", "-qm", "one"], cwd=repo, check=True)
        digest = h._artifact_digest("HEAD", repo)
        assert digest and len(digest) == 64, digest
        # repeated apply is refused (history is immutable)
        repeat_verification = os.path.join(td, "repeat-verification.json")
        with open(repeat_verification, "w", encoding="utf-8") as fh:
            json.dump(
                {
                    "findings": [
                        {
                            "finding_id": "f-1",
                            "disposition": "escalated",
                            "method": "orchestrator",
                            "result": "holds",
                            "evidence": {"locator": "x", "excerpt": "old"},
                        }
                    ]
                },
                fh,
            )
        pending_good = os.path.join(td, ".claude/parallel-dev/review-pending.json")
        with open(pending_good, "w", encoding="utf-8") as fh:
            json.dump(
                {
                    "task_id": "repeat",
                    "findings": [
                        {
                            "finding_id": "f-1",
                            "severity": "warning",
                            "rule": "r",
                            "file": "x",
                            "line": 1,
                            "detail": "d",
                            "suggestion": "s",
                        }
                    ],
                    "status": "applied",
                },
                fh,
            )
        p_rep = _run(
            HETERO,
            ["--apply-verification", "@" + repeat_verification, "--project-dir", td],
            td,
            _env(td),
        )
        # status guard refuses an already applied pending review
        assert p_rep.returncode != 0 and "already applied" in p_rep.stderr
        # --original-artifact cannot override the pending original digest
        original_fixture = os.path.join(td, "original.diff")
        with open(original_fixture, "w", encoding="utf-8") as fh:
            fh.write("original\n")
        pending_override = os.path.join(td, ".claude/parallel-dev/review-pending.json")
        with open(pending_override, "w", encoding="utf-8") as fh:
            json.dump(
                {
                    "task_id": "override",
                    "findings": [
                        {
                            "finding_id": "f-1",
                            "severity": "blocker",
                            "rule": "r",
                            "file": "x",
                            "line": 1,
                            "detail": "d",
                            "suggestion": "s",
                        }
                    ],
                    "original_artifact_sha256": h._artifact_digest(original_fixture),
                    "status": "pending-verification",
                },
                fh,
            )
        # A nonempty mismatching pending digest must refuse an override.
        other = os.path.join(td, "other.diff")
        with open(other, "w", encoding="utf-8") as fh:
            fh.write("other")
        p_over = _run(
            HETERO,
            [
                "--apply-verification",
                "@" + repeat_verification,
                "--original-artifact",
                other,
                "--project-dir",
                td,
            ],
            td,
            _env(td),
        )
        assert p_over.returncode != 0 and "original" in p_over.stderr.lower()
        # malformed dry-run verification item must refuse without traceback
        verification = os.path.join(td, "verification.json")
        with open(verification, "w", encoding="utf-8") as fh:
            json.dump({"findings": ["bad"]}, fh)
        p2 = _run(
            HETERO,
            [
                "--diff",
                "HEAD",
                "--blueprint",
                "t#b",
                "--task-id",
                "bad-dry",
                "--dry-run",
                "--code-review",
                "--verification",
                "@" + verification,
                "--project-dir",
                td,
            ],
            td,
            _env(td),
        )
        assert p2.returncode != 0 and "Traceback" not in p2.stderr
    print("  malformed pending/verification and repeated apply guards: PASS")


def check_finding_identity_and_code_review_verification():
    with tempfile.TemporaryDirectory() as td:
        verification = os.path.join(td, "verification.json")
        with open(verification, "w", encoding="utf-8") as fh:
            json.dump({"findings": []}, fh)
        r = _run(
            HETERO,
            [
                "--diff",
                "HEAD",
                "--blueprint",
                "t#b",
                "--task-id",
                "ac5-red",
                "--dry-run",
                "--code-review",
                "--project-dir",
                td,
            ],
            td,
            _env(td),
        )
        assert r.returncode != 0 and "verification" in (r.stderr + r.stdout).lower(), (
            r.stdout
        )

        r = _run(
            HETERO,
            [
                "--diff",
                "HEAD",
                "--blueprint",
                "t#b",
                "--task-id",
                "ac5-green",
                "--dry-run",
                "--code-review",
                "--verification",
                "@" + verification,
                "--project-dir",
                td,
            ],
            td,
            _env(td),
        )
        assert r.returncode == 0, r.stderr or r.stdout
        out = json.loads(r.stdout)
        assert out["review"]["opted_in"] is True
        assert out["findings"] == []
        assert out["run_record"]
        rec = json.load(open(out["run_record"], encoding="utf-8"))
        assert rec["review"]["opted_in"] is True
        assert rec["review"]["findings"] == []
    print("  opted-in code review -> verify-first + persistent empty review: PASS")


def check_embedded_preserves_review_and_blocks_unresolved_convergence():
    with tempfile.TemporaryDirectory() as td:
        verification = os.path.join(td, "verification.json")
        with open(verification, "w", encoding="utf-8") as fh:
            json.dump(
                {
                    "findings": [
                        {
                            "finding_id": "f-1",
                            "disposition": "escalated",
                            "method": "orchestrator",
                            "result": "holds",
                            "evidence": {"locator": "x.py:1", "excerpt": "x"},
                        }
                    ]
                },
                fh,
            )
        r = _run(
            HETERO,
            [
                "--diff",
                "HEAD",
                "--blueprint",
                "t#b",
                "--task-id",
                "ac5-embedded",
                "--dry-run",
                "--code-review",
                "--verification",
                "@" + verification,
                "--embedded",
                "--project-dir",
                td,
            ],
            td,
            _env(td),
        )
        assert r.returncode == 0, r.stderr or r.stdout
        assert not _runs(td, "ac5-embedded")
        state = json.load(
            open(
                os.path.join(td, ".claude/parallel-dev/loop-state.json"),
                encoding="utf-8",
            )
        )
        assert state["review"]["findings"][0]["finding_id"] == "f-1"
        blocked = _run(LOOP_STATE, ["mark-converged"], td, _env(td))
        assert (
            blocked.returncode != 0
            and "unresolved" in (blocked.stdout + blocked.stderr).lower()
        )
    print(
        "  --embedded -> review persists and unresolved findings block convergence: PASS"
    )


def check_verification_contract_requires_independence_and_evidence():
    with tempfile.TemporaryDirectory() as td:
        verification = os.path.join(td, "verification.json")
        with open(verification, "w", encoding="utf-8") as fh:
            json.dump(
                {
                    "findings": [
                        {
                            "finding_id": "f-1",
                            "disposition": "rejected",
                            "method": "second-reader",
                            "result": "refuted",
                            "evidence": {"locator": "x.py:1"},
                        }
                    ]
                },
                fh,
            )
        r = _run(
            HETERO,
            [
                "--diff",
                "HEAD",
                "--blueprint",
                "t#b",
                "--task-id",
                "ac5-invalid",
                "--dry-run",
                "--code-review",
                "--verification",
                "@" + verification,
                "--project-dir",
                td,
            ],
            td,
            _env(td),
        )
        assert r.returncode != 0 and (
            "independent" in (r.stdout + r.stderr).lower()
            or "evidence" in (r.stdout + r.stderr).lower()
        )
    print("  rejected defect -> independent refutation + evidence enforced: PASS")


def check_fixed_blocker_requires_revised_confirmation():
    with tempfile.TemporaryDirectory() as td:
        artifact = os.path.join(td, "revised.diff")
        with open(artifact, "w", encoding="utf-8") as fh:
            fh.write("revised artifact\n")
        finding = {"finding_id": "f-1", "severity": "blocker"}
        verification = {
            "findings": [
                {
                    "finding_id": "f-1",
                    "disposition": "fixed",
                    "method": "orchestrator",
                    "result": "holds",
                    "evidence": {"locator": "x.py:1", "excerpt": "old"},
                }
            ]
        }
        try:
            h._validate_review([finding], verification)
        except SystemExit as exc:
            assert "confirmation" in str(exc)
        else:
            raise AssertionError("fixed blocker accepted without confirmation")
        digest = h._artifact_digest(artifact)
        confirmation = {
            "findings": [
                {
                    "finding_id": "f-1",
                    "method": "second-reader",
                    "result": "holds",
                    "artifact_sha256": digest,
                    "evidence": {"locator": artifact, "excerpt": "revised"},
                }
            ]
        }
        result = h._validate_review(
            [finding],
            verification,
            confirmation=confirmation,
            revised_artifact=artifact,
            original_digest="0" * 64,
        )
        assert result["findings"][0]["confirmation"]["artifact_sha256"] == digest
    print("  fixed blocker -> independent revised-artifact confirmation: PASS")


def check_nonembedded_unresolved_finding_blocks_convergence():
    with tempfile.TemporaryDirectory() as td:
        verification = os.path.join(td, "verification.json")
        with open(verification, "w", encoding="utf-8") as fh:
            json.dump(
                {
                    "findings": [
                        {
                            "finding_id": "f-1",
                            "disposition": "escalated",
                            "method": "orchestrator",
                            "result": "holds",
                            "evidence": {"locator": "x.py:1", "excerpt": "x"},
                        }
                    ]
                },
                fh,
            )
        r = _run(
            HETERO,
            [
                "--diff",
                "HEAD",
                "--blueprint",
                "t#b",
                "--task-id",
                "ac5-nonembedded",
                "--dry-run",
                "--code-review",
                "--verification",
                "@" + verification,
                "--project-dir",
                td,
            ],
            td,
            _env(td),
        )
        assert r.returncode != 0 or "refused" in (r.stderr + r.stdout).lower(), r.stdout
    print("  non-embedded unresolved finding -> mark-converged blocked: PASS")


def check_pending_code_review_apply_and_schema():
    """A live review can persist pending IDs, then apply verification by CLI."""
    with tempfile.TemporaryDirectory() as td:
        artifact = os.path.join(td, "revised.diff")
        original = os.path.join(td, "original.diff")
        with open(original, "w", encoding="utf-8") as fh:
            fh.write("original\n")
        with open(artifact, "w", encoding="utf-8") as fh:
            fh.write("revised\n")
        pending = os.path.join(td, ".claude/parallel-dev/review-pending.json")
        os.makedirs(os.path.dirname(pending), exist_ok=True)
        findings = [
            {
                "finding_id": "f-1",
                "severity": "warning",
                "rule": "review",
                "file": "x.py",
                "line": 1,
                "detail": "review me",
                "suggestion": "fix",
            }
        ]
        with open(pending, "w", encoding="utf-8") as fh:
            json.dump(
                {
                    "task_id": "pending-task",
                    "findings": findings,
                    "status": "pending-verification",
                    "original_artifact_sha256": h._artifact_digest(original),
                },
                fh,
            )
        verification = os.path.join(td, "verification.json")
        with open(verification, "w", encoding="utf-8") as fh:
            json.dump(
                {
                    "findings": [
                        {
                            "finding_id": "f-1",
                            "disposition": "escalated",
                            "method": "orchestrator",
                            "result": "holds",
                            "evidence": {"locator": "x.py:1", "excerpt": "x"},
                        }
                    ]
                },
                fh,
            )
        # Seed a loop state + one outer review so mark-converged reaches the
        # unresolved-findings guard (not the no-outer guard).
        assert (
            _run(
                LOOP_STATE, ["init", "--task-id", "pending-task"], td, _env(td)
            ).returncode
            == 0
        )
        assert (
            _run(
                LOOP_STATE, ["record-outer", "--verdict", "pass"], td, _env(td)
            ).returncode
            == 0
        )
        r = _run(
            HETERO,
            [
                "--diff",
                artifact,
                "--blueprint",
                "t#b",
                "--task-id",
                "pending-task",
                "--apply-verification",
                "@" + verification,
                "--project-dir",
                td,
            ],
            td,
            _env(td),
        )
        assert r.returncode == 3, (r.returncode, r.stderr, r.stdout)
        state = json.load(
            open(
                os.path.join(td, ".claude/parallel-dev/loop-state.json"),
                encoding="utf-8",
            )
        )
        assert state["review"]["findings"][0]["disposition"] == "escalated"
        assert state["review"]["findings"][0]["evidence"]["excerpt"] == "x"
    print(
        "  pending review -> apply-verification persists provenance and blocks convergence: PASS"
    )


def check_cli_confirmation_binds_revised_artifact_and_rejects_original():
    with tempfile.TemporaryDirectory() as td:
        original = os.path.join(td, "original.diff")
        revised = os.path.join(td, "revised.diff")
        with open(original, "w", encoding="utf-8") as fh:
            fh.write("old content\n")
        with open(revised, "w", encoding="utf-8") as fh:
            fh.write("new content\n")
        digest = h._artifact_digest(revised)
        verification = os.path.join(td, "verification.json")
        confirmation = os.path.join(td, "confirmation.json")
        with open(verification, "w", encoding="utf-8") as fh:
            json.dump(
                {
                    "findings": [
                        {
                            "finding_id": "f-1",
                            "disposition": "fixed",
                            "method": "orchestrator",
                            "result": "holds",
                            "evidence": {"locator": "x.py:1", "excerpt": "old"},
                        }
                    ]
                },
                fh,
            )
        with open(confirmation, "w", encoding="utf-8") as fh:
            json.dump(
                {
                    "findings": [
                        {
                            "finding_id": "f-1",
                            "method": "second-reader",
                            "result": "holds",
                            "artifact_sha256": digest,
                            "evidence": {"locator": "x.py:1", "excerpt": "new"},
                        }
                    ]
                },
                fh,
            )
        # Pending review path + CLI apply, but the original digest must reject
        # a confirmation bound to the original revision before acceptance.
        pending = os.path.join(td, ".claude/parallel-dev/review-pending.json")
        os.makedirs(os.path.dirname(pending), exist_ok=True)
        with open(pending, "w", encoding="utf-8") as fh:
            json.dump(
                {
                    "task_id": "confirm-task",
                    "findings": [
                        {
                            "finding_id": "f-1",
                            "severity": "blocker",
                            "rule": "review",
                            "file": "x.py",
                            "line": 1,
                            "detail": "bad",
                            "suggestion": "fix",
                        }
                    ],
                    "original_artifact_sha256": h._artifact_digest(original),
                    "status": "pending-verification",
                },
                fh,
            )
        same_digest_confirmation = dict(json.load(open(confirmation)))
        same_digest_confirmation["findings"][0]["artifact_sha256"] = h._artifact_digest(
            original
        )
        with open(confirmation, "w", encoding="utf-8") as fh:
            json.dump(same_digest_confirmation, fh)
        r = _run(
            HETERO,
            [
                "--task-id",
                "confirm-task",
                "--apply-verification",
                "@" + verification,
                "--confirmation",
                "@" + confirmation,
                "--revised-artifact",
                revised,
                "--project-dir",
                td,
            ],
            td,
            _env(td),
        )
        assert r.returncode != 0 and (
            "original revision" in (r.stderr + r.stdout).lower()
            or "artifact digest" in (r.stderr + r.stdout).lower()
        )
        # Correct revised digest succeeds.
        with open(confirmation, "w", encoding="utf-8") as fh:
            json.dump(
                {
                    "findings": [
                        {
                            "finding_id": "f-1",
                            "method": "second-reader",
                            "result": "holds",
                            "artifact_sha256": digest,
                            "evidence": {"locator": "x.py:1", "excerpt": "new"},
                        }
                    ]
                },
                fh,
            )
        os.remove(pending)
        with open(pending, "w", encoding="utf-8") as fh:
            json.dump(
                {
                    "task_id": "confirm-task",
                    "findings": [
                        {
                            "finding_id": "f-1",
                            "severity": "blocker",
                            "rule": "review",
                            "file": "x.py",
                            "line": 1,
                            "detail": "bad",
                            "suggestion": "fix",
                        }
                    ],
                    "original_artifact_sha256": h._artifact_digest(original),
                    "status": "pending-verification",
                },
                fh,
            )
        r2 = _run(
            HETERO,
            [
                "--task-id",
                "confirm-task",
                "--apply-verification",
                "@" + verification,
                "--confirmation",
                "@" + confirmation,
                "--revised-artifact",
                revised,
                "--project-dir",
                td,
            ],
            td,
            _env(td),
        )
        # Without an outer review, mark-converged refuses for the independent
        # DoD reason; confirmation itself is accepted and persisted.
        assert r2.returncode in (0, 3), r2.stderr or r2.stdout
        out = json.loads(r2.stdout)
        assert out["review"]["findings"][0]["confirmation"]["artifact_sha256"] == digest
    print("  CLI confirmation binds revised artifact and rejects original: PASS")


def check_duplicate_verification_and_null_confirmation_guarded():
    finding = {"finding_id": "f-1", "severity": "blocker"}
    verification = {
        "findings": [
            {
                "finding_id": "f-1",
                "disposition": "fixed",
                "method": "orchestrator",
                "result": "refuted",
                "evidence": {"locator": "x", "excerpt": "a"},
            },
            {
                "finding_id": "f-1",
                "disposition": "fixed",
                "method": "orchestrator",
                "result": "holds",
                "evidence": {"locator": "x", "excerpt": "a"},
            },
        ]
    }
    try:
        h._validate_review([finding], verification)
    except SystemExit as exc:
        assert "duplicate" in str(exc)
    else:
        raise AssertionError("duplicate verification accepted")
    with tempfile.TemporaryDirectory() as td:
        env = _env(td)
        assert (
            _run(LOOP_STATE, ["init", "--task-id", "null-conf"], td, env).returncode
            == 0
        )
        state_path = os.path.join(td, ".claude/parallel-dev/loop-state.json")
        state = json.load(open(state_path, encoding="utf-8"))
        state["review"] = {
            "opted_in": True,
            "findings": [
                {
                    "finding_id": "f-1",
                    "disposition": "fixed",
                    "method": "orchestrator",
                    "result": "holds",
                    "evidence": {"locator": "x", "excerpt": "ok"},
                    "confirmation": None,
                }
            ],
        }
        json.dump(state, open(state_path, "w", encoding="utf-8"))
        r = _run(LOOP_STATE, ["run-record"], td, env)
        assert r.returncode != 0 and "confirmation" in r.stderr
    print("  duplicate verification and null confirmation rejected: PASS")


def check_drive_lifecycle_refuses_non_object_loop_state():
    with tempfile.TemporaryDirectory() as td:
        env = _env(td)
        state_dir = os.path.join(td, ".claude", "parallel-dev")
        os.makedirs(state_dir, exist_ok=True)
        with open(
            os.path.join(state_dir, "loop-state.json"), "w", encoding="utf-8"
        ) as fh:
            fh.write("[]")
        verification = os.path.join(td, "v.json")
        with open(verification, "w", encoding="utf-8") as fh:
            json.dump({"findings": []}, fh)
        r = _run(
            HETERO,
            [
                "--diff",
                "HEAD",
                "--blueprint",
                "t#b",
                "--task-id",
                "bad-state",
                "--dry-run",
                "--code-review",
                "--verification",
                "@" + verification,
                "--project-dir",
                td,
            ],
            td,
            env,
        )
        assert r.returncode != 0 and "Traceback" not in r.stderr
        assert "loop state must be an object" in r.stderr
    print("  drive_lifecycle refuses non-object loop state: PASS")


def check_whitespace_excerpt_with_valid_command_accepted():
    review = {
        "opted_in": True,
        "findings": [
            {
                "finding_id": "f-1",
                "disposition": "fixed",
                "method": "orchestrator",
                "result": "holds",
                "evidence": {
                    "locator": "x.py:1",
                    "excerpt": "   ",
                    "command": "pytest -q",
                },
            }
        ],
    }
    h._validate_review_record = (
        None  # not used; loop_state validator checked in subprocess path
    )
    import importlib.util

    spec = importlib.util.spec_from_file_location("ls_mod", LOOP_STATE)
    ls_mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(ls_mod)
    ls_mod._validate_review_record(review)
    print("  whitespace excerpt with valid command accepted: PASS")


def check_loop_state_confirmation_and_evidence_guards():
    with tempfile.TemporaryDirectory() as td:
        env = _env(td)
        assert (
            _run(LOOP_STATE, ["init", "--task-id", "strict-conf"], td, env).returncode
            == 0
        )
        assert (
            _run(LOOP_STATE, ["record-outer", "--verdict", "pass"], td, env).returncode
            == 0
        )
        state_path = os.path.join(td, ".claude/parallel-dev/loop-state.json")
        state = json.load(open(state_path, encoding="utf-8"))
        state["review"] = {
            "opted_in": True,
            "findings": [
                {
                    "finding_id": "f-1",
                    "disposition": "fixed",
                    "severity": "blocker",
                    "method": "orchestrator",
                    "result": "holds",
                    "evidence": {"locator": "x", "excerpt": "old"},
                    "confirmation": {
                        "method": "second-reader",
                        "result": "holds",
                        "artifact_sha256": "a" * 64,
                        "original_artifact_sha256": "a" * 64,
                        "evidence": {"locator": "x", "excerpt": "new"},
                    },
                }
            ],
        }
        json.dump(state, open(state_path, "w", encoding="utf-8"))
        r = _run(LOOP_STATE, ["mark-converged"], td, env)
        assert r.returncode != 0 and "original revision" in r.stdout
    print("  loop_state requires distinct digests and full evidence: PASS")


def check_run_record_rejects_converged_with_escalated_review():
    with tempfile.TemporaryDirectory() as td:
        env = _env(td)
        assert (
            _run(LOOP_STATE, ["init", "--task-id", "esc-conf"], td, env).returncode == 0
        )
        assert (
            _run(LOOP_STATE, ["record-outer", "--verdict", "pass"], td, env).returncode
            == 0
        )
        state_path = os.path.join(td, ".claude/parallel-dev/loop-state.json")
        state = json.load(open(state_path, encoding="utf-8"))
        state["status"] = "converged"
        state["review"] = {
            "opted_in": True,
            "findings": [
                {
                    "finding_id": "f-1",
                    "disposition": "escalated",
                    "method": "orchestrator",
                    "result": "holds",
                    "evidence": {"locator": "x", "excerpt": "y"},
                }
            ],
        }
        json.dump(state, open(state_path, "w", encoding="utf-8"))
        r = _run(LOOP_STATE, ["run-record"], td, env)
        assert r.returncode != 0 and "unresolved or escalated" in r.stderr
    print("  run-record refuses converged with escalated review: PASS")


def check_mark_converged_rejects_malformed_review_before_mutation():
    with tempfile.TemporaryDirectory() as td:
        env = _env(td)
        assert (
            _run(LOOP_STATE, ["init", "--task-id", "bad-state"], td, env).returncode
            == 0
        )
        assert (
            _run(LOOP_STATE, ["record-outer", "--verdict", "pass"], td, env).returncode
            == 0
        )
        state_path = os.path.join(td, ".claude/parallel-dev/loop-state.json")
        state = json.load(open(state_path, encoding="utf-8"))
        state["review"] = {
            "opted_in": True,
            "findings": [{"finding_id": "f-1", "disposition": "fixed"}],
        }
        json.dump(state, open(state_path, "w", encoding="utf-8"))
        r = _run(LOOP_STATE, ["mark-converged"], td, env)
        assert r.returncode != 0 and "malformed review provenance" in r.stdout
        state_after = json.load(open(state_path, encoding="utf-8"))
        assert state_after["status"] != "converged"
    print("  malformed review provenance blocks mark-converged before mutation: PASS")


def check_pending_validation_rejects_missing_severity_and_mismatched_task():
    with tempfile.TemporaryDirectory() as td:
        env = _env(td)
        pending = os.path.join(td, ".claude/parallel-dev/review-pending.json")
        os.makedirs(os.path.dirname(pending), exist_ok=True)
        verification = os.path.join(td, "verification.json")
        json.dump(
            {
                "findings": [
                    {
                        "finding_id": "f-1",
                        "disposition": "fixed",
                        "method": "orchestrator",
                        "result": "holds",
                        "evidence": {"locator": "x", "excerpt": "ok"},
                    }
                ]
            },
            open(verification, "w"),
        )
        json.dump(
            {
                "task_id": "task-a",
                "findings": [{"finding_id": "f-1"}],
                "status": "pending-verification",
                "original_artifact_sha256": "0" * 64,
            },
            open(pending, "w"),
        )
        r = _run(
            HETERO,
            ["--apply-verification", "@" + verification, "--project-dir", td],
            td,
            env,
        )
        assert r.returncode != 0 and "severity" in r.stderr
        # task mismatch is refused too
        assert (
            _run(LOOP_STATE, ["init", "--task-id", "task-b"], td, env).returncode == 0
        )
        json.dump(
            {
                "task_id": "task-a",
                "findings": [
                    {
                        "finding_id": "f-1",
                        "severity": "warning",
                        "rule": "r",
                        "file": "x",
                        "line": 1,
                        "detail": "d",
                        "suggestion": "s",
                    }
                ],
                "status": "pending-verification",
                "original_artifact_sha256": "0" * 64,
            },
            open(pending, "w"),
        )
        r2 = _run(
            HETERO,
            ["--apply-verification", "@" + verification, "--project-dir", td],
            td,
            env,
        )
        assert r2.returncode != 0 and "task_id" in r2.stderr
    print("  pending severity and task-id guards: PASS")


def check_confirmation_extra_id_and_whitespace_rejected():
    finding = {"finding_id": "f-1", "severity": "blocker"}
    verification = {
        "findings": [
            {
                "finding_id": "f-1",
                "disposition": "fixed",
                "method": "orchestrator",
                "result": "holds",
                "evidence": {"locator": "x", "excerpt": "old"},
            }
        ]
    }
    base = {
        "method": "second-reader",
        "result": "holds",
        "artifact_sha256": "a" * 64,
        "evidence": {"locator": "x", "excerpt": "new"},
    }
    extra = {
        "findings": [{"finding_id": "f-1", **base}, {"finding_id": "ghost", **base}]
    }
    try:
        h._validate_review(
            [finding],
            verification,
            confirmation=extra,
            revised_digest="a" * 64,
            original_digest="b" * 64,
        )
    except SystemExit as exc:
        assert "unknown finding" in str(exc)
    else:
        raise AssertionError("extra confirmation id accepted")
    ws = {
        "findings": [
            {
                "finding_id": "f-1",
                **base,
                "evidence": {"locator": "x", "excerpt": "   "},
            }
        ]
    }
    try:
        h._validate_review(
            [finding],
            verification,
            confirmation=ws,
            revised_digest="a" * 64,
            original_digest="b" * 64,
        )
    except SystemExit as exc:
        assert "evidence" in str(exc)
    else:
        raise AssertionError("whitespace confirmation accepted")
    print("  confirmation extra IDs and whitespace evidence rejected: PASS")


def check_loop_state_rejects_malformed_review_record():
    with tempfile.TemporaryDirectory() as td:
        env = _env(td)
        assert (
            _run(LOOP_STATE, ["init", "--task-id", "bad-review"], td, env).returncode
            == 0
        )
        state_path = os.path.join(td, ".claude/parallel-dev/loop-state.json")
        state = json.load(open(state_path, encoding="utf-8"))
        state["review"] = {
            "opted_in": True,
            "findings": [
                {
                    "finding_id": "f-1",
                    "disposition": "fixed",
                    "method": "orchestrator",
                    "result": "holds",
                    "evidence": {"locator": "x", "excerpt": "ok"},
                    "confirmation": {
                        "method": "second-reader",
                        "result": "holds",
                        "artifact_sha256": "a",
                        "evidence": {"bad": "x"},
                    },
                }
            ],
        }
        json.dump(state, open(state_path, "w", encoding="utf-8"))
        r = _run(LOOP_STATE, ["run-record"], td, env)
        assert r.returncode != 0 and "confirmation" in r.stderr


def check_pending_unresolved_record_matches_schema():
    state = {
        "task_id": "pending-schema",
        "started_at": "2026-12-22T00:00:00+00:00",
        "ended_at": "2026-12-22T00:00:01+00:00",
        "outcome": "non-terminal",
        "final_status": "inner_running",
        "converged": False,
        "dod_satisfied": False,
        "steps": {"inner": 0, "outer": 0, "total": 0},
        "budget": {
            "token_used": 0,
            "token_cap": 1,
            "time_used": 0,
            "time_cap": 1,
            "cost_used": 0.0,
            "cost_cap": 1.0,
        },
        "breakers_fired": [],
        "top_fingerprints": [],
        "outer_verdicts": [],
        "rollbacks": [],
        "l4_assessment": {
            "is_l4_probe": False,
            "provisional_verdict": "not-a-probe",
            "terminal_cause": "non-terminal",
            "horizon_met": False,
            "outcome_met": False,
            "error_compounding_defended": True,
            "goal_drift_defended": False,
            "context_rot_defended": False,
            "steps_total": 0,
            "target_horizon_steps": 60,
            "breakers_fired_count": 0,
            "rollbacks_count": 0,
            "outer_reviews": 0,
            "caveats_addressed": [],
            "human_confirm_required": True,
        },
        "review": {
            "opted_in": True,
            "findings": [{"finding_id": "f-1", "disposition": "unresolved"}],
        },
    }
    from run_record_schema import validate as validate_record

    assert not validate_record(state), validate_record(state)
    print("  pending unresolved review record validates against schema: PASS")


def check_confirmation_requires_original_digest_and_string_evidence():
    finding = {"finding_id": "f-1", "severity": "blocker"}
    verification = {
        "findings": [
            {
                "finding_id": "f-1",
                "disposition": "fixed",
                "method": "orchestrator",
                "result": "holds",
                "evidence": {"locator": "x", "excerpt": "old"},
            }
        ]
    }
    confirmation = {
        "findings": [
            {
                "finding_id": "f-1",
                "method": "second-reader",
                "result": "holds",
                "artifact_sha256": "revised-digest",
                "evidence": {"locator": "x", "excerpt": "new"},
            }
        ]
    }
    try:
        h._validate_review(
            [finding],
            verification,
            confirmation=confirmation,
            revised_digest="revised-digest",
        )
    except SystemExit as exc:
        assert "original artifact digest" in str(exc)
    else:
        raise AssertionError("confirmation accepted without original digest")
    bad = {
        "findings": [
            {
                "finding_id": "f-1",
                "disposition": "fixed",
                "method": "orchestrator",
                "result": "holds",
                "evidence": {"locator": 123, "excerpt": 456},
            }
        ]
    }
    try:
        h._validate_review([finding], bad)
    except SystemExit:
        pass
    else:
        raise AssertionError("non-string evidence accepted")
    print("  confirmation needs original digest and string evidence: PASS")


def check_review_record_schema_validation():
    with tempfile.TemporaryDirectory() as td:
        verification = os.path.join(td, "verification.json")
        with open(verification, "w", encoding="utf-8") as fh:
            json.dump(
                {
                    "findings": [
                        {
                            "finding_id": "f-1",
                            "disposition": "rejected",
                            "method": "second-reader",
                            "result": "refuted",
                            "evidence": {"locator": "x.py:1", "excerpt": "x"},
                        }
                    ]
                },
                fh,
            )
        r = _run(
            HETERO,
            [
                "--diff",
                "HEAD",
                "--blueprint",
                "t#b",
                "--task-id",
                "schema-review",
                "--dry-run",
                "--code-review",
                "--verification",
                "@" + verification,
                "--project-dir",
                td,
            ],
            td,
            _env(td),
        )
        assert r.returncode == 0, r.stderr or r.stdout
        rec = json.load(open(_runs(td, "schema-review")[-1], encoding="utf-8"))
        if HAVE_JSONSCHEMA:
            jsonschema.validate(rec, json.load(open(RUN_RECORD_SCHEMA)))
        else:
            from run_record_schema import validate as validate_record

            assert not validate_record(rec)
    print("  code-review provenance validates against run-record schema: PASS")


def check_finding_id_is_stable():
    a = h._finding_id({"rule": "r", "file": "f", "line": 1, "detail": "d"}, 0)
    b = h._finding_id({"rule": "r", "file": "f", "line": 1, "detail": "d"}, 0)
    assert a == b and a.startswith("f-1-")
    print("  finding identity is deterministic across calls: PASS")


def check_adversarial_prompt_assert():
    """Case 13 (PD ADR #92; spec L6 arm (a)): adversarial_prompt returns a
    whole-surface-asserted prompt — rules in full, declared ambient channel,
    repo-state routing paragraph, hunt-targets framing IFF prior findings, round
    token — and a needle-stripped prompt is REFUSED (mutation probes)."""
    p = h.adversarial_prompt("/tmp/d.diff", "/tmp/b.md", None, 1)
    base_needles = [
        "rule 3 — never silent",
        "rule 4 — heuristics are advisory",
        "declared ambient channel",
        "Repo-state routing (csr ADR #21)",
    ]
    for needle in base_needles:
        assert needle in p, f"missing needle {needle!r}"
    assert "rule 3/4" not in p, "bare rule 3/4 citation survived in the prompt tail"
    assert "Round 1." in p, "round token missing"
    p_prior = h.adversarial_prompt("/tmp/d.diff", "/tmp/b.md", [{"a": 1}], 2)
    assert "already found:" in p_prior and "already found:" not in p
    for needle in base_needles:
        stripped = p.replace(needle, "STRIPPED")
        try:
            h._assert_adversarial_prompt(stripped, None)
            raise AssertionError(f"assert accepted a prompt with {needle!r} stripped")
        except ValueError:
            pass
    try:
        h._assert_adversarial_prompt(p_prior, None)
        raise AssertionError("assert accepted prior framing with prior_findings=None")
    except ValueError:
        pass
    try:
        h._assert_adversarial_prompt(p_prior, [{"a": 1}])
    except ValueError as exc:
        raise AssertionError(f"valid prior prompt rejected: {exc}") from exc
    print("  adversarial_prompt whole-surface assert + mutation probes: PASS")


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
        check_claude_argv_tool_surface_restriction,
        check_live_code_review_rejects_circular_verification,
        check_finding_identity_and_code_review_verification,
        check_embedded_preserves_review_and_blocks_unresolved_convergence,
        check_verification_contract_requires_independence_and_evidence,
        check_fixed_blocker_requires_revised_confirmation,
        check_nonembedded_unresolved_finding_blocks_convergence,
        check_pending_code_review_apply_and_schema,
        check_review_record_schema_validation,
        check_pending_unresolved_record_matches_schema,
        check_loop_state_rejects_malformed_review_record,
        check_mark_converged_rejects_malformed_review_before_mutation,
        check_loop_state_confirmation_and_evidence_guards,
        check_whitespace_excerpt_with_valid_command_accepted,
        check_drive_lifecycle_refuses_non_object_loop_state,
        check_run_record_rejects_converged_with_escalated_review,
        check_pending_validation_rejects_missing_severity_and_mismatched_task,
        check_confirmation_extra_id_and_whitespace_rejected,
        check_duplicate_verification_and_null_confirmation_guarded,
        check_repeated_apply_and_git_ref_digest_and_malformed_pending,
        check_confirmation_requires_original_digest_and_string_evidence,
        check_finding_id_is_stable,
        check_cli_confirmation_binds_revised_artifact_and_rejects_original,
        check_adversarial_prompt_assert,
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
    print("\nwiring: all review provenance contracts pass.")
    sys.exit(0)


if __name__ == "__main__":
    main()
