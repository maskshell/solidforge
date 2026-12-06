#!/usr/bin/env python3
"""authority_snapshot.py — module B: the committed authority-snapshot primitive.

Vendors verbatim anchor text from a declared registry into the run dir's
verification snapshot (csr ADR #12; the 4-round-converged proposal
docs/module-b-proposal.md is the authority — every rule here carries its
proposal clause).

The corpus authored ten hand copies of this technique (nine REGIONS-shaped,
one one-off ancestor; the session that reviewed the evidence wrote three of
them). This committed tool replaces the hand route: the registry is a file
(anchors.json), the output is byte-deterministic, and the strongest silent-
drift class (a stale range quietly vending the wrong lines) is closed by the
opt-in `expect` substring check.

Usage:
    python3 skills/cross-source-review/infra/scripts/authority_snapshot.py <run-dir>
    python3 skills/cross-source-review/infra/scripts/authority_snapshot.py <run-dir> --root <dir>

`--root` is for anchored files that live outside any git repository (a
personal skill directory, a notes folder): the anchors then resolve under
that directory, and since no commit can vouch for the text, the snapshot
records each anchored file's sha256 (csr ADR #24). Without it the repo root
above the run dir is required, as before.

Exit codes: 0 wrote the snapshot; 1 contract violation (loud, named); 2 usage.
"""

import hashlib
import json
import os
import sys

REGISTRY_KEYS = ("label", "file", "start", "end")
OPTIONAL_KEYS = ("expect",)
TOOL_ARGV = "python3 skills/cross-source-review/infra/scripts/authority_snapshot.py"


class SnapshotError(Exception):
    """A registry/snapshot contract violation; the message is the loud
    refusal (rule 3 — never silent)."""


def _repo_root(start):
    cur = os.path.abspath(start)
    while True:
        if os.path.exists(os.path.join(cur, ".git")):
            return cur
        nxt = os.path.dirname(cur)
        if nxt == cur:
            return None
        cur = nxt


def _artifact_stem(run_dir):
    """The TITLE's <artifact>.md stem from frame.md's `- Artifact:` line.

    The line is READ per the ADR #11 PATH grammar (assemble_run.py owns it);
    the stem derivation — basename, extension swapped to .md — is THIS tool's
    own transformation (proposal §2.1, the r2-pin: not part of that grammar).
    """
    frame = os.path.join(run_dir, "frame.md")
    if not os.path.exists(frame):
        raise SnapshotError(
            f"no frame.md in {run_dir} — the title's stem derives from its "
            "`- Artifact:` line (there is nothing to derive from)"
        )
    with open(frame, encoding="utf-8") as fh:
        for ln in fh:
            if ln.startswith("- Artifact: "):
                raw = ln[len("- Artifact: ") :].strip().strip("`")
                # strip a trailing parenthetical (the corpus frames carry
                # "(~90 lines)" tails) then the extension
                if raw.endswith(")"):
                    cut = raw.rfind("(")
                    if cut > 0:
                        raw = raw[:cut].strip()
                base = os.path.basename(raw)
                stem = os.path.splitext(base)[0]
                if not stem:
                    raise SnapshotError(
                        "frame.md: malformed `- Artifact:` line — no stem"
                    )
                return stem
    raise SnapshotError(
        "frame.md carries no `- Artifact:` line — the title's stem derives "
        "from it (the ADR #11 PATH grammar)"
    )


def load_registry(run_dir):
    """Load + schema-check anchors.json (the five-key schema stated once;
    unknown keys refuse — strict vocabulary, the sidecar registry's
    philosophy). ABSENT ⇒ REFUSE naming the self-contained option."""
    path = os.path.join(run_dir, "authority", "anchors.json")
    if not os.path.exists(path):
        raise SnapshotError(
            f"no anchors.json in {run_dir}/authority — a run declaring no "
            "authority is SELF-CONTAINED and invokes this tool never; "
            "running it without a registry is the operator's error"
        )
    try:
        with open(path, encoding="utf-8") as fh:
            data = json.load(fh)
    except json.JSONDecodeError as e:
        raise SnapshotError(f"anchors.json: unparseable ({e})") from e
    if not isinstance(data, list) or not data:
        raise SnapshotError(
            "anchors.json: not a non-empty JSON array of anchor objects"
        )
    seen_labels = set()
    for i, row in enumerate(data):
        if not isinstance(row, dict):
            raise SnapshotError(f"anchors.json[{i}]: not an object")
        for k in row:
            if k not in REGISTRY_KEYS + OPTIONAL_KEYS:
                raise SnapshotError(
                    f"anchors.json[{i}]: unknown key {k!r} (strict "
                    f"vocabulary: {REGISTRY_KEYS + OPTIONAL_KEYS})"
                )
        for k in REGISTRY_KEYS:
            if k not in row:
                raise SnapshotError(f"anchors.json[{i}]: missing required key {k!r}")
        label, rel = row["label"], row["file"]
        if not isinstance(label, str) or not label:
            raise SnapshotError(f"anchors.json[{i}]: empty label")
        if label in seen_labels:
            raise SnapshotError(
                f"anchors.json[{i}]: duplicate label {label!r} (labels are "
                "the join key for the expect check)"
            )
        seen_labels.add(label)
        if not isinstance(rel, str) or not rel:
            raise SnapshotError(
                f"anchors.json[{i}] ({label!r}): file must be a non-empty "
                "repo-relative path"
            )
        start, end = row["start"], row["end"]
        if not isinstance(start, int) or not isinstance(end, int):
            raise SnapshotError(
                f"anchors.json[{i}] ({label!r}): start/end must be ints"
            )
        if start < 1 or end < start:
            raise SnapshotError(
                f"anchors.json[{i}] ({label!r}): start>=1 and end>=start "
                f"violated (got {start}..{end}; 1-based inclusive)"
            )
        if "expect" in row and not isinstance(row["expect"], str):
            raise SnapshotError(
                f"anchors.json[{i}] ({label!r}): expect must be a substring"
            )
    return data


def resolve(root, rel, label):
    """The anchored file's path under root. The path must STAY under it (an
    anchor is a path relative to that root by contract; `..` segments reaching
    outside are refused rather than followed — a join-then-open would vendor
    from outside the tree, the same wrong-tree class the implicit-base
    rejection names)."""
    path = os.path.join(root, rel)
    if not os.path.abspath(path).startswith(
        os.path.abspath(root).rstrip(os.sep) + os.sep
    ):
        raise SnapshotError(
            f"{label!r}: file {rel!r} resolves outside the root "
            f"{os.path.abspath(root)!r} (anchors are root-relative)"
        )
    return path


def vendor(repo, row):
    """Vendor one region. A range past the file's EOF REFUSES (never clamps
    — every hand copy clamped silently: nine via a bare slice, the ancestor
    via min(end, len(lines)); the loud form is chosen here, proposal §1.2/§2.2).
    Overlapping ranges on one file are LEGAL (the closed permissive decision).
    The OPT-IN expect check fails ⇒ REFUSE naming label + substring."""
    label, rel = row["label"], row["file"]
    path = resolve(repo, rel, label)
    if not os.path.exists(path):
        raise SnapshotError(
            f"{label!r}: file {rel!r} does not resolve under the root "
            "(anchors are relative to it; --root names it explicitly for "
            "anchored files outside a git repository)"
        )
    with open(path, encoding="utf-8") as fh:
        lines = fh.read().splitlines()
    start, end = row["start"], row["end"]
    if start > len(lines):
        raise SnapshotError(
            f"{label!r}: range {start}-{end} starts past the file's EOF "
            f"({len(lines)} lines) — a stale anchor; the hand copies clamped "
            "this silently, the committed tool refuses"
        )
    body = lines[start - 1 : end]
    if "expect" in row and row["expect"] not in "\n".join(body):
        raise SnapshotError(
            f"{label!r}: expect {row['expect']!r} not in the vendored range "
            f"{rel}:{start}-{end} — the anchor is stale (label fidelity, "
            "the proposal's §2.3 check)"
        )
    return body


def build_snapshot(run_dir, repo, explicit_root=False):
    registry = load_registry(run_dir)
    stem = _artifact_stem(run_dir)
    regenerate = f"{TOOL_ARGV} {os.path.abspath(run_dir)}"
    out = [
        f"# Verification snapshot — {stem}",
        "",
        "Vendored verbatim from the working tree by the committed tool.",
    ]
    if explicit_root:
        # no commit vouches for this text, so each anchored file's digest does
        regenerate += f" --root {os.path.abspath(repo)}"
        out.append(
            "Anchors resolve under "
            f"{os.path.abspath(repo)} (given with --root: not a repository, so "
            "no commit identifies the text; the digests below do):"
        )
        for rel in sorted({row["file"] for row in registry}):
            with open(resolve(repo, rel, rel), "rb") as fh:
                digest = hashlib.sha256(fh.read()).hexdigest()
            out.append(f"sha256 {digest}  {rel}")
    out.append(f"Regenerate: {regenerate}")
    out.append("")
    for row in registry:
        body = vendor(repo, row)
        out.append(f"## {row['label']}")
        out.append(f"### {row['file']}:{row['start']}-{row['end']}")
        out.append("```")
        out.extend(body)
        out.append("```")
        out.append("")
    return "\n".join(out)


def main(argv=None):
    import argparse

    ap = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    ap.add_argument("run_dir", help="the run dir (authority/anchors.json)")
    ap.add_argument(
        "--root",
        default="",
        help="the directory the anchors' file paths are relative to, for "
        "anchored files outside any git repository (its absence keeps the "
        "old rule: the repo root above the run dir)",
    )
    args = ap.parse_args(argv)
    explicit = bool(args.root)
    repo = os.path.abspath(args.root) if explicit else _repo_root(args.run_dir)
    if repo is None:
        print(
            "error: no repo root found above the run dir — pass --root <dir> "
            "when the anchored files live outside a git repository",
            file=sys.stderr,
        )
        return 2
    if explicit and not os.path.isdir(repo):
        print(f"error: --root {repo!r} is not a directory", file=sys.stderr)
        return 2
    try:
        text = build_snapshot(args.run_dir, repo, explicit)
        dest = os.path.join(args.run_dir, "authority", "verification-snapshot.md")
        with open(dest, "w", encoding="utf-8") as fh:
            fh.write(text)
        print(f"snapshot written: {dest}")
        return 0
    except SnapshotError as e:
        print(f"error: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
