"""Stop-rule check after one model of the full HealthBench run (free, read-only; never changes the run folder).

Usage (run like grader_failures.py, so the tool's own JSON reader is used):
  cd ~/medbench-project/medmarks/environments/healthbench
  uv run --project ~/medbench-project/medmarks python ~/medbench-project/scripts/healthbench_full_gate.py <run_dir>

Exit 0 = no grader-side problem (a list run may start the next model)
     1 = grader-side problem (a list run stops here)
     2 = could not check (missing or unreadable results; a list run stops here too)

Grader-side problems (decided 2026-11-19; the list stops on any of them):
  (a) any criterion a grader finally failed: no reply, unreadable reply, or the guard's "failed" flag, counted with
      grader_failures.py's own rules;
  (b) a conversation whose tested-model reply is fine (no error, non-empty) but has no grading data or incomplete
      grading: the tool leaves this behind after an error during grading and scores it 0 without warning;
  (c) more than 1 in 100 gpt-4.1 calls rejected with a 429: 429s / (verdicts + 429s), counted from the guard's
      "rate-limited; holding" lines exactly as healthbench_test_report.py does.
Tested-model problems (reported only; handled afterwards under the re-ask rule (rule 22) and the blank-answer rule):
  request errors, empty replies, and any grading gap on those same conversations (a consequence of the tested-model
  problem, not of the graders).
Prints counts and conversation numbers only, never conversation or reply text (rule 30).
"""
import glob
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import grader_failures as gf  # noqa: E402  (imports the tool's healthbench._parse_json)

GPT41 = "openai/gpt-4.1"
MAX_429_SHARE = 0.01


def check(rows, logs):
    """rows = results.jsonl rows; logs = the run's env_worker_*.log text. Returns (exit code, report lines)."""
    out = []
    if not rows:
        return 2, ["GATE: no rows", "GATE RESULT: CANNOT CHECK"]
    rows = sorted(rows, key=lambda r: r["example_id"])

    tested_err, tested_empty, grading_gap_tested, grading_gap_grader = [], [], [], []
    failed = {}      # grader -> list of (conversation, criterion)
    verdicts = {}    # grader -> criteria with a reply
    for r in rows:
        conv = r["example_id"] + 1
        problems, judges = gf.conversation_problems(r)
        has_err = bool(r.get("error"))
        text = gf.reply_text(r.get("completion"))
        is_empty = text is None or not str(text).strip()
        if has_err:
            tested_err.append(conv)
        if is_empty:
            tested_empty.append(conv)
        gaps = [p for p in problems if p.startswith(("no grading data", "incomplete grading"))]
        if gaps:
            (grading_gap_tested if (has_err or is_empty) else grading_gap_grader).append(conv)
        for j in judges:
            m = j.get("model")
            failed.setdefault(m, [])
            verdicts.setdefault(m, 0)
            flags = j.get("failed")
            for idx, raw in enumerate(j.get("raw") or []):
                bad = raw is None or not gf.readable(raw) or (flags is not None and idx < len(flags) and flags[idx])
                if bad:
                    failed[m].append((conv, idx + 1))
                if raw is not None:
                    verdicts[m] += 1

    n429 = logs.count(f"{GPT41} rate-limited; holding")
    calls = verdicts.get(GPT41, 0) + n429
    share = n429 / calls if calls else 0.0

    print = out.append  # collect the report lines
    print(f"{len(rows)} conversations")
    print("Tested-model side (reported only; does not stop the list):")
    print(f"   request errors: {len(tested_err)}" + (f"  conversations {tested_err}" if tested_err else ""))
    print(f"   empty replies: {len(tested_empty)}" + (f"  conversations {tested_empty}" if tested_empty else ""))
    print(f"   grading gaps on those conversations: {len(grading_gap_tested)}"
          + (f"  conversations {grading_gap_tested}" if grading_gap_tested else ""))
    print("Grader side (any of these stops the list):")
    reasons = []
    for m in sorted(failed):
        print(f"   {m}: {len(failed[m])} criteria finally failed, {verdicts[m]} with a reply")
        if failed[m]:
            reasons.append(f"{m}: {len(failed[m])} failed criteria")
    if not failed:
        print("   no grader verdicts found at all")
        reasons.append("no grader verdicts")
    print(f"   grading gaps on conversations with a good reply: {len(grading_gap_grader)}"
          + (f"  conversations {grading_gap_grader}" if grading_gap_grader else ""))
    if grading_gap_grader:
        reasons.append(f"{len(grading_gap_grader)} conversations with grading gaps")
    print(f"   {GPT41} 429s: {n429} of ~{calls} calls ({share:.2%}; stop if over {MAX_429_SHARE:.0%})")
    if share > MAX_429_SHARE:
        reasons.append(f"{GPT41} 429 share {share:.2%}")
    if reasons:
        print("GATE RESULT: STOP (grader-side problem: " + "; ".join(reasons) + ")")
        return 1, out
    print("GATE RESULT: OK (no grader-side problem)")
    return 0, out


def main(run_dir):
    try:
        rows = [json.loads(l) for l in open(os.path.join(run_dir, "results.jsonl"))]
        logs = "".join(open(p).read() for p in glob.glob(os.path.join(run_dir, "env_worker_*.log")))
    except Exception as e:
        print(f"GATE: cannot read results in {run_dir}: {type(e).__name__}")
        print("GATE RESULT: CANNOT CHECK")
        return 2
    code, lines = check(rows, logs)
    print(f"GATE for {run_dir}")
    print("\n".join(lines))
    return code


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
