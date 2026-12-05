#!/usr/bin/env python3
"""plan_queue init echoes the tracking policy (ruling 2 of
docs/fast-gate-open-items-decision.md, ADOPTED 2026-12-04).

The trio's tracking policy is documented in references/plan-driven-mode.md
(§ Tracking policy) and echoed by `plan_queue.py init` as the
`tracking_policy` JSON FIELD — deliberately a field, not a stdout line:
init's output is machine-parsed (json.loads on stdout), and a stray line
would break every consumer (the orchestrator's own post-init summary check
included).

Cases:
  1. init stdout parses as JSON and carries `tracking_policy`;
  2. the policy names BOTH halves of the layering (plan/queue tracked;
     runs/ gitignored by design + the explicit docs/ durable copy);
  3. a SECOND init (the faithful-resume merge path — init is merge not
     replace) still carries the field (the echo is unconditional).

Run: python3 infra/test/plan_queue_tracking_policy.py
"""

import json
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPTS = os.path.normpath(os.path.join(HERE, "..", "scripts"))
PLAN_QUEUE = os.path.join(SCRIPTS, "plan_queue.py")

QUEUE_MD = """---
queue_version: v1
frozen_at: 2026-12-04
plan_ref: docs/plan.md
authority_chain:
  - docs/plan.md
status: frozen
---

# Plan Queue — tracking policy echo

## Summary (checkpoint view)

one item, minimal fixture.

## Items

```json
[
  {
    "seq": 0,
    "item_id": "Coder-A",
    "title": "fixture item",
    "scope": "minimal",
    "source_location": "plan.md §1",
    "depends_on": [],
    "dod_ref": "inline: tests pass",
    "parallel_group": "wave-1"
  }
]
```
"""


def init_run(cwd):
    return subprocess.run(
        [sys.executable, PLAN_QUEUE, "init", "--queue-ref", "queue.queue.md"],
        cwd=cwd,
        capture_output=True,
        text=True,
        timeout=60,
    )


def main():
    failures = []
    d = tempfile.mkdtemp(prefix="pdsmoke_tq_")
    with open(os.path.join(d, "queue.queue.md"), "w") as fh:
        fh.write(QUEUE_MD)

    p = init_run(d)
    if p.returncode != 0:
        failures.append(f"init exited {p.returncode}: {p.stderr[:200]}")
        _finish(failures)
    try:
        out = json.loads(p.stdout)
    except Exception as e:
        failures.append(
            f"init stdout is not pure JSON (a stdout line would "
            f"break consumers): {e}; head={p.stdout[:120]!r}"
        )
        _finish(failures)

    policy = out.get("tracking_policy", "")
    if not policy:
        failures.append("init output carries no tracking_policy field")
    if "TRACKED" not in policy:
        failures.append(f"policy does not name the tracked half: {policy!r}")
    if "gitignored" not in policy or "runs/" not in policy:
        failures.append(f"policy does not name the ignored half (runs/): {policy!r}")
    if "docs/" not in policy:
        failures.append(f"policy does not name the durable-copy path: {policy!r}")

    # case 3: faithful-resume init still echoes
    p2 = init_run(d)
    if p2.returncode != 0:
        failures.append(f"second init exited {p2.returncode}: {p2.stderr[:200]}")
    else:
        out2 = json.loads(p2.stdout)
        if not out2.get("tracking_policy"):
            failures.append("faithful-resume init lost the tracking_policy echo")

    _finish(failures)


def _finish(failures):
    if failures:
        print("plan_queue tracking policy: FAIL")
        for f in failures:
            print(f"  - {f}")
        sys.exit(1)
    print(
        "plan_queue tracking policy: PASS (init echoes the policy as a JSON "
        "field; stdout stays pure JSON; faithful-resume init echoes too)"
    )


if __name__ == "__main__":
    main()
