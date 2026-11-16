#!/bin/bash
# PAID smoke test, 2026-11-16: MedQA, first 20 questions, -r 1, one model at a time, pinned providers.
# No retries: if a model fails, its exit code is logged and the script moves on to the next one.
# Usage: scripts/smoke_medqa_2026-11-16.sh <log_dir>
L="$1"; mkdir -p "$L"
cd ~/medbench-project/medmarks || exit 1
run() { echo "### $1 start $(date -u +%FT%TZ)"; shift; "$@" > "$L/$LOG.log" 2>&1; echo "### exit $? end $(date -u +%FT%TZ)"; }

LOG=gpt-oss-120b; run "$LOG" env MEDARC_INCLUDE_USAGE=true uv run medarc-eval medqa -m openai/gpt-oss-120b -b https://openrouter.ai/api/v1 -k OPENROUTER_API_KEY -n 20 -r 1 -c 4 --sampling-args '{"reasoning": {"effort": "medium"}, "provider": {"order": ["crusoe"], "allow_fallbacks": false, "quantizations": ["bf16"]}}'
LOG=gpt-oss-20b; run "$LOG" env MEDARC_INCLUDE_USAGE=true uv run medarc-eval medqa -m openai/gpt-oss-20b -b https://openrouter.ai/api/v1 -k OPENROUTER_API_KEY -n 20 -r 1 -c 4 --sampling-args '{"reasoning": {"effort": "medium"}, "provider": {"order": ["deepinfra"], "allow_fallbacks": false, "quantizations": ["bf16"]}}'
LOG=deepseek-v3.2; run "$LOG" env MEDARC_INCLUDE_USAGE=true uv run medarc-eval medqa -m deepseek/deepseek-v3.2 -b https://openrouter.ai/api/v1 -k OPENROUTER_API_KEY -n 20 -r 1 -c 4 --sampling-args '{"reasoning": {"enabled": true}, "provider": {"order": ["gmicloud"], "allow_fallbacks": false, "quantizations": ["fp8"]}}'
LOG=llama-3.3-70b; run "$LOG" env MEDARC_INCLUDE_USAGE=true uv run medarc-eval medqa -m meta-llama/llama-3.3-70b-instruct -b https://openrouter.ai/api/v1 -k OPENROUTER_API_KEY -n 20 -r 1 -c 4 --sampling-args '{"provider": {"order": ["coreweave"], "allow_fallbacks": false, "quantizations": ["fp16"]}}'
LOG=mistral-large-3; run "$LOG" env MEDARC_INCLUDE_USAGE=true uv run medarc-eval medqa -m mistralai/mistral-large-2512 -b https://openrouter.ai/api/v1 -k OPENROUTER_API_KEY -n 20 -r 1 -c 4 --sampling-args '{"provider": {"order": ["mistral"], "allow_fallbacks": false, "quantizations": ["unknown"]}}'
LOG=deepseek-v3-0324; run "$LOG" env MEDARC_INCLUDE_USAGE=true uv run medarc-eval medqa -m deepseek/deepseek-chat-v3-0324 -b https://openrouter.ai/api/v1 -k OPENROUTER_API_KEY -n 20 -r 1 -c 4 --sampling-args '{"provider": {"order": ["gmicloud"], "allow_fallbacks": false, "quantizations": ["fp8"]}}'
LOG=gemma-3-27b; run "$LOG" env MEDARC_INCLUDE_USAGE=true uv run medarc-eval medqa -m google/gemma-3-27b-it -b https://openrouter.ai/api/v1 -k OPENROUTER_API_KEY -n 20 -r 1 -c 4 --sampling-args '{"provider": {"order": ["nebius"], "allow_fallbacks": false, "quantizations": ["fp8"]}}'
LOG=mistral-small-3.2; run "$LOG" env MEDARC_INCLUDE_USAGE=true uv run medarc-eval medqa -m mistralai/mistral-small-3.2-24b-instruct -b https://openrouter.ai/api/v1 -k OPENROUTER_API_KEY -n 20 -r 1 -c 4 --sampling-args '{"provider": {"order": ["mistral"], "allow_fallbacks": false, "quantizations": ["unknown"]}}'
LOG=llama-3.1-8b; run "$LOG" env MEDARC_INCLUDE_USAGE=true uv run medarc-eval medqa -m meta-llama/llama-3.1-8b-instruct -b https://openrouter.ai/api/v1 -k OPENROUTER_API_KEY -n 20 -r 1 -c 4 --sampling-args '{"provider": {"order": ["coreweave"], "allow_fallbacks": false, "quantizations": ["bf16"]}}'
LOG=gemma-3-4b; run "$LOG" env MEDARC_INCLUDE_USAGE=true uv run medarc-eval medqa -m google/gemma-3-4b-it -b https://openrouter.ai/api/v1 -k OPENROUTER_API_KEY -n 20 -r 1 -c 4 --sampling-args '{"provider": {"order": ["deepinfra"], "allow_fallbacks": false, "quantizations": ["bf16"]}}'
