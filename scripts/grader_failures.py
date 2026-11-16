"""End-of-run failure report for a saved HealthBench run (free, reads results.jsonl only, never modifies it).

Conversation-level problems (the whole conversation's score is unusable):
  - tested-model error: the row has an error recorded
  - empty reply:        the tested model's reply is missing or empty
  - no grading data:    no judge_feedback recorded. This is what an error during grading leaves behind:
                        the tool catches it and scores the conversation 0 with no warning.
  - incomplete grading: a grader has fewer verdicts than the conversation has criteria
Criterion-level problems, per grader:
  - no reply:   the grader call failed (raw is None)
  - unreadable: the grader replied, but without a true/false criteria_met
                (the original code silently scored these "not met")
Runs made with the grader guard also carry explicit "failed" flags; those are used when present.
Conversations are numbered 1..N in run order (example_id + 1).

Run from medmarks/environments/healthbench/ so the tool's own JSON reader is used:
  uv run --project ~/medbench-project/medmarks python ~/medbench-project/scripts/grader_failures.py <run_dir>
Exit code 0 = no problems (scores final), 1 = problems found (fix/re-grade before using scores).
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


def reply_text(completion):
    """The tested model's final reply text, or None if missing."""
    if isinstance(completion, list):
        if not completion or not isinstance(completion[-1], dict):
            return None
        return completion[-1].get("content")
    return completion if isinstance(completion, str) else None


def conversation_problems(r):
    problems = []
    if r.get("error"):
        problems.append(f"tested-model error: {str(r['error'])[:150]}")
    text = reply_text(r.get("completion"))
    if text is None or not str(text).strip():
        problems.append("empty reply from tested model")
    info = r.get("info") or {}
    fb = info.get("judge_feedback")
    judges = fb[0].get("judges") if isinstance(fb, list) and fb and isinstance(fb[0], dict) else None
    if not judges:
        problems.append("no grading data (error during grading? the tool scores this 0)")
    else:
        n_crit = len(info.get("criteria") or [])
        for j in judges:
            if len(j.get("raw") or []) != n_crit:
                problems.append(f"incomplete grading: {j.get('model')} has {len(j.get('raw') or [])} of {n_crit} verdicts")
    return problems, judges or []


def main(run_dir):
    rows = sorted((json.loads(line) for line in open(os.path.join(run_dir, "results.jsonl"))),
                  key=lambda r: r["example_id"])
    report, conv_problems = {}, []
    for r in rows:
        conv = r["example_id"] + 1
        problems, judges = conversation_problems(r)
        conv_problems += [(conv, p) for p in problems]
        n_crit = len(r["info"].get("criteria") or [])
        for j in judges:
            g = report.setdefault(j["model"], {"graded": 0, "no_reply": [], "unreadable": []})
            flags = j.get("failed")
            for idx, raw in enumerate(j.get("raw") or []):
                g["graded"] += 1
                where = (conv, idx + 1, n_crit)
                if raw is None:
                    g["no_reply"].append(where)
                elif not readable(raw) or (flags is not None and idx < len(flags) and flags[idx]):
                    g["unreadable"].append(where)
    total = len(conv_problems)
    print(f"{run_dir}: {len(rows)} conversations")
    print(f"Conversation problems: {len(conv_problems)} "
          f"(in {len({c for c, _ in conv_problems})} conversations)")
    for conv, p in conv_problems:
        print(f"   conversation {conv}: {p}")
    for model, g in report.items():
        failed = len(g["no_reply"]) + len(g["unreadable"])
        total += failed
        print(f"{model}: {failed} failed of {g['graded']} criteria "
              f"({len(g['no_reply'])} no reply, {len(g['unreadable'])} unreadable)")
        for kind in ("no_reply", "unreadable"):
            for conv, crit, n in g[kind]:
                print(f"   {kind:10s} conversation {conv}, criterion {crit} of {n}")
    print("Scores are final." if total == 0 else
          "Scores are NOT final: fix the problems above (re-grade failed criteria with regrade_failed.py; re-run "
          "conversations with conversation problems) before using them.")
    return 0 if total == 0 else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
