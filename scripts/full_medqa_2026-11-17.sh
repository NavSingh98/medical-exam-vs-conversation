#!/bin/bash
# PAID full MedQA run, 2026-11-17: all 1,273 test questions, -r 1, -c 4, pinned providers (pin table in
# notes/model_candidates_2026-11-16.md). No retries in this script: a failed model is logged and its lane
# moves on.
#
# The 10 models run in 2 "lanes" side by side (one tmux window each); models in the same lane run one after
# another. Lane A = DeepSeek V3.2 alone (~5.2 h); lane B = the other 9 (~6.7 h). Lane B starts 90 s after
# lane A, so the two processes' start-up memory peaks (~700 MB each) never overlap.
# (Revised 2026-11-17 after the first launch, 7 lanes at once, ran out of memory: WSL has 2.7 GB.)
#
#   Usage:
#     scripts/full_medqa_2026-11-17.sh start       # start both lanes in a detached tmux session "medqa"
#     scripts/full_medqa_2026-11-17.sh dry-run     # dry-run all 10 commands (free, no API calls)
#     scripts/full_medqa_2026-11-17.sh lane <A|B>  # run one lane in the foreground (used by "start")

LOG_DIR=~/medbench-project/logs/full_medqa_2026-11-17
SCRIPT="$(readlink -f "$0")"
BASE=(-b https://openrouter.ai/api/v1 -k OPENROUTER_API_KEY -n 1273 -r 1 -c 4)

# name | model | --sampling-args (provider block + reasoning setting, exactly as in the pin table)
MODELS=(
  "gpt-oss-120b|openai/gpt-oss-120b|{\"reasoning\": {\"effort\": \"medium\"}, \"provider\": {\"order\": [\"crusoe\"], \"allow_fallbacks\": false, \"quantizations\": [\"bf16\"]}}"
  "gpt-oss-20b|openai/gpt-oss-20b|{\"reasoning\": {\"effort\": \"medium\"}, \"provider\": {\"order\": [\"coreweave\"], \"allow_fallbacks\": false, \"quantizations\": [\"fp4\"]}}"
  "deepseek-v3.2|deepseek/deepseek-v3.2|{\"reasoning\": {\"enabled\": true}, \"provider\": {\"order\": [\"gmicloud\"], \"allow_fallbacks\": false, \"quantizations\": [\"fp8\"]}}"
  "llama-3.3-70b|meta-llama/llama-3.3-70b-instruct|{\"provider\": {\"order\": [\"coreweave\"], \"allow_fallbacks\": false, \"quantizations\": [\"fp16\"]}}"
  "mistral-large-3|mistralai/mistral-large-2512|{\"provider\": {\"order\": [\"mistral\"], \"allow_fallbacks\": false, \"quantizations\": [\"unknown\"]}}"
  "deepseek-v3-0324|deepseek/deepseek-chat-v3-0324|{\"provider\": {\"order\": [\"gmicloud\"], \"allow_fallbacks\": false, \"quantizations\": [\"fp8\"]}}"
  "gemma-3-27b|google/gemma-3-27b-it|{\"provider\": {\"order\": [\"nebius\"], \"allow_fallbacks\": false, \"quantizations\": [\"fp8\"]}}"
  "mistral-small-3.2|mistralai/mistral-small-3.2-24b-instruct|{\"provider\": {\"order\": [\"mistral\"], \"allow_fallbacks\": false, \"quantizations\": [\"unknown\"]}}"
  "llama-3.1-8b|meta-llama/llama-3.1-8b-instruct|{\"provider\": {\"order\": [\"coreweave\"], \"allow_fallbacks\": false, \"quantizations\": [\"bf16\"]}}"
  "gemma-3-4b|google/gemma-3-4b-it|{\"provider\": {\"order\": [\"deepinfra\"], \"allow_fallbacks\": false, \"quantizations\": [\"bf16\"]}}"
)

# lane -> models, run one after another (estimated hours from the smoke tests)
declare -A LANES=(
  [A]="deepseek-v3.2"   # ~5.2 h
  [B]="gpt-oss-120b gpt-oss-20b llama-3.3-70b mistral-large-3 deepseek-v3-0324 gemma-3-27b mistral-small-3.2 llama-3.1-8b gemma-3-4b"   # ~6.7 h
)

lookup() { for m in "${MODELS[@]}"; do [[ "${m%%|*}" == "$1" ]] && { echo "$m"; return; }; done; }

run_model() {  # $1 = name, $2 = extra flag (e.g. --dry-run)
  local entry model sa
  entry="$(lookup "$1")"; model="$(echo "$entry" | cut -d'|' -f2)"; sa="$(echo "$entry" | cut -d'|' -f3-)"
  cd ~/medbench-project/medmarks || exit 1
  MEDARC_INCLUDE_USAGE=true HF_DATASETS_OFFLINE=1 HF_HUB_OFFLINE=1 \
    uv run medarc-eval medqa -m "$model" "${BASE[@]}" --sampling-args "$sa" $2
}

case "$1" in
  lane)
    mkdir -p "$LOG_DIR"
    for name in ${LANES[$2]}; do
      echo "$(date -u +%FT%TZ) START $name (lane $2)" >> "$LOG_DIR/status.log"
      run_model "$name" > "$LOG_DIR/$name.log" 2>&1
      echo "$(date -u +%FT%TZ) END   $name (lane $2) exit $?" >> "$LOG_DIR/status.log"
    done
    echo "$(date -u +%FT%TZ) LANE $2 DONE" >> "$LOG_DIR/status.log"
    ;;
  dry-run)
    for m in "${MODELS[@]}"; do
      name="${m%%|*}"; echo "### $name"; run_model "$name" --dry-run
    done
    ;;
  start)
    if tmux has-session -t medqa 2>/dev/null; then echo "tmux session 'medqa' already exists; not starting"; exit 1; fi
    mkdir -p "$LOG_DIR"
    echo "$(date -u +%FT%TZ) RUN START" >> "$LOG_DIR/status.log"
    tmux new-session -d -s medqa -n A "$SCRIPT lane A"
    echo "Started lane A; waiting 90 s before lane B so their start-up memory peaks don't overlap"
    sleep 90
    tmux new-window -t medqa -n B "$SCRIPT lane B"
    echo "Started 2 lanes in tmux session 'medqa'. Logs: $LOG_DIR"
    ;;
  *)
    echo "usage: $0 start | dry-run | lane <A|B>"; exit 2
    ;;
esac
