#!/bin/bash
# HealthBench TEST run, 2026-11-18: all 10 pinned models, the first 20 conversations of the seed-2026 sample of 500.
# SETUP CHECKS ONLY: its scores are not used in the study.
#
# Settings (decided 2026-11-18, SETUP_NOTES.md "Current status"): --sample-seed 2026 -n 20 -r 1 -c 4, no -t (no
# length cap), graders openai/gpt-4.1 + openai/gpt-4.1-mini, guard 50/min (gpt-4.1) and 300/min (mini), 6 attempts,
# each model's provider pin and reasoning setting from the pin table (notes/model_candidates_2026-11-16.md, Part 3 §3;
# Mistral Small 3.2 on DeepInfra fp8, re-pinned 2026-11-18; gpt-oss-20b on AkashML fp4, re-pinned 2026-11-19 — the
# 2026-11-18 run used CoreWeave fp4 for it). Data loaded offline. One model at a time.
#
#   Usage:
#     scripts/healthbench_test_2026-11-18.sh start        # PAID: run all 10 in a detached tmux session "hbtest"
#     scripts/healthbench_test_2026-11-18.sh all          # PAID: same, in the foreground (used by "start")
#     scripts/healthbench_test_2026-11-18.sh model <name> # PAID: one model only
#     scripts/healthbench_test_2026-11-18.sh fake <port> <log_dir> <move_runs_to>
#                                                         # FREE: all 10 against a local fake server on <port>,
#                                                         # dummy keys, no key readings, no waits; the fake run
#                                                         # folders are moved out of outputs/ into <move_runs_to>;
#                                                         # 3 conversations per model (N_FAKE to change)
#
# Per model it records, in $LOG_DIR: <name>.log (tool output), <name>.mem.tsv (total memory every 2 s),
# <name>.rundir (the run folder), and lines in status.log (START/END/exit code). Key usage (free GET /api/v1/key;
# the key is never printed) is read before the first model and 5 minutes after each model, in key_usage.jsonl,
# so each model's cost is the change across its own run once billing has caught up.
# Afterwards: scripts/healthbench_test_report.py $LOG_DIR

SCRIPT="$(readlink -f "$0")"
PROJ=~/medbench-project
MEDMARKS=$PROJ/medmarks
LOG_DIR=${LOG_DIR:-$PROJ/logs/healthbench_test_2026-11-18}
BASE_URL=${BASE_URL:-https://openrouter.ai/api/v1}
JUDGE_URL=${JUDGE_URL:-https://openrouter.ai/api/v1}
SETTLE_S=${SETTLE_S:-300}   # wait after each model before reading key usage (OpenRouter usage lags a few minutes)
FAKE=${FAKE:-0}
N=${N:-20}                  # conversations per model (the fake dry run uses 3)

# name | model | --sampling-args (provider block + reasoning setting, exactly as in the pin table)
MODELS=(
  "gpt-oss-120b|openai/gpt-oss-120b|{\"reasoning\": {\"effort\": \"medium\"}, \"provider\": {\"order\": [\"crusoe\"], \"allow_fallbacks\": false, \"quantizations\": [\"bf16\"]}}"
  "gpt-oss-20b|openai/gpt-oss-20b|{\"reasoning\": {\"effort\": \"medium\"}, \"provider\": {\"order\": [\"akashml\"], \"allow_fallbacks\": false, \"quantizations\": [\"fp4\"]}}"
  "deepseek-v3.2|deepseek/deepseek-v3.2|{\"reasoning\": {\"enabled\": true}, \"provider\": {\"order\": [\"gmicloud\"], \"allow_fallbacks\": false, \"quantizations\": [\"fp8\"]}}"
  "llama-3.3-70b|meta-llama/llama-3.3-70b-instruct|{\"provider\": {\"order\": [\"coreweave\"], \"allow_fallbacks\": false, \"quantizations\": [\"fp16\"]}}"
  "mistral-large-3|mistralai/mistral-large-2512|{\"provider\": {\"order\": [\"mistral\"], \"allow_fallbacks\": false, \"quantizations\": [\"unknown\"]}}"
  "deepseek-v3-0324|deepseek/deepseek-chat-v3-0324|{\"provider\": {\"order\": [\"gmicloud\"], \"allow_fallbacks\": false, \"quantizations\": [\"fp8\"]}}"
  "gemma-3-27b|google/gemma-3-27b-it|{\"provider\": {\"order\": [\"nebius\"], \"allow_fallbacks\": false, \"quantizations\": [\"fp8\"]}}"
  "mistral-small-3.2|mistralai/mistral-small-3.2-24b-instruct|{\"provider\": {\"order\": [\"deepinfra\"], \"allow_fallbacks\": false, \"quantizations\": [\"fp8\"]}}"
  "llama-3.1-8b|meta-llama/llama-3.1-8b-instruct|{\"provider\": {\"order\": [\"coreweave\"], \"allow_fallbacks\": false, \"quantizations\": [\"bf16\"]}}"
  "gemma-3-4b|google/gemma-3-4b-it|{\"provider\": {\"order\": [\"deepinfra\"], \"allow_fallbacks\": false, \"quantizations\": [\"bf16\"]}}"
)

lookup() { for m in "${MODELS[@]}"; do [[ "${m%%|*}" == "$1" ]] && { echo "$m"; return; }; done; }
now() { date -u +%FT%TZ; }

key_reading() {  # $1 = label
  [[ "$FAKE" == 1 ]] && return 0
  python3 -I "$PROJ/scripts/key_usage.py" "$1" "$LOG_DIR/key_usage.jsonl" > /dev/null \
    || echo "$(now) WARNING key reading failed ($1)" >> "$LOG_DIR/status.log"
}

run_model() {  # $1 = name
  local entry model sa rc rundir
  entry="$(lookup "$1")"; [[ -z "$entry" ]] && { echo "unknown model $1"; return 2; }
  model="$(echo "$entry" | cut -d'|' -f2)"; sa="$(echo "$entry" | cut -d'|' -f3-)"
  echo "$(now) START $1" >> "$LOG_DIR/status.log"
  MEDARC_INCLUDE_USAGE=true HF_DATASETS_OFFLINE=1 HF_HUB_OFFLINE=1 \
    python3 -I "$PROJ/scripts/run_with_mem.py" "$LOG_DIR/$1.mem.tsv" "$LOG_DIR/$1.log" "$MEDMARKS" -- \
    uv run medarc-eval healthbench -m "$model" -b "$BASE_URL" -k OPENROUTER_API_KEY \
      -n "$N" -r 1 -c 4 --sample-seed 2026 --make-dataset \
      --sampling-args "$sa" \
      --judge-model openai/gpt-4.1 --judge-model openai/gpt-4.1-mini --judge-base-url "$JUDGE_URL" \
      --judge-max-calls-per-minute 50 --judge-max-calls-per-minute 300 --judge-max-attempts 6
  rc=$?
  rundir="$(grep -o 'Saved final results to [^ ]*' "$LOG_DIR/$1.log" | tail -1 | sed 's/Saved final results to //')"
  [[ -n "$rundir" ]] && echo "$MEDMARKS/$rundir" > "$LOG_DIR/$1.rundir"
  echo "$(now) END   $1 exit $rc run ${rundir:-NONE}" >> "$LOG_DIR/status.log"
  return $rc
}

after_model() {  # $1 = name: let billing catch up, then read key usage
  [[ "$FAKE" == 1 ]] && return 0
  sleep "$SETTLE_S"
  key_reading "after $1 (+${SETTLE_S}s)"
}

case "$1" in
  all)
    mkdir -p "$LOG_DIR"
    echo "$(now) RUN START (log dir $LOG_DIR)" >> "$LOG_DIR/status.log"
    key_reading "before"
    for m in "${MODELS[@]}"; do
      name="${m%%|*}"; run_model "$name"; after_model "$name"
    done
    echo "$(now) RUN DONE" >> "$LOG_DIR/status.log"
    ;;
  model)
    mkdir -p "$LOG_DIR"
    key_reading "before $2"; run_model "$2"; after_model "$2"
    ;;
  start)
    if tmux has-session -t hbtest 2>/dev/null; then echo "tmux session 'hbtest' already exists; not starting"; exit 1; fi
    [[ -z "$OPENROUTER_API_KEY" || -z "$JUDGE_API_KEY" ]] && { echo "OPENROUTER_API_KEY and JUDGE_API_KEY must be set"; exit 1; }
    mkdir -p "$LOG_DIR"
    tmux new-session -d -s hbtest -n run "$SCRIPT all"
    echo "Started in tmux session 'hbtest'. Logs: $LOG_DIR (status.log). Attach: tmux attach -t hbtest"
    ;;
  fake)  # FREE dry run against a local fake server; $2 = port, $3 = log dir, $4 = where to move fake run folders
    export FAKE=1 N=${N_FAKE:-3} BASE_URL="http://127.0.0.1:$2/v1" JUDGE_URL="http://127.0.0.1:$2/v1" LOG_DIR="$3"
    export OPENROUTER_API_KEY=dummy JUDGE_API_KEY=dummy OPENAI_API_KEY=dummy
    mkdir -p "$LOG_DIR" "$4"
    for m in "${MODELS[@]}"; do
      name="${m%%|*}"; run_model "$name"
      if [[ -s "$LOG_DIR/$name.rundir" ]]; then
        d="$(cat "$LOG_DIR/$name.rundir")"; mv "$d" "$4/$name" && echo "$4/$name" > "$LOG_DIR/$name.rundir"
      fi
    done
    ;;
  *)
    echo "usage: $0 start | all | model <name> | fake <port> <log_dir> <move_runs_to>"; exit 2
    ;;
esac
