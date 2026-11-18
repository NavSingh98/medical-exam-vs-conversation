"""Read the OpenRouter key's usage and limit (free: GET https://openrouter.ai/api/v1/key). Never prints the key.

Usage: python3 -I key_usage.py [label] [out.jsonl]
Reads the key from OPENROUTER_API_KEY. Prints one JSON line (time, label, usage, limit, limit_remaining) and, if
out.jsonl is given, appends it there too. Exit 1 if the key is missing or the request fails.
"""
import datetime
import json
import os
import sys
import urllib.request

label = sys.argv[1] if len(sys.argv) > 1 else ""
out = sys.argv[2] if len(sys.argv) > 2 else None
key = os.environ.get("OPENROUTER_API_KEY")
if not key:
    print(json.dumps({"label": label, "error": "OPENROUTER_API_KEY is not set"}))
    sys.exit(1)
req = urllib.request.Request("https://openrouter.ai/api/v1/key",
                             headers={"Authorization": f"Bearer {key}", "User-Agent": "medbench-key-check"})
row = {"time_utc": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "label": label}
try:
    with urllib.request.urlopen(req, timeout=30) as r:
        data = json.load(r).get("data", {})
    row.update({k: data.get(k) for k in ("usage", "limit", "limit_remaining")})
    code = 0
except Exception as e:  # report the failure without echoing headers (which hold the key)
    row["error"] = f"{type(e).__name__}: {str(e)[:200]}"
    code = 1
line = json.dumps(row)
print(line)
if out:
    with open(out, "a") as f:
        f.write(line + "\n")
sys.exit(code)
