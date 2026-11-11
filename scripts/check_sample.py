"""Free local check: which conversations would `-n N` select? No API calls are made.

Usage: python check_sample.py <seed|none> <n> <out.json>
Loads the HealthBench environment the same way medarc-eval does and calls get_eval_dataset(n),
which is what the eval loop uses to pick its inputs.
"""
import json
import sys

import verifiers as vf

seed_arg, n, out = sys.argv[1], int(sys.argv[2]), sys.argv[3]
kwargs = {"judge_model": ["openai/gpt-4.1"], "judge_base_url": ["https://openrouter.ai/api/v1"]}
if seed_arg != "none":
    kwargs["sample_seed"] = int(seed_arg)

env = vf.load_environment("healthbench", **kwargs)
ds = env.get_eval_dataset(n=n)
rows = [
    {"pos": i, "prompt_id": r["info"]["prompt_id"], "theme": r["info"]["theme"], "n_criteria": len(r["info"]["criteria"])}
    for i, r in enumerate(ds)
]
json.dump(rows, open(out, "w"), indent=1)
print(f"seed={seed_arg} n={len(rows)} written to {out}")
