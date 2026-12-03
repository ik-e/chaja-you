"""화면 정적 서버(로컬 모의 전용). 개발 중 낡은 모듈이 남지 않도록 캐시를 끄고 loopback에만 연다."""
import sys
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path


class NoStore(SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header("Cache-Control", "no-store")
        super().end_headers()


if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 5173
    root = Path(__file__).resolve().parent.parent
    ThreadingHTTPServer(("127.0.0.1", port), partial(NoStore, directory=str(root))).serve_forever()
