"""Send ONE HealthBench conversation from a finished run to OpenRouter, pinned to one provider (PAID: one call).

Usage: python3 -I probe_provider.py <run_dir> <conversation_number> <model> <provider_slug> <quantization> \
           <reasoning_json|-> <out.jsonl> [--dry] [--text-out <path.jsonl>]
Rebuilds the request exactly as the tool (verifiers' chat client) sends it: the conversation's prompt messages
(empty system message; earlier assistant turns carry "tool_calls": null and "reasoning_content": null), "n": 1,
"usage": {"include": true}, the reasoning setting, and provider {"order": [slug], "allow_fallbacks": false,
"quantizations": [quantization]}. No length cap. Key from OPENROUTER_API_KEY, never printed.
Prints and appends one JSON line with NO conversation or reply text: HTTP status; on error the full error object
(message, code, metadata.raw, provider_name, provider_error_code if any); on success the answering provider,
finish reason, reply and reasoning lengths (characters), tokens and reported cost. --dry prints the request shape
(roles, keys, lengths) without sending. --text-out appends the reply and reasoning TEXT to a separate file, for
checking replies by eye; point it at a scratch folder, never at the notes or a committed file.
"""
import datetime
import json
import os
import sys
import urllib.error
import urllib.request

run_dir, conv, model, slug, quant, reasoning, out = sys.argv[1:8]
dry = "--dry" in sys.argv
text_out = sys.argv[sys.argv.index("--text-out") + 1] if "--text-out" in sys.argv else None
row = next(json.loads(l) for l in open(f"{run_dir}/results.jsonl") if json.loads(l)["example_id"] == int(conv) - 1)


def wire(m):  # the shape verifiers' to_native_prompt produces for each role
    if m["role"] == "assistant":
        return {"role": "assistant", "content": m.get("content"), "tool_calls": None, "reasoning_content": None}
    return {"role": m["role"], "content": m.get("content")}


body = {"model": model, "messages": [wire(m) for m in row["prompt"]], "n": 1,
        "provider": {"order": [slug], "allow_fallbacks": False, "quantizations": [quant]}, "usage": {"include": True}}
if reasoning != "-":
    body["reasoning"] = json.loads(reasoning)
shape = [{k: (v if k == "role" or v is None else f"<{len(v)} chars>") for k, v in m.items()} for m in body["messages"]]
if dry:
    print(json.dumps({"conversation": int(conv), "provider": body["provider"], "reasoning": body.get("reasoning"),
                      "messages": shape}))
    sys.exit(0)

key = os.environ.get("OPENROUTER_API_KEY")
if not key:
    sys.exit("OPENROUTER_API_KEY is not set")
req = urllib.request.Request("https://openrouter.ai/api/v1/chat/completions", data=json.dumps(body).encode(),
                             headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json",
                                      "User-Agent": "medbench-probe"})
res = {"time_utc": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
       "conversation": int(conv), "model": model, "pin": f"{slug}/{quant}", "reasoning": body.get("reasoning")}
try:
    with urllib.request.urlopen(req, timeout=600) as r:
        status, data = r.status, json.load(r)
except urllib.error.HTTPError as e:
    status, data = e.code, json.loads(e.read().decode() or "{}")
except Exception as e:  # never echo headers
    status, data = None, {"error": {"message": f"{type(e).__name__}: {str(e)[:200]}"}}
res["http_status"] = status
if "error" in data:
    res["error"] = data["error"]  # message, code, metadata (raw, provider_name, ...): provider text, not ours
if data.get("choices"):
    msg = data["choices"][0].get("message") or {}
    res.update({"provider": data.get("provider"), "finish_reason": data["choices"][0].get("finish_reason"),
                "reply_chars": len(msg.get("content") or ""), "reasoning_chars": len(msg.get("reasoning") or ""),
                "usage": data.get("usage")})
    if text_out:
        with open(text_out, "a") as f:
            f.write(json.dumps({"conversation": int(conv), "pin": res["pin"], "content": msg.get("content"),
                                "reasoning": msg.get("reasoning")}) + "\n")
line = json.dumps(res)
print(line)
with open(out, "a") as f:
    f.write(line + "\n")
