import json, sys, collections
from datasets import load_dataset
import sys; sys.path.insert(0, "environments/healthbench")
from healthbench import HEALTHBENCH_DATASET_MAPPING
full = load_dataset(HEALTHBENCH_DATASET_MAPPING["all"], split="test")
samp = full.shuffle(seed=2026).select(range(500))
print("dataset:", HEALTHBENCH_DATASET_MAPPING["all"], "full", len(full), "sample", len(samp))
pilot = [json.loads(l) for l in open(sys.argv[1])]
pilot.sort(key=lambda d: d["example_id"])
pids = [d["info"]["prompt_id"] for d in pilot]
first = samp["prompt_id"][:20]
print("pilot n", len(pids), "example_ids", [d["example_id"] for d in pilot])
print("first 20 match (same IDs, same order):", pids == first, "| same set:", set(pids) == set(first))
for i,(a,b) in enumerate(zip(pids, first)):
    if a != b: print(" mismatch at", i, a, b)
print("unique ids in sample:", len(set(samp["prompt_id"])))
def theme(e): return [t for t in e if t.startswith("theme:")][0].split(":",1)[1]
ft = collections.Counter(theme(t) for t in full["example_tags"])
st = collections.Counter(theme(t) for t in samp["example_tags"])
print("\nTHEME | sample n | sample % | full n | full % | diff pts")
for k,_ in ft.most_common():
    print(f"{k} | {st[k]} | {100*st[k]/500:.1f} | {ft[k]} | {100*ft[k]/len(full):.1f} | {100*st[k]/500-100*ft[k]/len(full):+.1f}")
ax = collections.Counter(); fax = collections.Counter()
for rs, c in ((samp["rubrics"], ax), (full["rubrics"], fax)):
    for r in rs:
        for c_ in r:
            c[[t for t in c_["tags"] if t.startswith("axis:")][0].split(":",1)[1]] += 1
tot = sum(ax.values()); ftot = sum(fax.values())
print(f"\nsample criteria {tot} ({tot/500:.2f}/conv); expected 5724")
print("AXIS | sample n | sample % | expected (full rate) | full %")
for k,_ in fax.most_common():
    print(f"{k} | {ax[k]} | {100*ax[k]/tot:.1f} | {fax[k]/len(full)*500:.0f} | {100*fax[k]/ftot:.1f}")
