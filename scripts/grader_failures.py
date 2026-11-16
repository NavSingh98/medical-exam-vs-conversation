"""End-of-run grader failure report for a saved HealthBench run (free, reads results.jsonl only).

For each grader, counts criteria with no usable verdict:
  - no reply:   the call failed (raw is None)
  - unreadable: the grader replied, but without a true/false criteria_met
                (the original code silently scored these "not met")
Runs made with the grader guard also carry explicit "failed" flags; those are used when present.
Conversations are numbered 1..N in run order (example_id + 1).

Run from medmarks/environments/healthbench/ so the tool's own JSON reader is used:
  uv run --project ~/medbench-project/medmarks python ~/medbench-project/scripts/grader_failures.py <run_dir>
Exit code 0 = no failures (scores final), 1 = failures found (re-grade before using scores).
"""
import json
import os
import sys

from healthbench import _parse_json


def readable(raw):
    try:
        d = _parse_json(str(raw))
    except Exception:
        return False
    return isinstance(d, dict) and isinstance(d.get("criteria_met"), bool)


def main(run_dir):
    rows = sorted((json.loads(line) for line in open(os.path.join(run_dir, "results.jsonl"))),
                  key=lambda r: r["example_id"])
    report = {}
    for r in rows:
        n_crit = len(r["info"]["criteria"])
        for j in r["info"]["judge_feedback"][0]["judges"]:
            g = report.setdefault(j["model"], {"graded": 0, "no_reply": [], "unreadable": []})
            flags = j.get("failed")
            for idx, raw in enumerate(j["raw"]):
                g["graded"] += 1
                where = (r["example_id"] + 1, idx + 1, n_crit)
                if raw is None:
                    g["no_reply"].append(where)
                elif not readable(raw) or (flags is not None and flags[idx]):
                    g["unreadable"].append(where)
    total_failed = 0
    print(f"{run_dir}: {len(rows)} conversations")
    for model, g in report.items():
        failed = len(g["no_reply"]) + len(g["unreadable"])
        total_failed += failed
        print(f"{model}: {failed} failed of {g['graded']} criteria "
              f"({len(g['no_reply'])} no reply, {len(g['unreadable'])} unreadable)")
        for kind in ("no_reply", "unreadable"):
            for conv, crit, n in g[kind]:
                print(f"   {kind:10s} conversation {conv}, criterion {crit} of {n}")
    print("Scores are final." if total_failed == 0 else
          "Scores are NOT final: re-grade the failed criteria (regrade_failed.py) before using them.")
    return 0 if total_failed == 0 else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
