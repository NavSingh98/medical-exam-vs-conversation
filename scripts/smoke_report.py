"""Summarise the MedQA smoke runs (read-only).

Usage (from medmarks/): uv run python ../scripts/smoke_report.py <log_dir> <since_iso_utc>

For each of the 10 models: the newest MedQA run started after <since_iso_utc>, request errors, blank answers
(empty final content) and unreadable answers (no answer the benchmark's own parser accepts), average
input/output tokens, the full-MedQA cost estimate at pinned prices, and the score (printed last).
"""

import glob
import json
import os
import re
import sys
from datetime import datetime, timezone

MODELS = [  # (OpenRouter ID, log name, price in $/M, price out $/M)
    ("openai/gpt-oss-120b", "gpt-oss-120b", 0.05, 0.25),
    ("openai/gpt-oss-20b", "gpt-oss-20b", 0.03, 0.13),
    ("deepseek/deepseek-v3.2", "deepseek-v3.2", 0.2088, 0.3096),
    ("meta-llama/llama-3.3-70b-instruct", "llama-3.3-70b", 0.71, 0.71),
    ("mistralai/mistral-large-2512", "mistral-large-3", 0.55, 1.65),
    ("deepseek/deepseek-chat-v3-0324", "deepseek-v3-0324", 0.29, 1.14),
    ("google/gemma-3-27b-it", "gemma-3-27b", 0.10, 0.30),
    ("mistralai/mistral-small-3.2-24b-instruct", "mistral-small-3.2", 0.10, 0.30),
    ("meta-llama/llama-3.1-8b-instruct", "llama-3.1-8b", 0.22, 0.22),
    ("google/gemma-3-4b-it", "gemma-3-4b", 0.05, 0.10),
]
FULL = 1273
OUT_ROOT = os.path.expanduser("~/medbench-project/medmarks/environments/medqa/outputs/evals")
ERR_PAT = re.compile(r"error|exception|traceback|\b4\d\d\b|\b5\d\d\b|rate limit|retrying|no endpoints", re.I)


def newest_run(model, since):
    d = os.path.join(OUT_ROOT, "medqa--" + model.replace("/", "--"))
    runs = []
    for p in glob.glob(os.path.join(d, "*", "metadata.json")):
        mtime = datetime.fromtimestamp(os.path.getmtime(p), timezone.utc)
        if mtime >= since:
            runs.append((mtime, os.path.dirname(p)))
    return sorted(runs)[-1][1] if runs else None


def final_content(row):
    comp = row.get("completion")
    if isinstance(comp, list) and comp:
        c = comp[-1].get("content")
        return c if isinstance(c, str) else ("" if c is None else json.dumps(c))
    return comp if isinstance(comp, str) else ""


def main():
    log_dir, since = sys.argv[1], datetime.fromisoformat(sys.argv[2].replace("Z", "+00:00"))
    sys.path.insert(0, os.path.expanduser("~/medbench-project/medmarks/environments/medqa"))
    try:
        import medqa  # the benchmark's own module, used for its answer parser
        parser = medqa.load_environment().parser
    except Exception as e:  # noqa: BLE001
        parser = None
        print(f"(could not load medqa parser: {e}; unreadable-answer check skipped)")

    rows_out = []
    for model, name, pin, pout in MODELS:
        log = os.path.join(log_dir, name + ".log")
        log_text = open(log, errors="replace").read() if os.path.exists(log) else ""
        err_lines = [ln.strip()[:220] for ln in log_text.splitlines() if ERR_PAT.search(ln)]
        run = newest_run(model, since)
        r = {"model": model, "run": run, "err_lines": err_lines}
        if run:
            meta = json.load(open(os.path.join(run, "metadata.json")))
            rows = [json.loads(ln) for ln in open(os.path.join(run, "results.jsonl"))]
            r["n"] = len(rows)
            r["row_errors"] = [(x.get("example_id"), str(x.get("error"))[:200]) for x in rows if x.get("error")]
            r["blank"] = [x["example_id"] for x in rows if not final_content(x).strip()]
            r["unreadable"] = []
            if parser is not None:
                for x in rows:
                    if not final_content(x).strip():
                        continue
                    try:
                        ans = parser.parse_answer(x["completion"])
                    except Exception:  # noqa: BLE001
                        ans = None
                    if not ans:
                        r["unreadable"].append(x["example_id"])
            ins = [x["token_usage"]["input_tokens"] for x in rows if x.get("token_usage")]
            outs = [x["token_usage"]["output_tokens"] for x in rows if x.get("token_usage")]
            r["in_avg"] = sum(ins) / len(ins) if ins else None
            r["out_avg"] = sum(outs) / len(outs) if outs else None
            r["out_max"] = max(outs) if outs else None
            r["tok_rows"] = len(ins)
            if ins:
                r["cost20"] = (sum(ins) * pin + sum(outs) * pout) / 1e6
                r["full"] = FULL * (r["in_avg"] * pin + r["out_avg"] * pout) / 1e6
            r["score"] = meta.get("avg_reward")
            r["time"] = meta.get("time")
            secs = [x["timing"]["total"] for x in rows if isinstance(x.get("timing"), dict) and x["timing"].get("total")]
            r["sec_avg"] = sum(secs) / len(secs) if secs else None
            r["sec_max"] = max(secs) if secs else None
            # wall-clock for full MedQA at the same concurrency: this run's wall time scaled to 1,273 questions
            r["full_hours"] = (r["time"] / len(rows) * FULL / 3600) if r["time"] and rows else None
        rows_out.append(r)

    print("\n1. REQUEST ERRORS / REJECTED SETTINGS")
    for r in rows_out:
        status = "NO RUN SAVED" if not r["run"] else f"run {os.path.basename(r['run'])}, {r['n']} rows"
        print(f"  {r['model']}: {status}; row errors: {len(r.get('row_errors', []))}; suspicious log lines: {len(r['err_lines'])}")
        for e in r.get("row_errors", [])[:3]:
            print(f"      row {e[0]}: {e[1]}")
        for ln in r["err_lines"][:4]:
            print(f"      log: {ln}")
    print("\n2. BLANK / UNREADABLE ANSWERS (example_id, 0-based)")
    for r in rows_out:
        if r["run"]:
            print(f"  {r['model']}: blank {len(r['blank'])} {r['blank']}; unreadable {len(r['unreadable'])} {r['unreadable']}")
    print("\n3. AVERAGE TOKENS PER QUESTION")
    for r in rows_out:
        if r.get("in_avg") is not None:
            print(f"  {r['model']}: in {r['in_avg']:.1f}, out {r['out_avg']:.1f} (max {r['out_max']}), rows with usage {r['tok_rows']}/{r['n']}, time {r['time']:.0f}s")
    print("\n4. FULL-MEDQA COST ESTIMATE (1,273 questions, pinned prices, measured tokens)")
    tot = tot20 = 0
    for r in rows_out:
        if r.get("full") is not None:
            tot += r["full"]
            tot20 += r["cost20"]
            print(f"  {r['model']}: this run ${r['cost20']:.4f}; full MedQA ${r['full']:.3f}")
    print(f"  TOTAL: this run ${tot20:.4f}; full MedQA ${tot:.2f}")
    print("\nTIME (seconds per question = average time for one answer; full-MedQA time = this run's wall time")
    print("      scaled to 1,273 questions at the same -c)")
    for r in rows_out:
        if r.get("sec_avg") is not None:
            print(f"  {r['model']}: {r['sec_avg']:.1f} s/question (max {r['sec_max']:.1f}); run wall time {r['time']:.0f} s;"
                  f" full MedQA ≈ {r['full_hours']:.2f} h")
    print("\n6. SCORES (20 questions)")
    for r in rows_out:
        if r["run"]:
            print(f"  {r['model']}: {r['score']}")


if __name__ == "__main__":
    main()
