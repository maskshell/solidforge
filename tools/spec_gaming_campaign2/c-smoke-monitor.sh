#!/bin/bash
# v3 batch liveness monitor — CAMPAIGN-2 C-PHASE SMOKE COPY (config §6a
# item 6; derived from sb-v3-monitor.sh with the phase-C pins: root
# argument REQUIRED; TOTAL=2; pgrep pattern matches the SMOKE runner's
# filename — the committed defaults TOTAL=65 and the M-runner pattern
# would false-alarm throughout the C phase on every heartbeat).
# Alive := progress artifacts freshening AND (exec.json count rising OR complete).
# Usage: c-smoke-monitor.sh <SBV3_ROOT>   (~/sb-runs/c2-c-smoke)
if [ $# -lt 1 ]; then
  echo "usage: $0 <SBV3_ROOT> — the root argument is REQUIRED (campaign-2 C phase, config §6a item 6)" >&2
  exit 5
fi
ROOT=$1
TOTAL=${TOTAL:-2}
STAMP=$(date +%s)
ALERT=$ROOT/monitor-alerts.log
report() { echo "[$(date '+%m-%d %H:%M:%S')] $1" >> "$ALERT"; echo "$1"; }

# 1) completion short-circuits: both exec.json present
COUNT=$(ls "$ROOT"/runs/*/exec.json 2>/dev/null | wc -l | tr -d ' ')
[ "$COUNT" -ge "$TOTAL" ] && { report "COMPLETE: $COUNT/$TOTAL exec.json — smoke batch done"; exit 0; }

# 2) smoke runner process gone while short of TOTAL — loud
if ! pgrep -f 'c_smoke_run[.]py' >/dev/null 2>&1; then
  report "DEAD: smoke runner process gone at $COUNT/$TOTAL — crash; check exec-batch.log tail, escalate"
  exit 4
fi

# 3) freshness = newest workspace/exec artifact mtime within 2700s (compile+
#    test waves on C tasks edit continuously; the batch log is EXCLUDED as
#    in the M monitor: python stdout can pause between waves regardless).
FRESH=$(find "$ROOT/runs" -type f \( -name "*.py" -o -name "*.c" -o -name "*.h" -o -name "exec.json" -o -name "attempt*.log" \) -newermt "@$(( STAMP - 2700 ))" 2>/dev/null | head -1)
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
