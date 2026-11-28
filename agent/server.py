"""Dashboard + API for The Tenant. Stdlib only, so it runs identically on a
laptop, this VM, and a Sprite. On a Sprite it is registered as a service:
  sprite-env services create tenant --cmd python3 --args agent/server.py --http-port 8080
The Sprite sleeps when idle and wakes on the next HTTP request; that wake IS the
tenant waking up. POST /api/run performs one full wake/work/brief/sleep cycle.
POST /api/teach stores a correction in memory (Pinecone via connector when set up).
"""
import json, os, sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tenant

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HTML = open(os.path.join(ROOT, "dashboard", "index.html")).read()

class H(BaseHTTPRequestHandler):
    def _send(self, code, body, ctype="application/json"):
        b = body if isinstance(body, bytes) else json.dumps(body).encode() if ctype == "application/json" else body.encode()
        self.send_response(code); self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", len(b)); self.end_headers(); self.wfile.write(b)
    def do_GET(self):
        if self.path == "/": return self._send(200, HTML, "text/html; charset=utf-8")
        if self.path == "/healthz": return self._send(200, {"ok": True})
        if self.path == "/api/state":
            return self._send(200, {"state": tenant.load("state.json", {"status": "sleeping"}),
                                    "ledger": tenant.ledger(),
                                    "briefs": tenant.load("briefs.json", [])})
        return self._send(404, {"error": "not found"})
    def do_POST(self):
        n = int(self.headers.get("Content-Length") or 0)
        try: body = json.loads(self.rfile.read(n) or b"{}")
        except Exception: return self._send(400, {"error": "bad json"})
        if self.path == "/api/run":
            try: return self._send(200, tenant.run_cycle())
            except Exception as e: return self._send(500, {"error": str(e)[:200]})
        if self.path == "/api/teach":
            text = (body.get("text") or "").strip()
            if not text or len(text) > 500: return self._send(400, {"error": "correction must be 1-500 chars"})
            import gateway as g; from memory import make_memory
            mem = make_memory(g.discover(), tenant.DATA)
            mem.remember("correction-" + str(abs(hash(text))), text, {"kind": "correction"})
            return self._send(200, {"stored": True, "memory": mem.mode})
        return self._send(404, {"error": "not found"})
    def log_message(self, *a): pass

if __name__ == "__main__":
    port = int(os.environ.get("PORT", "8080"))
    print(f"tenant dashboard on :{port}", flush=True)
    ThreadingHTTPServer(("0.0.0.0", port), H).serve_forever()
