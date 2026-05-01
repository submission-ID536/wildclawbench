#!/usr/bin/env python3
"""Pin every OpenRouter request to a single sub-provider.

Listens on a local port, forwards POSTs to https://openrouter.ai, and
injects ``provider: {only: [<name>]}`` into the JSON body so OpenRouter
won't fall back to other sub-providers.
"""
from __future__ import annotations

import argparse
import http.server
import json
import sys
import time
import urllib.error
import urllib.request


UPSTREAM = "https://openrouter.ai"
HOP_HEADERS = {"transfer-encoding", "content-encoding", "connection"}


class Proxy(http.server.BaseHTTPRequestHandler):
    provider = ""

    def do_POST(self) -> None:
        start = time.perf_counter()
        raw = self.rfile.read(int(self.headers.get("Content-Length", "0")))
        body = raw
        if self.path.endswith(("/chat/completions", "/completions")):
            try:
                payload = json.loads(raw.decode("utf-8"))
                payload["provider"] = {
                    "only": [self.provider],
                    "order": [self.provider],
                    "allow_fallbacks": False,
                }
                body = json.dumps(payload).encode("utf-8")
            except Exception:
                pass

        headers = {
            k: v for k, v in self.headers.items()
            if k.lower() not in {"host", "content-length", "accept-encoding"}
        }
        headers["Content-Length"] = str(len(body))
        req = urllib.request.Request(
            f"{UPSTREAM}{self.path}", data=body, headers=headers, method="POST"
        )

        status: int
        try:
            with urllib.request.urlopen(req, timeout=600) as resp:
                data = resp.read()
                status = resp.status
                resp_headers = resp.headers
        except urllib.error.HTTPError as exc:
            data = exc.read()
            status = exc.code
            resp_headers = exc.headers
        except Exception as exc:
            data = str(exc).encode("utf-8", "replace")
            status = 502
            resp_headers = None

        self.send_response(status)
        if resp_headers is not None:
            for k, v in resp_headers.items():
                if k.lower() in HOP_HEADERS:
                    continue
                self.send_header(k, v)
        else:
            self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.end_headers()
        self.wfile.write(data)

        elapsed = time.perf_counter() - start
        sys.stderr.write(
            f"{self.command} {self.path} -> {status} provider={self.provider} {elapsed:.1f}s\n"
        )
        sys.stderr.flush()

    def log_message(self, fmt: str, *args: object) -> None:
        sys.stderr.write(f"{self.log_date_time_string()} - {fmt % args}\n")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--host", default="0.0.0.0")
    ap.add_argument("--port", type=int, required=True)
    ap.add_argument("--provider", required=True)
    args = ap.parse_args()

    Proxy.provider = args.provider
    server = http.server.ThreadingHTTPServer((args.host, args.port), Proxy)
    sys.stderr.write(
        f"proxy listening on {args.host}:{args.port}; provider={args.provider}\n"
    )
    sys.stderr.flush()
    server.serve_forever()


if __name__ == "__main__":
    main()
