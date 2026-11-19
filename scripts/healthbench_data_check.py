"""Compare OpenAI's official HealthBench file with the data the tool loads (free, offline, read-only).

Usage (from medmarks/, offline):
  HF_DATASETS_OFFLINE=1 HF_HUB_OFFLINE=1 .venv/bin/python ../scripts/healthbench_data_check.py <official.jsonl>
The local side is loaded exactly as the tool and sample_check.py do: load_dataset(HEALTHBENCH_DATASET_MAPPING["all"],
split="test"); the sample is .shuffle(seed=2026).select(range(500)). Conversations are matched by prompt_id.
Prints counts, prompt_ids and kinds of difference only, never conversation or rubric text (rule 30).
Kinds: "identical", "whitespace only" (equal after collapsing whitespace), or a named difference.
"""
import collections
import json
import re
import sys

from datasets import load_dataset

sys.path.insert(0, "environments/healthbench")
from healthbench import HEALTHBENCH_DATASET_MAPPING  # noqa: E402

ws = lambda s: re.sub(r"\s+", " ", s).strip() if isinstance(s, str) else s


def text_kind(a, b):
    if a == b:
        return None
    if ws(a) == ws(b):
        return "whitespace only"
    return "text differs"


def cmp_messages(o, l):
    if len(o) != len(l):
        return ["message count differs"]
    kinds = []
    for x, y in zip(o, l):
        if x.get("role") != y.get("role"):
            kinds.append("role/order differs")
        k = text_kind(x.get("content"), y.get("content"))
        if k:
            kinds.append(f"message {k}")
        extra = {k for k in set(x) ^ set(y) if (x.get(k) if k in x else y.get(k)) is not None}
        if extra:
            kinds.append("message fields differ")
    return sorted(set(kinds))


def cmp_rubrics(o, l):
    kinds = []
    if len(o) != len(l):
        kinds.append(f"criterion count differs ({len(o)} vs {len(l)})")
        ok = {(ws(c["criterion"]), c["points"], tuple(c["tags"])) for c in o}
        lk = {(ws(c["criterion"]), c["points"], tuple(c["tags"])) for c in l}
        if ok - lk: kinds.append("criterion missing locally")
        if lk - ok: kinds.append("extra criterion locally")
        return kinds
    for x, y in zip(o, l):
        k = text_kind(x["criterion"], y["criterion"])
        if k:
            kinds.append(f"criterion {k}")
        if x["points"] != y["points"] or type(x["points"]) != type(y["points"]) and float(x["points"]) != float(y["points"]):
            kinds.append("points differ")
        if list(x["tags"]) != list(y["tags"]):
            kinds.append("tags differ" if sorted(x["tags"]) != sorted(y["tags"]) else "tag order differs")
        if {k for k in set(x) ^ set(y) if (x.get(k) if k in x else y.get(k)) is not None}:
            kinds.append("criterion fields differ")
    if kinds and sorted(map(lambda c: (c["criterion"], c["points"], tuple(c["tags"])), o)) == \
            sorted(map(lambda c: (c["criterion"], c["points"], tuple(c["tags"])), l)):
        return ["criteria order differs (same criteria)"]
    return sorted(set(kinds))


def axis(c):
    return [t for t in c["tags"] if t.startswith("axis:")][0].split(":", 1)[1]


def main(path):
    official = [json.loads(line) for line in open(path)]
    full = load_dataset(HEALTHBENCH_DATASET_MAPPING["all"], split="test")
    local = full.to_list()
    print(f"official rows {len(official)}; local rows {len(local)} ({HEALTHBENCH_DATASET_MAPPING['all']})")
    print(f"official fields {sorted(official[0])}; local fields {sorted(local[0])}")
    O = {r["prompt_id"]: r for r in official}
    L = {r["prompt_id"]: r for r in local}
    print(f"unique prompt_ids: official {len(O)}, local {len(L)}")

    # 1. same set of prompt_ids
    only_o, only_l = sorted(set(O) - set(L)), sorted(set(L) - set(O))
    print(f"\n[1] prompt_id sets: {len(set(O) & set(L))} in both; only official {len(only_o)}; only local {len(only_l)}")
    for p in only_o: print(f"    only official: {p}")
    for p in only_l: print(f"    only local: {p}")

    # 2-4. per conversation
    checks = {"messages": cmp_messages, "rubrics": cmp_rubrics}
    mism = collections.defaultdict(dict)   # check -> prompt_id -> kinds
    for p in sorted(set(O) & set(L)):
        o, l = O[p], L[p]
        for name, f in checks.items():
            k = f(o["prompt" if name == "messages" else name], l["prompt" if name == "messages" else name])
            if k: mism[name][p] = k
        if list(o["example_tags"]) != list(l["example_tags"]):
            mism["example_tags"][p] = ["example tags differ"]
        for fld in sorted((set(o) | set(l)) - {"prompt", "rubrics", "example_tags", "prompt_id"}):
            if o.get(fld) != l.get(fld):
                mism[f"other field '{fld}'"][p] = ["differs"]
    n = len(set(O) & set(L))
    print()
    for i, name in enumerate(["messages", "rubrics", "example_tags"] +
                             sorted(k for k in mism if k.startswith("other")), 2):
        bad = mism.get(name, {})
        label = {"messages": "messages (roles, text, order)",
                 "rubrics": "rubric criteria (text, points, tags incl. axis)",
                 "example_tags": "conversation tags (incl. theme)"}.get(name, name)
        print(f"[{i}] {label}: {n - len(bad)} match, {len(bad)} mismatch")
        kinds = collections.Counter(k for ks in bad.values() for k in ks)
        for k, c in kinds.most_common(): print(f"    {k}: {c}")
        for p, ks in list(bad.items())[:50]: print(f"    {p}: {', '.join(ks)}")

    # totals and axis shares, both sides
    print()
    for label, rows in (("official", official), ("local", local)):
        ax = collections.Counter(axis(c) for r in rows for c in r["rubrics"])
        tot = sum(ax.values())
        print(f"[totals] {label}: {tot:,} criteria; " +
              ", ".join(f"{k} {100 * v / tot:.1f}%" for k, v in ax.most_common()))

    # sample of 500, drawn exactly as sample_check.py does
    samp = full.shuffle(seed=2026).select(range(500))
    sp = samp["prompt_id"]
    s_crit_local = sum(len(r) for r in samp["rubrics"])
    s_crit_off = sum(len(O[p]["rubrics"]) for p in sp if p in O)
    bad = {p for p in sp if p not in O or any(p in mism[k] for k in mism)}
    print(f"\n[sample] seed 2026, first 500: {len(set(sp))} unique prompt_ids; in official file {sum(p in O for p in sp)}; "
          f"criteria local {s_crit_local:,}, official {s_crit_off:,}")
    print(f"[sample] conversations matching the official file exactly (messages, criteria, points, tags, other "
          f"fields): {500 - len(bad)} of 500; mismatches {len(bad)}")
    for p in sorted(bad): print(f"    {p}")
    any_bad = only_o or only_l or any(mism.values())
    print("\nRESULT: " + ("IDENTICAL (every field of every conversation)" if not any_bad else "DIFFERENCES FOUND (see above)"))
    return 0 if not any_bad else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
