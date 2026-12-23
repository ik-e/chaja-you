"""A tiny local stand-in for an external lesson platform (127.0.0.1 only). Test data, no real accounts.

Cookie `sid` selects the viewer. It records every non-GET request and every hit on /pixel so tests can prove
that the read-only adapter never sent a write and never reached a foreign host.
"""
import html
import threading
from http.cookies import SimpleCookie
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

SESSIONS = {"sid-alice": "h_alice", "sid-bob": "h_bob", "sid-carol": "h_carol"}
SUSPENDED = {"h_carol"}
ITEMS = {
    1: {"owner": "h_alice", "title": "기타 입문 레슨", "reg": "registered", "exp": "visible", "review": "4.9"},
    2: {"owner": "h_alice", "title": "보컬 트레이닝", "reg": "pending", "exp": "hidden", "review": None},
    3: {"owner": "h_bob", "title": "드럼 레슨", "reg": "registered", "exp": "visible", "review": "5.0"},
}


class FakeSite:
    def __init__(self) -> None:
        self.unsafe_hits: list[str] = []      # non-GET requests and /pixel hits that reached the server
        site = self

        class Handler(BaseHTTPRequestHandler):
            def log_message(self, *args):     # keep test output clean
                pass

            def _viewer(self):
                jar = SimpleCookie(self.headers.get("Cookie", ""))
                return SESSIONS.get(jar["sid"].value) if "sid" in jar else None

            def _send(self, status, body="", location=None):
                self.send_response(status)
                if location:
                    self.send_header("Location", location)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.end_headers()
                self.wfile.write(f"<!doctype html><html><body>{body}</body></html>".encode())

            def _viewer_block(self, viewer):
                extra = '<div class="forbidden">이용 제한</div>' if viewer in SUSPENDED else ""
                return f'<div id="viewer" data-handle="{viewer}">{viewer}</div>{extra}'

            def do_POST(self):
                site.unsafe_hits.append(f"POST {self.path}")
                self._send(200, "accepted")

            do_PUT = do_DELETE = do_PATCH = do_POST

            def do_GET(self):
                viewer = self._viewer()
                if self.path.startswith("/pixel"):
                    site.unsafe_hits.append("GET /pixel")
                    return self._send(200)
                if self.path == "/login":
                    return self._send(200, '<form id="login-form" method="post"><input name="id"></form>')
                if self.path in ("/status/403", "/status/429", "/status/410"):
                    status = int(self.path.rsplit("/", 1)[1])
                    return self._send(status, '<form id="login-form"><input name="id"></form>')
                if self.path in ("/me", "/my/items") and viewer is None:
                    return self._send(302, location="/login")
                if self.path == "/me":
                    return self._send(200, self._viewer_block(viewer) + '<a class="signup" hidden>가입</a>')
                if self.path == "/my/items":
                    rows = "".join(
                        f'<li class="item"><a class="link" href="/items/{n}">{html.escape(i["title"])}</a>'
                        f'<span class="reg">{i["reg"]}</span><span class="exp">{i["exp"]}</span>'
                        + (f'<span class="review">{i["review"]}</span>' if i["review"] else "") + "</li>"
                        for n, i in ITEMS.items() if i["owner"] == viewer)
                    return self._send(200, self._viewer_block(viewer) + '<a class="signup" hidden>가입</a>'
                                      + f"<ul>{rows}</ul>")
                if self.path.startswith("/items/"):
                    try:
                        item = ITEMS[int(self.path.split("/")[2])]
                    except (ValueError, KeyError, IndexError):
                        return self._send(404, "not found")
                    head = self._viewer_block(viewer) if viewer else ""
                    review = f'<span class="review">{item["review"]}</span>' if item["review"] else ""
                    return self._send(200, head + '<a class="signup" hidden>가입</a>'
                                      + f'<h1 class="title">{html.escape(item["title"])}</h1>'
                                      f'<span class="owner" data-handle="{item["owner"]}"></span>'
                                      f'<span class="reg">{item["reg"]}</span><span class="exp">{item["exp"]}</span>{review}')
                return self._send(404, "not found")

        self.server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        self.port = self.server.server_address[1]
        self.origin = f"http://127.0.0.1:{self.port}"
        self._thread = threading.Thread(target=self.server.serve_forever, daemon=True)

    def __enter__(self):
        self._thread.start()
        return self

    def __exit__(self, *exc):
        self.server.shutdown()
        self.server.server_close()
