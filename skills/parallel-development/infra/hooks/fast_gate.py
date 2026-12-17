#!/usr/bin/env python3
"""fast_gate.py — PostToolUse hook: the cheap "快速门".

Runs after every Edit/Write. Performs only single-file, ms~sec checks (lint / format). The heavier type-check / full-suite / architecture-contract checks belong to the arch-contract gate at the inner convergence point, NOT here.

SCOPE (ADR #59): files OUTSIDE the project root (CLAUDE_PROJECT_DIR-or-cwd) are NOT gated — silent pass, no fingerprint, no breaker. Out-of-repo scratch (e.g. /tmp diagnostics written while driving another harness) never enters the diff the outer ring reviews, so linting it is out-of-contract over-reach with a real cost: scratch-file findings fed the thrashing breaker and escalated spurious inner->outer handoffs (the observed 2026-07-07 dogfood). NOT enforced beyond the root check: symlinks crossing the root boundary resolve to their target's side.

ANCHORING (ADR #76): a gate verdict must be anchored in the project's expressed standard, never in the invoking machine's accident. Python lint: a file whose ancestors express no ruff LINT intent (no lint-bearing ruff.toml/.ruff.toml, no lint-bearing [tool.ruff.lint] table; a bare or format-only pyproject is transparent, matching and deliberately extending ruff's own climb) is checked against the skill's documented minimum select (E4/E7/E9/F — the set lint_self.py holds this skill to), NOT the PATH binary's default rule set — upstream changed those defaults wholesale in ruff 0.16.0 and the drift manufactured 114 phantom findings in one armed consumer project that was config-less AND lint-intent-less. Project lint config present -> the hook mirrors the project's own rule set, stricter or looser. Format keeps its block everywhere (canonical style, self-healing remediation) with its cross-version style drift documented as residual.

On failure: records the error fingerprint via loop_state.py (Thrashing feed), queries the breaker state, and emits a structured `decision:block` so Claude self-corrects on the next turn and the orchestrator treats the result as "inner red — short-circuit, do not enter the outer ring."

EXEMPTION (ruling 1 of docs/fast-gate-open-items-decision.md, ADOPTED 2026-12-04): a `ruff check` failure whose ENTIRE finding set is unused-binding arrival transients (F401/F811/F841/F842 — the F family's full unused-binding quartet per the fetched 43-code enumeration) still BLOCKS but skips the breaker feed: the fingerprint of a finding that self-heals when the multi-edit sequence completes must not accumulate toward spurious escalation (the incident's harm channel was exactly such accumulation). A mixed finding set (any non-exempt code present) keeps feeding — a partial exemption must never lose a genuine finding's fingerprint. Residual feed loss for genuinely-dead bindings of the exempt codes is accepted and disclosed in the ruling; F821/E402/E731 stay outside the set.

Tool missing or not configured → silent pass (exit 0). Never hard-errors.
"""

import os
import re
import subprocess
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import detect_toolchain as dt  # noqa: E402

TIMEOUT = 20


def run_quiet(argv, timeout=TIMEOUT):
    """Run a command, capturing output. Returns (rc, combined_output_str)."""
    try:
        proc = subprocess.run(argv, capture_output=True, text=True, timeout=timeout)
    except FileNotFoundError:
        return None, ""  # tool not installed
    except subprocess.TimeoutExpired:
        return 124, f"timeout after {timeout}s"
    out = (proc.stdout or "") + (proc.stderr or "")
    return proc.returncode, out.strip()


def first_meaningful_line(output):
    for line in output.splitlines():
        s = line.strip()
        if s:
            return s
    return "unknown error"


RUFF_MINIMUM_SELECT = "E4,E7,E9,F"

# Breaker-feed exemption (ruling 1 of docs/fast-gate-open-items-decision.md,
# ADOPTED 2026-12-04; ADR #76 provisional): the F family's UNUSED-BINDING
# rules are exactly these four (43-code F-family enumeration, fetched
# 2026-12-03, vendored at docs/fast-gate-open-items.evidence/
# R5-F-family-sweep.json). Each flags a symbol that is merely not-yet-used or
# not-yet-removed in a mid-sequence state and self-heals when the multi-edit
# sequence completes — the finding still BLOCKS its edit (the model
# self-corrects immediately; teeth intact), but its fingerprint no longer
# feeds the thrashing breaker. Accepted cost, disclosed in the ruling: the
# rule-code predicate cannot observe sequence completion, so a GENUINELY dead
# binding of these codes also stops accumulating breaker signal — the block
# still fires on every edit, and the outer ring + the project's own lint
# observe survivors at convergence. Reverse-order F821 order-transients and
# E402/E731 placement transients stay OUTSIDE the set (they keep feeding; if
# they materialize, revisit).
BREAKER_FEED_EXEMPT_RULES = {"F401", "F811", "F841", "F842"}


def _finding_codes(output):
    """All diagnostic tokens in a concise-format output, deduplicated.

    ruff's concise lines look like `path:line:col: F401 [*] message`; the
    regex anchors on the `line:col:` prefix so codes mentioned inside
    messages or paths cannot match. Non-coded diagnostic tokens are captured
    too — ruff emits `path:line:col: invalid-syntax: ...` for parse errors —
    so an exempt-code + syntax-error co-emission is a MIXED set that keeps
    feeding (a bare [A-Z]+\\d+ class would go blind to the syntax defect and
    exempt it wholesale). A timeout stub or empty output yields no tokens
    (the caller then treats the failure as NOT exempt — a guess must never
    silently skip the breaker, workspace rule 4)."""
    return sorted(set(re.findall(r"^.+?:\d+:\d+:\s+([A-Za-z][\w-]*)", output, re.M)))


FORMAT_TOOLS = ("ruff format", "google-java-format", "gofmt", "rustfmt")


def _formatter_parse_error(output):
    """True iff a formatter's output indicates a parse-level failure (ADR #85).

    google-java-format emits `<file>:<line>: error: ...` (e.g. an illegal
    fullwidth character in code position); ruff format emits `invalid-syntax`.
    Either marker means the formatter could not PROCESS the file — the failure
    is a source defect, not formatting drift. Disclosed coarseness (rule 4):
    the markers are textual; a false positive wrongly exempts real drift from
    the breaker feed, but drift output is a bare file list / diff and never
    carries either marker, so the false-positive surface is empty in practice
    and a miss keeps feeding (conservative direction)."""
    return bool(re.search(r"\berror:|invalid-syntax", output))


def _breaker_feed_exempt(tool_name, output):
    """True iff this gate-fail's WHOLE finding set is exempt-class.

    Deliberately all-or-nothing (the ruling's extraction contract): a mixed
    edit (one exempt F401 + one genuine F821, say) keeps feeding — the
    genuine finding's fingerprint must not be lost to a partial exemption.

    ADR #85 (2026-12-17): format-class failures (FORMAT_TOOLS) are feed-exempt
    wholesale — the remediation is deterministic (run the pinned formatter; the
    STRATIFY wall restates it on every red edit) and the observed legacy-tree
    case (2026-12-17, impexp-new: 8 files' format drift escalated 4x into
    spurious inner->outer handoffs) shows the breaker counts per-file edit
    churn, not non-convergence. This supersedes the 2026-12-04 quartet ruling's
    scope note ("format and other tools are untouched") — the quartet itself is
    unchanged. A parse-level formatter failure keeps feeding: it is a real
    source defect, not drift."""
    if tool_name in FORMAT_TOOLS:
        return not _formatter_parse_error(output)
    if tool_name != "ruff check":
        return False
    codes = _finding_codes(output)
    return bool(codes) and all(c in BREAKER_FEED_EXEMPT_RULES for c in codes)


def _has_lint_table(path, ruff_toml):
    """True iff a ruff config file carries a LINT-bearing table (csr round-1
    F1): ruff.toml/.ruff.toml -> a [lint...] table; pyproject.toml ->
    [tool.ruff.lint...] or a [tool.ruff] section with dotted
    lint.select/ignore keys. A format-only config ([tool.ruff] line-length /
    [tool.ruff.format] with no lint table) expresses NO lint intent and does
    NOT anchor — ruff would stop there and rule lint by the binary's default
    set, which is the phantom class itself (ADR #76). Known coarseness,
    disclosed: an EMPTY lint-table header, or a '[tool.ruff.lint' literal
    inside a comment/string, anchors anyway (stdlib substring/regex
    classing — no TOML-parser dependency in the hook)."""
    try:
        with open(path, encoding="utf-8") as fh:
            text = fh.read()
    except OSError:
        return False  # unreadable config: no expressed intent (keep climbing)
    if ruff_toml:
        return "[lint" in text
    if "[tool.ruff.lint" in text:
        return True
    return "[tool.ruff]" in text and bool(
        re.search(r"^\s*lint\.(?:select|ignore)\s*=", text, re.M)
    )


def ruff_config_anchors(file_path):
    """True iff the file's ancestor chain expresses ruff LINT intent — a
    ruff.toml/.ruff.toml with a [lint...] table, or a pyproject.toml with a
    lint-bearing [tool.ruff.lint] table (_has_lint_table). A bare
    pyproject.toml is TRANSPARENT (mirrors ruff's own discovery: it keeps
    climbing past it — verified 2026-12-03, ADR #76), so a project that
    installed ruff as a dev dep but never configured it does NOT anchor:
    its ruff verdicts would be whatever the invoking binary's default rule
    set is, and those defaults changed wholesale in ruff 0.16.0 (413 rules
    up from 59 — ruff's own BREAKING_CHANGES.md, 0.16.0 entry). Deliberate
    divergences from ruff
    semantics, documented in ADR #76: (1) a format-only config does not
    anchor (ruff would stop there and default its lint set); (2) ruff ALSO
    falls back to the CWD's config for anchorless files (verified — the
    same file scores differently from different cwds); this gate ignores
    the cwd so a stray config from outside the project can never become
    the project's standard — check_python's explicit select replaces it."""
    d = os.path.dirname(os.path.abspath(file_path))
    while True:
        for name in ("ruff.toml", ".ruff.toml"):
            cand = os.path.join(d, name)
            if os.path.isfile(cand) and _has_lint_table(cand, ruff_toml=True):
                return True
        pyproject = os.path.join(d, "pyproject.toml")
        if os.path.isfile(pyproject) and _has_lint_table(pyproject, ruff_toml=False):
            return True
        parent = os.path.dirname(d)
        if parent == d:
            return False
        d = parent


def check_python(file_path):
    tool = dt.resolve_tool("ruff")
    if not tool:
        return True, None
    argv = ["check", "--no-cache", "--output-format=concise"]
    if not ruff_config_anchors(file_path):
        # ADR #76: no project-expressed lint intent. Enforce the skill's own
        # documented minimum (the E4/E7/E9/F real-bug-catchers this skill
        # self-lints with, extending.md/lint_self.py) — never the PATH
        # binary's default rule set. The 2026-12-03 incident: a config-less
        # armed consumer project, hook PATH ruff 0.17.6 (post-0.16 defaults,
        # 413 rules) vs the project's uv-pinned 0.15.20 (59 rules) produced
        # 114 findings the project's own toolchain never reported (65x BLE001,
        # 13x I001, 11x S110) — phantom blocks, one spent outer-ring round,
        # distorted breaker fingerprints. With the explicit select both
        # versions agree exactly (verified: 2 == 2 on the incident tree).
        argv += ["--select", RUFF_MINIMUM_SELECT]
    argv.append(file_path)
    rc, out = run_quiet(tool + argv)
    if rc not in (0, None):
        return False, ("ruff check", out)
    rc, out = run_quiet(tool + ["format", "--check", file_path])
    if rc not in (0, None):
        return False, ("ruff format", out)
    return True, None


def check_swift(file_path):
    tool = dt.which_any("swift-format")
    if not tool:
        return True, None
    rc, out = run_quiet([tool, "lint", file_path])
    if rc not in (0, None):
        return False, ("swift-format", out)
    return True, None


def _manifest_editions(text):
    """Parse a Cargo.toml (regex, section-aware — stdlib only) into
    (package_edition, workspace_package_edition, inherits_edition).

    Covers both inheritance spellings (`edition.workspace = true` and
    `edition = { workspace = true }`). Comments and section headers are
    respected — `edition` under [package] vs [workspace.package] mean
    different things and must not be conflated."""
    pkg = wsp = None
    inherits = False
    section = ""
    for line in text.splitlines():
        s = line.strip()
        if not s or s.startswith("#"):
            continue
        header = re.match(r"^\[([^\]]+)\]$", s)
        if header:
            section = header.group(1)
            continue
        direct = re.match(r'^edition\s*=\s*"(\d{4})"', s)
        if direct:
            if section == "package":
                pkg = direct.group(1)
            elif section == "workspace.package":
                wsp = direct.group(1)
            continue
        if section == "package" and re.match(
            r"^edition(?:\.workspace\s*=\s*true|\s*=\s*\{\s*workspace\s*=\s*true)", s
        ):
            inherits = True
    return pkg, wsp, inherits


def _rust_edition(file_path):
    """Resolve the rustfmt --edition for file_path from the nearest manifest.

    A hardcoded edition parsed 2024 code (e.g. let-chains) with 2021 grammar
    and false-positived EVERY edit on edition-2024 projects — the tianwang-waf
    handoff (2026-08-22) measured gate-red while `cargo fmt --check` was green,
    tripping the thrashing breaker on phantom violations. A false-positive
    Blocker breaks gate truthfulness exactly like a fake green (rule 3, both
    directions). Walk parent dirs from the file:

      1. nearest Cargo.toml with a direct `[package].edition = "YYYY"` -> that;
      2. `edition.workspace = true` (inherited) -> the first ANCESTOR's
         `[workspace.package].edition = "YYYY"` (an ancestor's own
         [package].edition is NOT the workspace default and is skipped);
      3. a nearest manifest that declares NO edition ends the walk (cargo
         defaults that crate; an ancestor's edition does not apply to it);
      4. no manifest at all / unresolved -> "2021" — the historical hardcoded
         default, preserved so manifest-less paths keep pre-fix behavior
         (rustfmt's own bare default would be 2015).

    Why not `cargo fmt`: it derives the edition itself but formats the WHOLE
    crate — this is a per-file ms~sec PostToolUse check (ADR #54)."""
    d = os.path.dirname(os.path.abspath(file_path))
    inherits = False
    while True:
        manifest = os.path.join(d, "Cargo.toml")
        if os.path.isfile(manifest):
            try:
                with open(manifest, encoding="utf-8") as fh:
                    pkg, wsp, inh = _manifest_editions(fh.read())
            except OSError:
                pkg, wsp, inh = None, None, False
            if not inherits:
                if pkg:
                    return pkg
                if inh:
                    inherits = True  # resolve via an ancestor's [workspace.package]
                elif wsp:
                    return wsp  # a root manifest without its own [package]
                else:
                    return (
                        "2021"  # nearest manifest declares nothing: stop, no poaching
                    )
            elif wsp:
                return wsp  # the inherited edition's source
        parent = os.path.dirname(d)
        if parent == d:
            break
        d = parent
    return "2021"


def check_rust(file_path):
    # Cheap per-file check: rustfmt --check. cargo check / clippy are whole-crate and belong to the architecture-contract gate at the convergence point.
    # The edition is DERIVED from the file's nearest manifest (_rust_edition,
    # ADR #54) — never hardcoded: 2024 code parsed with 2021 grammar is a
    # systematic false positive on edition-2024 projects.
    tool = dt.resolve_tool("rustfmt")
    if not tool:
        return True, None
    rc, out = run_quiet(
        tool + ["--edition", _rust_edition(file_path), "--check", file_path]
    )
    if rc not in (0, None):
        return False, ("rustfmt", out)
    return True, None


def _editorconfig_indent_size(file_path):
    """Return the .editorconfig-expressed indent_size for a .java file, or None.

    ADR #86 (2026-12-17): the Java format gate's style selection (google 2-space
    vs AOSP 4-space — the same tool's two official styles) is DERIVED from the
    project's nearest .editorconfig, the ecosystem-native project-expressed
    standard (the ADR #54 "derive from the nearest manifest" shape; a session
    env var is the ADR #76 Rejected-(a) class — a machine-accidental standard
    bearer, policy in a shell). Walk semantics mirror the real one, minimally:

      1. nearest ancestor .editorconfig with an applicable section (`*`,
         `*.java`, or a `{...}` group naming java) that sets `indent_size` ->
         that value (later applicable sections in one file override earlier);
      2. a climbed file carrying `root = true` STOPS the walk (spec semantics):
         with no applicable indent_size the answer is None (the google default);
      3. no .editorconfig at all -> None.

    Disclosed coarseness (rule 4, stdlib line parsing — no editorconfig lib):
    globs are matched literally beyond the three forms above (a `[*.{java,kt}]`
    group matches, an exotic glob may be skipped), comments are not stripped
    (`#`-prefixed lines skipped only), and a non-4/2 indent_size (tabs, 8) maps
    to None — the google default — since the tool has exactly two styles."""
    d = os.path.dirname(os.path.abspath(file_path))
    while True:
        cand = os.path.join(d, ".editorconfig")
        if os.path.isfile(cand):
            try:
                with open(cand, encoding="utf-8") as fh:
                    lines = fh.readlines()
            except OSError:
                lines = []
            size = None
            root = False
            applies = False
            for raw in lines:
                line = raw.strip()
                if not line or line.startswith("#") or line.startswith(";"):
                    continue
                m = re.match(r"^\[([^\]]+)\]", line)
                if m:
                    glob = m.group(1).strip()
                    applies = glob in ("*", "*.java") or (
                        "{" in glob and "java" in glob
                    )
                    continue
                if "=" not in line:
                    continue
                key, _, val = line.partition("=")
                key = key.strip().lower()
                val = val.strip()
                if applies and key == "indent_size":
                    size = val
                if not applies and key == "root" and val.lower() == "true":
                    root = True
            if size is not None:
                try:
                    return int(size)
                except ValueError:
                    return None  # e.g. "tab" — the tool has exactly two styles
            if root:
                return None  # the walk's declared stop: no poaching past root
        parent = os.path.dirname(d)
        if parent == d:
            return None
        d = parent


def check_java(file_path):
    # Cheap per-file check: google-java-format --dry-run. Checkstyle / jdeps are whole-project and belong to the architecture-contract gate at convergence.
    tool = dt.resolve_tool("google-java-format")
    if not tool:
        jar = os.environ.get("GOOGLE_JAVA_FORMAT_JAR")
        if jar and os.path.exists(jar):
            tool = ["java", "-jar", jar]
    if not tool:
        return True, None
    args = ["--dry-run", "--set-exit-if-changed"]
    if _editorconfig_indent_size(file_path) == 4:
        # ADR #86: indent_size 4 -> the tool's AOSP style; any other expression
        # (2, absent, tabs) -> the google default. The standard lives in the
        # project's committed .editorconfig, never in a session env var.
        args.insert(0, "--aosp")
    rc, out = run_quiet(tool + args + [file_path])
    if rc not in (0, None):
        return False, ("google-java-format", out)
    return True, None


def check_go(file_path):
    # Cheap per-file check: `gofmt -l <file>` lists files needing formatting. Unlike
    # `rustfmt --check` / `google-java-format --dry-run`, `gofmt -l` ALWAYS exits 0 — the
    # failure signal is NON-EMPTY stdout (the file's name is printed when it needs
    # formatting). `go vet` / `golangci-lint` are whole-module and belong to the
    # architecture-contract gate at convergence.
    tool = dt.resolve_tool("gofmt")
    if not tool:
        return True, None
    rc, out = run_quiet(tool + ["-l", file_path])
    # gofmt -l exits 0 even when files need formatting — gate on non-empty stdout.
    if rc not in (0, None) or (out or "").strip():
        return False, ("gofmt", out)
    return True, None


def check_web(file_path):
    # Only run if an eslint config is present in the project and eslint is reachable.
    root = dt.project_root()
    has_cfg = any(
        os.path.exists(os.path.join(root, name))
        for name in (
            "eslint.config.js",
            "eslint.config.mjs",
            "eslint.config.cjs",
            ".eslintrc.js",
            ".eslintrc.json",
            ".eslintrc",
        )
    )
    if not has_cfg:
        return True, None
    tool = dt.resolve_tool("eslint")
    if not tool:
        return True, None
    rc, out = run_quiet(tool + ["--no-error-on-unmatched-pattern", file_path])
    if rc not in (0, None):
        return False, ("eslint", out)
    return True, None


def _in_project_root(file_path):
    """True iff file_path sits under the project root (ADR #59 scope). On any
    path-comparison failure, gate it anyway — conservative (a false lint beats
    a silent skip)."""
    try:
        root = os.path.abspath(dt.project_root())
        target = os.path.abspath(file_path)
        return os.path.commonpath([root, target]) == root
    except ValueError:
        return True


def main():
    payload = dt.read_payload()
    file_path = (payload.get("tool_input") or {}).get("file_path")
    if not file_path:
        sys.exit(0)

    if not _in_project_root(file_path):
        sys.exit(0)  # out-of-repo scratch: not the convergence target (ADR #59)

    platform = dt.classify(file_path)
    if platform is None:
        sys.exit(0)  # not a source file we gate

    if platform == "python":
        ok, detail = check_python(file_path)
    elif platform == "swift":
        ok, detail = check_swift(file_path)
    elif platform == "rust":
        ok, detail = check_rust(file_path)
    elif platform == "java":
        ok, detail = check_java(file_path)
    elif platform == "go":
        ok, detail = check_go(file_path)
    elif platform == "web":
        ok, detail = check_web(file_path)
    else:
        sys.exit(0)  # unknown platform: no fast-gate check (do not fall through to web)

    if ok:
        sys.exit(0)

    tool_name, output = detail
    rel = dt.relpath(file_path)
    msg = first_meaningful_line(output)
    feed_exempt = _breaker_feed_exempt(tool_name, output)

    # Record fingerprint + query breaker (single spawn) — SKIPPED for
    # exempt-class findings (the block below still fires; only the thrashing
    # breaker's input stops absorbing self-healing arrival transients).
    if not feed_exempt:
        ls = dt.loop_state_path()
        fingerprint = f"{rel}:{tool_name}:{msg}"
        action = "ok"
        breaker_reason = ""
        try:
            if not ls:
                raise FileNotFoundError(
                    "loop_state not resolvable (fail-closed, no project-dir fallback)"
                )
            proc = subprocess.run(
                ["python3", ls, "gate-fail", fingerprint],
                capture_output=True,
                text=True,
                timeout=10,
            )
            import json as _json

            data = _json.loads(proc.stdout) if proc.stdout.strip() else {}
            action = data.get("action", "ok")
            breaker_reason = data.get("reason", "")
        except Exception:
            pass  # never let state accounting break the gate
    else:
        action = "ok"
        breaker_reason = ""

    guidance = {
        "escalate": "Breaker=ESCALATE (same root cause repeated): package this context and hand to the outer Reviewer — this is the inner->outer exception channel.",
        "degrade": "Breaker=DEGRADE (iteration cap): split the task / narrow the convergence target to a sub-task and stabilize locally.",
        "suspend": "Breaker=SUSPEND (iteration cap + budget near exhaustion): pause and surface a diagnostic summary for human review; if a blueprint defect, open the revision channel.",
        "hard-terminate": "Breaker=HARD-TERMINATE (budget exhausted): output the best snapshot + failure diagnosis and stop. Do not retry.",
    }.get(
        action,
        "Breaker=OK: fix in the inner ring and re-run; do NOT proceed to the arch-contract gate while red.",
    )

    # Option C (fast-gate-format-advisory-design.md §4): lint and format are both
    # Blockers, but a FORMAT failure's remediation STRATIFIES — the reformat churn
    # is isolated into a standalone style: commit (references/commit-stratification.md,
    # C-pre) instead of being inline-rewritten into the logic diff, so the logic diff
    # stays reviewable in MR/PR. Lint failures keep the fix-in-ring remediation above.
    if tool_name in FORMAT_TOOLS:
        if _formatter_parse_error(output):
            # ADR #85: a parse-level failure is NOT format drift — the formatter
            # itself cannot run, so the stratify remediation is unactionable.
            guidance = (
                "Parse-level failure — the formatter cannot process the file "
                "(illegal character / syntax error, e.g. fullwidth punctuation "
                "in code position). Fix the source first; the format-remediation "
                "advice does not apply while the parse fails. "
            ) + guidance
        else:
            guidance = (
                "Format check failed — STRATIFY if the file is legacy-unformatted (the "
                "reformat churn would drown your logic diff): run the formatter on this "
                "file, commit the pure-format change as a standalone `style:` commit "
                "(references/commit-stratification.md, C-pre), then redo the logic edit "
                "on top. Run the PROJECT's pinned formatter (e.g. `uv run ruff format`), "
                "not your PATH binary — formatter styles drift across versions (ADR #76 "
                "measured 25-vs-1 on one tree) and a PATH-binary reformat can fight the "
                "convergence gate's verdict. The gate derives the JAVA style from the "
                "nearest .editorconfig (`indent_size = 4` -> --aosp; otherwise the "
                "google default) — format with the same setting (ADR #86). If your own "
                "edit introduced the drift on an already-formatted file, fix it inline "
                "instead. If SEVERAL distinct files share this root cause (a legacy "
                "tree), per-file stratification is the wrong altitude — format the "
                "whole tree once in a single standalone `style:` commit. If the file "
                "STILL fails after a formatter run passes locally, the gate's style "
                "pin and your formatter disagree — stop iterating and surface the "
                "mismatch to the human. "
            ) + guidance

    reason = f"Fast-gate failed ({tool_name}) on {rel}: {msg}. {guidance}" + (
        f" [{breaker_reason}]" if breaker_reason and action != "ok" else ""
    )
    if feed_exempt:
        if tool_name in FORMAT_TOOLS:
            reason += (
                " [breaker feed exempt: format drift (ADR #85 — deterministic "
                "remediation; repeated red edits on legacy trees are edit churn, "
                "not non-convergence); the wall itself is the persistent-failure "
                "surface]"
            )
        else:
            codes = _finding_codes(output)
            reason += (
                " [breaker feed exempt: unused-binding arrival-transient SHAPE "
                f"({'+'.join(codes)}) — self-heals when the sequence completes, "
                "though genuinely-dead bindings of these codes also stop feeding "
                "(disclosed, accepted); fix it anyway; ruling 1 of "
                "docs/fast-gate-open-items-decision.md]"
            )
    dt.emit_block(reason)


if __name__ == "__main__":
    main()
