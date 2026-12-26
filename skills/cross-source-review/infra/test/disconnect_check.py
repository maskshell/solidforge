#!/usr/bin/env python3
"""disconnect_check.py — structure + loading-chain gate for cross-source-review.

Adapts blueprint-crafting's disconnect_check.py (rule 7 — copy the helper, do NOT
import a shared lib) to this skill's doc-centric layout. Verifies the skill is
structurally wired and the LOADING CHAIN is unbroken at every authority doc — i.e.
each capability is reachable at the POINT OF NEED, not just from some doc. This is
what prevents a model following progressive disclosure (description -> SKILL.md ->
docs/) from hitting a dead end.

Checks (additive; grows as CSR-I6 lands):
  - SKILL.md frontmatter: name + description present; Scope Guard section present.
  - Loading chain: SKILL.md routes to each authority doc (proposal.md /
    iteration-plan.md / proposal.convergence.md), and each exists.
  - Required infra files present (schemas, scripts, fixtures, profiles, the 6
    self-gates, plugin.json, ruff.toml).
  - solidforge:doc-reviewer (the same-family leg) is plugin-level at <repo-root>/agents/
    (mirrors solidforge:plan-reviewer); its backing file frontmatter is checked:
    name + description + tools + disallowedTools; no hardcoded model/max_turns.
  - Link integrity: no broken markdown links across SKILL.md + docs/.
  - Profile parity (proposal §3.7): both skills' git-tracked
    infra/scripts/profiles/*.json are lockstep — same basename union, identical
    {env, model, _provider, _family, _token_env}; every <doc>.md token inside a
    tracked profile resolves under its OWN skill's references/. Untracked
    files, a missing peer directory, and an unavailable git are NAMED coverage
    notes — never findings, never silence (rule 3).

Self-contained (rule 7): pure stdlib. Format discipline: format --check passes
under BOTH per-skill (88) and repo-root (100) configs; E501 is not enforced
under the per-skill override (a few pre-existing 90-96 char lines remain).

Usage:
    python3 infra/test/disconnect_check.py               # the live gate
    python3 infra/test/disconnect_check.py --fixtures    # §5.2 parity fixture
                                                         #   matrix (temp dirs)
"""

import argparse
import json
import os
import re
import subprocess
import sys
import tempfile

GATE = "disconnect-check"
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))  # skills/cross-source-review
DOCS = os.path.join(ROOT, "docs")
INFRA = os.path.join(ROOT, "infra")
SKILL = os.path.join(ROOT, "SKILL.md")

# Sibling skill (cross-skill read — csr_progress_gates.py already reads pd's
# references/design-decisions.md; same shape, not a new dependency direction).
PD = os.path.join(os.path.dirname(ROOT), "parallel-development")
PD_PROFILES = os.path.join(PD, "infra", "scripts", "profiles")
CSR_PROFILES = os.path.join(ROOT, "infra", "scripts", "profiles")
PD_REFS = os.path.join(PD, "references")
CSR_REFS = os.path.join(ROOT, "references")

# Authority docs SKILL.md MUST reference + that MUST exist (loading chain).
AUTHORITY_DOCS = ["proposal.md", "iteration-plan.md", "proposal.convergence.md"]

# Structural pieces (rule 8 — the FULL loading chain). Each must exist.
REQUIRED_FILES = {
    "plugin.json": "the skill plugin manifest (name/version/description)",
    "ruff.toml": "the per-skill dev lint config (skill root, mirrors pd)",
    "references/install.md": "the provisioning + custom-provider guide (portable arming)",
    "infra/schemas/doc-findings.schema.json": "the findings output contract",
    "infra/schemas/convergence-record.schema.json": "the convergence-record contract",
    "infra/scripts/hetero_doc_review.py": "the different-family leg substrate (CSR-I3)",
    "infra/scripts/hetero_doc_review.divergence.md": (
        "the substrate divergence log (rule 7 copy-pattern trail)"
    ),
    "infra/scripts/csr_progress.py": (
        "the run-progress sidecar writer + status renderer (ADR #61)"
    ),
    "infra/scripts/converge.py": "the deterministic convergence-policy engine",
    "infra/scripts/review_trust.py": "review-v2 snapshot and verification contract",
    "infra/test/review_trust_gates.py": "review-v2 CLI regression tests",
    "references/review-trust.md": "review-v2 operating protocol",
    "infra/scripts/claim_audit.py": "independent claim map and coverage attestations",
    "references/claim-audit.md": "claim map and observation capture",
    "infra/scripts/profiles/deepseek.json": "the default different-family provider template",
    "infra/scripts/converge_fixtures/converged.json": "fixture: BOTH prongs pass",
    "infra/scripts/converge_fixtures/stalemate.json": "fixture: prong_b fails",
    "infra/scripts/converge_fixtures/core_claims_uncovered.json": (
        "fixture: prong_a fails (load-bearing)"
    ),
    "infra/scripts/converge_fixtures/degraded.json": "fixture: hetero-degraded reconcile",
    "infra/scripts/converge_fixtures/warnings_dont_block.json": (
        "fixture: rule 4 warnings never block"
    ),
    "infra/scripts/converge_fixtures/cap_declared.json": (
        "fixture: cap-provenance note absent (explicit cap)"
    ),
    "infra/scripts/converge_fixtures/cap_boolean.json": (
        "fixture: bool cap joins the fail set (long-tier default 7)"
    ),
    "infra/scripts/converge_fixtures/intake_present.json": (
        "fixture: intake note, declared segment"
    ),
    "infra/scripts/converge_fixtures/intake_derived.json": (
        "fixture: intake-declared + invalid cap → build-record rejects"
    ),
    "infra/scripts/converge_fixtures/intake_no_span.json": (
        "fixture: span-not-declared note"
    ),
    "infra/scripts/converge_fixtures/intake_absent.json": (
        "fixture: intake-note absent (producer contract)"
    ),
    "infra/scripts/converge_fixtures/verify.py": "the CSR-I4 offline verify harness",
    "infra/scripts/assemble_run.py": (
        "module C: the per-round run.json builder + packet gate"
    ),
    "infra/scripts/authority_snapshot.py": (
        "module B: the committed authority-snapshot primitive"
    ),
    "infra/test/authority_snapshot_gates.py": (
        "MB2: module B's test matrix (refusals/determinism/conformance)"
    ),
    "infra/test/hetero_round_diff_gates.py": (
        "substrate-determinism v1: the round-diff injection builder's test matrix (pd ADR #75 / csr ADR #18)"
    ),
    "infra/test/hetero_claims_gates.py": (
        "claims injection: the --claims-file surface + block builder + assert conditioning test matrix (csr ADR #32)"
    ),
    "infra/test/assemble_run_gates.py": (
        "MC3: the frame/classifier/envelope test file"
    ),
    "infra/test/assemble_run_dispositions_gates.py": (
        "MC4: the dispositions/era/attestation/fixture test file"
    ),
    "infra/scripts/durable_record.py": (
        "module R′: the durable record copy (the committed run-end)"
    ),
    "infra/test/durable_record_gates.py": (
        "MR: module R′'s test matrix (the durable-record families)"
    ),
    "infra/scripts/ingest_hetero.py": (
        "module W′: the wrapper-output ingest (the committed parse)"
    ),
    "infra/test/ingest_hetero_gates.py": (
        "MW: module W′'s test matrix (the ingest families)"
    ),
    "infra/scripts/spawn_prompts.py": (
        "module J: the two PINNED spawn prompts' committed builders"
    ),
    "infra/test/spawn_prompt_gates.py": (
        "MJ: module J's test matrix (the builders + self-asserts)"
    ),
    "infra/scripts/converge_fixtures/README.md": "the fixtures documentation",
    "infra/test/disconnect_check.py": "this gate (self)",
    "infra/test/findings_shape_check.py": "the findings shape-contract gate",
    "infra/test/convergence_policy_check.py": "the offline convergence-policy gate",
    "infra/test/hetero_doc_guards.py": "the different-family substrate guard gate (ADR #52)",
    "infra/test/csr_progress_gates.py": (
        "the run-progress observability gate (ADR #61)"
    ),
    "infra/test/lint_self.py": "the dogfood lint gate",
    "infra/test/plugin_layout.py": "the plugin-layout gate",
    "infra/test/dogfood.py": "the dogfood convergence-loop gate (skip path)",
}

MAX_DESC_LEN = 1024
MAX_SKILL_LINES = 500


def _read(path):
    try:
        with open(path, encoding="utf-8") as fh:
            return fh.read()
    except OSError:
        return None


def _exists(path):
    return os.path.exists(path)


def _description_text(text):
    """Lowercased description value from YAML frontmatter (block + inline).

    Line-based parse to avoid regex newline traps (mirrors bc / pd)."""
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return ""
    fm = []
    for line in lines[1:]:
        if line.strip() == "---":
            break
        fm.append(line)
    i = 0
    while i < len(fm) and not fm[i].startswith("description:"):
        i += 1
    if i >= len(fm):
        return ""
    head = fm[i][len("description:") :].strip()
    if head in ("|", ">", ""):
        body = []
        for line in fm[i + 1 :]:
            if line[:1] in (" ", "\t") or line.strip() == "":
                body.append(line.strip())
            else:
                break
        return " ".join(b for b in body if b)
    return head


def _finding(rule, detail, suggestion, severity="blocker"):
    file_ = detail.split(" -> ")[0].split(":")[0] if " -> " in detail else "SKILL.md"
    return {
        "severity": severity,
        "rule": rule,
        "file": file_,
        "line": 0,
        "detail": detail,
        "suggestion": suggestion,
    }


# --- profile parity (proposal §3.7): fields + pointers, tracked-only --------
# The structured fields BOTH wrappers route on. _token_env is in the set
# because the code READS it (the _resolve_token_var override) — it wires a
# credential, it does not document one. _comment is deliberately NOT compared:
# it legitimately carries per-skill provenance and per-skill doc pointers.
PARITY_FIELDS = ("env", "model", "_provider", "_family", "_token_env")

# PINNED token pattern (proposal §3.7 step 4). No "/" in the class, so a
# path-prefixed mention (references/install.md) degrades to its basename
# token (install.md) — and each token is looked up directly as
# references/<token> under the OWNING skill. Deliberately not narrowed to
# "See <doc>.md": four of the five csr profiles carry the <doc>.md only as a
# _family-style parenthetical, which a See-only pattern would pass.
DOC_TOKEN_RE = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]*\.md")


def _tracked_json_basenames(dirpath):
    """git-tracked *.json basenames under dirpath, or None when git is
    unavailable (§3.7 step 7's documented degrade — never an exception)."""
    try:
        proc = subprocess.run(
            ["git", "ls-files", "-z", "."],
            cwd=dirpath,
            capture_output=True,
        )
    except OSError:
        return None
    if proc.returncode != 0:
        return None
    return {
        os.path.basename(entry)
        for entry in proc.stdout.decode("utf-8", "replace").split("\0")
        # flat-directory contract: a tracked .json in a SUBDIRECTORY would
        # basename-collapse into a phantom flat entry whose read then fails —
        # skip it rather than diagnose nonexistent corruption.
        if entry.endswith(".json") and os.path.dirname(entry) == ""
    }


def _ondisk_json(dirpath):
    """*.json file basenames present on disk under dirpath."""
    try:
        names = os.listdir(dirpath)
    except OSError:
        return set()
    found = set()
    for n in names:
        if n.endswith(".json") and os.path.isfile(os.path.join(dirpath, n)):
            found.add(n)
    return found


def _parse_profile(text):
    """Parsed JSON object of a profile file, or None when unreadable / not a
    JSON object (the wrapper fail-fasts on exactly these, §3.4)."""
    if text is None:
        return None
    try:
        doc = json.loads(text)
    except ValueError:
        return None
    return doc if isinstance(doc, dict) else None


def profile_parity(pd_profiles, csr_profiles, pd_refs, csr_refs, lsfiles=None):
    """The §3.7 parity gate as a pure function — (findings, coverage lines).

    Directories and the tracked-set probe are parameters so the --fixtures
    matrix exercises every defect class against temp dirs without touching the
    live tree (the live tree is EXPECTED RED until the data remediation lands).
    lsfiles(dir) returns the git-tracked *.json basenames, or None when git is
    unavailable (step 7 degrade)."""
    if lsfiles is None:
        lsfiles = _tracked_json_basenames
    findings = []
    coverage = []
    sides = (("pd", pd_profiles, pd_refs), ("csr", csr_profiles, csr_refs))

    # step 6 — a missing peer directory is a NAMED skip: no false red (each
    # skill must stay independently deployable) and no false green (the skip
    # is stated, not silent — rule 3). BOTH absent sides are named.
    absent = [f"{label} ({d})" for label, d, _ in sides if not os.path.isdir(d)]
    if absent:
        coverage.append(
            "profile-parity: skipped — profiles directory absent: "
            + "; ".join(absent)
            + "; parity needs both peers"
        )
        return findings, coverage

    disk = {label: _ondisk_json(d) for label, d, _ in sides}
    tracked = {label: lsfiles(d) for label, d, _ in sides}
    if any(t is None for t in tracked.values()):
        # step 7 — degrade to the on-disk set, NAMED (the basis change is
        # disclosed, never silent). Interaction: on this degraded basis the
        # "untracked never a finding" guarantee is git-health-conditional —
        # an on-disk-only file IS compared (and can dangle) where healthy git
        # would exclude it from the contract set.
        coverage.append(
            "profile-parity: git ls-files unavailable — comparing the on-disk "
            "*.json set best-effort (tracked-only basis lost)"
        )
        tracked = {label: set(disk[label]) for label in disk}
    for label, _, _ in sides:
        # step 5 — untracked files never reach a consumer (outside the
        # contract): a coverage note naming them, never a finding. In the
        # degraded basis disk == tracked, so no untracked notes fire there.
        for name in sorted(disk[label] - tracked[label]):
            coverage.append(
                f"profile-parity: untracked {label} profile, excluded from "
                f"the comparison: {name}"
            )

    docs = {}  # (label, basename) -> raw file text; shared by steps 2-4
    for label, profiles_dir, _ in sides:
        for name in tracked[label]:
            docs[(label, name)] = _read(os.path.join(profiles_dir, name))

    # steps 2 + 3 — one-sided basenames and structured-field drift, in union
    # order so output is deterministic. All three finding classes are blockers.
    for name in sorted(tracked["pd"] | tracked["csr"]):
        pd_doc = _parse_profile(docs.get(("pd", name)))
        csr_doc = _parse_profile(docs.get(("csr", name)))
        if name not in tracked["pd"]:
            findings.append(
                _finding(
                    "requirement-missing",
                    f"csr infra/scripts/profiles/{name} -> tracked on the csr "
                    "side only; the pd side has no counterpart (lockstep "
                    "parity, hetero ADR #68)",
                    f"copy {name} into pd's infra/scripts/profiles/ or retire "
                    "it on the csr side",
                )
            )
        elif name not in tracked["csr"]:
            findings.append(
                _finding(
                    "requirement-missing",
                    f"pd infra/scripts/profiles/{name} -> tracked on the pd "
                    "side only; the csr side has no counterpart (lockstep "
                    "parity, hetero ADR #68)",
                    f"copy {name} into csr's infra/scripts/profiles/ or retire "
                    "it on the pd side",
                )
            )
        elif pd_doc is None or csr_doc is None:
            # Tracked on both sides but unreadable / not a JSON object — the
            # wrapper would sys.exit on this file (§3.4); never skip silently.
            for label, doc in (("pd", pd_doc), ("csr", csr_doc)):
                if doc is None:
                    findings.append(
                        _finding(
                            "profile-unparsable",
                            f"{label} infra/scripts/profiles/{name} -> tracked "
                            "profile unreadable or not a JSON object",
                            "restore it to parseable JSON (the wrapper "
                            "fail-fasts on this file)",
                        )
                    )
        else:
            differing = [k for k in PARITY_FIELDS if pd_doc.get(k) != csr_doc.get(k)]
            if differing:
                findings.append(
                    _finding(
                        "profile-drift",
                        f"infra/scripts/profiles/{name} (pd vs csr) -> "
                        f"structured fields differ: {', '.join(differing)}",
                        "reconcile the named fields between both copies "
                        "(_comment is exempt — per-skill provenance and "
                        "per-skill doc pointers are legitimate)",
                    )
                )

    # step 4 — every <doc>.md token in every tracked profile resolves under
    # ITS OWN skill's references/. Runs per side (a one-sided basename is
    # still checked on the side that has it).
    for label, _, refs_dir in sides:
        for name in sorted(tracked[label]):
            text = docs.get((label, name))
            if text is None:
                # two-sided names: already reported as profile-unparsable
                # above; ONE-SIDED names: requirement-missing fired, and the
                # unreadable text cannot be token-scanned anyway.
                continue
            for token in sorted(set(DOC_TOKEN_RE.findall(text))):
                if not _exists(os.path.join(refs_dir, token)):
                    findings.append(
                        _finding(
                            "profile-reference-dangling",
                            f"{label} infra/scripts/profiles/{name} -> "
                            f"dangling doc reference: references/{token} not "
                            f"found under the {label} skill",
                            "repoint the mention to a doc that exists under "
                            "this skill's references/ (per-skill pointers are "
                            "legitimate; dangling ones are not)",
                        )
                    )

    coverage.append(
        f"profile-parity: {len(tracked['pd'] | tracked['csr'])} tracked "
        "profile basenames compared across pd+csr (fields: "
        f"{', '.join(PARITY_FIELDS)}); every <doc>.md pointer resolved under "
        "its own skill"
    )
    return findings, coverage


def run():
    coverage = [
        "disconnect-check (BLOCKER, rule 4 codifiable): structure + loading "
        "chain. SKILL.md frontmatter + Scope Guard, authority docs, required "
        "infra, agent frontmatter, link integrity, profile parity (§3.7)."
    ]
    findings = []
    skill = _read(SKILL) or ""

    # --- different-family profile-hardcode guard (external-app regression) ---
    # SKILL.md's step-2 command MUST NOT hardcode `--profile <name>`: a CLI arg
    # silently drops every other provider configured via HETERO_DOC_PROFILE
    # (e.g. a dual-different-family .env.solidforge — regression 2026-08-11).
    # The wrapper resolves the provider(s) itself; the instruction text may only
    # reference the selector and defaults, never pass a concrete profile.
    # Argument class is WIDER than the legal name grammar (§3.3's
    # [A-Za-z0-9][A-Za-z0-9._-]*): a guard must also catch the leading-dot and
    # slash forms name validation rejects (--profile ../x). It captures the
    # FULL argument — the old pattern matched a truncated prefix and its
    # message reported "--profile qwen" for "--profile qwen-token-plan-cn".
    hardcoded_profile = re.findall(r"--profile ([A-Za-z0-9._/,-]+)", skill)
    if hardcoded_profile:
        findings.append(
            _finding(
                "profile-hardcode",
                f"SKILL.md hardcodes --profile {hardcoded_profile[0]} — a CLI "
                "--profile silently drops other providers configured via "
                "HETERO_DOC_PROFILE (external-app regression, 2026-08-11)",
                "remove --profile from the step-2 command; the wrapper resolves "
                "the provider(s) from HETERO_DOC_PROFILE (default deepseek)",
            )
        )
    else:
        coverage.append(
            "  profile-selector: no hardcoded --profile in SKILL.md (wrapper "
            "resolves HETERO_DOC_PROFILE, default deepseek)"
        )

    # --- SKILL.md frontmatter ---
    lines = skill.splitlines()
    if not lines or lines[0].strip() != "---":
        findings.append(
            _finding(
                "frontmatter",
                "SKILL.md has no YAML frontmatter",
                "add a --- -delimited frontmatter block",
            )
        )
    else:
        fm = []
        for line in lines[1:]:
            if line.strip() == "---":
                break
            fm.append(line)
        if not any(ln.startswith("name:") for ln in fm):
            findings.append(
                _finding(
                    "frontmatter",
                    "SKILL.md frontmatter missing name:",
                    "add `name: cross-source-review`",
                )
            )
        desc = _description_text(skill)
        if not desc:
            findings.append(
                _finding(
                    "frontmatter",
                    "SKILL.md frontmatter missing description:",
                    "add a description (the routing surface)",
                )
            )
        elif len(desc) > MAX_DESC_LEN:
            findings.append(
                _finding(
                    "frontmatter",
                    f"SKILL.md description is {len(desc)} chars (>{MAX_DESC_LEN})",
                    "trim it (skill-creator quick_validate rejects)",
                )
            )
    if len(lines) > MAX_SKILL_LINES:
        findings.append(
            _finding(
                "skill-length",
                f"SKILL.md is {len(lines)} lines (>{MAX_SKILL_LINES} ideal)",
                "extract detail to docs/",
            )
        )

    # --- Scope Guard section (the entry-time routing guard) ---
    if "Scope Guard" not in skill:
        findings.append(
            _finding(
                "scope-guard",
                "SKILL.md has no Scope Guard section",
                "add a `### Scope Guard` section (entry-time route to pd/bc)",
            )
        )

    # --- loading chain: SKILL.md references each authority doc + each exists ---
    for doc in AUTHORITY_DOCS:
        doc_path = os.path.join(DOCS, doc)
        ref_inline = f"docs/{doc}"
        if not _exists(doc_path):
            findings.append(
                _finding(
                    "loading-chain",
                    f"authority doc missing: docs/{doc}",
                    f"create docs/{doc}",
                )
            )
        elif ref_inline not in skill:
            findings.append(
                _finding(
                    "loading-chain",
                    f"LOADING-CHAIN BREAK: SKILL.md does not reference docs/{doc}",
                    f"add a link to docs/{doc} (a model must reach it from SKILL.md)",
                )
            )

    # --- required infra files ---
    missing = []
    for rel in REQUIRED_FILES:
        if not _exists(os.path.join(ROOT, rel)):
            missing.append(rel)
    for rel in missing:
        findings.append(
            _finding(
                "required-file",
                f"missing {rel}",
                f"create it ({REQUIRED_FILES[rel]})",
            )
        )
    present = len(REQUIRED_FILES) - len(missing)
    total = len(REQUIRED_FILES)
    coverage.append(f"required files: {present}/{total} present")

    # --- cross-skill profile parity gate (proposal §3.7) -------------------
    # The two skills keep profiles/*.json as lockstep copies (hetero ADR #68).
    # Convention is now a deterministic gate (rule 4): tracked-only union;
    # one-sided basenames, structured-field drift (incl. _token_env, which the
    # code reads), and dangling <doc>.md pointers are Blockers; _comment is
    # exempt. Untracked files (e.g. the deliberate qwen-incoai-splash.json
    # fixtures), a missing peer directory, and an unavailable git degrade to
    # NAMED coverage notes — no false green, no false red, no silence (rule 3).
    # Fixture matrix for every defect class: python3 disconnect_check.py
    # --fixtures (temp dirs only, no live-tree dependence).
    parity_findings, parity_coverage = profile_parity(
        PD_PROFILES,
        CSR_PROFILES,
        PD_REFS,
        CSR_REFS,
    )
    findings += parity_findings
    coverage += parity_coverage

    # --- same-family leg agent: solidforge:doc-reviewer is PLUGIN-LEVEL (repo-root agents/) ---
    # doc-reviewer was moved from skill-internal to plugin-level (Q1) — mirrors how bc
    # registers solidforge:plan-reviewer. Verify the backing file exists + well-formed.
    repo_root = os.path.dirname(os.path.dirname(ROOT))  # skills/<skill> -> repo root
    doc_reviewer = os.path.join(repo_root, "agents", "doc-reviewer.agent.md")
    if not _exists(doc_reviewer):
        findings.append(
            _finding(
                "agent-missing",
                "solidforge:doc-reviewer backing file missing at "
                "agents/doc-reviewer.agent.md (repo root)",
                "register the same-family leg agent at plugin level (repo-root agents/), "
                "mirroring solidforge:plan-reviewer",
            )
        )
    else:
        atext = _read(doc_reviewer) or ""
        if not atext.startswith("---"):
            findings.append(
                _finding(
                    "agent-frontmatter",
                    "doc-reviewer.agent.md has no YAML frontmatter",
                    "add a --- -delimited frontmatter block",
                )
            )
        else:
            fm = atext.split("---", 2)[1]
            fm_lines = fm.splitlines()
            for field in ("name", "description", "tools", "disallowedTools"):
                if not any(ln.startswith(f"{field}:") for ln in fm_lines):
                    findings.append(
                        _finding(
                            "agent-frontmatter",
                            f"doc-reviewer.agent.md frontmatter missing {field}:",
                            f"add `{field}:` (the agent contract)",
                        )
                    )
            # do NOT hardcode model/max_turns (workspace rule + global conventions)
            if any(ln.startswith("model:") for ln in fm_lines) or any(
                ln.startswith("max_turns:") for ln in fm_lines
            ):
                findings.append(
                    _finding(
                        "agent-frontmatter",
                        "doc-reviewer.agent.md hardcodes model/max_turns",
                        "omit to inherit (workspace rule)",
                    )
                )

    # --- link integrity across SKILL.md + docs/ ---
    md_files = [SKILL]
    if _exists(DOCS):
        doc_mds = [f for f in os.listdir(DOCS) if f.endswith(".md")]
        md_files += [os.path.join(DOCS, f) for f in doc_mds]
    link_re = re.compile(r"\]\(([^)]+\.md[^)]*)\)")
    fenced_re = re.compile(r"```.*?```", re.DOTALL)
    inline_re = re.compile(r"`[^`\n]*`")
    for md in md_files:
        text = _read(md) or ""
        clean = fenced_re.sub("", text)
        clean = inline_re.sub("", clean)
        base = os.path.dirname(md)
        for tgt in link_re.findall(clean):
            if tgt.startswith("http"):
                continue
            path = tgt.split("#")[0]
            if path and not _exists(os.path.join(base, path)):
                findings.append(
                    _finding(
                        "link-integrity",
                        f"broken link in {os.path.relpath(md, ROOT)} -> {tgt}",
                        "create the target or fix the link",
                    )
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


# --- fixtures (proposal §5.2): every §3.7 defect class, self-contained ------
# Each case builds its own pd/csr trees in a temp dir and injects the tracked
# set (or a broken git probe), so NO case depends on the live tree's state —
# the live tree is EXPECTED RED on profile-reference-dangling until the data
# remediation lands (§6 before-run clause); fixtures stay green regardless.


def _expect(cond, msg):
    if not cond:
        raise AssertionError(msg)


def _write_text(dirpath, name, text):
    os.makedirs(dirpath, exist_ok=True)
    with open(os.path.join(dirpath, name), "w", encoding="utf-8") as fh:
        fh.write(text)


def _write_refs(dirpath, docs):
    os.makedirs(dirpath, exist_ok=True)
    for doc in docs:
        _write_text(dirpath, doc, f"# {doc}\n")


def _fixture_profile(**overrides):
    """A valid profile body; overrides drive the defect classes."""
    doc = {
        "_comment": "template. See install.md. ADR #40.",
        "_provider": "deepseek",
        "env": {"ANTHROPIC_BASE_URL": "https://api.deepseek.com/anthropic"},
        "model": "deepseek-chat",
        "_family": "deepseek",
        "_token_env": "DEEPSEEK_ANTHROPIC_AUTH_TOKEN",
    }
    doc.update(overrides)
    return json.dumps(doc, indent=2)


def _sandbox(
    td,
    pd_files=None,
    csr_files=None,
    pd_refs=("install.md",),
    csr_refs=("install.md",),
    absent_side=None,
):
    """Baseline pd/csr trees under td; returns the four directory paths.

    absent_side ("pd"/"csr") leaves that skill's profiles directory UNCREATED
    (the peer-absent degrade fixture). Reference docs get stub files so the
    pointer check has something to resolve."""
    paths = {
        "pd_profiles": os.path.join(td, "pd", "infra", "scripts", "profiles"),
        "csr_profiles": os.path.join(td, "csr", "infra", "scripts", "profiles"),
        "pd_refs": os.path.join(td, "pd", "references"),
        "csr_refs": os.path.join(td, "csr", "references"),
    }
    for side, files in (("pd", pd_files), ("csr", csr_files)):
        if absent_side == side:
            continue
        os.makedirs(paths[f"{side}_profiles"], exist_ok=True)
        for name, text in (files or {}).items():
            _write_text(paths[f"{side}_profiles"], name, text)
    _write_refs(paths["pd_refs"], pd_refs)
    _write_refs(paths["csr_refs"], csr_refs)
    return paths


def _tracked_stub(mapping):
    """lsfiles stub keyed by directory — fixtures inject the tracked set."""

    def _ls(dirpath):
        return set(mapping.get(dirpath, ()))

    return _ls


def _git_broken(_dirpath):
    """lsfiles stub for the §3.7 step-7 degrade: git ls-files unavailable."""
    return None


def _fixture_one_sided():
    with tempfile.TemporaryDirectory() as td:
        p = _sandbox(td, pd_files={"deepseek.json": _fixture_profile()})
        tracked = {p["pd_profiles"]: {"deepseek.json"}, p["csr_profiles"]: set()}
        findings, _ = profile_parity(
            p["pd_profiles"],
            p["csr_profiles"],
            p["pd_refs"],
            p["csr_refs"],
            lsfiles=_tracked_stub(tracked),
        )
        rules = [f["rule"] for f in findings]
        _expect(
            rules == ["requirement-missing"],
            f"expected exactly one requirement-missing, got {rules}",
        )
        detail = findings[0]["detail"]
        _expect(
            "pd" in detail and "deepseek.json" in detail,
            f"finding must name the side and the basename: {detail}",
        )


def _fixture_drift(key, forbidden_key):
    with tempfile.TemporaryDirectory() as td:
        p = _sandbox(
            td,
            pd_files={"deepseek.json": _fixture_profile()},
            csr_files={"deepseek.json": _fixture_profile(**{key: "x-drifted"})},
        )
        both = {p["pd_profiles"], p["csr_profiles"]}
        tracked = {d: {"deepseek.json"} for d in both}
        findings, _ = profile_parity(
            p["pd_profiles"],
            p["csr_profiles"],
            p["pd_refs"],
            p["csr_refs"],
            lsfiles=_tracked_stub(tracked),
        )
        rules = [f["rule"] for f in findings]
        _expect(
            rules == ["profile-drift"],
            f"expected exactly one profile-drift on {key}, got {rules}",
        )
        detail = findings[0]["detail"]
        _expect(
            key in detail and forbidden_key not in detail,
            f"finding must name {key} and only {key}: {detail}",
        )


def _fixture_drift_model():
    _fixture_drift("model", "_token_env")


def _fixture_drift_token_env():
    _fixture_drift("_token_env", "model")


def _fixture_comment_exempt():
    with tempfile.TemporaryDirectory() as td:
        p = _sandbox(
            td,
            pd_files={"deepseek.json": _fixture_profile()},
            csr_files={
                "deepseek.json": _fixture_profile(
                    _comment="csr-side provenance (CSR-I3 substrate) — "
                    "diverges on purpose."
                )
            },
        )
        both = {p["pd_profiles"], p["csr_profiles"]}
        tracked = {d: {"deepseek.json"} for d in both}
        findings, coverage = profile_parity(
            p["pd_profiles"],
            p["csr_profiles"],
            p["pd_refs"],
            p["csr_refs"],
            lsfiles=_tracked_stub(tracked),
        )
        _expect(
            findings == [],
            f"_comment divergence must be exempt (0 findings), got {findings}",
        )
        _expect(
            any("compared" in c for c in coverage),
            f"the gate must actually run, not skip silently: {coverage}",
        )


def _fixture_dangling(kind):
    with tempfile.TemporaryDirectory() as td:
        if kind == "family":
            # the parenthetical sits in _family on BOTH sides — structured
            # fields stay identical; only pointer validity differs per skill
            # (the live shape: pd owns model-routing.md, csr does not)
            family = "deepseek (model-routing.md)"
            pd_profile = _fixture_profile(_family=family)
            csr_profile = _fixture_profile(_family=family)
            pd_refs = ("install.md", "model-routing.md")
        else:
            pd_profile = _fixture_profile()
            csr_profile = _fixture_profile(
                _comment="template. See model-routing.md. ADR #40."
            )
            pd_refs = ("install.md",)
        p = _sandbox(
            td,
            pd_files={"deepseek.json": pd_profile},
            csr_files={"deepseek.json": csr_profile},
            pd_refs=pd_refs,
            csr_refs=("install.md",),  # csr lacks model-routing.md — live shape
        )
        both = {p["pd_profiles"], p["csr_profiles"]}
        tracked = {d: {"deepseek.json"} for d in both}
        findings, _ = profile_parity(
            p["pd_profiles"],
            p["csr_profiles"],
            p["pd_refs"],
            p["csr_refs"],
            lsfiles=_tracked_stub(tracked),
        )
        rules = [f["rule"] for f in findings]
        _expect(
            rules == ["profile-reference-dangling"],
            f"expected exactly one dangling finding ({kind}), got {rules}",
        )
        detail = findings[0]["detail"]
        _expect(
            "csr" in detail
            and "deepseek.json" in detail
            and "model-routing.md" in detail,
            f"finding must name skill, profile, and missing doc: {detail}",
        )


def _fixture_dangling_see():
    _fixture_dangling("see")


def _fixture_dangling_family():
    _fixture_dangling("family")


def _fixture_untracked():
    with tempfile.TemporaryDirectory() as td:
        p = _sandbox(
            td,
            pd_files={"deepseek.json": _fixture_profile()},
            csr_files={
                "deepseek.json": _fixture_profile(),
                "local-extra.json": _fixture_profile(
                    _comment="untracked local fixture. See nowhere.md."
                ),
            },
        )
        both = {p["pd_profiles"], p["csr_profiles"]}
        tracked = {d: {"deepseek.json"} for d in both}
        findings, coverage = profile_parity(
            p["pd_profiles"],
            p["csr_profiles"],
            p["pd_refs"],
            p["csr_refs"],
            lsfiles=_tracked_stub(tracked),
        )
        _expect(
            findings == [],
            f"untracked extra must never be a finding, got {findings}",
        )
        _expect(
            any("local-extra.json" in c and "untracked" in c for c in coverage),
            f"coverage must NAME the untracked file: {coverage}",
        )


def _fixture_peer_absent():
    with tempfile.TemporaryDirectory() as td:
        p = _sandbox(
            td,
            csr_files={
                "deepseek.json": _fixture_profile(
                    _comment="dangles on purpose. See model-routing.md."
                )
            },
            absent_side="pd",
        )
        tracked = {p["csr_profiles"]: {"deepseek.json"}}
        findings, coverage = profile_parity(
            p["pd_profiles"],
            p["csr_profiles"],
            p["pd_refs"],
            p["csr_refs"],
            lsfiles=_tracked_stub(tracked),
        )
        _expect(
            findings == [],
            f"peer-absent must skip with NO finding, got {findings}",
        )
        _expect(
            any("absent" in c and "pd" in c for c in coverage),
            f"coverage must name the absent peer: {coverage}",
        )


def _fixture_git_unavailable():
    with tempfile.TemporaryDirectory() as td:
        p = _sandbox(
            td,
            pd_files={"deepseek.json": _fixture_profile()},
            csr_files={"deepseek.json": _fixture_profile()},
        )
        findings, coverage = profile_parity(
            p["pd_profiles"],
            p["csr_profiles"],
            p["pd_refs"],
            p["csr_refs"],
            lsfiles=_git_broken,
        )
        _expect(
            findings == [],
            f"degraded symmetric tree must stay green, got {findings}",
        )
        _expect(
            any("git ls-files" in c and "best-effort" in c for c in coverage),
            f"coverage must name the degradation: {coverage}",
        )
    # the degraded basis still COMPARES — an on-disk asymmetry still finds
    with tempfile.TemporaryDirectory() as td:
        p = _sandbox(
            td,
            pd_files={"deepseek.json": _fixture_profile()},
            csr_files={"other.json": _fixture_profile()},
        )
        findings, _ = profile_parity(
            p["pd_profiles"],
            p["csr_profiles"],
            p["pd_refs"],
            p["csr_refs"],
            lsfiles=_git_broken,
        )
        rules = [f["rule"] for f in findings]
        _expect(
            rules == ["requirement-missing", "requirement-missing"],
            f"degraded basis must still compare best-effort, got {rules}",
        )


def _fixture_unparsable():
    # regression guard for the coder-added profile-unparsable class (the one
    # finding class outside SS3.7's seven-step enumeration — added because a
    # tracked-but-unreadable file silently skipped would be a false green).
    with tempfile.TemporaryDirectory() as td:
        p = _sandbox(
            td,
            pd_files={"broken.json": "[1, 2]"},
            csr_files={"broken.json": "[1, 2]"},
        )
        tracked = {
            p["pd_profiles"]: {"broken.json"},
            p["csr_profiles"]: {"broken.json"},
        }
        findings, _ = profile_parity(
            p["pd_profiles"],
            p["csr_profiles"],
            p["pd_refs"],
            p["csr_refs"],
            lsfiles=_tracked_stub(tracked),
        )
        rules = [f["rule"] for f in findings]
        _expect(
            rules == ["profile-unparsable", "profile-unparsable"],
            f"expected exactly two profile-unparsable (one per side), got {rules}",
        )
        for f in findings:
            _expect(
                "broken.json" in f["detail"],
                f"expected the profile named in the detail, got: {f['detail']}",
            )


def run_fixtures():
    """--fixtures: the §5.2 defect-class matrix for the parity gate.

    Builds temp-dir trees only (no repo mutation); injects tracked sets and a
    broken git probe. Prints one line per case; exits non-zero on any failure.
    NOT part of the live gate's JSON contract — a test-runner mode."""
    cases = [
        ("one-sided-tracked", _fixture_one_sided),
        ("field-drift-model", _fixture_drift_model),
        ("field-drift-token-env-only", _fixture_drift_token_env),
        ("comment-exempt-green", _fixture_comment_exempt),
        ("dangling-see-mention", _fixture_dangling_see),
        ("dangling-family-parenthetical", _fixture_dangling_family),
        ("untracked-extra-note", _fixture_untracked),
        ("peer-absent-skip", _fixture_peer_absent),
        ("git-unavailable-degrade", _fixture_git_unavailable),
        ("profile-unparsable", _fixture_unparsable),
    ]
    failed = 0
    for name, fn in cases:
        try:
            fn()
        except AssertionError as exc:
            failed += 1
            print(f"FAIL  {name}: {exc}")
        else:
            print(f"PASS  {name}")
    total = len(cases)
    print(f"profile-parity fixtures: {total - failed}/{total} passed")
    return 1 if failed else 0


def main():
    ap = argparse.ArgumentParser(
        description="Structure + loading-chain + profile-parity checker for "
        "cross-source-review."
    )
    ap.add_argument(
        "--fixtures",
        action="store_true",
        help="run the §5.2 parity defect-class matrix (temp dirs only)",
    )
    args = ap.parse_args()
    if args.fixtures:
        sys.exit(run_fixtures())
    findings, coverage = run()
    emit(findings, coverage)


if __name__ == "__main__":
    main()
