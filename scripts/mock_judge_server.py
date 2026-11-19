"""Fake grader server on localhost: records each request body (with arrival time "t"), replies 'criteria_met: false'.

Usage: python3 -I mock_judge_server.py PORT LOG [--no-text]
  --no-text  record every request field except message text: each message is saved as its role, its key names and
             the length of its content (rule 30: no conversation or reply text outside the run folders).
"""
import json
import sys
import time
from http.server import BaseHTTPRequestHandler, HTTPServer

LOG = sys.argv[2]
NO_TEXT = "--no-text" in sys.argv[3:]
CONTENT = json.dumps({"explanation": "mock", "criteria_met": False})


class H(BaseHTTPRequestHandler):
    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))))
        if NO_TEXT and isinstance(body.get("messages"), list):
            body["messages"] = [{"role": m.get("role"), "keys": sorted(m), "content_chars": len(str(m.get("content") or ""))}
                                for m in body["messages"]]
        with open(LOG, "a") as f:
            f.write(json.dumps({"t": time.time(), "path": self.path, "body": body}) + "\n")
        resp = {"id": "mock", "object": "chat.completion", "created": int(time.time()), "model": "mock",
                "choices": [{"index": 0, "finish_reason": "stop", "message": {"role": "assistant", "content": CONTENT}}],
                "usage": {"prompt_tokens": 1, "completion_tokens": 1, "total_tokens": 2}}
        out = json.dumps(resp).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(out)))
        self.end_headers()
        self.wfile.write(out)

    def log_message(self, *a):
        pass


HTTPServer(("127.0.0.1", int(sys.argv[1])), H).serve_forever()
