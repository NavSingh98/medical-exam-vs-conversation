"""Estimate the cost of redoing some HealthBench conversations (free, read-only; counts only, no text: rule 30).

Usage: python3 -I reask_estimate.py <run_dir> <reask|blank> <full_run_cost_usd> <rounds> [limit_remaining]

Targets: reask = rows with a request error (re-ask rule 22); blank = rows with no error and an empty reply.
  average  = criteria in the target conversations x (the model's full-run cost / its criteria), x rounds
             (each round can be paid in full: the tool grades failed requests' empty replies too)
  high     = average + for every criterion, a reply as long as the model's longest VISIBLE reply in this run read by
             both graders (characters / 4 ~ tokens; gpt-4.1 $2.00/M + gpt-4.1-mini $0.40/M input), + $0.05 per
             conversation for the tested model (its own output incl. hidden reasoning), x rounds.
             (The graders see only the visible reply, completion[-1]["content"], never the reasoning: healthbench.py.)
Decision (rule decided 2026-11-20): go ahead only if the HIGH estimate is under $5 and under half of limit_remaining.
Exit 0 = go ahead (or no limit given), 1 = stop and ask, 3 = nothing to redo.
"""
import json
import os
import sys

run_dir, mode, full_cost, rounds = sys.argv[1], sys.argv[2], float(sys.argv[3]), int(sys.argv[4])
remaining = float(sys.argv[5]) if len(sys.argv) > 5 else None
rows = [json.loads(line) for line in open(os.path.join(run_dir, "results.jsonl"))]


def empty(r):
    c = r.get("completion")
    content = c if isinstance(c, str) else ((c[-1] if c else {}).get("content") or "")
    return not str(content).strip()


target = [r for r in rows if (bool(r.get("error")) if mode == "reask" else (not r.get("error") and empty(r)))]
total_crit = sum(len(r["info"]["criteria"]) for r in rows)
crit = sum(len(r["info"]["criteria"]) for r in target)
longest = max(((r.get("token_usage") or {}).get("output_tokens") or 0) for r in rows)


def visible(r):
    c = r.get("completion")
    return len(str(c if isinstance(c, str) else ((c[-1] if c else {}).get("content") or "")))


longest_vis = max(visible(r) for r in rows) / 4
rate = full_cost / total_crit
avg = crit * rate * rounds
high = (crit * rate + crit * longest_vis * (2.00 + 0.40) / 1e6 + 0.05 * len(target)) * rounds
print(f"conversations to redo: {len(target)} (example_ids {sorted(r['example_id'] for r in target)}; "
      f"conversation numbers {sorted(r['example_id'] + 1 for r in target)})")
print(f"criteria in them: {crit}; full run {total_crit} criteria at ${full_cost:.2f} = ${rate:.6f} per criterion")
print(f"longest reply in this run: {longest:,.0f} output tokens; longest visible reply ~{longest_vis:,.0f} tokens (chars / 4)")
print(f"estimate for {rounds} round(s): average ${avg:.2f}, high ${high:.2f}")
if not target:
    print("DECISION: nothing to redo"); sys.exit(3)
if remaining is None:
    sys.exit(0)
ok = high < 5 and high < remaining / 2
print(f"limit_remaining ${remaining:.2f}; rule: high < $5 and < half of limit_remaining (${remaining / 2:.2f})")
print("DECISION: " + ("GO" if ok else "STOP AND ASK"))
sys.exit(0 if ok else 1)
