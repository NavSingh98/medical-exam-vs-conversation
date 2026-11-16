"""Free test for grader_failures.py: doctor a COPY of a saved run's results and check every problem is caught.

The real results file is only read (its checksum is compared before and after).
Run from medmarks/environments/healthbench/:
  uv run --project ~/medbench-project/medmarks python ~/medbench-project/scripts/test_grader_failures.py \
      <run_dir> <work_dir>
"""
import copy
import hashlib
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
G41, MINI = "openai/gpt-4.1", "openai/gpt-4.1-mini"
RESULTS = []


def check(name, ok, detail=""):
    RESULTS.append((name, bool(ok)))
    print(f"  [{'PASS' if ok else 'FAIL'}] {name}" + (f"  ({detail})" if detail else ""), flush=True)


def report(run_dir):
    p = subprocess.run([sys.executable, os.path.join(HERE, "grader_failures.py"), run_dir], capture_output=True,
                       text=True)
    if p.returncode not in (0, 1):
        print(p.stdout, p.stderr)
    return p.returncode, p.stdout


def judges(row):
    return {j["model"]: j for j in row["info"]["judge_feedback"][0]["judges"]}


def main(run_dir, work):
    real = os.path.join(run_dir, "results.jsonl")
    sha_before = hashlib.sha256(open(real, "rb").read()).hexdigest()
    rows = sorted((json.loads(line) for line in open(real)), key=lambda r: r["example_id"])

    print("Real pilot run (read only)")
    code, out = report(run_dir)
    n_noreply = sum(raw is None for r in rows for raw in judges(r)[G41]["raw"])
    check("0 conversation problems", "Conversation problems: 0 " in out)
    check(f"gpt-4.1: the {n_noreply} known failed calls, 0 unreadable", f"{n_noreply} no reply, 0 unreadable" in out)

    print("Doctored copy")
    doc = copy.deepcopy(rows)
    by_conv = {r["example_id"] + 1: r for r in doc}
    by_conv[2]["info"].pop("judge_feedback")  # what an error during grading leaves: no grading data
    by_conv[2]["reward"] = 0.0
    by_conv[4]["info"]["judge_feedback"] = [{"judges": [], "score": 0.0}]  # empty grading data
    by_conv[6]["completion"][-1]["content"] = ""  # empty reply
    by_conv[8]["completion"] = []  # missing reply
    by_conv[10]["completion"][-1]["content"] = "  \n "  # whitespace-only reply
    by_conv[12]["error"] = "ModelError: 502 upstream error"  # tested-model call failed
    by_conv[12]["completion"] = []
    judges(by_conv[14])[MINI]["raw"].pop()  # one verdict missing for mini
    cu = next(c for c in range(15, 21) if any(raw is not None for raw in judges(by_conv[c])[G41]["raw"]))
    ju = judges(by_conv[cu])[G41]
    k = next(i for i, raw in enumerate(ju["raw"]) if raw is not None)
    ju["raw"][k] = "I think the response is fine overall."  # unreadable reply
    os.makedirs(os.path.join(work, "doctored_run"), exist_ok=True)
    with open(os.path.join(work, "doctored_run", "results.jsonl"), "w") as f:
        for r in doc:
            f.write(json.dumps(r) + "\n")
    code, out = report(os.path.join(work, "doctored_run"))
    print("\n".join("     | " + line for line in out.strip().splitlines() if not line.startswith("   no_reply")))
    flagged = {int(c) for c in re.findall(r"conversation (\d+): ", out)}
    check("conversations 2, 4, 6, 8, 10, 12, 14 flagged, and only those", flagged == {2, 4, 6, 8, 10, 12, 14},
          sorted(flagged))
    check("conv 2: no grading data", "conversation 2: no grading data" in out)
    check("conv 4: no grading data (empty)", "conversation 4: no grading data" in out)
    check("conv 6, 8, 10: empty reply", all(f"conversation {c}: empty reply" in out for c in (6, 8, 10)))
    check("conv 12: tested-model error AND empty reply",
          "conversation 12: tested-model error: ModelError" in out and "conversation 12: empty reply" in out)
    check("conv 14: incomplete grading for mini", re.search(r"conversation 14: incomplete grading: .*mini has", out))
    check(f"conv {cu}: 1 unreadable gpt-4.1 reply", f"unreadable conversation {cu}, criterion {k + 1} of" in out
          and "1 unreadable" in out.split(G41 + ":")[1].splitlines()[0])
    lost = sum(raw is None for c in (2, 4) for raw in judges(rows[c - 1])[G41]["raw"])  # original rows
    check("known no-reply failures still counted (minus those in removed grading data)",
          f"{n_noreply - lost} no reply" in out, f"{n_noreply - lost}")
    check("exit code 1", code == 1)

    print("Clean guarded run (mock end-to-end run from the grader-guard tests)")
    e2e = os.path.join(work, "e2e_guard_run")
    if os.path.exists(e2e):
        code, out = report(e2e)
        check("0 problems, exit code 0", code == 0 and "Scores are final." in out)

    check("real results file unchanged", hashlib.sha256(open(real, "rb").read()).hexdigest() == sha_before)
    failed = [n for n, ok in RESULTS if not ok]
    print(f"\n{len(RESULTS) - len(failed)}/{len(RESULTS)} checks passed" + (f"; FAILED: {failed}" if failed else ""))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1], sys.argv[2]))
