#!/usr/bin/env python3
"""starx provider-tap.

A tiny OpenAI-compatible local proxy that:
  * injects the `x-opencode-session` header required by OpenCode Go,
  * forwards to the Go inference gateway,
  * records per-request telemetry (tokens, cost, latency, bytes) to a JSONL trace.

This exists so agents that cannot emit the Go session header (pi, goose, hermes)
can still use the same subscription-gateway models, and so every agent's model
traffic is observable in one uniform format.

Usage:
    set OPENCODE_API_KEY=... ; python provider-tap/tap.py
    # then point an agent at base URL  http://127.0.0.1:8787/v1
"""
import http.server
import json
import os
import time
import uuid
import datetime
import threading
import urllib.request
import urllib.error

GO_BASE = os.environ.get("GO_BASE", "https://opencode.ai/inference/go/openai/v1").rstrip("/")
API_KEY = os.environ.get("OPENCODE_API_KEY", "")
PORT = int(os.environ.get("TAP_PORT", "8787"))
_HERE = os.path.dirname(os.path.abspath(__file__))
TRACE_ROOT = os.environ.get("TAP_TRACE_DIR", os.path.join(_HERE, "..", "traces", "raw"))
os.makedirs(TRACE_ROOT, exist_ok=True)
LOG = os.path.join(TRACE_ROOT, "requests.jsonl")
_lock = threading.Lock()


def log(rec):
    rec["ts"] = datetime.datetime.utcnow().isoformat() + "Z"
    with _lock:
        with open(LOG, "a", encoding="utf-8") as f:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")


def parse_usage_stream(raw: bytes):
    usage = None
    for line in raw.splitlines():
        line = line.strip()
        if not line.startswith(b"data:"):
            continue
        payload = line[5:].strip()
        if payload == b"[DONE]":
            continue
        try:
            obj = json.loads(payload)
        except Exception:
            continue
        if isinstance(obj, dict) and obj.get("usage"):
            usage = obj["usage"]
        if isinstance(obj, dict) and obj.get("opencode"):
            if usage is None:
                usage = {}
            usage["opencode"] = obj["opencode"]
    return usage


class Handler(http.server.BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, *a):
        pass

    def _target(self, path):
        suffix = path[3:] if path.startswith("/v1") else path
        return GO_BASE + suffix

    def do_GET(self):
        if self.path.rstrip("/").endswith("/models"):
            self._forward("GET", b"")
        else:
            self.send_error(404)

    def do_POST(self):
        n = int(self.headers.get("Content-Length", "0") or 0)
        body = self.rfile.read(n) if n else b""
        self._forward("POST", body)

    def _forward(self, method, body):
        hdrs = {}
        for k, v in self.headers.items():
            if k.lower() in ("host", "authorization", "content-length",
                             "x-opencode-session", "accept-encoding", "connection"):
                continue
            hdrs[k] = v
        hdrs["Authorization"] = "Bearer " + API_KEY
        hdrs["x-opencode-session"] = str(uuid.uuid4())

        model = None
        stream = False
        if body:
            try:
                obj = json.loads(body)
                model = obj.get("model")
                stream = bool(obj.get("stream"))
                if stream:
                    so = obj.get("stream_options") or {}
                    so["include_usage"] = True
                    obj["stream_options"] = so
                    body = json.dumps(obj).encode()
            except Exception:
                pass

        req = urllib.request.Request(
            self._target(self.path),
            data=(body if method != "GET" else None),
            headers=hdrs,
            method=method,
        )
        t0 = time.monotonic()
        ttft = None
        status = 0
        usage = None
        content = b""
        try:
            resp = urllib.request.urlopen(req, timeout=600)
            status = resp.status
            ctype = resp.headers.get("Content-Type", "application/json")
            if stream:
                self.send_response(status)
                self.send_header("Content-Type", ctype)
                self.send_header("Cache-Control", "no-cache")
                self.send_header("Transfer-Encoding", "chunked")
                self.end_headers()
                while True:
                    chunk = resp.read(4096)
                    if not chunk:
                        break
                    if ttft is None:
                        ttft = (time.monotonic() - t0) * 1000.0
                    content += chunk
                    self.wfile.write(b"%x\r\n" % len(chunk) + chunk + b"\r\n")
                    self.wfile.flush()
                self.wfile.write(b"0\r\n\r\n")
                self.wfile.flush()
                usage = parse_usage_stream(content)
            else:
                content = resp.read()
                self.send_response(status)
                self.send_header("Content-Type", ctype)
                self.send_header("Content-Length", str(len(content)))
                self.end_headers()
                self.wfile.write(content)
                self.wfile.flush()
                try:
                    j = json.loads(content)
                    usage = j.get("usage")
                    if isinstance(j.get("opencode"), dict):
                        usage = usage or {}
                        usage["opencode"] = j["opencode"]
                except Exception:
                    pass
        except urllib.error.HTTPError as e:
            status = e.code
            err = e.read()
            try:
                self.send_response(status)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(err)))
                self.end_headers()
                self.wfile.write(err)
                self.wfile.flush()
            except Exception:
                pass
            usage = {"error": err.decode("utf-8", "replace")[:800]}
        except Exception as e:  # noqa
            status = 502
            try:
                self.send_error(502, str(e))
            except Exception:
                pass
            usage = {"error": str(e)[:800]}

        dt = (time.monotonic() - t0) * 1000.0
        cost = None
        if isinstance(usage, dict):
            cost = usage.get("cost")
            oc = usage.get("opencode")
            if cost is None and isinstance(oc, dict):
                cost = oc.get("list_cost")
        log({
            "model": model,
            "stream": stream,
            "status": status,
            "duration_ms": round(dt, 1),
            "ttft_ms": round(ttft, 1) if ttft is not None else None,
            "req_bytes": len(body) if body else 0,
            "resp_bytes": len(content),
            "cost_usd": cost,
            "usage": usage,
        })


class ThreadingServer(http.server.ThreadingHTTPServer):
    daemon_threads = True
    allow_reuse_address = True


if __name__ == "__main__":
    print(f"starx provider-tap :{PORT} -> {GO_BASE}")
    print(f"telemetry -> {LOG}")
    if not API_KEY:
        print("WARNING: OPENCODE_API_KEY not set; upstream will reject requests")
    ThreadingServer(("127.0.0.1", PORT), Handler).serve_forever()
