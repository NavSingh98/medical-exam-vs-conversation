#!/bin/bash
# HealthBench FULL run, 2026-11-19: the seed-2026 sample of 500 conversations, the study's real HealthBench scores.
#
# Settings: identical to scripts/healthbench_test_2026-11-18.sh except -n 500 (and the log folder / tmux name):
# --sample-seed 2026 -n 500 -r 1 -c 4 --make-dataset, no -t (no length cap), graders openai/gpt-4.1 +
# openai/gpt-4.1-mini, guard 50/min (gpt-4.1) and 300/min (mini), 6 attempts, MEDARC_INCLUDE_USAGE=true, data offline,
# each model's provider pin and reasoning setting from the pin table (notes/model_candidates_2026-11-16.md, Part 3 §3;
# gpt-oss-20b on AkashML fp4, Mistral Small 3.2 on DeepInfra fp8). One model at a time.
#
#   Usage:
#     scripts/healthbench_full_2026-11-19.sh start <name> [<name> ...]
#                     PAID: run the named model(s), in this order, in a detached tmux session "hbfull" (list rules)
#     scripts/healthbench_full_2026-11-19.sh model <name>             PAID: one model, in the foreground
#     scripts/healthbench_full_2026-11-19.sh list <name> [<name> ...] PAID: several, in order, in the foreground
#     scripts/healthbench_full_2026-11-19.sh print [<name> ...]       FREE: print the exact paid command(s); runs nothing
#     scripts/healthbench_full_2026-11-19.sh names                    FREE: list the model names
#     scripts/healthbench_full_2026-11-19.sh fake <port> <log_dir> <move_runs_to> [<name> ...]
#                     FREE: list mode against a local fake server on <port> (default: all 10), dummy keys, no waits,
#                     N_FAKE conversations per model (default 3), simulated key reading FAKE_LIMIT_REMAINING (default
#                     110); fake run folders are moved out of outputs/ into <move_runs_to> after each model
#
# Before each model: key usage is read (free GET /api/v1/key; the key is never printed) and the model is NOT started
# if limit_remaining is under $MIN_REMAINING (45) or the reading fails. The reading is logged.
# After each model: wait SETTLE_S (300 s; OpenRouter usage lags), read key usage again, then write
#   report.txt              healthbench_test_report.py on this log folder (all models so far)
#   <name>.grader_failures.txt   grader_failures.py on the run
#   <name>.gate.txt         healthbench_full_gate.py: the stop rule
# List rule (start / list / fake): the next model is NOT started if the previous one had a grader-side problem (any
# grader call that finally failed, a grading gap on a conversation with a good reply, or more than 1 in 100 gpt-4.1
# calls rejected with a 429), or if it produced no run folder or a non-zero exit code. Tested-model request errors
# and empty replies do NOT stop the list; they are reported in <name>.gate.txt and handled afterwards (re-ask rule,
# blank-answer rule).
# Per model, in $LOG_DIR: <name>.log (tool output), <name>.mem.tsv (memory every 2 s), <name>.rundir (run folder);
# status.log (START / END / NOT STARTED / GATE / LIST STOPPED lines); key_usage.jsonl.
# Nothing here saves conversation or reply text outside the run folders (rule 30).

SCRIPT="$(readlink -f "$0")"
PROJ=~/medbench-project
MEDMARKS=$PROJ/medmarks
HB_DIR=$MEDMARKS/environments/healthbench
LOG_DIR=${LOG_DIR:-$PROJ/logs/healthbench_full_2026-11-19}
BASE_URL=${BASE_URL:-https://openrouter.ai/api/v1}
JUDGE_URL=${JUDGE_URL:-https://openrouter.ai/api/v1}
SETTLE_S=${SETTLE_S:-300}       # wait after each model before reading key usage
MIN_REMAINING=${MIN_REMAINING:-45}
FAKE=${FAKE:-0}
N=${N:-500}                     # conversations per model
TMUX_NAME=hbfull

# name | model | --sampling-args (provider block + reasoning setting, exactly as in the pin table)
# (identical to the MODELS list in healthbench_test_2026-11-18.sh)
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
ALL_NAMES=(); for m in "${MODELS[@]}"; do ALL_NAMES+=("${m%%|*}"); done

lookup() { for m in "${MODELS[@]}"; do [[ "${m%%|*}" == "$1" ]] && { echo "$m"; return; }; done; }
now() { date -u +%FT%TZ; }
status() { echo "$(now) $*" | tee -a "$LOG_DIR/status.log"; }

check_names() {
  [[ $# -eq 0 ]] && { echo "no model names given; names: ${ALL_NAMES[*]}"; return 2; }
  for n in "$@"; do [[ -z "$(lookup "$n")" ]] && { echo "unknown model '$n'; names: ${ALL_NAMES[*]}"; return 2; }; done
  return 0
}

# The exact medarc-eval command for one model, one argument per line (used both to run and to print).
build_cmd() {  # $1 = name
  local entry model sa
  entry="$(lookup "$1")"; model="$(echo "$entry" | cut -d'|' -f2)"; sa="$(echo "$entry" | cut -d'|' -f3-)"
  CMD=(uv run medarc-eval healthbench -m "$model" -b "$BASE_URL" -k OPENROUTER_API_KEY
       -n "$N" -r 1 -c 4 --sample-seed 2026 --make-dataset
       --sampling-args "$sa"
       --judge-model openai/gpt-4.1 --judge-model openai/gpt-4.1-mini --judge-base-url "$JUDGE_URL"
       --judge-max-calls-per-minute 50 --judge-max-calls-per-minute 300 --judge-max-attempts 6)
}
ENV_PREFIX=(MEDARC_INCLUDE_USAGE=true HF_DATASETS_OFFLINE=1 HF_HUB_OFFLINE=1)

key_reading() {  # $1 = label; prints the JSON line and appends it to key_usage.jsonl
  if [[ "$FAKE" == 1 ]]; then  # simulated reading, no network
    local line="{\"time_utc\": \"$(now)\", \"label\": \"$1\", \"usage\": null, \"limit\": null, \"limit_remaining\": ${FAKE_LIMIT_REMAINING:-110}, \"simulated\": true}"
    echo "$line" >> "$LOG_DIR/key_usage.jsonl"; echo "$line"; return 0
  fi
  python3 -I "$PROJ/scripts/key_usage.py" "$1" "$LOG_DIR/key_usage.jsonl"
}

budget_ok() {  # $1 = name: read key usage; 0 = may start
  local line rem
  line="$(key_reading "before $1")"
  rem="$(echo "$line" | python3 -I -c 'import json,sys; v=json.loads(sys.stdin.read()).get("limit_remaining"); print("" if v is None else v)' 2>/dev/null)"
  if [[ -z "$rem" ]]; then
    status "NOT STARTED $1: key reading failed (${line:0:200})"; return 1
  fi
  if python3 -I -c "import sys; sys.exit(0 if float('$rem') >= float('$MIN_REMAINING') else 1)"; then
    status "BUDGET $1: limit_remaining \$$rem >= \$$MIN_REMAINING, starting"; return 0
  fi
  status "NOT STARTED $1: limit_remaining \$$rem is under \$$MIN_REMAINING"; return 1
}

run_model() {  # $1 = name; returns the tool's exit code
  local rc rundir
  build_cmd "$1"
  rm -f "$LOG_DIR/$1.rundir"
  status "START $1 (-n $N)"
  env "${ENV_PREFIX[@]}" python3 -I "$PROJ/scripts/run_with_mem.py" "$LOG_DIR/$1.mem.tsv" "$LOG_DIR/$1.log" "$MEDMARKS" -- "${CMD[@]}"
  rc=$?
  rundir="$(grep -o 'Saved final results to [^ ]*' "$LOG_DIR/$1.log" | tail -1 | sed 's/Saved final results to //')"
  [[ -n "$rundir" ]] && echo "$MEDMARKS/$rundir" > "$LOG_DIR/$1.rundir"
  status "END   $1 exit $rc run ${rundir:-NONE}"
  return $rc
}

after_model() {  # $1 = name; returns the gate's exit code (0 ok, 1 grader-side problem, 2 cannot check)
  local rundir g
  if [[ "$FAKE" != 1 ]]; then sleep "$SETTLE_S"; key_reading "after $1 (+${SETTLE_S}s)" > /dev/null; fi
  python3 -I "$PROJ/scripts/healthbench_test_report.py" "$LOG_DIR" > "$LOG_DIR/report.txt" 2>&1
  rundir="$(cat "$LOG_DIR/$1.rundir" 2>/dev/null)"
  if [[ -z "$rundir" || ! -d "$rundir" ]]; then status "GATE $1: STOP (no run folder)"; return 2; fi
  (cd "$HB_DIR" && uv run --project "$MEDMARKS" python "$PROJ/scripts/grader_failures.py" "$rundir") \
    > "$LOG_DIR/$1.grader_failures.txt" 2>&1
  status "GRADER_FAILURES $1: exit $? (details in $1.grader_failures.txt)"
  (cd "$HB_DIR" && uv run --project "$MEDMARKS" python "$PROJ/scripts/healthbench_full_gate.py" "$rundir") \
    > "$LOG_DIR/$1.gate.txt" 2>&1
  g=$?
  status "GATE $1: $(grep -h '^GATE RESULT' "$LOG_DIR/$1.gate.txt" || echo "no result (exit $g)") | tested-model: $(grep -h 'request errors:\|empty replies:' "$LOG_DIR/$1.gate.txt" | sed 's/^ *//; s/  conversations.*//' | paste -sd, -)"
  if [[ "$FAKE" == 1 && -n "$MOVE_TO" ]]; then
    mv "$rundir" "$MOVE_TO/$1" && echo "$MOVE_TO/$1" > "$LOG_DIR/$1.rundir"
  fi
  return $g
}

run_list() {  # names...; stops on budget, missing run, non-zero exit or grader-side problem
  local name rc g
  status "LIST START: $* (log dir $LOG_DIR)"
  for name in "$@"; do
    budget_ok "$name" || { status "LIST STOPPED before $name (budget rule)"; return 1; }
    run_model "$name"; rc=$?
    after_model "$name"; g=$?
    if [[ $rc -ne 0 ]]; then status "LIST STOPPED after $name (tool exit code $rc)"; return 1; fi
    if [[ $g -ne 0 ]]; then status "LIST STOPPED after $name (gate: see $name.gate.txt)"; return 1; fi
  done
  status "LIST DONE: $*"
}

# When sourced (e.g. by healthbench_reask_2026-11-20.sh, to reuse MODELS / build_cmd / ENV_PREFIX), stop here.
[[ "${BASH_SOURCE[0]}" != "$0" ]] && return 0

case "$1" in
  names) echo "${ALL_NAMES[*]}" ;;
  print)
    shift; [[ $# -eq 0 ]] && set -- "${ALL_NAMES[@]}"; check_names "$@" || exit 2
    for name in "$@"; do
      build_cmd "$name"
      line=""
      for a in "${CMD[@]}"; do
        if [[ "$a" =~ ^[A-Za-z0-9_./:=@,+-]+$ ]]; then line+=" $a"; else line+=" '${a//\'/\'\\\'\'}'"; fi
      done
      echo "# $name"; echo "cd $MEDMARKS && ${ENV_PREFIX[*]}$line"
    done
    ;;
  model)
    check_names "$2" || exit 2; [[ $# -ne 2 ]] && { echo "model takes exactly one name"; exit 2; }
    mkdir -p "$LOG_DIR"; run_list "$2"
    ;;
  list)
    shift; check_names "$@" || exit 2
    mkdir -p "$LOG_DIR"; run_list "$@"
    ;;
  start)
    shift; check_names "$@" || exit 2
    if tmux ls 2>/dev/null | grep -q .; then
      echo "a tmux session is already running (one run at a time; RAM):"; tmux ls; exit 1
    fi
    [[ -z "$OPENROUTER_API_KEY" || -z "$JUDGE_API_KEY" ]] && { echo "OPENROUTER_API_KEY and JUDGE_API_KEY must be set"; exit 1; }
    mkdir -p "$LOG_DIR"
    tmux new-session -d -s "$TMUX_NAME" -n run "$SCRIPT list $*"
    echo "Started in tmux session '$TMUX_NAME': $*. Logs: $LOG_DIR (status.log). Attach: tmux attach -t $TMUX_NAME"
    ;;
  fake)  # FREE: list mode against a local fake server
    [[ $# -lt 4 ]] && { echo "usage: $0 fake <port> <log_dir> <move_runs_to> [<name> ...]"; exit 2; }
    export FAKE=1 N=${N_FAKE:-3} BASE_URL="http://127.0.0.1:$2/v1" JUDGE_URL="http://127.0.0.1:$2/v1" LOG_DIR="$3" MOVE_TO="$4"
    export OPENROUTER_API_KEY=dummy JUDGE_API_KEY=dummy OPENAI_API_KEY=dummy
    shift 4; [[ $# -eq 0 ]] && set -- "${ALL_NAMES[@]}"; check_names "$@" || exit 2
    mkdir -p "$LOG_DIR" "$MOVE_TO"; run_list "$@"
    ;;
  *)
    echo "usage: $0 start <name>... | model <name> | list <name>... | print [<name>...] | names | fake <port> <log_dir> <move_runs_to> [<name>...]"
    exit 2
    ;;
esac
