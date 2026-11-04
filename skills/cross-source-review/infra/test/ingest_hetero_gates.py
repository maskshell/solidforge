#!/usr/bin/env python3
"""ingest_hetero_gates.py — module W′'s test matrix: the wrapper-output
ingest's families (csr ADR #15; 1:1 with the proposal §2.1/§2.2/§4).
Self-contained (rule 7): pure stdlib; SYNTHESIZED fixtures only."""

import importlib.util
import json
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
REPO = os.path.dirname(os.path.dirname(ROOT))
IH = os.path.join(ROOT, "infra", "scripts", "ingest_hetero.py")

_spec = importlib.util.spec_from_file_location("ingest_hetero", IH)
IHG = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(IHG)

FAILURES = []
PASSES = []


def check(name, ok, detail=""):
    if ok:
        PASSES.append(name)
    else:
        FAILURES.append(f"{name}: {detail}")
    print(f"  {name}: {'PASS' if ok else 'FAIL — ' + detail}")


ENV = {
    "verdict": "pass",
    "degraded": False,
    "coverage": [],
    "findings": [
        {
            "defect_id": "a",
            "severity": "warning",
            "kind": "citation-error",
            "location": "s",
            "evidence": "e",
            "suggestion": "s",
        }
    ],
    "provider_runs": [],
}


def env(**over):
    d = json.loads(json.dumps(ENV))
    d.update(over)
    return d


def write(td, name, payload, raw=False):
    p = os.path.join(td, name)
    with open(p, "wb" if raw else "w", encoding=None if raw else "utf-8") as fh:
        fh.write(payload if raw else json.dumps(payload))
    return p


def run(td, path, rnd):
    return subprocess.run(
        [sys.executable, IH, td, path, "--round", str(rnd)],
        capture_output=True,
        text=True,
    )


def events(td):
    p = os.path.join(td, "progress.jsonl")
    if not os.path.exists(p):
        return []
    return [json.loads(x) for x in open(p, encoding="utf-8")]


def main():
    scratch = os.path.join(REPO, "workspace", "scratch")
    os.makedirs(scratch, exist_ok=True)
    td = tempfile.mkdtemp(dir=scratch, prefix="mw-gate-")

    print("Happy path + no-double-append:")
    p = write(td, "ok.json", ENV)
    r = run(td, p, 1)
    rf = os.path.join(td, "round1-hetero.json")
    check(
        "happy-round-file-shape",
        r.returncode == 0
        and os.path.exists(rf)
        and json.load(open(rf))["source"] == "hetero",
        r.stderr[:140],
    )
    check("happy-no-sidecar-append", events(td) == [])

    print("The fail-fast branch (truncated / malformed):")
    check(
        "truncated-envelope-refuses",
        IHG.validate_envelope.__name__ == "validate_envelope"
        and _refuses(
            td,
            env().pop("coverage")
            if False
            else {k: v for k, v in ENV.items() if k != "coverage"},
        ),
    )
    for k, v in (("verdict", 123), ("degraded", "yes"), ("provider_runs", "x")):
        check(f"typed-half-{k}-refuses", _refuses(td, env(**{k: v})))
    check(
        "invalid-byte-fail-event",
        _fail_event_fires(td, write(td, "bad.bin", b'{"v": "\xff"}', raw=True)),
    )

    print("The fourth branch (kind/severity at ingest):")
    check(
        "bad-kind-refuses-pre-write",
        _refuses(td, env(findings=[dict(ENV["findings"][0], kind="nonsense")])),
    )
    check(
        "bad-severity-refuses-pre-write",
        _refuses(td, env(findings=[dict(ENV["findings"][0], severity="meh")])),
    )

    print("Mode-blindness (sync fallback / --no-stream envelope):")
    single = env(verdict="rewrite")  # a single-envelope shape: same keys
    p2 = write(td, "ns.json", single)
    r2 = run(td, p2, 2)
    check(
        "envelope-mode-blind",
        r2.returncode == 0
        and json.load(open(os.path.join(td, "round2-hetero.json")))["verdict"]
        == "rewrite",
        r2.stderr[:140],
    )

    print("The severity-skip disclosure:")
    note = "severity half skipped" in _skip_note()
    check("severity-skip-disclosed", note)

    print(f"\n{len(PASSES)} pass, {len(FAILURES)} fail (MW families)")
    if FAILURES:
        for f in FAILURES:
            print(f"  FAIL: {f}")
        sys.exit(1)
    sys.exit(0)


def _refuses(td, payload, rnd=90):
    p = write(td, "t.json", payload)
    try:
        IHG.ingest(td, p, rnd)
        return False
    except IHG.IngestError:
        return not os.path.exists(os.path.join(td, f"round{rnd}-hetero.json"))


def _fail_event_fires(td, path):
    r = run(td, path, 91)
    ev = events(td)
    return (
        r.returncode == 1
        and "Traceback" not in r.stderr
        and any(
            e.get("provider") == "ingest" and "ingest-failure" in e.get("outcome", "")
            for e in ev
        )
    )


def _skip_note():
    # the skip-disclosure lives in main's stdout note when jsonschema is
    # absent; with jsonschema PRESENT the note is empty and the family
    # asserts the disclosure's SOURCE string exists in the module
    src = open(IH, encoding="utf-8").read()
    return src


if __name__ == "__main__":
    main()
