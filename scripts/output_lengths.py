"""Output length per run, from results.jsonl token_usage (free, read-only).

Usage: python3 -I output_lengths.py <cap> <label>=<run_dir> [<label>=<run_dir> ...]

For each run: rows, rows with a token count, largest / median output tokens, and how many outputs are over <cap>.
output_tokens is OpenRouter's completion_tokens, which includes reasoning tokens.
"""
import json
import statistics
import sys
from pathlib import Path

cap = int(sys.argv[1])
print(f"label | rows | with tokens | largest | median | over {cap:,}")
for arg in sys.argv[2:]:
    label, run_dir = arg.split("=", 1)
    toks, rows = [], 0
    for line in open(Path(run_dir) / "results.jsonl"):
        rows += 1
        usage = json.loads(line).get("token_usage") or {}
        if usage.get("output_tokens"):
            toks.append(int(usage["output_tokens"]))
    over = sum(t > cap for t in toks)
    print(f"{label} | {rows} | {len(toks)} | {max(toks):,} | {statistics.median(toks):,.0f} | {over}")
