"""PAID (~1 cent): does OpenRouter's per-model request limit still hit the graders? (approved 2026-11-18)

Sends 60 tiny requests ("Hi", max_tokens 16) to one model, one launched every second (60 in ~59 s, each in
its own thread so slow replies don't delay the next launch), and counts the 429s. Then the next model.
Key read from OPENROUTER_API_KEY; never printed. Full per-request details saved as JSON lines to <out_file>.

Usage: python3 -I scripts/burst_test_graders_2026-11-18.py <out_file> [model ...]
"""

import json
import os
import sys
import threading
import time
import urllib.error
import urllib.request

URL = "https://openrouter.ai/api/v1/chat/completions"
KEY = os.environ["OPENROUTER_API_KEY"]
N, SPACING = 60, 1.0
out_file = sys.argv[1]
models = sys.argv[2:] or ["openai/gpt-4.1", "openai/gpt-4.1-mini"]


def one(model, i, t0, results):
    body = json.dumps({"model": model, "messages": [{"role": "user", "content": "Hi"}],
                       "max_tokens": 16, "temperature": 0, "usage": {"include": True}}).encode()
    req = urllib.request.Request(URL, data=body, headers={"Authorization": f"Bearer {KEY}",
                                                          "Content-Type": "application/json"})
    sent = time.time() - t0
    rec = {"model": model, "i": i, "sent_s": round(sent, 2)}
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            d = json.loads(r.read())
            rec.update(status=r.status, provider=d.get("provider"), usage=d.get("usage"),
                       headers={k: v for k, v in r.headers.items() if "ratelimit" in k.lower()})
    except urllib.error.HTTPError as e:
        raw = e.read().decode(errors="replace")
        rec.update(status=e.code, error_body=raw,
                   headers={k: v for k, v in e.headers.items()
                            if "ratelimit" in k.lower() or k.lower() == "retry-after"})
    except Exception as e:  # connection problems, timeouts
        rec.update(status=None, error_body=f"{type(e).__name__}: {e}")
    rec["done_s"] = round(time.time() - t0, 2)
    results.append(rec)


with open(out_file, "a") as f:
    for model in models:
        results, threads = [], []
        t0 = time.time()
        print(f"{time.strftime('%FT%TZ', time.gmtime())} {model}: sending {N}, one per {SPACING} s", flush=True)
        for i in range(N):
            time.sleep(max(0, t0 + i * SPACING - time.time()))
            th = threading.Thread(target=one, args=(model, i, t0, results))
            th.start()
            threads.append(th)
        for th in threads:
            th.join()
        results.sort(key=lambda r: r["i"])
        for r in results:
            f.write(json.dumps(r) + "\n")
        codes = {}
        for r in results:
            codes[r["status"]] = codes.get(r["status"], 0) + 1
        cost = sum((r.get("usage") or {}).get("cost") or 0 for r in results)
        print(f"  status counts {codes}; last launch at {results[-1]['sent_s']} s; cost from replies ${cost:.6f}")
        for msg in sorted({r["error_body"] for r in results if r.get("error_body")}):
            print("  error text:", msg)
        print("  providers:", sorted({str(r.get("provider")) for r in results if r["status"] == 200}))
