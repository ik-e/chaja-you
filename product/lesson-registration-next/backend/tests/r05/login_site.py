"""A local stand-in platform with a real login form (127.0.0.1 only, synthetic account)."""
import threading
from http.cookies import SimpleCookie
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs

USER, PASSWORD = "강사하나", "pw-합성-1234"
FORM = """<form id="login-form" method="post" action="/login" style="margin:0">
<input name="id" style="position:absolute;left:100px;top:100px;width:300px;height:40px">
<input name="pw" type="password" style="position:absolute;left:100px;top:160px;width:300px;height:40px">
<button style="position:absolute;left:100px;top:220px;width:300px;height:40px">로그인</button>
<input type="file" id="file" style="position:absolute;left:500px;top:100px;width:200px;height:40px">
<a id="popup" href="/login?popup=1" target="_blank" style="position:absolute;left:500px;top:160px">새 창</a></form>"""


class LoginSite:
    def __init__(self, *, session_only=False):
        self.hits: list[str] = []
        self.session_valid = True
        site = self

        class Handler(BaseHTTPRequestHandler):
            def log_message(self, *args):
                pass

            def _send(self, status, body="", headers=()):
                self.send_response(status)
                for name, value in headers:
                    self.send_header(name, value)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.end_headers()
                self.wfile.write(f"<!doctype html><html><body>{body}</body></html>".encode())

            def do_GET(self):
                site.hits.append(f"GET {self.path}")
                jar = SimpleCookie(self.headers.get("Cookie", ""))
                user = jar["sid"].value if "sid" in jar and site.session_valid else None
                if self.path.startswith("/login"):
                    return self._send(200, FORM)
                if self.path == "/items":
                    if user is None:
                        return self._send(302, headers=[("Location", "/login")])
                    return self._send(
                        200,
                        f'<div id="viewer" data-handle="{user}">내 계정</div>'
                        '<ul><li><a href="/items/1">로그인 세션의 레슨</a></li></ul>',
                    )
                if self.path in ("/history-a", "/history-b"):
                    return self._send(200, f"<h1>{self.path}</h1>")
                if user is None:
                    return self._send(302, headers=[("Location", "/login")])
                return self._send(200, f'<div id="viewer" data-handle="{user}">내 계정</div>')

            def do_POST(self):
                form = parse_qs(self.rfile.read(int(self.headers.get("Content-Length", 0))).decode())
                good = form.get("id") == [USER] and form.get("pw") == [PASSWORD]
                site.hits.append(f"POST {self.path} {'ok' if good else 'wrong'}")
                if not good:
                    return self._send(200, FORM + "<p>다시 입력</p>")
                return self._send(303, headers=[("Location", "/home"), ("Set-Cookie", "sid=h_hana; Path=/; HttpOnly" + ("" if session_only else "; Max-Age=86400"))])

        self.server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        self.port = self.server.server_address[1]
        self.origin = f"http://127.0.0.1:{self.port}"

    def __enter__(self):
        threading.Thread(target=self.server.serve_forever, daemon=True).start()
        return self

    def __exit__(self, *exc):
        self.server.shutdown()
        self.server.server_close()
