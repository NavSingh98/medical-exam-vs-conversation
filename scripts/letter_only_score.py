"""Primary vs letter-only MedQA scores (free, read-only). Rule: notes/model_candidates_2026-11-16.md, Part 8.

Run from medmarks/:
  HF_DATASETS_OFFLINE=1 HF_HUB_OFFLINE=1 uv run python ../scripts/letter_only_score.py <name=run_dir> [...] [--examples N]

Primary = the benchmark's own `reward`. Letter-only changes only replies the benchmark could not grade:
(a) the parser finds no <answer> tags, or (b) tags found but the grader matched nothing (method == "none").
Never changes failed requests or answers the benchmark graded as a different option.
"""

import json
import os
import re
import sys

sys.path.insert(0, os.path.join(os.getcwd(), "environments", "medqa"))
import medqa  # noqa: E402

from medarc_verifiers.rewards.multiple_choice_accuracy import multiple_choice_accuracy  # noqa: E402

PARSER = medqa.load_environment().parser

# (b) tags present: after stripping leading spaces, '*' and '(', one capital A-D then . ) : * space or end
TAG_START = re.compile(r"^[\s*(]*([A-D])(?=[.):*\s]|$)")
# (a) no tags: bold span starting with a letter (**A.  **A)  **(A)  **A**), or explicit "answer is/: A"
BOLD_LETTER = re.compile(r"\*\*\s*\(?([A-D])(?:[.)]|\)?\s*\*\*)")
ANSWER_STMT = re.compile(r"(?i:answer)\s*(?:is|:|—|-)\s*\**\s*\(?([A-D])(?![a-z])(?!\s+[a-z])")


def final_content(row):
    comp = row.get("completion")
    if isinstance(comp, list) and comp:
        return comp[-1].get("content") or ""
    return comp if isinstance(comp, str) else ""


def letter_only(row):
    """Return (correct_under_letter_only: bool, changed: bool, case: str, committed_letter or None)."""
    primary = bool(row.get("reward"))
    if row.get("error"):
        return primary, False, "failed request", None
    parsed = PARSER.parse_answer(row["completion"]) or ""
    if parsed.strip():
        details = multiple_choice_accuracy(
            llm_answer=parsed, answer_letter=row["answer"], answer_text=row["info"].get("answer_text"),
            return_details=True,
        )
        if details.method != "none":
            return primary, False, "graded by benchmark", None
        m = TAG_START.match(parsed)
        letter = m.group(1) if m else None
        case = "(b) ungradable tags"
    else:
        text = final_content(row)
        letters = set(BOLD_LETTER.findall(text)) | set(ANSWER_STMT.findall(text))
        letter = letters.pop() if len(letters) == 1 else None
        case = "(a) no tags" + ("" if len(letters) <= 1 else " (ambiguous)")
    correct = letter == row["answer"]
    return correct, correct != primary, case, letter


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    n_examples = int(sys.argv[sys.argv.index("--examples") + 1]) if "--examples" in sys.argv else 0
    if n_examples:
        args = args[:-1] if args and args[-1].isdigit() else args
    examples = []
    print(f"{'model':20s} {'n':>5s} {'primary':>8s} {'letter-only':>12s} {'changed':>8s}  ungradable (a)/(b)")
    for spec in args:
        name, run = spec.split("=", 1)
        rows = [json.loads(line) for line in open(os.path.join(run, "results.jsonl"))]
        prim = lo = changed = a_n = b_n = 0
        for r in rows:
            c, ch, case, letter = letter_only(r)
            prim += bool(r.get("reward"))
            lo += c
            changed += ch
            a_n += case.startswith("(a)")
            b_n += case.startswith("(b)")
            if ch:
                examples.append((name, r, case, letter))
        n = len(rows)
        print(f"{name:20s} {n:5d} {prim / n * 100:7.1f}% {lo / n * 100:11.1f}% {changed:8d}  {a_n}/{b_n}")
    if n_examples:
        import random

        random.seed(2026)
        for name, r, case, letter in random.sample(examples, min(n_examples, len(examples))):
            parsed = PARSER.parse_answer(r["completion"]) or ""
            print(f"\n=== {name} example_id {r['example_id']} | key {r['answer']} | case {case} | committed letter {letter}")
            print("  inside tags:", repr(parsed[:160]) if parsed else "(no tags)")
            print("  reply, last 350 chars:", final_content(r)[-350:].replace("\n", " "))


if __name__ == "__main__":
    main()
