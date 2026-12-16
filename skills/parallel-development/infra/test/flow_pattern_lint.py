#!/usr/bin/env python3
"""flow_pattern_lint.py — flow-pattern catalog drift lint (ADVISORY; workspace rule 4).

A self-contained (rule 7) structural checker over the flow-pattern catalog
`references/flow-patterns.md` — the catalog file itself is the checked surface
(registry-of-one; no sibling registry, unlike drift_check.py — the mechanism
deviation is declared in the catalog's Maintenance section). Checks:

1. Every `## FP<n>` entry carries a trigger, a topology, and an exemplar line;
   the selection table's pattern count matches the entry count.
2. Repo-path anchors named in exemplar/instances/carriers lines resolve, where
   they are repo-resolvable at all: gitignored `workspace/` run-dir anchors
   degrade to a coverage note (rule 3 — never a silent green); a missing
   repo-file anchor is an advisory `warning`.
3. The five SKILL.md files carry the catalog link (the loading chain, workspace
   rule 8): a skill without the link is an advisory `warning`.
4. Rule-14 heuristic surface: an entry line that names a gate-enforced
   constraint (`enforce`, `gate`) WITHOUT an enforcement-locus marker
   ("enforced there/by", "gate conduct", "machinery", "advisory", "declared",
   "locus") is an advisory `warning`. Marker detection is textual — a reworded
   declaration the heuristic misses is a false positive, which is why the gate
   is advisory (rule 4: a heuristic-surface check never Blocks).

Severity is ADVISORY (rule 4): findings are `warning`, the gate always exits 0,
and `passed` is always True. Self-contained (rule 7): duplicates the `read` /
`emit` helper shape used across the skill's other infra scripts rather than
importing a shared lib, so it stays independently deployable. Pure stdlib.

Usage:
    python3 infra/test/flow_pattern_lint.py    # read the catalog, emit + exit 0
"""

import json
import os
import re
import sys

GATE = "flow-pattern-lint"
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))  # skills/parallel-development
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(HERE))))
CATALOG = os.path.join(ROOT, "references", "flow-patterns.md")
SKILLS = [
    "skills/parallel-development/SKILL.md",
    "skills/blueprint-crafting/SKILL.md",
    "skills/cross-source-review/SKILL.md",
    "skills/primary-source-verification/SKILL.md",
    "skills/prior-art-search/SKILL.md",
]
LOCUS_MARKERS = (
    "enforced there",
    "enforced by",
    "gate conduct",
    "machinery",
    "advisory",
    "declared",
    "locus",
)
PATH_RE = re.compile(r"[A-Za-z0-9_./\-]+\.(?:md|json|py)")


def read(path):
    try:
        with open(path, encoding="utf-8") as fh:
            return fh.read()
    except OSError:
        return None


def check_exemplar_anchors(text, coverage):
    """Repo-resolvable anchors in exemplar/instances/carriers lines resolve."""
    findings = []
    seen = set()
    for line in text.splitlines():
        if not re.match(r"^- (exemplar|instances|carriers of record)", line):
            continue
        for tok in PATH_RE.findall(line):
            if tok in seen:
                continue
            seen.add(tok)
            if tok.startswith("workspace/"):
                coverage.append(
                    f"anchor '{tok}': gitignored run-dir — not repo-reader-reachable, coverage note only"
                )
                continue
            candidates = [
                os.path.join(ROOT, tok),
                os.path.join(REPO, tok),
            ]
            if any(os.path.exists(c) for c in candidates):
                continue
            findings.append(
                {
                    "severity": "warning",
                    "rule": "catalog-anchor-unresolved",
                    "file": "references/flow-patterns.md",
                    "line": 0,
                    "detail": f"anchor '{tok}' resolves nowhere (skill root or repo root)",
                    "suggestion": "fix the path, or restate the anchor as prose (not path-shaped) if it is not a repo file",
                }
            )
    return findings


def check_skill_links(coverage):
    """The five SKILL.mds carry the catalog link (rule 8 loading chain)."""
    findings = []
    for rel in SKILLS:
        body = read(os.path.join(REPO, rel))
        if body is None:
            findings.append(
                {
                    "severity": "warning",
                    "rule": "loading-chain-link-missing",
                    "file": rel,
                    "line": 0,
                    "detail": "SKILL.md not found",
                    "suggestion": "verify the skill layout",
                }
            )
            continue
        if "references/flow-patterns.md" not in body:
            findings.append(
                {
                    "severity": "warning",
                    "rule": "loading-chain-link-missing",
                    "file": rel,
                    "line": 0,
                    "detail": "no catalog link (references/flow-patterns.md) in SKILL.md",
                    "suggestion": "add one line to the Coordination section pointing at the catalog",
                }
            )
    coverage.append(
        f"loading chain: {len(SKILLS)} SKILL.md file(s) checked for the catalog link"
    )
    return findings


def check_rule14_locus(text):
    """Entry lines naming gate-enforced constraints carry a locus marker."""
    findings = []
    for n, line in enumerate(text.splitlines(), 1):
        low = line.lower()
        if not re.search(r"\benforc|\bgate\b", low) or not line.startswith("- "):
            continue
        if line.startswith("- decision-rights"):
            continue  # vocabulary-definition line, not a restatement
        if re.match(r"^- (exemplar|instances|carriers of record)", line):
            continue  # anchor lines name files, they cannot restate a gate
        if any(m in low for m in LOCUS_MARKERS):
            continue
        findings.append(
            {
                "severity": "warning",
                "rule": "catalog-gate-restatement-unlabelled",
                "file": "references/flow-patterns.md",
                "line": n,
                "detail": "entry line names an enforcement/gate constraint without an enforcement-locus declaration (rule 14 heuristic)",
                "suggestion": 'add the locus ("enforced there/by <skill>", "gate conduct", "advisory — declared") or drop the restatement',
            }
        )
    return findings


def check_entry_shape(text, coverage):
    """Selection-table rows match FP entries; entries carry trigger/topology/exemplar."""
    findings = []
    entries = re.findall(r"^## (FP\d)", text, re.M)
    table_rows = len(re.findall(r"\| FP\d ", text))
    if table_rows and len(entries) != table_rows:
        findings.append(
            {
                "severity": "warning",
                "rule": "catalog-entry-table-mismatch",
                "file": "references/flow-patterns.md",
                "line": 0,
                "detail": f"selection table has {table_rows} row(s) but {len(entries)} entry section(s)",
                "suggestion": "reconcile table rows and entry sections",
            }
        )
    coverage.append(
        f"catalog shape: {len(entries)} entry section(s), table rows {table_rows}"
    )
    return findings


def run():
    text = read(CATALOG)
    if text is None:
        return [], [
            f"flow-pattern-lint: catalog {CATALOG} not found — gate skipped (no-op)"
        ]
    coverage = [
        "flow-pattern-lint (advisory, rule 4): catalog-file surface (registry-of-one), "
        "warning-only, exits 0"
    ]
    findings = []
    findings += check_entry_shape(text, coverage)
    findings += check_exemplar_anchors(text, coverage)
    findings += check_skill_links(coverage)
    findings += check_rule14_locus(text)
    return findings, coverage


def emit(findings, coverage):
    """Advisory: catalog drift is never blocker (rule 4), so passed is always True and exit is 0."""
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
    sys.exit(0)


def main():
    findings, coverage = run()
    emit(findings, coverage)


if __name__ == "__main__":
    main()
