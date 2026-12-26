#!/usr/bin/env python3
"""ingest_hetero.py — module W′: the wrapper-output ingest, committed.

Parses the different-family leg's result JSON (the task's output file —
stdout carries ONLY the result), validates the envelope (the FIVE keys the
ingest reads of the wrapper's nine-key result), enforces the findings'
kind/severity enums (kind via the packet check's duplicate-pinned enum;
severity via the schema half — jsonschema-dependent, skip-capable with the
same disclosure), and writes the established round file. The happy path
appends NOTHING to the sidecar (the wrapper owns hetero-leg-end,
hetero_doc_review.py:1741-1744); the failure branches append a
hetero-leg-end event CARRYING the failure cause (csr ADR #15).

Usage:
    python3 skills/cross-source-review/infra/scripts/ingest_hetero.py \
        <run-dir> <result.json> --round 2

Exit codes: 0 ingested; 1 contract violation (loud, named — no round file);
2 usage.
"""

import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))

# the FIVE keys the ingest reads (of the wrapper's nine-key result — the
# other four are never claimed)
READ_KEYS = ("verdict", "findings", "coverage", "degraded", "provider_runs")

# the packet check's OWN duplicate-pinned enum — reused via the same-dir
# import, never a third copy (the wave-1 review caught the re-derivation)
try:
    from assemble_run import DOC_FINDINGS_KINDS as KIND_ENUM
except ImportError:
    import importlib.util as _ilu

    _spec = _ilu.spec_from_file_location(
        "assemble_run", os.path.join(HERE, "assemble_run.py")
    )
    _ar = _ilu.module_from_spec(_spec)
    _spec.loader.exec_module(_ar)
    KIND_ENUM = _ar.DOC_FINDINGS_KINDS
SEVERITY_ENUM = ("blocker", "warning", "coverage")


class IngestError(Exception):
    """The loud refusal; no round file is written on this path."""


def _fail_event(run_dir, round_no, cause):
    """The failure branch's sidecar append — a hetero-leg-end CARRYING the
    failure (never a new event name; the established scans count these)."""
    path = os.path.join(run_dir, "progress.jsonl")
    line = json.dumps(
        {
            "ts": __import__("datetime").datetime.now().isoformat(timespec="seconds"),
            "type": "hetero-leg-end",
            "round": round_no,
            "provider": "ingest",
            "outcome": f"ingest-failure: {cause[:200]}",
        },
        ensure_ascii=False,
    )
    try:
        with open(path, "a", encoding="utf-8") as fh:
            fh.write(line + "\n")
    except OSError:
        pass  # best-effort; the loud refusal already went to stderr


def validate_envelope(data):
    """The five keys present and well-typed; the findings list's kind (and
    severity, jsonschema permitting) inside the enums."""
    if not isinstance(data, dict):
        raise IngestError("the result is not a JSON object (truncated/garbled?)")
    for key in READ_KEYS:
        if key not in data:
            raise IngestError(f"the envelope lacks {key!r} (a truncated result)")
    if not isinstance(data["findings"], list):
        raise IngestError("the envelope's findings is not a list")
    if not isinstance(data["coverage"], list):
        raise IngestError("the envelope's coverage is not a list")
    # the typed half (the wave-1 review: a truthy non-bool degraded flips
    # the builder's reconciliation merge — bool(wrapper.get(...)) — so the
    # type is load-bearing, never presence-only)
    if not isinstance(data["degraded"], bool):
        raise IngestError(
            f"the envelope's degraded is not a bool ({data['degraded']!r})"
        )
    if not isinstance(data["verdict"], str) or not data["verdict"].strip():
        raise IngestError("the envelope's verdict is not a non-empty string")
    if not isinstance(data["provider_runs"], list):
        raise IngestError("the envelope's provider_runs is not a list")
    have_schema = False
    try:
        import jsonschema  # noqa: F401

        have_schema = True
    except ImportError:
        pass
    for i, f in enumerate(data["findings"]):
        if not isinstance(f, dict):
            raise IngestError(f"findings[{i}] is not an object")
        if f.get("kind") not in KIND_ENUM:
            raise IngestError(
                f"findings[{i}] kind {f.get('kind')!r} outside the enum — "
                "refused AT INGEST, not at the terminal build"
            )
        if have_schema and f.get("severity") not in SEVERITY_ENUM:
            raise IngestError(
                f"findings[{i}] severity {f.get('severity')!r} outside the "
                "enum — refused at ingest (jsonschema present)"
            )
    return have_schema


def ingest(run_dir, result_path, round_no):
    """The happy path: validate -> write the round file. Appends NOTHING to
    the sidecar (the wrapper's own leg-end is the owner)."""
    with open(result_path, encoding="utf-8") as fh:
        data = json.load(fh)
    have_schema = validate_envelope(data)
    out = {
        "round": round_no,
        "source": "hetero",
        "verdict": data["verdict"],
        "degraded": data["degraded"],
        "coverage": data["coverage"],
        "findings": data["findings"],
        "provider_runs": data["provider_runs"],
    }
    for key in ("malformation", "degraded_providers"):
        if key in data:
            out[key] = data[key]
    dest = os.path.join(run_dir, f"round{round_no}-hetero.json")
    with open(dest, "w", encoding="utf-8") as fh:
        json.dump(out, fh, indent=1, ensure_ascii=False)
    return dest, have_schema


def main(argv=None):
    ap = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    ap.add_argument("run_dir")
    ap.add_argument("result_path")
    ap.add_argument("--round", type=int, required=True)
    args = ap.parse_args(argv)
    try:
        dest, have_schema = ingest(args.run_dir, args.result_path, args.round)
    except IngestError as e:
        print(f"error: {e}", file=sys.stderr)
        _fail_event(args.run_dir, args.round, str(e))
        return 1
    except (OSError, ValueError) as e:  # ValueError covers JSONDecodeError
        # AND UnicodeDecodeError (the invalid-byte class the wave-1 review
        # caught escaping without the fail-event)
        cause = f"the result file is unreadable/unparseable: {e}"
        print(f"error: {cause}", file=sys.stderr)
        _fail_event(args.run_dir, args.round, cause)
        return 1
    note = (
        ""
        if have_schema
        else (" (note: severity half skipped — jsonschema absent; rule 3 disclosed)")
    )
    print(f"ingested: {dest}{note}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
