"""Prepare a re-ask of failed requests by copy-and-resume (free; never touches the original run).

Usage: python3 reask_failed.py <original_run_dir> <copy_dir> [--blank]

- If <copy_dir> doesn't exist: copies the original run there.
- Then removes from <copy_dir>/results.jsonl every row whose request failed (non-null "error").
  `medarc-eval ... --resume <copy_dir>` with the identical command then re-asks exactly those questions.
- With --blank (blank-answer rule): removes instead every row with NO error whose final answer content is empty,
  so those questions are asked again once. (Run it once only: the rule allows one retry.)
- Prints how many rows were removed (0 = nothing left to re-ask) and their example_ids.
"""

import hashlib
import json
import os
import shutil
import sys

orig, copy = sys.argv[1], sys.argv[2]
blank_mode = "--blank" in sys.argv


def is_blank(r):
    c = r.get("completion")
    content = c if isinstance(c, str) else ((c[-1] if c else {}).get("content") or "")
    return not r.get("error") and not str(content).strip()


digest = hashlib.sha256(open(os.path.join(orig, "results.jsonl"), "rb").read()).hexdigest()
if not os.path.exists(copy):
    shutil.copytree(orig, copy)
    print(f"copied {orig} -> {copy}")
path = os.path.join(copy, "results.jsonl")
rows = [json.loads(line) for line in open(path)]
drop = is_blank if blank_mode else (lambda r: bool(r.get("error")))
keep = [r for r in rows if not drop(r)]
failed = sorted(r["example_id"] for r in rows if drop(r))
with open(path, "w") as f:
    for r in keep:
        f.write(json.dumps(r) + "\n")
after = hashlib.sha256(open(os.path.join(orig, "results.jsonl"), "rb").read()).hexdigest()
print(f"rows {len(rows)}, removed {len(failed)} {'blank' if blank_mode else 'failed'} rows to re-ask: {failed}")
print(f"original results.jsonl unchanged: {digest == after}")
print(f"TO_REASK={len(failed)}")
