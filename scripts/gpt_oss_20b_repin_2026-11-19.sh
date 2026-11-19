#!/bin/bash
# PAID: MedQA for gpt-oss-20b re-pinned off CoreWeave (decided 2026-11-19, SETUP_NOTES.md "Current status").
# Same settings as the 2026-11-17 full run (scripts/full_medqa_2026-11-17.sh) except the pin: -r 1 -c 4, no -t,
# reasoning effort medium, MEDARC_INCLUDE_USAGE=true, data offline.
#
#   Usage:
#     scripts/gpt_oss_20b_repin_2026-11-19.sh run <akashml|parasail> <N> <log_file> [--dry-run]
#                                              # N questions (20 = test, 1273 = full) in the foreground
#     scripts/gpt_oss_20b_repin_2026-11-19.sh start <akashml|parasail>
#                                              # full 1,273 in a detached tmux session "medqa20b"
#   BASE_URL (default OpenRouter) can point at a local fake server for a free dry run.
SCRIPT="$(readlink -f "$0")"
LOG_DIR=~/medbench-project/logs/medqa_gpt-oss-20b_2026-11-19
BASE_URL=${BASE_URL:-https://openrouter.ai/api/v1}

pin() {  # provider block for the chosen provider (both fp4; see the pin table)
  case "$1" in
    akashml)  echo '{"reasoning": {"effort": "medium"}, "provider": {"order": ["akashml"], "allow_fallbacks": false, "quantizations": ["fp4"]}}' ;;
    parasail) echo '{"reasoning": {"effort": "medium"}, "provider": {"order": ["parasail"], "allow_fallbacks": false, "quantizations": ["fp4"]}}' ;;
    *) echo "unknown provider $1" >&2; exit 2 ;;
  esac
}

case "$1" in
  run)
    sa="$(pin "$2")" || exit 2
    mkdir -p "$(dirname "$4")"; log="$(readlink -f "$4")"   # absolute, since we cd below
    cd ~/medbench-project/medmarks || exit 1
    MEDARC_INCLUDE_USAGE=true HF_DATASETS_OFFLINE=1 HF_HUB_OFFLINE=1 \
      uv run medarc-eval medqa -m openai/gpt-oss-20b -b "$BASE_URL" -k OPENROUTER_API_KEY \
      -n "$3" -r 1 -c 4 --sampling-args "$sa" $5 > "$log" 2>&1
    echo "exit $?"
    ;;
  start)
    pin "$2" > /dev/null || exit 2
    if tmux has-session -t medqa20b 2>/dev/null; then echo "tmux session 'medqa20b' already exists"; exit 1; fi
    [[ -z "$OPENROUTER_API_KEY" ]] && { echo "OPENROUTER_API_KEY must be set"; exit 1; }
    mkdir -p "$LOG_DIR"
    tmux new-session -d -s medqa20b "echo \"\$(date -u +%FT%TZ) START full $2\" >> $LOG_DIR/status.log; \
      $SCRIPT run $2 1273 $LOG_DIR/full_$2.log; echo \"\$(date -u +%FT%TZ) END full $2 \$?\" >> $LOG_DIR/status.log"
    echo "Started in tmux session 'medqa20b'. Log: $LOG_DIR/full_$2.log"
    ;;
  *) echo "usage: $0 run <akashml|parasail> <N> <log_file> [--dry-run] | start <akashml|parasail>"; exit 2 ;;
esac
