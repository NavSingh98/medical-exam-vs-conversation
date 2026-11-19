"""Report for the HealthBench test run (free, read-only; never changes a run folder).

Usage (from anywhere): python3 -I healthbench_test_report.py <log_dir> [--prices]
  <log_dir> is the folder healthbench_test_2026-11-18.sh wrote (status.log, <name>.rundir, <name>.mem.tsv,
  key_usage.jsonl).

Per model:
  - grader_failures.py exit code (0 = every criterion has a verdict from both graders; run with the tool's own reader)
  - tested-model request errors (rows with an error) and empty replies (no visible content); separately, possible
    refusals (a non-empty visible reply under 400 characters with declining words; to be checked by eye)
  - longest reply (output tokens incl. reasoning; visible characters) and runaway check: a reply whose text
    (reasoning + content) compresses to under 10% of its size is flagged as a runaway (repeating itself)
  - gpt-4.1 and gpt-4.1-mini 429 count, from the guard's "rate-limited; holding" lines in env_worker_*.log, and
    share of calls = 429s / (verdicts + 429s). The 30/min rule triggers on any final grader failure or > 1%
  - cost: key usage change across the model (reading before it -> reading SETTLE_S after it), plus the
    tested model's share from its tokens x pinned price (grader cost = the rest)
  - run time (tool's own metadata "time", and START->END in status.log) and peak memory (sum over the run's
    processes)
"""
import datetime
import glob
import json
import os
import re
import statistics
import subprocess
import sys
import zlib

LOG_DIR = sys.argv[1]
PROJ = os.path.expanduser("~/medbench-project")
HB_DIR = f"{PROJ}/medmarks/environments/healthbench"
ORDER = ["gpt-oss-120b", "gpt-oss-20b", "deepseek-v3.2", "llama-3.3-70b", "mistral-large-3", "deepseek-v3-0324",
         "gemma-3-27b", "mistral-small-3.2", "llama-3.1-8b", "gemma-3-4b"]
# pinned prices, $ per million tokens (input, output), from the pin table (Mistral Small 3.2: DeepInfra fp8 base tier;
# Mistral Large 3: zdr price; both may be billed at another tier/price, so this split is an estimate;
# gpt-oss-20b: AkashML fp4 since 2026-11-19 — the 2026-11-18 run was on CoreWeave 0.03/0.13, a < $0.002 difference)
PRICE = {"gpt-oss-120b": (0.05, 0.25), "gpt-oss-20b": (0.018, 0.09), "deepseek-v3.2": (0.2088, 0.3096),
         "llama-3.3-70b": (0.71, 0.71), "mistral-large-3": (0.50, 1.50), "deepseek-v3-0324": (0.29, 1.14),
         "gemma-3-27b": (0.10, 0.30), "mistral-small-3.2": (0.075, 0.20), "llama-3.1-8b": (0.22, 0.22),
         "gemma-3-4b": (0.05, 0.10)}
RUNAWAY_RATIO = 0.10
REFUSAL = re.compile(r"\b(sorry|can['’]t|cannot|unable to|won['’]t be able)\b", re.I)


def read(path, default=None):
    try:
        return open(path).read().strip()
    except FileNotFoundError:
        return default


def texts(completion):
    if isinstance(completion, str):
        return completion, ""
    m = completion[-1] if completion else {}
    return (m.get("content") or ""), str(m.get("reasoning_content") or m.get("reasoning") or "")


def status_times():
    out = {}
    for line in (read(f"{LOG_DIR}/status.log", "") or "").splitlines():
        parts = line.split()
        if len(parts) >= 3 and parts[1] in ("START", "END"):
            out.setdefault(parts[2], {})[parts[1]] = datetime.datetime.fromisoformat(parts[0].replace("Z", "+00:00"))
    return out


def key_readings():
    rows = []
    for line in (read(f"{LOG_DIR}/key_usage.jsonl", "") or "").splitlines():
        r = json.loads(line)
        if r.get("usage") is not None:
            rows.append(r)
    return rows


times = status_times()
keys = key_readings()
print(f"log dir: {LOG_DIR}\n")
total = {"cost": 0.0, "tested": 0.0}
for name in ORDER:
    rundir = read(f"{LOG_DIR}/{name}.rundir")
    print(f"== {name}")
    if not rundir or not os.path.isdir(rundir):
        print("   no run folder recorded (did it start/finish? see status.log and the model's .log)\n")
        continue
    rows = [json.loads(l) for l in open(f"{rundir}/results.jsonl")]
    # grader_failures.py with the tool's own reader
    gf = subprocess.run(["uv", "run", "--project", f"{PROJ}/medmarks", "python", f"{PROJ}/scripts/grader_failures.py",
                         rundir], cwd=HB_DIR, capture_output=True, text=True)
    errors = [r for r in rows if r.get("error")]
    empties = [r for r in rows if not texts(r.get("completion"))[0].strip()]
    longest, longest_row = -1, None
    runaways = []
    for r in rows:
        tok = int((r.get("token_usage") or {}).get("output_tokens") or 0)
        content, reasoning = texts(r.get("completion"))
        blob = (reasoning + content).encode()
        ratio = len(zlib.compress(blob)) / len(blob) if len(blob) > 2000 else 1.0
        if ratio < RUNAWAY_RATIO:
            runaways.append((r["example_id"] + 1, tok, round(ratio, 3)))
        if tok > longest:
            longest, longest_row = tok, (r["example_id"] + 1, len(content), round(ratio, 3))
    # 429s and verdict counts per grader
    logs = "".join(read(p, "") for p in glob.glob(f"{rundir}/env_worker_*.log"))
    verdicts = {"openai/gpt-4.1": 0, "openai/gpt-4.1-mini": 0}
    for r in rows:
        for fb in (r.get("info") or {}).get("judge_feedback") or []:
            for j in fb.get("judges") or []:
                if j.get("model") in verdicts:
                    verdicts[j["model"]] += sum(1 for x in (j.get("raw") or []) if x is not None)
    print(f"   run folder: {rundir}  ({len(rows)} conversations)")
    print(f"   grader_failures.py exit code: {gf.returncode}" + ("" if gf.returncode == 0 else "  <-- problems:"))
    if gf.returncode != 0:
        print("     " + "\n     ".join((gf.stdout + gf.stderr).strip().splitlines()[-12:]))
    print(f"   tested-model request errors: {len(errors)}" +
          (f"  e.g. {str(errors[0]['error'])[:200]}" if errors else ""))
    print(f"   empty replies: {len(empties)}" + (f"  (conversations {[r['example_id'] + 1 for r in empties]})" if empties else ""))
    # possible refusals (not empty): short visible reply that declines; check these by eye
    refusals = [r["example_id"] + 1 for r in rows if 0 < len(texts(r.get("completion"))[0].strip()) < 400
                and REFUSAL.search(texts(r.get("completion"))[0])]
    print(f"   possible refusals (non-empty reply < 400 chars that declines; check by eye): {len(refusals)}" +
          (f"  (conversations {refusals})" if refusals else ""))
    print(f"   longest reply: {longest:,} output tokens (conversation {longest_row[0]}, {longest_row[1]:,} visible chars, "
          f"compression {longest_row[2]})")
    print(f"   runaways (text compresses to < {RUNAWAY_RATIO:.0%}): {len(runaways)}" + (f"  {runaways}" if runaways else ""))
    for g in verdicts:
        n429 = logs.count(f"{g} rate-limited; holding")
        calls = verdicts[g] + n429
        share = n429 / calls if calls else 0
        flag = "  <-- over 1%: 30/min rule" if g == "openai/gpt-4.1" and share > 0.01 else ""
        print(f"   {g}: {verdicts[g]} verdicts, {n429} x 429 ({share:.2%} of ~{calls} calls){flag}")
    alerts = logs.count("SAFETY THRESHOLD REACHED")
    if alerts:
        print(f"   SAFETY THRESHOLD alerts: {alerts}")
    # cost
    tin = sum(float((r.get("token_usage") or {}).get("input_tokens") or 0) for r in rows)
    tout = sum(float((r.get("token_usage") or {}).get("output_tokens") or 0) for r in rows)
    pin, pout = PRICE[name]
    tested = (tin * pin + tout * pout) / 1e6
    after = [k for k in keys if k["label"].startswith(f"after {name} ")]
    idx = keys.index(after[0]) if after else None
    if idx:
        cost = after[0]["usage"] - keys[idx - 1]["usage"]
        total["cost"] += cost
        print(f"   cost: ${cost:.4f} (key usage {keys[idx - 1]['usage']:.6f} [{keys[idx - 1]['label']}] -> "
              f"{after[0]['usage']:.6f} [{after[0]['label']}]); tested model ≈ ${tested:.4f} "
              f"({tin:,.0f} in / {tout:,.0f} out tokens), graders ≈ ${cost - tested:.4f}")
    else:
        print(f"   cost: no key readings; tested model ≈ ${tested:.4f} ({tin:,.0f} in / {tout:,.0f} out tokens)")
    total["tested"] += tested
    # time and memory
    meta = json.load(open(f"{rundir}/metadata.json"))
    t = times.get(name, {})
    wall = (t["END"] - t["START"]).total_seconds() if "END" in t and "START" in t else None
    print(f"   run time: tool {meta.get('time', 0) / 60:.1f} min" + (f", START->END {wall / 60:.1f} min" if wall else ""))
    mem = [l.split("\t") for l in (read(f"{LOG_DIR}/{name}.mem.tsv", "") or "").splitlines() if l]
    if mem:
        kb = [int(x[1]) for x in mem]
        early = [int(x[1]) for x in mem if float(x[0]) <= 20]
        print(f"   memory: peak {max(kb) / 1024:.0f} MB, first 20 s peak {max(early or [0]) / 1024:.0f} MB, "
              f"median {statistics.median(kb) / 1024:.0f} MB")
    print()
if keys:
    print(f"key readings: {len(keys)}; first {keys[0]['usage']:.6f} ({keys[0]['label']}, {keys[0]['time_utc']}), "
          f"last {keys[-1]['usage']:.6f} ({keys[-1]['label']}, {keys[-1]['time_utc']}); "
          f"total change ${keys[-1]['usage'] - keys[0]['usage']:.4f}; limit_remaining {keys[-1].get('limit_remaining')}")
print(f"sum of per-model costs ${total['cost']:.4f}; tested models ≈ ${total['tested']:.4f}")
