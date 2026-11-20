"""Free test of copy-and-resume on HealthBench against the fake server (counts and ids only, no text: rule 30).

Usage:
  python3 -I healthbench_resume_check.py tree <dir>          print a SHA-256 over every file in <dir> (names + bytes)
  python3 -I healthbench_resume_check.py prep <orig> <copy> <id,id,...>
        copy <orig> to <copy> (must not exist) and delete those example_ids from the copy's results.jsonl
  python3 -I healthbench_resume_check.py verify <orig> <copy> <id,id,...> <mock_log> <model> <sampling_args_json> <tree_before>
        checks, after `medarc-eval ... --resume <copy>` against the fake server:
        1. only the deleted conversations went to the tested model (count, model name, sampling args, conversation
           length matches the original prompt), nothing else;
        2. both graders graded every criterion of them (gpt-4.1 and gpt-4.1-mini call counts) at the guard's pacing
           (mean spacing over any 10 calls: gpt-4.1 >= 1.2 s
           at 50/min, mini >= 0.2 s at 300/min, within 1%);
        3. the copy has 500 rows with the same example_ids as the original, each once;
        4. untouched conversations are byte-for-byte the same rows (so the same scores);
        5. redone conversations are the same conversations (same prompt_id, prompt and criteria) and fully graded;
        6. the original folder is unchanged (tree checksum).
"""
import hashlib
import json
import os
import shutil
import sys


def tree(d):
    h = hashlib.sha256()
    for root, _, files in sorted(os.walk(d)):
        for f in sorted(files):
            p = os.path.join(root, f)
            h.update(os.path.relpath(p, d).encode() + b"\0" + open(p, "rb").read() + b"\0")
    return h.hexdigest()


def rows(d):
    return [json.loads(line) for line in open(os.path.join(d, "results.jsonl"))]


cmd = sys.argv[1]
if cmd == "tree":
    print(tree(sys.argv[2]))
    sys.exit(0)

orig, copy, ids = sys.argv[2], sys.argv[3], [int(x) for x in sys.argv[4].split(",")]
if cmd == "prep":
    assert not os.path.exists(copy), f"{copy} exists"
    shutil.copytree(orig, copy)
    keep = [r for r in rows(copy) if r["example_id"] not in ids]
    with open(os.path.join(copy, "results.jsonl"), "w") as f:
        for r in keep:
            f.write(json.dumps(r) + "\n")
    print(f"copied; deleted {500 - len(keep)} rows {sorted(ids)}; {len(keep)} left")
    sys.exit(0)

mock_log, model, sa, tree_before = sys.argv[5], sys.argv[6], json.loads(sys.argv[7]), sys.argv[8]
O = {r["example_id"]: r for r in rows(orig)}
C_rows = rows(copy)
C = {r["example_id"]: r for r in C_rows}
calls = [json.loads(line) for line in open(mock_log)]
results = []


def check(name, ok, detail=""):
    results.append(ok)
    print(f"[{'PASS' if ok else 'FAIL'}] {name}" + (f": {detail}" if detail else ""))


# 1. tested-model calls
tested = [c for c in calls if c["body"].get("model") == model]
others = [c for c in calls if c["body"].get("model") not in (model, "openai/gpt-4.1", "openai/gpt-4.1-mini")]
check("tested-model calls = deleted conversations", len(tested) == len(ids), f"{len(tested)} calls for {len(ids)} deleted")
check("no calls to any other model", not others, f"{len(others)} other")
want = {k: v for k, v in sa.items()}
got_ok = all(all(c["body"].get(k) == v for k, v in want.items()) for c in tested)
check("tested-model calls carry the identical sampling args (provider pin, reasoning)", got_ok)
lens = sorted(len(c["body"]["messages"]) for c in tested)
want_lens = sorted(len(O[i]["prompt"]) for i in ids)
check("tested-model calls have the deleted conversations' message counts", lens == want_lens, f"{lens} vs {want_lens}")

# 2. graders
crit = sum(len(O[i]["info"]["criteria"]) for i in ids)
for g, gap in (("openai/gpt-4.1", 1.2), ("openai/gpt-4.1-mini", 0.2)):
    gc = sorted(c["t"] for c in calls if c["body"].get("model") == g)
    gaps = [b - a for a, b in zip(gc, gc[1:])]
    mn = min(gaps) if gaps else 0
    # The guard spaces call STARTS exactly; arrival times at the fake server jitter by a few ms (seen in the
    # 2026-11-19 normal dry run too: min gaps 1.187 / 0.194 s). So test the rate: mean spacing over any 10 calls.
    w = [(gc[i + 10] - gc[i]) / 10 for i in range(len(gc) - 10)]
    mw = min(w) if w else 0
    check(f"{g}: one call per criterion of the deleted conversations", len(gc) == crit, f"{len(gc)} calls, {crit} criteria")
    check(f"{g}: guard pacing, mean spacing over any 10 calls >= {gap} s (within 1%)", bool(w) and mw >= gap * 0.99,
          f"min 10-call mean {mw:.3f} s; smallest single gap {mn:.3f} s")

# 3. rows and ids
check("copy has 500 rows", len(C_rows) == 500, str(len(C_rows)))
check("each example_id once", len(C) == len(C_rows))
check("same example_ids as the original", sorted(C) == sorted(O))

# 4. untouched rows identical
untouched = [i for i in O if i not in ids]
diff = [i for i in untouched if C.get(i) != O[i]]
check(f"{len(untouched)} untouched rows identical to the original (same scores)", not diff, f"{len(diff)} differ")
check("untouched rewards identical", all(C[i]["reward"] == O[i]["reward"] for i in untouched if i in C))

# 5. redone rows: same conversation, fully graded
for i in ids:
    r = C.get(i)
    if r is None:
        check(f"redone example_id {i} present", False); continue
    same = (r["info"]["prompt_id"] == O[i]["info"]["prompt_id"] and r["prompt"] == O[i]["prompt"]
            and r["info"]["criteria"] == O[i]["info"]["criteria"])
    js = (r["info"].get("judge_feedback") or [{}])[0].get("judges") or []
    n = len(r["info"]["criteria"])
    graded = len(js) == 2 and all(len(j.get("raw") or []) == n and all(x is not None for x in j["raw"]) for j in js)
    check(f"redone example_id {i} (conversation {i + 1}): same conversation, no error, both graders on all {n} criteria",
          same and not r.get("error") and graded)

# 6. original unchanged
after = tree(orig)
check("original folder unchanged (SHA-256 over all files)", after == tree_before, after[:16])
print(f"{sum(results)}/{len(results)} passed")
sys.exit(0 if all(results) else 1)
