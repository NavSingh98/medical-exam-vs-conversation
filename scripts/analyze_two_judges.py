"""Per-grader analysis of a multi-grader HealthBench run.

Usage: python analyze_two_judges.py <run_dir> <worker_log> [<regrade_file.jsonl>]

If a regrade file (from regrade_failed.py) is given, its verdicts fill in that grader's failed calls
(matched by example_id + criterion index, and only where the original call failed). The run folder is
only read, never modified.

Reads each grader reply with the tool's own `_parse_json` (environments/healthbench/healthbench.py) and
applies the same formula as `reward_healthbench`:
    score = clip(sum(points for criteria judged met, incl. negatives) / sum(positive points), 0, 1)
"""
import json
import re
import sys
from collections import Counter, defaultdict

from healthbench import _parse_json  # the tool's own parser

run_dir, worker_log = sys.argv[1], sys.argv[2]
regrade = {}
if len(sys.argv) > 3:
    for line in open(sys.argv[3]):
        d = json.loads(line)
        if d["succeeded"]:
            regrade[(d["judge_model"], d["example_id"], d["criterion_idx"])] = d["raw"]
filled = Counter()
rows = [json.loads(line) for line in open(f"{run_dir}/results.jsonl")]
meta = json.load(open(f"{run_dir}/metadata.json"))


def verdict(raw):
    """Same logic as _judge_single_criterion: parse JSON, read criteria_met, default False."""
    if raw is None:
        return None  # call failed
    try:
        d = _parse_json(str(raw))
    except Exception:
        d = {}
    return bool(d.get("criteria_met", False)) if isinstance(d, dict) else False


def unparsable(raw):
    if raw is None:
        return False
    try:
        d = _parse_json(str(raw))
    except Exception:
        return True
    return not (isinstance(d, dict) and "criteria_met" in d)


judges = [j["model"] for j in rows[0]["info"]["judge_feedback"][0]["judges"]]
failed = Counter()
unparsed = Counter()
calls = Counter()
per_judge_scores = defaultdict(list)
agree = total_pairs = 0
axis_dis = Counter()
axis_tot = Counter()
blank = []
clipped = []
out_tokens = []
ncrit = []
conv_lines = []

for r in rows:
    info = r["info"]
    pts = info["points_list"]
    axes = info["axes"]
    total_pos = sum(p for p in pts if p > 0)
    ncrit.append(len(pts))
    out_tokens.append(r["token_usage"]["output_tokens"])
    if not (r["completion"][-1].get("content") or "").strip():
        blank.append(r["example_id"])
    fb = info["judge_feedback"]
    assert len(fb) == 1, "expected exactly one judge_feedback entry per row"
    by_model = {j["model"]: j for j in fb[0]["judges"]}
    verdicts = {}
    scores = {}
    for m in judges:
        raws = list(by_model[m]["raw"])
        assert len(raws) == len(pts)
        calls[m] += len(raws)
        for i, x in enumerate(raws):
            key = (m, r["example_id"], i)
            if x is None and key in regrade:
                raws[i] = regrade[key]
                filled[m] += 1
            elif key in regrade:
                sys.exit(f"regrade entry {key} does not correspond to a failed call")
        failed[m] += sum(x is None for x in raws)
        unparsed[m] += sum(unparsable(x) for x in raws)
        v = [verdict(x) for x in raws]
        verdicts[m] = v
        earned = sum(p for p, met in zip(pts, v) if met)
        raw_score = earned / total_pos if total_pos else 0.0
        s = max(0.0, min(1.0, raw_score))
        if raw_score != s:
            clipped.append((r["example_id"], m, round(raw_score, 3)))
        scores[m] = s
        per_judge_scores[m].append(s)
    a, b = judges[0], judges[1]
    for i, (va, vb) in enumerate(zip(verdicts[a], verdicts[b])):
        if va is None or vb is None:
            continue
        total_pairs += 1
        axis_tot[axes[i]] += 1
        if va == vb:
            agree += 1
        else:
            axis_dis[axes[i]] += 1
    conv_lines.append((r["example_id"], info["theme"], len(pts), scores[a], scores[b], r["reward"]))

print("JUDGES:", judges)
for m in judges:
    print(f"  {m}: calls={calls[m]} filled-from-regrade={filled[m]} still-failed={failed[m]} unparsable={unparsed[m]}")
print("429/rate-limit lines in worker log:", sum(1 for l in open(worker_log) if "429" in l or "Rate limit" in l))
print("BLANK replies:", blank)
print()
for m in judges:
    s = per_judge_scores[m]
    print(f"SCORE {m}: {sum(s)/len(s):.4f}")
blend = meta["avg_reward"]  # NB: the tool's blend used the ORIGINAL (failed-as-not-met) verdicts
avg_of_two = sum(sum(per_judge_scores[m]) / len(rows) for m in judges) / len(judges)
print(f"blended (tool) avg_reward: {blend:.4f}   average of the two grader scores: {avg_of_two:.4f}   diff: {blend-avg_of_two:+.4f}")
print("clipped conversations (score forced into 0-1):", clipped)
print()
print(f"AGREEMENT: {agree}/{total_pairs} = {100*agree/total_pairs:.1f}%")
for ax in sorted(axis_tot, key=lambda k: -axis_dis[k]):
    print(f"  {ax:22} disagreements {axis_dis[ax]:3} of {axis_tot[ax]:3} ({100*axis_dis[ax]/axis_tot[ax]:.0f}%)")
print()
print(f"avg criteria/conversation: {sum(ncrit)/len(ncrit):.2f}  total {sum(ncrit)}")
print(f"avg reply (output) tokens: {sum(out_tokens)/len(out_tokens):.0f}  min {min(out_tokens)} max {max(out_tokens)}")
print(f"model input tokens total: {sum(r['token_usage']['input_tokens'] for r in rows):.0f}  output total: {sum(out_tokens):.0f}")
print("run time (s):", round(meta["time"], 1))
print("prompt_ids:", [r["info"]["prompt_id"][:8] for r in rows])
print()
print("table# (=example_id+1) theme ncrit", judges, "blended")
for line in conv_lines:
    print(f"  {line[0]+1:3} {line[1]:22} {line[2]:3}  {line[3]:.3f}  {line[4]:.3f}  {line[5]:.3f}")
