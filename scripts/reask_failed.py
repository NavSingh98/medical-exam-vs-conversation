"""Prepare a re-ask of failed requests by copy-and-resume (free; never touches the original run).

Usage: python3 reask_failed.py <original_run_dir> <copy_dir>

- If <copy_dir> doesn't exist: copies the original run there.
- Then removes from <copy_dir>/results.jsonl every row whose request failed (non-null "error").
  `medarc-eval ... --resume <copy_dir>` with the identical command then re-asks exactly those questions.
- Prints how many rows were removed (0 = nothing left to re-ask) and their example_ids.
"""

import hashlib
import json
import os
import shutil
import sys

orig, copy = sys.argv[1], sys.argv[2]
digest = hashlib.sha256(open(os.path.join(orig, "results.jsonl"), "rb").read()).hexdigest()
if not os.path.exists(copy):
    shutil.copytree(orig, copy)
    print(f"copied {orig} -> {copy}")
path = os.path.join(copy, "results.jsonl")
rows = [json.loads(line) for line in open(path)]
keep = [r for r in rows if not r.get("error")]
failed = sorted(r["example_id"] for r in rows if r.get("error"))
with open(path, "w") as f:
    for r in keep:
        f.write(json.dumps(r) + "\n")
after = hashlib.sha256(open(os.path.join(orig, "results.jsonl"), "rb").read()).hexdigest()
print(f"rows {len(rows)}, removed {len(failed)} failed rows to re-ask: {failed}")
print(f"original results.jsonl unchanged: {digest == after}")
print(f"TO_REASK={len(failed)}")
