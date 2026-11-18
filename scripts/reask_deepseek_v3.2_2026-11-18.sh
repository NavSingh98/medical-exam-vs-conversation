#!/bin/bash
# PAID: re-ask DeepSeek V3.2's failed MedQA requests (rule decided 2026-11-18), identical settings, by
# copy-and-resume. Up to 3 rounds; waits 5 minutes between rounds. Never modifies the original run.
# Usage: scripts/reask_deepseek_v3.2_2026-11-18.sh <log_file>
LOG="$1"
EVALS=~/medbench-project/medmarks/environments/medqa/outputs/evals/medqa--deepseek--deepseek-v3.2
ORIG="$EVALS/6dcd26fe"
COPY="$EVALS/6dcd26fe_reask"
cd ~/medbench-project/medmarks || exit 1
for round in 1 2 3; do
  out=$(python3 -I ../scripts/reask_failed.py "$ORIG" "$COPY")
  echo "$(date -u +%FT%TZ) round $round prepare: $out" >> "$LOG"
  n=$(echo "$out" | grep -o 'TO_REASK=[0-9]*' | cut -d= -f2)
  if [[ "$n" == "0" ]]; then echo "$(date -u +%FT%TZ) nothing left to re-ask" >> "$LOG"; break; fi
  if [[ $round -gt 1 ]]; then echo "$(date -u +%FT%TZ) waiting 5 min before round $round" >> "$LOG"; sleep 300; fi
  echo "$(date -u +%FT%TZ) round $round START ($n questions)" >> "$LOG"
  MEDARC_INCLUDE_USAGE=true HF_DATASETS_OFFLINE=1 HF_HUB_OFFLINE=1 \
    uv run medarc-eval medqa -m deepseek/deepseek-v3.2 -b https://openrouter.ai/api/v1 -k OPENROUTER_API_KEY \
    -n 1273 -r 1 -c 4 \
    --sampling-args '{"reasoning": {"enabled": true}, "provider": {"order": ["gmicloud"], "allow_fallbacks": false, "quantizations": ["fp8"]}}' \
    --resume "$COPY" >> "$LOG.round$round" 2>&1
  echo "$(date -u +%FT%TZ) round $round END exit $?" >> "$LOG"
done
python3 -I -c 'import json,sys; rows=[json.loads(l) for l in open(sys.argv[1])]; print("FINAL rows", len(rows), "still failed", sum(1 for r in rows if r.get("error")))' "$COPY/results.jsonl" >> "$LOG"
echo "$(date -u +%FT%TZ) DONE" >> "$LOG"
