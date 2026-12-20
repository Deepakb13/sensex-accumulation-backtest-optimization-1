"""Vercel entry point: serves the page and the comparison API.

GET /                                        -> the page
GET /api/run?index=sensex&years=20&variant=daily&rf=6.5&lump=1&ladder=<id>
                                             -> every ladder's metrics, plus one ladder's series
"""

import json
import sys
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import backtest  # noqa: E402

INDEX_HTML = (HERE / "index.html").read_text(encoding="utf-8")
ROLLING_JSON = HERE / "data" / "rolling.json"


class handler(BaseHTTPRequestHandler):
    def _send(self, status, body, content_type):
        payload = body.encode("utf-8") if isinstance(body, str) else body
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(payload)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(payload)

    def do_GET(self):
        parsed = urlparse(self.path)
        query = parse_qs(parsed.query)
        if "rolling" in query:
            self._rolling(query)
        elif "years" in query or "index" in query or "variant" in query:
            self._run(query)
        else:
            self._send(200, INDEX_HTML, "text/html; charset=utf-8")

    def _rolling(self, query):
        index = (query.get("index", ["sensex"])[0] or "sensex").lower()
        variant = (query.get("variant", ["daily"])[0] or "daily").lower()
        lump = "lump" if query.get("lump", ["1"])[0] not in ("0", "false", "no") else "no_lump"
        try:
            payload = json.loads(ROLLING_JSON.read_text(encoding="utf-8"))
            slice_ = payload[index][variant][lump]
        except Exception as exc:
            self._send(500, json.dumps({"error": "rolling data unavailable: %s" % exc}), "application/json")
            return
        self._send(200, json.dumps(slice_), "application/json")

    def _run(self, query):
        index = (query.get("index", ["sensex"])[0] or "sensex").lower()
        variant = (query.get("variant", ["daily"])[0] or "daily").lower()
        try:
            years = int(query.get("years", ["20"])[0])
        except ValueError:
            years = 20
        try:
            rf = float(query.get("rf", ["6.5"])[0])
        except ValueError:
            rf = 6.5
        lump = query.get("lump", ["1"])[0] not in ("0", "false", "no")
        ladder = query.get("ladder", [None])[0]

        if index not in backtest.INDICES:
            self._send(400, json.dumps({"error": "unknown index"}), "application/json")
            return
        if years not in backtest.WINDOWS:
            self._send(400, json.dumps({"error": "unknown window"}), "application/json")
            return
        if variant not in ("daily", "weekly"):
            self._send(400, json.dumps({"error": "unknown variant"}), "application/json")
            return
        if not 0 <= rf <= 30:
            rf = 6.5
        try:
            result = backtest.run(index, years, variant, lump, rf, ladder)
        except Exception as exc:
            self._send(500, json.dumps({"error": str(exc)}), "application/json")
            return
        self._send(200, json.dumps(result), "application/json")

    def do_POST(self):
        self.do_GET()

    def log_message(self, *args):
        pass


if __name__ == "__main__":
    port = 8000
    print("Serving on http://localhost:%d" % port)
    HTTPServer(("127.0.0.1", port), handler).serve_forever()
