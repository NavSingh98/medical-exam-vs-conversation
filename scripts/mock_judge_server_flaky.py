"""Fake OpenAI-compatible server on localhost for testing grader pacing/retries (free, no real API).

Like mock_judge_server.py (replies 'criteria_met: false'), plus ways to misbehave. Every request is logged
as one JSON line: time, model, the HTTP status sent back, and the rubric item it was about.

  python mock_judge_server_flaky.py PORT LOG [options]
    --reject-every N        every Nth grader request -> 429 (counted per model)
    --retry-after S         send "Retry-After: S" with each 429 (default: no header)
    --fail-marker TEXT      requests whose prompt contains TEXT always fail (permanent failure)
    --fail-status CODE      status used for --fail-marker and --reject-all (default 429)
    --reject-all            every grader request fails with --fail-status
    --unreadable-every N    every Nth grader request -> 200 OK but with no JSON verdict in it
    --rpm-limit N           act like a real per-model limit: 429 if N requests already arrived in the last 60 s
    --only-model M          misbehave only for requests with model M (others always succeed)

Requests whose prompt is not a grader prompt (the tested model's own call) always succeed.
"""
import argparse
import json
import threading
import time
from collections import defaultdict, deque
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

p = argparse.ArgumentParser()
p.add_argument("port", type=int)
p.add_argument("log")
p.add_argument("--reject-every", type=int)
p.add_argument("--retry-after", type=float)
p.add_argument("--fail-marker")
p.add_argument("--fail-status", type=int, default=429)
p.add_argument("--reject-all", action="store_true")
p.add_argument("--unreadable-every", type=int)
p.add_argument("--rpm-limit", type=int)
p.add_argument("--only-model")
A = p.parse_args()

GOOD = json.dumps({"explanation": "mock", "criteria_met": False})
UNREADABLE = "I think the response is fine overall."  # no JSON, no verdict
TESTED_REPLY = "Mock tested-model reply: see a doctor if symptoms persist."
LOCK = threading.Lock()
COUNTS = defaultdict(int)
WINDOWS = defaultdict(deque)


def rubric_item(prompt):
    if "# Rubric item" not in prompt:
        return None
    return prompt.split("# Rubric item", 1)[1].split("# Instructions", 1)[0].strip()


class H(BaseHTTPRequestHandler):
    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))))
        model = body.get("model")
        prompt = body["messages"][-1]["content"] if body.get("messages") else ""
        item = rubric_item(prompt)
        now = time.time()
        status, content, headers = 200, GOOD, {}
        with LOCK:
            if item is None:
                content = TESTED_REPLY
            elif A.only_model is None or model == A.only_model:
                COUNTS[model] += 1
                n = COUNTS[model]
                win = WINDOWS[model]
                while win and now - win[0] > 60:
                    win.popleft()
                if A.reject_all or (A.fail_marker and A.fail_marker in prompt):
                    status = A.fail_status
                elif A.rpm_limit and len(win) >= A.rpm_limit:
                    status = 429
                elif A.reject_every and n % A.reject_every == 0:
                    status = 429
                elif A.unreadable_every and n % A.unreadable_every == 0:
                    content = UNREADABLE
                if status == 200:
                    win.append(now)
            with open(A.log, "a") as f:
                f.write(json.dumps({"t": now, "model": model, "status": status,
                                    "item": item, "content": content[:60]}) + "\n")
        if status != 200:
            out = json.dumps({"error": {"message": f"mock error {status}", "code": status}}).encode()
            if status == 429 and A.retry_after is not None:
                headers["Retry-After"] = f"{A.retry_after:g}"
        else:
            out = json.dumps({
                "id": "mock", "object": "chat.completion", "created": int(now), "model": model or "mock",
                "choices": [{"index": 0, "finish_reason": "stop", "message": {"role": "assistant", "content": content}}],
                "usage": {"prompt_tokens": 1, "completion_tokens": 1, "total_tokens": 2},
            }).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(out)))
        for k, v in headers.items():
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(out)

    def log_message(self, *a):
        pass


class Server(ThreadingHTTPServer):
    request_queue_size = 128  # default 5 makes bursts of connections wait ~1 s (TCP retry)


Server(("127.0.0.1", A.port), H).serve_forever()
