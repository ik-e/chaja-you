"""Exercise the existing OpenAI extractor through a real loopback HTTP stub.

The extractor keeps its production URL fixed. This probe translates only the
injected opener's request to a disposable local server, so no external traffic
is possible and no product/R02 source is modified.
"""
from __future__ import annotations

import json
import hashlib
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import sys
from threading import Thread

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT))
REPO = ROOT.parents[1]
sys.path.insert(0, str(REPO))

from lesson_registration.preparation.openai_extractor import OpenAIResponsesExtractor
from lesson_registration.preparation.provider import PreparationProvider
from lesson_registration.app import contract
from lesson_registration.app.knowledge import Knowledge
from urllib.request import Request, urlopen


observed = {}
candidate = {"field": "/title", "value": "합성 기타 레슨", "kind": "text",
             "quote": "합성 기타 레슨"}
response_body = json.dumps({"status": "completed", "output": [{"type": "message",
    "content": [{"type": "output_text", "text": json.dumps({"candidates": [candidate]}, ensure_ascii=False)}]}]},
    ensure_ascii=False).encode("utf-8")


class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        length = int(self.headers.get("Content-Length", "0"))
        observed["path"] = self.path
        observed["authorization"] = self.headers.get("Authorization")
        observed["body"] = json.loads(self.rfile.read(length))
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(response_body)

    def log_message(self, *_args):
        pass


def main():
    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    thread = Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        local_url = f"http://127.0.0.1:{server.server_port}/v1/responses"

        def local_only_opener(request, timeout):
            # Redirect the prepared request to the loopback stub; never call the
            # production host. Preserve body and headers to exercise wire shape.
            stub_request = Request(local_url, data=request.data,
                                  headers=dict(request.header_items()), method=request.method)
            return urlopen(stub_request, timeout=timeout)

        extractor = OpenAIResponsesExtractor("synthetic-test-key", "stub-model", 3,
            synthetic_input_confirmed=True, opener=local_only_opener)
        source = "제목은 합성 기타 레슨입니다."
        request = {"source": {"source_id": "synthetic", "raw_text": source,
                    "asset_refs": [], "created_at": "2026-11-25T00:00:00Z"},
                   "profile": Knowledge().resolve("kmong")["profile"], "answers": []}
        result = PreparationProvider(contract.catalog(), extractor).prepare(request)
        assert observed["path"] == "/v1/responses"
        assert observed["authorization"] == "Bearer synthetic-test-key"
        assert observed["body"]["model"] == "stub-model"
        assert observed["body"]["store"] is False
        assert result["values"]["title"] == "합성 기타 레슨"
        assert result["ready"] is False
        print(json.dumps({"candidate": __import__("subprocess").check_output(
            ["git", "rev-parse", "HEAD"], cwd=REPO, text=True).strip(),
            "verdict": "pass", "transport": "real HTTP to loopback only",
            "path": observed["path"], "model": observed["body"]["model"],
            "store": observed["body"]["store"],
            "grounded_title_matches_synthetic_input": result["values"]["title"] == "합성 기타 레슨",
            "grounded_title_sha256": hashlib.sha256(result["values"]["title"].encode("utf-8")).hexdigest(),
            "approval_required": not result["ready"]}, ensure_ascii=False, indent=2))
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=2)


if __name__ == "__main__":
    main()
