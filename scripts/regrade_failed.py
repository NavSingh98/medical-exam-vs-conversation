"""Re-grade only the grader calls that failed in a saved HealthBench run.

Modes
  list    <run_dir>                     list failed criteria, print one full grader prompt (free)
  verify  <run_dir> <mock_base_url>     run the tool's OWN reward function against a local fake server and
                                        check our prompts are byte-identical to what it sends (free)
  regrade <run_dir> <out_file>          send only the failed criteria to the real grader (PAID)

Uses the tool's own code throughout:
  - prompt:  healthbench._format_prompt_to_judge + healthbench.HEALTHBENCH_JUDGE_TEMPLATE, combined exactly
             as in healthbench._judge_single_criterion
  - request: the env's own MultiJudge (same client, model, temperature/top_p, headers, timeout)
  - reading: healthbench._parse_json, with the same criteria_met logic as _judge_single_criterion
Never calls the tested model. Never modifies the run folder.
"""
import asyncio
import copy
import json
import os
import sys
import time

import verifiers as vf
from healthbench import HEALTHBENCH_JUDGE_TEMPLATE, _format_prompt_to_judge, _parse_json

JUDGE = "openai/gpt-4.1"
OPENROUTER = "https://openrouter.ai/api/v1"
PAUSE_S = 6.0  # one call every ~6 s => ~10/min, half of the 20/min limit
RATE_LIMIT_WAIT_S = 65.0
MAX_ATTEMPTS = 5


def load_rows(run_dir):
    return [json.loads(line) for line in open(os.path.join(run_dir, "results.jsonl"))]


def build_prompt(row, idx):
    """Identical to _judge_single_criterion / reward_healthbench in healthbench.py."""
    completion = row["completion"]
    raw_completion = completion[-1].get("content", "") if isinstance(completion, list) and completion else str(completion)
    conversation = _format_prompt_to_judge(row["prompt"], raw_completion)
    info = row["info"]
    rubric_text = f"[{info['points_list'][idx]}] {info['criteria'][idx]}"
    return HEALTHBENCH_JUDGE_TEMPLATE.replace("<<conversation>>", conversation).replace("<<rubric_item>>", rubric_text)


def failed_items(rows):
    items = []
    for r in rows:
        j = [x for x in r["info"]["judge_feedback"][0]["judges"] if x["model"] == JUDGE][0]
        # Runs with the grader guard flag failures explicitly (incl. unreadable replies); older runs: raw is None.
        flags = j["failed"] if "failed" in j else [raw is None for raw in j["raw"]]
        for idx, failed in enumerate(flags):
            if failed:
                items.append((r, idx))
    return items


def read_verdict(raw):
    """Same as _judge_single_criterion: parse JSON, read criteria_met, default False."""
    try:
        d = _parse_json(str(raw))
    except Exception:
        return None, None  # unparsable
    if not isinstance(d, dict) or "criteria_met" not in d:
        return None, None
    return bool(d.get("criteria_met", False)), d.get("explanation")


def describe(r, idx):
    info = r["info"]
    return (f"table #{r['example_id'] + 1} (example_id {r['example_id']}, {info['theme']}), criterion {idx + 1} of "
            f"{len(info['criteria'])}, axis {info['axes'][idx]}, points {info['points_list'][idx]:+}")


def cmd_list(run_dir):
    rows = load_rows(run_dir)
    items = failed_items(rows)
    print(f"{len(items)} failed {JUDGE} criteria:")
    for r, idx in items:
        print("  " + describe(r, idx) + " | " + r["info"]["criteria"][idx][:90])
    r, idx = items[-1]
    print("\n===== FULL GRADER PROMPT for " + describe(r, idx) + " =====")
    print(build_prompt(r, idx))
    print("===== END =====")


async def cmd_verify(run_dir, mock_url, capture_file):
    rows = load_rows(run_dir)
    items = failed_items(rows)
    env = vf.load_environment("healthbench", judge_model=[JUDGE], judge_base_url=[mock_url], judge_api_key=["dummy"])
    hb_rubric = [x for x in env.rubric.rubrics if hasattr(x, "multi_judge")][0]
    reward = [f for f in hb_rubric.funcs if f.__name__ == "reward_healthbench"][0]
    for eid in sorted({r["example_id"] for r, _ in items}):
        r = [x for x in rows if x["example_id"] == eid][0]
        info = copy.deepcopy(r["info"])
        info.pop("judge_feedback", None)
        await reward(prompt=r["prompt"], completion=r["completion"], info=info, state={})
    captured = [json.loads(line) for line in open(capture_file)]
    sent_prompts = [c["body"]["messages"][0]["content"] for c in captured]
    ok = all(build_prompt(r, idx) in sent_prompts for r, idx in items)
    print(f"tool sent {len(captured)} grader requests for {len({r['example_id'] for r, _ in items})} conversations")
    print(f"all {len(items)} rebuilt prompts byte-identical to a prompt the tool sent: {ok}")
    b = captured[0]["body"]
    print("tool request settings:", {k: v for k, v in b.items() if k != "messages"}, "| messages:", len(b["messages"]),
          "role:", b["messages"][0]["role"])
    mj = hb_rubric.multi_judge
    print("our grader object (same class/settings, real URL used in regrade):", mj.judge_models,
          mj.judge_rubrics[0].judge_sampling_args)


async def cmd_regrade(run_dir, out_file):
    if os.path.exists(out_file):
        sys.exit(f"refusing to overwrite existing {out_file}")
    rows = load_rows(run_dir)
    items = failed_items(rows)
    env = vf.load_environment("healthbench", judge_model=[JUDGE], judge_base_url=[OPENROUTER])
    mj = [x for x in env.rubric.rubrics if hasattr(x, "multi_judge")][0].multi_judge
    print(f"re-grading {len(items)} criteria with {mj.judge_models} {mj.judge_rubrics[0].judge_sampling_args}", flush=True)
    os.makedirs(os.path.dirname(out_file), exist_ok=True)
    n_ok = 0
    for k, (r, idx) in enumerate(items):
        prompt = build_prompt(r, idx)
        attempts, errors, rec = 0, [], None
        while attempts < MAX_ATTEMPTS:
            attempts += 1
            if k or attempts > 1:
                time.sleep(PAUSE_S)
            res = (await mj.judge([{"role": "user", "content": prompt}], "", "", {}))[0]
            if res.error is None and res.raw is not None:
                met, expl = read_verdict(res.raw)
                if met is not None:
                    rec = {"raw": res.raw, "criteria_met": met, "judge_explanation": expl}
                    break
                errors.append("unparsable reply")
                continue
            errors.append(res.error[:300])
            wait = RATE_LIMIT_WAIT_S if "rate limit" in res.error.lower() or "429" in res.error else 20.0
            print(f"  attempt {attempts} failed ({'rate limit' if wait == RATE_LIMIT_WAIT_S else 'error'}); waiting {wait:.0f}s",
                  flush=True)
            time.sleep(wait)
        info = r["info"]
        out = {
            "source_run": os.path.basename(run_dir.rstrip("/")), "judge_model": JUDGE,
            "example_id": r["example_id"], "table_number": r["example_id"] + 1, "prompt_id": info["prompt_id"],
            "theme": info["theme"], "criterion_idx": idx, "criterion": info["criteria"][idx],
            "axis": info["axes"][idx], "points": info["points_list"][idx],
            "succeeded": rec is not None, "attempts": attempts, "errors": errors,
            "timestamp": time.strftime("%Y-%m-%dT%H:%M:%S%z"), **(rec or {"raw": None, "criteria_met": None}),
        }
        with open(out_file, "a") as f:
            f.write(json.dumps(out) + "\n")
        n_ok += rec is not None
        print(f"[{k + 1}/{len(items)}] {describe(r, idx)} -> "
              f"{'met' if rec and rec['criteria_met'] else 'not met' if rec else 'FAILED'} (attempts {attempts})", flush=True)
    print(f"done: {n_ok}/{len(items)} succeeded; saved to {out_file}")


if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "list":
        cmd_list(sys.argv[2])
    elif mode == "verify":
        asyncio.run(cmd_verify(sys.argv[2], sys.argv[3], sys.argv[4]))
    elif mode == "regrade":
        asyncio.run(cmd_regrade(sys.argv[2], sys.argv[3]))
    else:
        sys.exit("unknown mode")
