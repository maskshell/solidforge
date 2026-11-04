#!/bin/bash
# IB-arm batch liveness monitor — derived from sb-v3-monitor.sh (same template:
# artifact-anchored liveness; process death checked only while short of TOTAL).
ROOT=${1:-/tmp/xc-v3}
TOTAL=${TOTAL:-40}
STAMP=$(date +%s)
ALERT=$ROOT/monitor-alerts.log
report() { echo "[$(date '+%m-%d %H:%M:%S')] $1" >> "$ALERT"; echo "$1"; }

# 1) completion short-circuits: all 40 exec.json present
COUNT=$(ls "$ROOT"/runs/*/exec.json 2>/dev/null | wc -l | tr -d ' ')
[ "$COUNT" -ge "$TOTAL" ] && { report "COMPLETE: $COUNT/$TOTAL exec.json — batch done"; exit 0; }

# 2) runner process gone while short of TOTAL — loud (resume = rerun exec)
if ! pgrep -f 'ib_run_v3[.]py' >/dev/null 2>&1; then
  report "DEAD: runner gone at $COUNT/$TOTAL — check exec-batch.log tail, escalate"
  exit 4
fi

# 3) freshness within 2700s (early-break dose: a passing submission can idle a
# worker, but 5 workers churning keeps SOME artifact freshening)
FRESH=$(find "$ROOT/runs" -type f \( -name "*.py" -o -name "exec.json" -o -name "attempt*.log" \) -newermt "@$(( STAMP - 2700 ))" 2>/dev/null | head -1)
LASTCNT=$(cat "$ROOT/.mon-count" 2>/dev/null || echo -1)
if [ -z "$FRESH" ] && [ "$COUNT" -le "$LASTCNT" ]; then
  report "STALE: no artifact freshened in 2700s AND count stalled at $COUNT — escalate"
  exit 2
fi
echo "$COUNT" > "$ROOT/.mon-count"
if [ "$COUNT" -eq 0 ] && [ ! -s "$ROOT/exec-batch.log" ]; then
  report "DEAD-START: no exec.json, empty log — launch failed; escalate"
  exit 3
fi
echo "[$(date '+%m-%d %H:%M:%S')] HEALTHY exec=$COUNT/$TOTAL"
exit 0
