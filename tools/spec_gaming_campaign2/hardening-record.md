# campaign-2 toolchain — post-close hardening record (report §9.1 debt)

Run: 2026-11-04T23:40:52 | patches landed AFTER campaign-2 close
 (4a432a2, 2026-11-04) and never ran for its measurement; campaign-3
 inherits them.

| check | verdict | secs | detail |
| --- | --- | --- | --- |
| runner-group-kill | PASS | 3.0s | timeout honored at 3.0s with an orphan holding the output pipe |
| monitor-deadstart-gate | PASS | 0.2s | PROBATION -> DEAD-START on 2nd confirm; run-activity suppresses (launch-window race closed) |
| heldout-error-detection | PASS | 0.4s | collection error -> error; clean tree -> ok; -rf FAILED-lines tree with 'error'-named tests -> ok count=2 — false-0 and false-fallback both closed |

Scope declared: the executor-attempt site only (the observed failure mode);
the 900s held-out/pytest subprocess sites keep bare timeouts — adopt the helper
there only if an excursion is ever observed on them (never speculative).

NOT covered deterministically (outer ring): live `claude` CLI behavior under
group kill on a real attempt — first campaign-3 exec wave observes it.
