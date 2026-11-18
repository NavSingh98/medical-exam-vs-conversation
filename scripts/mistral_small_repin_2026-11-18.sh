#!/bin/bash
# PAID: Mistral Small 3.2 re-pinned to DeepInfra fp8 (decided 2026-11-18; release is BF16, recorded deviation).
# Same settings as the full run otherwise. Usage: scripts/mistral_small_repin_2026-11-18.sh <20|1273> <log_file> [--dry-run]
N="$1"; LOG="$2"
cd ~/medbench-project/medmarks || exit 1
MEDARC_INCLUDE_USAGE=true HF_DATASETS_OFFLINE=1 HF_HUB_OFFLINE=1 \
  uv run medarc-eval medqa -m mistralai/mistral-small-3.2-24b-instruct -b https://openrouter.ai/api/v1 -k OPENROUTER_API_KEY \
  -n "$N" -r 1 -c 4 \
  --sampling-args '{"provider": {"order": ["deepinfra"], "allow_fallbacks": false, "quantizations": ["fp8"]}}' $3 > "$LOG" 2>&1
echo "exit $?"
