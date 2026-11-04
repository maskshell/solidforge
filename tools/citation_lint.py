#!/usr/bin/env python3
"""citation_lint.py — advisory citation-forensics lint (E-c, first descent slice).

The defect classes this lint descends from the cursor/pi seat's yield (the
C9 ladder: 6+ recorded instances) so quota stops paying for greppable checks.
ADVISORY ONLY — findings are warnings, never blockers (workspace rule 4);
exit 0 with findings printed; exit 1 only on operational failure.

Checks (v1):
  1. cross-log ADR qualification — repo-root docs/*.md occurrences of
     "ADR #N" whose N collides across skill design-decision logs MUST carry
     a skill qualifier tag (bc/pd/csr/psv/pas) on the same occurrence;
     unqualified occurrences of colliding numbers are flagged.
  2. stale post-adoption conditionals — a doc whose status header records
     adoption/registration AND whose body still carries conditional framing
     ("if adopted", "before adoption", "awaiting ... maintainer", "PENDING")
     is flagged per occurrence (the lifecycle-staleness class's greppable
     half; historical quotes may false-positive — that is why this is
     advisory).

Usage: python3 tools/citation_lint.py [--root <repo>] [--self-test]
"""

import re
import sys
from pathlib import Path

SKILL_TAG = {
    "blueprint-crafting": "bc",
    "parallel-development": "pd",
    "cross-source-review": "csr",
    "primary-source-verification": "psv",
    "prior-art-search": "pas",
}
ADR_REF = re.compile(r"\b(BC|PD|CSR|PSV|PAS|bc|pd|csr|psv|pas)?\s*ADR\s*#\s*(\d+)")
ADOPTED = re.compile(r"(ADOPTED|REGISTERED)\b[^\n]*20\d\d", re.I)
STALE = re.compile(r"if adopted|before adoption|awaiting (the )?maintainer"
                   r"|— PENDING|\bPENDING\b")


def collect_log_numbers(root: Path) -> dict[int, list[str]]:
    """Map ADR number -> list of skill tags whose logs contain that number."""
    numbers: dict[int, list[str]] = {}
    for skill_dir, tag in SKILL_TAG.items():
        for sub in ("docs", "references"):
            log = root / "skills" / skill_dir / sub / "design-decisions.md"
            if not log.exists():
                continue
            for m in re.finditer(r"^##\s+(\d+)\.", log.read_text(
                    encoding="utf-8"), re.M):
                n = int(m.group(1))
                numbers.setdefault(n, [])
                if tag not in numbers[n]:
                    numbers[n].append(tag)
    return numbers


def lint_doc(path: Path, collisions: dict[int, list[str]]) -> list[str]:
    findings = []
    text = path.read_text(encoding="utf-8")
    lines = text.split("\n")
    adopted = any(ADOPTED.search(line) for line in lines[:15])
    for i, line in enumerate(lines, 1):
        for m in ADR_REF.finditer(line):
            qualifier, num_s = m.group(1), m.group(2)
            num = int(num_s)
            owners = collisions.get(num, [])
            if len(owners) < 2:
                continue
            if qualifier and qualifier.lower() in SKILL_TAG.values():
                continue
            findings.append(
                f"{path}:{i}: unqualified 'ADR #{num}' "
                f"(collides across: {', '.join(owners)}) — add a skill tag")
        if adopted:
            for m in STALE.finditer(line):
                findings.append(
                    f"{path}:{i}: stale-conditional '{m.group(0)}' in a doc "
                    f"whose header records adoption/registration")
    return findings


def run(root: Path) -> list[str]:
    collisions = collect_log_numbers(root)
    findings = []
    for path in sorted((root / "docs").glob("*.md")):
        findings.extend(lint_doc(path, collisions))
    return findings


def self_test() -> int:
    fixtures = [
        # (text, expected_findings_count)
        ("see ADR #17 for the practice", 1),          # colliding, bare
        ("see bc ADR #17 for the practice", 0),       # qualified
        ("see ADR #22 decision packets", 0),          # single-owner number
        ("Status: ADOPTED 2026-11-04.\n\nEnumerations (rule 5 - if adopted)",
         1),                                          # stale conditional
        ("Enumerations (rule 5 - if adopted)", 0),    # not adopted
    ]
    collisions = {17: ["bc", "pd"], 22: ["bc"]}
    ok = True
    for text, want in fixtures:
        tmp = Path("/tmp/_citation_lint_fixture.md")
        tmp.write_text(text, encoding="utf-8")
        got = len(lint_doc(tmp, collisions))
        status = "ok" if got == want else "FAIL"
        if got != want:
            ok = False
        print(f"[self-test] want={want} got={got} {status} :: {text[:48]}")
    print("SELF-TEST", "PASS" if ok else "FAIL")
    return 0 if ok else 1


def main() -> int:
    if "--self-test" in sys.argv:
        return self_test()
    root = Path(__file__).resolve().parent.parent
    findings = run(root)
    print("citation_lint: ADVISORY sweep — warnings never block (rule 4)")
    for f in findings:
        print("warning:", f)
    print(f"citation_lint: {len(findings)} warning(s)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
