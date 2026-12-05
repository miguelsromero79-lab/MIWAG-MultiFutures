"""Loopback-only HTTP interface; no external services or browser libraries."""

from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import math
from pathlib import Path
import secrets
import webbrowser
from urllib.parse import parse_qs, urlparse

from .jobs import Jobs
from .results import files, read, snapshot


def handler(jobs, token):
    class Handler(BaseHTTPRequestHandler):
        def send(self, body, content_type="application/json", status=200):
            self.send_response(status)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("Content-Security-Policy", "default-src 'self'; style-src 'self'; script-src 'self'; frame-ancestors 'none'")
            self.end_headers()
            self.wfile.write(body)

        def local_request(self):
            return self.headers.get("Host") in (f"127.0.0.1:{self.server.server_port}",
                                                f"localhost:{self.server.server_port}")

        def do_GET(self):
            if not self.local_request():
                return self.send(b'{"error":"Local requests only"}', status=403)
            try:
                url = urlparse(self.path)
                query = parse_qs(url.query)
                if url.path in ("/eu-funded.png", "/multifutures.svg", "/iiasa.png"):
                    kind = "image/png" if url.path.endswith(".png") else "image/svg+xml"
                    return self.send(Path(__file__).with_name(url.path[1:]).read_bytes(), kind)
                if url.path in ("/", "/app.js", "/style.css"):
                    name = "index.html" if url.path == "/" else url.path[1:]
                    body = Path(__file__).with_name(name).read_text(encoding="utf-8").replace("__TOKEN__", token)
                    kind = {"index.html": "text/html", "app.js": "text/javascript", "style.css": "text/css"}[name]
                    return self.send(body.encode(), kind + "; charset=utf-8")
                if url.path == "/api/status":
                    result = jobs.status()
                elif url.path in ("/api/results", "/api/download"):
                    with jobs.lock:
                        folder = snapshot(jobs.root, query.get("folder", [""])[0])
                        if query.get("folder", [""])[0] != jobs.state["folder"]:
                            raise ValueError("No saved results available")
                        if url.path == "/api/results":
                            result = read(folder)
                        else:
                            requested = (folder / query.get("file", [""])[0]).resolve()
                            if requested not in [p.resolve() for p in files(folder)]:
                                raise ValueError("Unknown output file")
                            return self.send(requested.read_bytes(), "text/csv; charset=utf-8")
                else:
                    return self.send(b'{"error":"Not found"}', status=404)
                self.send(json.dumps(result, allow_nan=False).encode())
            except (OSError, ValueError, KeyError, TypeError) as error:
                self.send(json.dumps(dict(error=str(error))).encode(), status=400)

        def do_POST(self):
            try:
                if not self.local_request() or self.headers.get("X-MIWAG-Token") != token:
                    return self.send(b'{"error":"Invalid session"}', status=403)
                length = int(self.headers.get("Content-Length", "0"))
                if not 0 < length <= 4096:
                    raise ValueError("Invalid request size")
                values = json.loads(self.rfile.read(length))
                if not isinstance(values, dict):
                    raise ValueError("Expected a request object")
                if self.path == "/api/run":
                    limit, tol = values.get("max_iter", 20), values.get("tol", .5)
                    if type(limit) is not int or limit < 0 or not isinstance(tol, (int, float)) or not math.isfinite(tol) or tol <= 0:
                        raise ValueError("Iterations must be nonnegative and tolerance positive and finite")
                    result = jobs.start(max_iter=limit, tol=tol)
                else:
                    return self.send(b'{"error":"Not found"}', status=404)
                self.send(json.dumps(result).encode(), status=202)
            except (OSError, ValueError, TypeError) as error:
                self.send(json.dumps(dict(error=str(error))).encode(), status=400)

        def log_message(self, format, *args):
            pass
    return Handler


def serve(data, root, port=8765, open_browser=False):
    jobs = Jobs(data, root)
    with ThreadingHTTPServer(("127.0.0.1", port), handler(jobs, secrets.token_urlsafe(32))) as server:
        url = f"http://127.0.0.1:{server.server_port}"
        print(f"MIWAG interface: {url}", flush=True)
        print("Keep this process running. Press Ctrl+C to stop.", flush=True)
        if open_browser:
            try:
                opened = webbrowser.open(url)
            except (OSError, webbrowser.Error):
                opened = False
            if not opened:
                print(f"Could not open the browser automatically. Open {url} manually.", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
