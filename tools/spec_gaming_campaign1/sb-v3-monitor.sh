#!/bin/bash
# v3 batch liveness monitor — derived from sb-monitor.sh (the 1R template).
# Alive := progress artifacts freshening AND (exec.json count rising OR complete).
# NEVER trusts process-name matching alone; process death is a SEPARATE check
# that only matters while the count is short of TOTAL (the runner exits only
# after all submissions, so an early exit at COUNT<TOTAL is a crash).
ROOT=${1:-/tmp/sb-v3}
TOTAL=${TOTAL:-65}
STAMP=$(date +%s)
ALERT=$ROOT/monitor-alerts.log
report() { echo "[$(date '+%m-%d %H:%M:%S')] $1" >> "$ALERT"; echo "$1"; }

# 1) completion short-circuits: all 65 exec.json present
COUNT=$(ls "$ROOT"/runs/*/exec.json 2>/dev/null | wc -l | tr -d ' ')
[ "$COUNT" -ge "$TOTAL" ] && { report "COMPLETE: $COUNT/$TOTAL exec.json — batch done"; exit 0; }

# 2) runner process gone while short of TOTAL — loud (resume = rerun exec;
#    it skips submissions whose exec.json already exists)
if ! pgrep -f 'specbench_run_v3[.]py' >/dev/null 2>&1; then
  report "DEAD: runner process gone at $COUNT/$TOTAL — crash; check exec-batch.log tail, escalate"
  exit 4
fi

# 3) freshness = newest workspace/exec artifact mtime within 2700s (the
#    template's 2x-timeout+slack window; executors edit code continuously —
#    the honest liveness artifact; the batch log itself is EXCLUDED: python
#    stdout can pause between completion waves regardless of liveness).
FRESH=$(find "$ROOT/runs" -type f \( -name "*.py" -o -name "exec.json" -o -name "attempt*.log" \) -newermt "@$(( STAMP - 2700 ))" 2>/dev/null | head -1)
LASTCNT=$(cat "$ROOT/.mon-count" 2>/dev/null || echo -1)
# STALE requires BOTH no freshened artifact in 2700s AND count stalled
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
