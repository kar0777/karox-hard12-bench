"""HTTPS on 443 as Tailscale serves it: the longest mounted path wins, it is cut off, the rest is joined to the target; a dead target is 502."""
import http.client, json, os, ssl, sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit
STATE, LOG = sys.argv[1], sys.argv[2]
class H(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    def log_message(self, *a): pass
    def go(self):
        body = self.rfile.read(int(self.headers.get("content-length", 0))); u = urlsplit(self.path); routes = json.load(open(STATE))["Web"]["box.tail1234.ts.net:443"]["Handlers"]; m = u.path
        while m not in routes and m != "/": m = m.rsplit("/", 1)[0] or "/"
        def out(code, head, data):
            open(LOG, "a").write(f"{self.command} {self.path.split('?')[0]} {code}\n"); self.send_response(code)
            for k, v in head:
                if k.lower() not in ("transfer-encoding", "connection", "content-length", "date", "server"): self.send_header(k, v)
            self.send_header("content-length", str(len(data))); self.end_headers(); self.wfile.write(data)
        if m not in routes: return out(404, [], b"")
        t = urlsplit(routes[m]["Proxy"]); rest = u.path if m == "/" else u.path[len(m):]
        path = t.path.rstrip("/") + "/" + rest.lstrip("/") + ("?" + u.query if u.query else "")
        head = {k: v for k, v in self.headers.items() if k.lower() not in ("connection",)}; head.update({"X-Forwarded-Host": self.headers["host"], "X-Forwarded-Proto": "https", "X-Forwarded-For": "203.0.113.7"})
        try: c = http.client.HTTPConnection(t.hostname, t.port, timeout=30); c.request(self.command, path, body or None, head); r = c.getresponse(); out(r.status, r.getheaders(), r.read())
        except OSError: out(502, [], b"")
    do_GET = do_POST = do_DELETE = do_OPTIONS = do_HEAD = go
s = ThreadingHTTPServer(("0.0.0.0", 443), H); c = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER); c.load_cert_chain(sys.argv[3], sys.argv[4]); s.socket = c.wrap_socket(s.socket, server_side=True); s.serve_forever()
