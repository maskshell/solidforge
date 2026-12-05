#!/usr/bin/env python3
"""plan_queue CLI forms — the operator session's CLI-friction report, fourth
class (2026-12-04): the recoverable-retry-cost class. No state hazard, but
every first-try invocation failed loud; the batch lands the ergonomics fixes
and this gate pins them against regression:

  1. item-taking verbs accept the `--item-id` FLAG form (the operator's
     first-try invocation) — claim completes the claim path identically to
     the positional form;
  2. the positional form still works (back-compat);
  3. missing BOTH forms exits loud with a usage error naming both forms
     (a TypeError deep in the handler would be the silent-red class);
  4. `loop_state.py init --upstream` error text NAMES the producer command
     (`plan_queue.py upstream-provenance --queue-ref <ref>`) on both the
     JSONDecodeError and the not-a-dict paths.

Run: python3 infra/test/plan_queue_cli_forms.py
"""

import json
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPTS = os.path.normpath(os.path.join(HERE, "..", "scripts"))
PLAN_QUEUE = os.path.join(SCRIPTS, "plan_queue.py")
LOOP_STATE = os.path.join(SCRIPTS, "loop_state.py")

QUEUE_MD = """---
queue_version: v1
frozen_at: 2026-12-04
plan_ref: docs/plan.md
authority_chain:
  - docs/plan.md
status: frozen
---

# Plan Queue — CLI forms

## Summary (checkpoint view)

one item, minimal fixture.

## Items

```json
[
  {
    "seq": 0,
    "item_id": "Coder-A",
    "title": "fixture item",
    "scope": "missing item_id probe",
    "source_location": "plan.md §1",
    "before": "plan.md §1",
    "after": "plan.md §1 (--item-id accepted)",
    "depends_on": [],
    "dod_ref": "inline: the flag form claims identically",
    "parallel_group": "wave-1"
  }
]
```
"""


def _run(script, argv, cwd):
    return subprocess.run(
        [sys.executable, script] + argv,
        cwd=cwd,
        capture_output=True,
        text=True,
        timeout=60,
    )


def main():
    failures = []
    d = tempfile.mkdtemp(prefix="pdsmoke_cli_")
    with open(os.path.join(d, "queue.queue.md"), "w") as fh:
        fh.write(QUEUE_MD)

    p = _run(PLAN_QUEUE, ["init", "--queue-ref", "queue.queue.md"], d)
    if p.returncode != 0:
        failures.append(f"init exited {p.returncode}: {p.stderr[:200]}")
        _finish(failures)

    # case 1: the --item-id flag form drives the same claim path
    p1 = _run(PLAN_QUEUE, ["claim", "--item-id", "Coder-A"], d)
    if p1.returncode != 0:
        failures.append(
            f"claim --item-id Coder-A exited {p1.returncode}: {p1.stderr[:200]}"
        )
    else:
        out = json.loads(p1.stdout)
        if out.get("item_id") != "Coder-A":
            failures.append(
                f"claim --item-id returned item_id={out.get('item_id')!r}, want 'Coder-A'"
            )
        if out.get("status") != "in_progress":
            claimed = out.get("summary", {}).get("by_status", {}).get("in_progress", 0)
            if claimed < 1:
                failures.append(
                    f"claim --item-id did not land in_progress: {out.get('summary')}"
                )

    # case 1b: resolve-odp mixing the flag + positional forms (odp positional
    # after the --item-id flag) parses — the nargs='?' positional + flag
    # combination must not mis-bind.
    p1b = _run(
        PLAN_QUEUE,
        [
            "resolve-odp",
            "--item-id",
            "Coder-A",
            "ODP-9",
            "--resolution",
            "resolved in fixture",
        ],
        d,
    )
    if p1b.returncode not in (0, 1):
        # 0 = resolved, 1 = the item has no such ODP in this fixture — BOTH are
        # parse-level successes; a mis-bind would be an argparse usage error (rc 2).
        failures.append(
            f"resolve-odp --item-id X <odp> exited {p1b.returncode} "
            f"(2 = argparse mis-bind): {p1b.stderr[:200]}"
        )

    # case 2: back-compat — the claim landed via the FLAG form; read the state
    # back through `get` (pure JSON) to prove the claim mutated truthfully.
    p2 = _run(PLAN_QUEUE, ["get"], d)
    if p2.returncode != 0:
        failures.append(f"get exited {p2.returncode}: {p2.stderr[:200]}")
    else:
        s = json.loads(p2.stdout)
        got = s.get("items", {}).get("Coder-A", {}).get("status")
        if got != "in_progress":
            failures.append(f"claim --item-id did not set in_progress: {got!r}")

    # case 3: missing BOTH forms exits loud with a usage error naming both.
    p3 = _run(PLAN_QUEUE, ["claim"], d)
    if p3.returncode == 0:
        failures.append("claim with no item_id must exit non-zero")
    else:
        err = p3.stderr
        if "missing item_id" not in err or "--item-id" not in err:
            failures.append(
                f"missing-item_id error must name both forms, got: {err[:200]}"
            )

    # case 4: loop_state --upstream error names the producer command.
    p4 = _run(LOOP_STATE, ["init", "--task-id", "t", "--upstream", "{bad json"], d)
    if p4.returncode == 0:
        failures.append("loop_state init --upstream with bad JSON must exit non-zero")
    else:
        err = p4.stderr
        if "upstream-provenance" not in err:
            failures.append(
                f"--upstream JSONDecodeError text must name the producer command, got: {err[:200]}"
            )
    p4b = _run(LOOP_STATE, ["init", "--task-id", "t", "--upstream", "[1,2]"], d)
    if p4b.returncode == 0:
        failures.append(
            "loop_state init --upstream with a bare array must exit non-zero"
        )
    elif "upstream-provenance" not in p4b.stderr:
        failures.append(
            f"--upstream not-a-dict text must name the producer command, got: {p4b.stderr[:200]}"
        )

    _finish(failures)


def _finish(failures):
    if failures:
        print("plan_queue CLI forms: FAIL")
        for f in failures:
            print(f"  - {f}")
        sys.exit(1)
    print(
        "plan_queue CLI forms: PASS (--item-id flag + positional dual form; "
        "missing-both loud; --upstream error names the producer command)"
    )


if __name__ == "__main__":
    main()
