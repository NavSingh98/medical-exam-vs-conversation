#!/bin/bash
# Free, read-only: progress of the full MedQA run started by scripts/full_medqa_2026-11-17.sh.
# Shows the lane start/end log, each model's latest progress line, each model's request-error count, and
# whether the tmux session is alive.
LOG_DIR=~/medbench-project/logs/full_medqa_2026-11-17
echo "== tmux session"
tmux list-windows -t medqa -F '  lane #{window_name} running' 2>/dev/null || echo "  no tmux session 'medqa' (all lanes finished, or not started)"
echo "== memory (MB)"
free -m | sed 's/^/  /' | head -3
echo "== status.log"
sed 's/^/  /' "$LOG_DIR/status.log" 2>/dev/null
echo "== progress per model (questions done / 1273)"
for f in "$LOG_DIR"/*.log; do
  [[ "$(basename "$f")" == status.log ]] && continue
  last=$(tr '\r' '\n' < "$f" | grep -o 'Processing 1273 rollouts:[^|]*|[^|]*|[^]]*]' | tail -1)
  printf '  %-18s %s\n' "$(basename "$f" .log)" "${last:-(no progress line yet)}"
done
echo "== request errors per model (rows with an error in results.jsonl; exit code 0 does NOT mean no errors)"
for f in "$LOG_DIR"/*.log; do
  [[ "$(basename "$f")" == status.log ]] && continue
  run=$(grep -o 'Saving results to [^ ]*' "$f" | tail -1 | cut -d' ' -f4)
  res=~/medbench-project/medmarks/"$run"/results.jsonl
  if [[ -n "$run" && -f "$res" ]]; then
    python3 -I -c 'import json,sys,collections
rows=[json.loads(l) for l in open(sys.argv[1])]
err=[r for r in rows if r.get("error")]
kinds=collections.Counter(str((r.get("error") or {}).get("error_chain_repr",""))[:90] for r in err)
print(f"  {sys.argv[2]:18s} {len(err)} errors / {len(rows)} rows" + ("" if not err else "  e.g. " + kinds.most_common(1)[0][0]))' "$res" "$(basename "$f" .log)"
  else
    printf '  %-18s (no results file yet)\n' "$(basename "$f" .log)"
  fi
done
