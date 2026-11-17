#!/bin/bash
# PAID smoke test #2, 2026-11-16: MedQA, first 20 questions, -r 1, one model at a time, pinned providers.
# Only the two models that failed smoke test #1. No retries: if a model fails, its exit code is logged and the
# script moves on.
# Usage: scripts/smoke2_medqa_2026-11-16.sh <log_dir>
L="$1"; mkdir -p "$L"
cd ~/medbench-project/medmarks || exit 1
run() { echo "### $1 start $(date -u +%FT%TZ)"; shift; "$@" > "$L/$LOG.log" 2>&1; echo "### exit $? end $(date -u +%FT%TZ)"; }

LOG=gpt-oss-20b; run "$LOG" env MEDARC_INCLUDE_USAGE=true uv run medarc-eval medqa -m openai/gpt-oss-20b -b https://openrouter.ai/api/v1 -k OPENROUTER_API_KEY -n 20 -r 1 -c 4 --sampling-args '{"reasoning": {"effort": "medium"}, "provider": {"order": ["coreweave"], "allow_fallbacks": false, "quantizations": ["fp4"]}}'
LOG=deepseek-v3.2; run "$LOG" env MEDARC_INCLUDE_USAGE=true uv run medarc-eval medqa -m deepseek/deepseek-v3.2 -b https://openrouter.ai/api/v1 -k OPENROUTER_API_KEY -n 20 -r 1 -c 4 --sampling-args '{"reasoning": {"enabled": true}, "provider": {"order": ["gmicloud"], "allow_fallbacks": false, "quantizations": ["fp8"]}}'
