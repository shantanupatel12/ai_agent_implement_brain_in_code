import json, sys
from http.server import BaseHTTPRequestHandler
from pathlib import Path
from urllib.parse import urlsplit

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent / "src"))
from implement_brain_in_code.runner import ROOT, run_all

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        route = urlsplit(self.path).path
        if route == "/":
            body, kind = (HERE / "index.html").read_bytes(), "text/html"
        elif route == "/api/run":
            # Vercel functions have a read-only deployment filesystem.
            body = json.dumps(run_all(Path("/tmp/brain-in-code-runs.jsonl"))).encode()
            kind = "application/json"
        elif route == "/favicon.ico":
            self.send_response(204)
            self.end_headers()
            return
        else:
            return self.send_error(404)
        self.send_response(200)
        self.send_header("Content-Type", kind + "; charset=utf-8")
        self.end_headers()
        self.wfile.write(body)
