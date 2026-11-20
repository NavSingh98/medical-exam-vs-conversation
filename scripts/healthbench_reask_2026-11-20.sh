#!/bin/bash
# HealthBench re-asks after the full run (decided 2026-11-20), by copy-and-resume. Never modifies the original run.
# The command is the full run's, built by the same build_cmd (sourced from healthbench_full_2026-11-19.sh), plus
# --resume <copy>. One model at a time.
#
#   scripts/healthbench_reask_2026-11-20.sh fake-test <name> <orig_run_dir> <ids,comma,separated> <port> <log_dir>
#       FREE: copy the run to <orig>_resumetest, delete those example_ids, resume against a local fake server
#       (mock_judge_server.py --no-text), check with healthbench_resume_check.py, then delete the test copy.
#   scripts/healthbench_reask_2026-11-20.sh run <name> <orig_run_dir> <reask|blank> <full_run_cost> <log_dir>
#       PAID: reask = re-ask rule 22 (rows with a request error; up to 3 rounds, 5 min apart) into <orig>_reask;
#             blank = blank-answer rule (rows with no error and an empty reply; once) into <orig>_blankretry.
#       Before: key reading + reask_estimate.py; STOPS unless the high estimate is < $5 and < half of
#       limit_remaining. After: wait 5 min, key reading, grader_failures.py and the gate on the copy.
# Nothing here saves conversation or reply text outside the run folders (rule 30).

PROJ=~/medbench-project
source "$PROJ/scripts/healthbench_full_2026-11-19.sh"   # MODELS, build_cmd, ENV_PREFIX, MEDMARKS, HB_DIR
S=$PROJ/scripts
now() { date -u +%FT%TZ; }
log() { echo "$(now) $*" | tee -a "$LOGD/reask.log"; }

resume_once() {  # $1 name, $2 copy, $3 tag -> runs the identical command + --resume, returns its exit code
  build_cmd "$1"
  CMD+=(--resume "$2")
  env "${ENV_PREFIX[@]}" python3 -I "$S/run_with_mem.py" "$LOGD/$1.$3.mem.tsv" "$LOGD/$1.$3.log" "$MEDMARKS" -- "${CMD[@]}"
}

checks() {  # $1 name, $2 copy, $3 tag
  (cd "$HB_DIR" && uv run --project "$MEDMARKS" python "$S/grader_failures.py" "$2") > "$LOGD/$1.$3.grader_failures.txt" 2>&1
  log "GRADER_FAILURES $1 $3: exit $? ($1.$3.grader_failures.txt)"
  (cd "$HB_DIR" && uv run --project "$MEDMARKS" python "$S/healthbench_full_gate.py" "$2") > "$LOGD/$1.$3.gate.txt" 2>&1
  log "GATE $1 $3: $(grep -h '^GATE RESULT' "$LOGD/$1.$3.gate.txt") | $(grep -h 'request errors:\|empty replies:' "$LOGD/$1.$3.gate.txt" | sed 's/^ *//' | paste -sd';' -)"
}

case "$1" in
  fake-test)
    name=$2; orig=$3; ids=$4; port=$5; LOGD=$6; copy="${orig%/}_resumetest"
    mkdir -p "$LOGD"; mlog="$LOGD/mock_requests.jsonl"; rm -f "$mlog"
    export BASE_URL="http://127.0.0.1:$port/v1" JUDGE_URL="http://127.0.0.1:$port/v1"
    export OPENROUTER_API_KEY=dummy JUDGE_API_KEY=dummy OPENAI_API_KEY=dummy
    python3 -I "$S/mock_judge_server.py" "$port" "$mlog" --no-text & mpid=$!
    sleep 1
    before=$(python3 -I "$S/healthbench_resume_check.py" tree "$orig")
    log "FAKE TEST $name: original tree $before"
    python3 -I "$S/healthbench_resume_check.py" prep "$orig" "$copy" "$ids" | tee -a "$LOGD/reask.log"
    resume_once "$name" "$copy" faketest; rc=$?
    log "FAKE TEST $name: tool exit $rc"
    kill $mpid
    build_cmd "$name"; sa=""; for ((i=0; i<${#CMD[@]}; i++)); do [[ "${CMD[$i]}" == --sampling-args ]] && sa="${CMD[$((i+1))]}"; done
    model=""; for ((i=0; i<${#CMD[@]}; i++)); do [[ "${CMD[$i]}" == -m ]] && model="${CMD[$((i+1))]}"; done
    python3 -I "$S/healthbench_resume_check.py" verify "$orig" "$copy" "$ids" "$mlog" "$model" "$sa" "$before" \
      | tee "$LOGD/$name.faketest.check.txt"; v=${PIPESTATUS[0]}
    log "FAKE TEST $name: check exit $v"
    rm -rf "$copy" && log "FAKE TEST $name: test copy deleted"
    exit $(( rc != 0 ? 1 : v ))
    ;;
  run)
    name=$2; orig=${3%/}; mode=$4; cost=$5; LOGD=$6
    [[ "$mode" == reask ]] && { copy="${orig}_reask"; rounds=3; flag=""; } || { copy="${orig}_blankretry"; rounds=1; flag="--blank"; }
    [[ -z "$OPENROUTER_API_KEY" || -z "$JUDGE_API_KEY" ]] && { echo "OPENROUTER_API_KEY and JUDGE_API_KEY must be set"; exit 1; }
    mkdir -p "$LOGD"
    before=$(python3 -I "$S/healthbench_resume_check.py" tree "$orig")
    k=$(python3 -I "$S/key_usage.py" "before $name $mode" "$LOGD/key_usage.jsonl"); log "KEY $k"
    rem=$(echo "$k" | python3 -I -c 'import json,sys; print(json.loads(sys.stdin.read())["limit_remaining"])') || { log "STOP: key reading failed"; exit 1; }
    python3 -I "$S/reask_estimate.py" "$orig" "$mode" "$cost" "$rounds" "$rem" | tee -a "$LOGD/reask.log"
    e=${PIPESTATUS[0]}
    [[ $e -eq 3 ]] && { log "$name: nothing to redo"; exit 0; }
    [[ $e -ne 0 ]] && { log "STOP $name: estimate over the rule; ask the user"; exit 1; }
    for ((round=1; round<=rounds; round++)); do
      out=$(cd "$MEDMARKS" && python3 -I "$S/reask_failed.py" "$orig" "$copy" $flag); log "round $round prepare: $(echo "$out" | paste -sd' ' -)"
      n=$(echo "$out" | grep -o 'TO_REASK=[0-9]*' | cut -d= -f2)
      [[ "$n" == 0 ]] && { log "$name: nothing left to redo"; break; }
      [[ $round -gt 1 ]] && { log "waiting 5 min before round $round"; sleep 300; }
      log "round $round START ($n conversations)"
      resume_once "$name" "$copy" "${mode}_round$round"; rc=$?
      log "round $round END exit $rc"
      [[ $rc -ne 0 ]] && { log "STOP $name: tool exit $rc"; break; }
    done
    sleep 300; k=$(python3 -I "$S/key_usage.py" "after $name $mode (+300s)" "$LOGD/key_usage.jsonl"); log "KEY $k"
    checks "$name" "$copy" "$mode"
    after=$(python3 -I "$S/healthbench_resume_check.py" tree "$orig")
    log "$name: original unchanged: $([[ "$before" == "$after" ]] && echo yes || echo NO)"
    python3 -I -c 'import json,sys; r=[json.loads(l) for l in open(sys.argv[1])]; print("FINAL rows", len(r), "unique ids", len({x["example_id"] for x in r}), "errors", [x["example_id"]+1 for x in r if x.get("error")])' "$copy/results.jsonl" | tee -a "$LOGD/reask.log"
    log "DONE $name $mode"
    ;;
  *) echo "usage: $0 fake-test <name> <orig> <ids> <port> <log_dir> | run <name> <orig> <reask|blank> <full_cost> <log_dir>"; exit 2 ;;
esac
