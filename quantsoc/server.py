"""Loopback HTTP adapter for the QuantSOC laboratory."""
import hmac
import json
import os
import secrets
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from .core import Store
from .simulation import Playback
from .ueba import evaluation, simulate

def make_handler(store, tokens):
    page = Path(__file__).with_name("index.html").read_bytes()
    playback = Playback(store)
    class Handler(BaseHTTPRequestHandler):
        def setup(self):
            super().setup()
            self.connection.settimeout(10)

        def send_payload(self, status, data, mime="application/json"):
            body = data if isinstance(data,bytes) else json.dumps(data).encode()
            self.send_response(status)
            self.send_header("Content-Type",mime)
            self.send_header("Content-Length",str(len(body)))
            self.send_header("Cache-Control","no-store")
            self.send_header("X-Content-Type-Options","nosniff")
            self.send_header("Referrer-Policy","no-referrer")
            self.send_header("Content-Security-Policy","default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; connect-src 'self'; base-uri 'none'; frame-ancestors 'none'")
            self.end_headers()
            self.wfile.write(body)
        def role(self):
            token = self.headers.get("Authorization","")
            for role, secret in tokens.items():
                if hmac.compare_digest(token.encode(),("Bearer "+secret).encode()):
                    return role
            raise PermissionError("Unauthorized")
        def body(self):
            try:
                size = int(self.headers.get("Content-Length","0"))
            except ValueError:
                raise ValueError("Invalid content length")
            if not 0 < size <= 16384:
                raise ValueError("Invalid request size")
            if self.headers.get_content_type() != "application/json":
                raise ValueError("Expected JSON")
            result = json.loads(self.rfile.read(size))
            if not isinstance(result,dict):
                raise ValueError("Expected JSON object")
            return result
        def valid_origin(self):
            port=self.server.server_port
            return self.headers.get("Host") in (f"127.0.0.1:{port}",f"localhost:{port}") and self.headers.get("Origin") in (None,f"http://127.0.0.1:{port}",f"http://localhost:{port}")
        def do_GET(self):
            if not self.valid_origin():
                return self.send_payload(403,{"error":"Forbidden"})
            try:
                if self.path == "/":
                    self.send_payload(200,page,"text/html; charset=utf-8")
                elif self.path == "/api/ueba":
                    if self.role() not in {"analyst","approver"}: raise PermissionError("Unauthorized")
                    self.send_payload(200,evaluation())
                elif self.path == "/api/state":
                    if self.role() not in {"analyst","approver"}:
                        raise PermissionError("Unauthorized")
                    self.send_payload(200,store.state())
                else:
                    self.send_payload(404,{"error":"Not found"})
            except PermissionError:
                self.send_payload(403,{"error":"Forbidden"})
        def do_POST(self):
            if not self.valid_origin():
                return self.send_payload(403,{"error":"Forbidden"})
            try:
                role = self.role()
                data = self.body()
                if self.path == "/api/events":
                    if role in {"analyst","approver"}:
                        raise PermissionError("Producer required")
                    result = store.ingest(data,role)
                elif self.path == "/api/ueba":
                    if role != "analyst": raise PermissionError("Analyst required")
                    result=simulate(store,data.get("scenario"))
                elif self.path == "/api/replay":
                    if role != "analyst":
                        raise PermissionError("Analyst required")
                    result = store.replay(data.get("scenario","correlation"))
                elif self.path == "/api/playback/start":
                    if role != "analyst":
                        raise PermissionError("Analyst required")
                    result = playback.start(data.get("scenario"))
                elif self.path == "/api/playback/step":
                    if role != "analyst":
                        raise PermissionError("Analyst required")
                    result = playback.step(data.get("run_id"),data.get("cursor"))
                elif self.path == "/api/transition":
                    if role not in {"analyst","approver"}:
                        raise PermissionError("Operator required")
                    result = store.transition(data.get("incident_id"),data.get("action"),role)
                else:
                    self.send_payload(404,{"error":"Not found"})
                    return
                self.send_payload(200,result)
            except PermissionError:
                self.send_payload(403,{"error":"Forbidden"})
            except (ValueError, UnicodeError) as e:
                self.send_payload(400,{"error":str(e)[:200]})
    return Handler

def main():
    tokens = {}
    for role in ["analyst","approver","TradeShield","ModelFortress","MarketSentinel","Infrastructure"]:
        env = "QUANTSOC_"+role.upper()+"_TOKEN"
        token = os.environ.get(env)
        if not token:
            token = secrets.token_urlsafe(32)
            print(f"Local {role} token: {token}",flush=True)
        if len(token)<24 or token in tokens.values():
            raise SystemExit("Use distinct tokens of at least 24 characters")
        tokens[role] = token
    store = Store(os.environ.get("QUANTSOC_DB","quantsoc.db"))
    host = os.environ.get("QUANTSOC_HOST","127.0.0.1")
    if host!="127.0.0.1": raise SystemExit("Synthetic server requires loopback host 127.0.0.1")
    port = int(os.environ.get("QUANTSOC_PORT","8765"))
    server = ThreadingHTTPServer((host,port),make_handler(store,tokens))
    print(f"QuantSOC laboratory: http://{host}:{port}",flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()

if __name__ == "__main__":
    main()
