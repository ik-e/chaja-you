"""Synthetic technology probe, not product acceptance; no real sites or accounts."""
import asyncio
import concurrent.futures
from pathlib import Path
import sys
import threading
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer
from fastapi import FastAPI, WebSocket
from fastapi.testclient import TestClient
from playwright.sync_api import sync_playwright
from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parents[1]
if __name__ == "__main__":
    sys.path[:0] = [str(ROOT), str(ROOT / "src")]

from tests.pg_support import temp_store


class Probe(unittest.TestCase):
    def test_http_ws_thread_bridge(self):
        app = FastAPI()
        @app.get("/probe")
        async def probe():
            return {"value": await asyncio.to_thread(lambda: 1)}
        @app.websocket("/probe")
        async def socket(ws: WebSocket):
            await ws.accept()
            await ws.send_json(await ws.receive_json())
            await ws.close()
        with TestClient(app) as c:
            self.assertEqual(c.get("/probe").json(), {"value": 1})
            with c.websocket_connect("/probe") as ws:
                ws.send_json({"synthetic": True})
                self.assertEqual(ws.receive_json(), {"synthetic": True})

    def test_postgres_competing_insert(self):
        store = temp_store(self)
        with store.connect() as conn:
            conn.execute("CREATE TABLE probe_admissions(effect TEXT PRIMARY KEY)")

        def insert(_):
            with store.connect() as conn:
                return conn.execute(
                    "INSERT INTO probe_admissions VALUES (%s) ON CONFLICT (effect) DO NOTHING",
                    ("effect",),
                ).rowcount

        with concurrent.futures.ThreadPoolExecutor(4) as pool:
            self.assertEqual(sum(pool.map(insert, range(8))), 1)

    def test_jsonschema(self):
        validator = Draft202012Validator({"type":"object","properties":{"id":{"type":"integer"}},"required":["id"]})
        self.assertTrue(validator.is_valid({"id":1}))
        self.assertFalse(validator.is_valid({"id":"1"}))

    def test_loopback_context_and_screencast(self):
        class Handler(BaseHTTPRequestHandler):
            def do_GET(self):
                self.send_response(200)
                self.send_header("Content-Type", "text/html")
                self.end_headers()
                self.wfile.write(b"<h1>synthetic</h1>")
            def log_message(self, *args): pass
        with HTTPServer(("127.0.0.1",0), Handler) as server:
            t = threading.Thread(target=server.serve_forever,daemon=True)
            t.start()
            try:
                with sync_playwright() as p:
                    browser = p.chromium.launch(headless=True)
                    try:
                        a, other = browser.new_context(), browser.new_context()
                        page = a.new_page()
                        page.goto(f"http://127.0.0.1:{server.server_port}/",timeout=10000)
                        self.assertEqual(page.locator("h1").inner_text(),"synthetic")
                        a.add_cookies([{"name":"mock","value":"synthetic","url":page.url}])
                        self.assertFalse(other.cookies())
                        cdp = a.new_cdp_session(page)
                        frames = []
                        def receive(frame):
                            frames.append(bool(frame["data"]))
                            cdp.send("Page.screencastFrameAck",{"sessionId":frame["sessionId"]})
                        cdp.on("Page.screencastFrame",receive)
                        cdp.send("Page.startScreencast",{"format":"jpeg","quality":50})
                        page.wait_for_timeout(1000)
                        cdp.send("Page.stopScreencast")
                        self.assertTrue(any(frames))
                        cdp.detach()
                    finally: browser.close()
            finally:
                server.shutdown()
                t.join()

    def test_mock_auth_context_storage_and_teardown(self):
        # Synthetic origin only; route guard is not an OS/network sandbox.
        class Handler(BaseHTTPRequestHandler):
            def do_GET(self):
                self.send_response(200)
                self.send_header("Content-Type","text/html")
                self.end_headers()
                self.wfile.write(b"<h1>synthetic session</h1>")
            def log_message(self,*args): pass
        with HTTPServer(("127.0.0.1",0),Handler) as server, HTTPServer(("127.0.0.1",0),Handler) as denied_server:
            t = threading.Thread(target=server.serve_forever,daemon=True)
            denied_thread = threading.Thread(target=denied_server.serve_forever,daemon=True)
            t.start()
            denied_thread.start()
            try:
                from urllib.parse import urlsplit
                from playwright.sync_api import Error
                with sync_playwright() as p:
                    browser = p.chromium.launch(headless=True)
                    try:
                        base = f"http://127.0.0.1:{server.server_port}"
                        a = browser.new_context(service_workers="block")
                        b = browser.new_context(service_workers="block")
                        allowed = urlsplit(base).netloc
                        denied_url = f"http://127.0.0.1:{denied_server.server_port}/blocked"
                        rejected = []
                        def guard(route):
                            u = urlsplit(route.request.url)
                            if u.scheme == "http" and u.netloc == allowed:
                                route.continue_()
                            else:
                                rejected.append(route.request.url)
                                route.abort()
                        a.route("**/*",guard)
                        pa,pb = a.new_page(),b.new_page()
                        pa.goto(base,timeout=10000)
                        pb.goto(base,timeout=10000)
                        a.add_cookies([{"name":"mock-auth","value":"synthetic-only","url":base,"httpOnly":True}])
                        pa.evaluate("localStorage.setItem('mock-session','synthetic-only')")
                        self.assertEqual(len(a.cookies()),1)
                        self.assertEqual(b.cookies(),[])
                        self.assertIsNone(pb.evaluate("localStorage.getItem('mock-session')"))
                        # Positive control: the denied origin is actually reachable without guard.
                        self.assertEqual(pb.goto(denied_url,timeout=3000).status, 200)
                        with self.assertRaises(Error):
                            pa.goto(denied_url,timeout=3000)
                        self.assertIn(denied_url, rejected)
                        a.close()
                        self.assertTrue(pa.is_closed())
                        fresh = browser.new_context(service_workers="block")
                        pc = fresh.new_page()
                        pc.goto(base,timeout=10000)
                        self.assertEqual(fresh.cookies(),[])
                        self.assertIsNone(pc.evaluate("localStorage.getItem('mock-session')"))
                        fresh.close()
                        b.close()
                    finally:
                        browser.close()
            finally:
                server.shutdown()
                denied_server.shutdown()
                t.join()
                denied_thread.join()

if __name__ == "__main__":
    unittest.main(verbosity=2)
