"""Drive the TASK-074 MV3 fixture in an isolated Windows Edge profile."""

import argparse
import base64
from contextlib import ExitStack
from datetime import datetime, timedelta, timezone
import hashlib
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from importlib.metadata import version
from importlib.util import find_spec
from ipaddress import ip_address
import json
import os
from pathlib import Path
import platform
import secrets
import shutil
import socket
import ssl
import subprocess
import sys
import tempfile
from threading import Event, Thread
from urllib.parse import unquote

from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.x509.oid import NameOID


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[5]
FIXTURE = ROOT / "product/lesson-registration/tests/modules/remote"
sys.path.insert(0, str(FIXTURE))
from neutral_site import NeutralSite


CASES = {
    "normal": ("CONFIRMED",),
    "permit_drop": ("APPROVAL_UNKNOWN",),
    "submit_drop": ("RESULT_UNKNOWN", "READ_ONLY_CONFIRMED"),
    "report_drop": ("REPORT_ACK_UNKNOWN", "READ_ONLY_CONFIRMED"),
}


def save_json(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def credentials(root):
    key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    subject = x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, "TASK-074 loopback fixture")])
    now = datetime.now(timezone.utc)
    cert = (
        x509.CertificateBuilder().subject_name(subject).issuer_name(subject)
        .public_key(key.public_key()).serial_number(x509.random_serial_number())
        .not_valid_before(now - timedelta(minutes=1)).not_valid_after(now + timedelta(hours=1))
        .add_extension(x509.SubjectAlternativeName([
            x509.DNSName("localhost"), x509.IPAddress(ip_address("127.0.0.1")),
        ]), critical=False)
        .sign(key, hashes.SHA256())
    )
    cert_file, key_file = root / "fixture.crt", root / "fixture.key"
    cert_file.write_bytes(cert.public_bytes(serialization.Encoding.PEM))
    key_file.write_bytes(key.private_bytes(
        serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8, serialization.NoEncryption(),
    ))
    context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    context.load_cert_chain(cert_file, key_file)
    der = key.public_key().public_bytes(
        serialization.Encoding.DER, serialization.PublicFormat.SubjectPublicKeyInfo,
    )
    return context, der


class BrowserFixture(NeutralSite):
    """Reuse the neutral site's authentication, forms, counters and receipt storage."""

    def __init__(self, tls):
        self.csrf = secrets.token_urlsafe(20)
        self.reads = []
        self.draft_requests = []
        self.submit_token_matches = 0
        super().__init__(accounts=("mock-account",))
        self.server.socket = tls.wrap_socket(self.server.socket, server_side=True)

    @property
    def origin(self):
        return f"https://localhost:{self.server.server_port}"

    def page(self, key, body, account=None):
        if key == "work":
            button = '<button type="submit" name="submit_work"'
            hidden = f'<input type="hidden" name="fixture_csrf" value="{self.csrf}">'
            body = body.replace(button, hidden + button)
        return super().page(key, body, account)

    def _handler(self):
        original = super()._handler()
        fixture = self

        class Handler(original):
            def route(self, method):
                if method == "GET" and self.path.startswith("/slots/") and self.account():
                    fixture.reads.append(unquote(self.path.removeprefix("/slots/")))
                return super().route(method)

            def form(self):
                fields, files = super().form()
                if self.path.endswith("/values"):
                    fixture.draft_requests.append(self.path)
                if self.path.endswith("/submit") and fields.get("fixture_csrf") == fixture.csrf:
                    fixture.submit_token_matches += 1
                return fields, files

        return Handler

    def seed(self, jobs):
        for index, case in enumerate(CASES, 1):
            work_id = f"w-{index:04x}"
            job = {
                "id": case, "account": "mock-account", "slot": f"approved-{case}",
                "path": f"/work/{work_id}", "payload": f"합성 레슨 / {case}",
                "origin": self.origin,
            }
            self.works[work_id] = {
                "id": work_id, "account": job["account"], "slot": job["slot"],
                "payload": "", "files": [], "marks": [],
            }
            jobs[case] = job


class MockControl:
    def __init__(self, tls, fixture, jobs, root):
        self.fixture = fixture
        self.jobs = jobs
        self.finished = Event()
        self.result = None
        self.audit = []
        self.effects = {}
        self.revisions = []
        self.root = root
        self.server = ThreadingHTTPServer(("127.0.0.1", 0), self.handler())
        self.server.socket = tls.wrap_socket(self.server.socket, server_side=True)
        self.thread = Thread(target=self.server.serve_forever, daemon=True)

    @property
    def origin(self):
        return f"https://127.0.0.1:{self.server.server_port}"

    def start(self):
        self.thread.start()

    def close(self):
        self.server.shutdown()
        self.server.server_close()

    def handler(self):
        control = self

        class Handler(BaseHTTPRequestHandler):
            def log_message(self, *_):
                pass

            def send_json(self, data, status=200):
                body = json.dumps(data).encode()
                self.send_response(status)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)

            def drop(self, entry, reason):
                entry["outcome"] = reason
                try:
                    self.connection.shutdown(socket.SHUT_RDWR)
                except OSError:
                    pass
                self.close_connection = True

            def do_POST(self):
                size = int(self.headers.get("Content-Length", "0"))
                if size > 4096:
                    self.send_json({}, 413)
                    return
                raw = self.rfile.read(size)
                data = json.loads(raw)
                case = data.get("id") if isinstance(data, dict) else None
                entry = {"path": self.path, "case": case, "outcome": "RESPONSE",
                         "headers": dict(self.headers), "body": raw.decode()}
                control.audit.append(entry)
                if self.path == "/fixture-complete":
                    control.result = data
                    self.send_json({"done": True})
                    control.finished.set()
                    return
                job = control.jobs.get(case)
                if not job or self.path not in {"/job", "/permit", "/effect"}:
                    self.send_json({}, 404)
                    return
                if self.path == "/job":
                    entry["registrations_at_request"] = len(
                        control.fixture.receipts.get((job["account"], job["slot"]), [])
                    )
                    self.send_json(job)
                elif self.path == "/permit":
                    if case == "permit_drop":
                        self.drop(entry, "PERMIT_RESPONSE_DROPPED")
                        return
                    if case == "submit_drop":
                        control.fixture.faults["submit"] = "drop_after_commit"
                    else:
                        control.fixture.faults.pop("submit", None)
                    self.send_json({"approved": True, "job": job})
                else:
                    control.effects[case] = data
                    save_json(control.root / "mock-control-state.json", control.effects)
                    control.revisions.append(json.dumps(control.effects, ensure_ascii=False))
                    if case == "report_drop" and data.get("path") == "AFTER_WRITE":
                        self.drop(entry, "RESULT_ACK_DROPPED")
                        return
                    self.send_json({"stored": True})

        return Handler


def prepare_extension(root, der, control, fixture):
    extension = root / "extension"
    extension.mkdir()
    for name in ("manifest.json", "platform.js", "worker.js", "runner.js", "runner.html"):
        shutil.copyfile(HERE / name, extension / name)
    manifest = json.loads((extension / "manifest.json").read_text(encoding="utf-8"))
    manifest["key"] = base64.b64encode(der).decode()
    save_json(extension / "manifest.json", manifest)
    config = {"control": control.origin, "platform": fixture.origin}
    (extension / "config.js").write_text(
        "globalThis.TASK074 = " + json.dumps(config) + ";\n", encoding="utf-8",
    )
    test_input = {
        "account": "mock-account",
        "password": fixture.accounts["mock-account"],
        "jobs": [{"id": case, "reconnect": len(expected) == 2} for case, expected in CASES.items()],
    }
    (extension / "test-input.js").write_text(
        "globalThis.TASK074_FIXTURE = " + json.dumps(test_input) + ";\n", encoding="utf-8",
    )
    return extension


def launch(edge, headless, root, der, extension):
    pinned = base64.b64encode(hashlib.sha256(der).digest()).decode()
    args = [
        str(edge), "--no-first-run", "--no-default-browser-check", "--disable-background-networking",
        "--disable-sync", "--disable-component-update", "--disable-gpu",
        "--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE localhost, EXCLUDE 127.0.0.1",
        f"--user-data-dir={root / 'edge-profile'}", f"--load-extension={extension}",
        f"--disable-extensions-except={extension}", f"--ignore-certificate-errors-spki-list={pinned}",
    ]
    args.extend(["--headless=new"] if headless else ["--start-minimized"])
    startup = subprocess.STARTUPINFO()
    startup.dwFlags |= subprocess.STARTF_USESHOWWINDOW
    startup.wShowWindow = subprocess.SW_HIDE
    return subprocess.Popen(
        [*args, "about:blank"], startupinfo=startup, creationflags=subprocess.CREATE_NO_WINDOW,
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )


def stop_process(process):
    if process.poll() is None:
        subprocess.run(
            ["taskkill", "/PID", str(process.pid), "/T", "/F"],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=False,
        )
        process.wait(timeout=8)


def report(fixture, control, jobs, headless):
    result = control.result
    if not result or result.get("error") or set(result) != set(CASES):
        raise AssertionError(f"Browser did not complete every scenario: {result}")
    assert fixture.logins == 1
    assert fixture.submit_token_matches == fixture.submissions == 3
    stored = (control.root / "mock-control-state.json").read_text(encoding="utf-8")
    raw_audit = json.dumps(control.audit, ensure_ascii=False)
    synthetic_secrets = [*fixture.sessions, fixture.csrf, *fixture.accounts.values()]
    assert all(
        secret not in artifact
        for secret in synthetic_secrets
        for artifact in (raw_audit, stored, *control.revisions)
    )
    assert all(
        name.lower() not in {"cookie", "authorization"}
        for row in control.audit for name in row["headers"]
    )
    counts, traces = {}, {}
    for case, expected in CASES.items():
        replies = result[case]
        assert tuple(row["state"] for row in replies) == expected, (case, replies)
        assert all(row.get("background") for row in replies if row["state"] != "APPROVAL_UNKNOWN")
        job = jobs[case]
        submissions = fixture.receipts.get((job["account"], job["slot"]), [])
        submit_count = sum(row["path"] == job["path"] + "/submit" for row in fixture.submit_requests)
        draft_writes = fixture.draft_requests.count(job["path"] + "/values")
        readbacks = fixture.reads.count(job["slot"])
        assert len(submissions) == submit_count == (0 if case == "permit_drop" else 1), case
        assert draft_writes == submit_count
        assert all(row["payload"] == job["payload"] for row in submissions)
        assert readbacks == {"normal": 1, "permit_drop": 0, "submit_drop": 1, "report_drop": 2}[case]
        relevant = [
            {"endpoint": row["path"], "result": row["outcome"]}
            for row in control.audit if row["case"] == case
        ]
        before_requests = [
            row["registrations_at_request"] for row in control.audit
            if row["case"] == case and row["path"] == "/job"
        ]
        assert before_requests == ([0, 1] if len(expected) == 2 else [0]), case
        if case == "permit_drop":
            assert any(r["result"] == "PERMIT_RESPONSE_DROPPED" for r in relevant)
            assert case not in control.effects
        else:
            assert control.effects[case]["effect"] == "CONFIRMED"
            assert sum(r["endpoint"] == "/permit" for r in relevant) == 1
        if case == "report_drop":
            assert any(r["result"] == "RESULT_ACK_DROPPED" for r in relevant)
        counts[case] = {
            "draft_value_writes": draft_writes, "submit_requests": submit_count,
            "registrations": len(submissions), "readbacks": readbacks,
            "registrations_at_each_job_fetch": before_requests,
        }
        traces[case] = relevant
    return {
        "status": "PASS", "os": platform.platform(), "python": platform.python_version(),
        "cryptography": version("cryptography"), "python_playwright_installed": bool(find_spec("playwright")),
        "browser_mode": "HEADLESS" if headless else "HEADED_MINIMIZED",
        "browser_extension": "MV3_UNPACKED", "loopback_tls_origins": 2,
        "synthetic_logins": fixture.logins,
        "csrf_received_by_mock_platform_on_submit": fixture.submit_token_matches,
        "synthetic_secret_hits_in_control_requests_or_store": 0,
        "cookie_or_authorization_headers_in_control_requests": 0,
        "control_requests_scanned": len(control.audit),
        "control_store_revisions_scanned": len(control.revisions),
        "result": result, "counts": counts, "sanitized_control_trace": traces,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--edge", type=Path, default=Path(
        os.environ.get("ProgramFiles(x86)", "C:/Program Files (x86)")
    ) / "Microsoft/Edge/Application/msedge.exe")
    parser.add_argument("--headless", action="store_true")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    if os.name != "nt" or not args.edge.is_file():
        parser.error("Windows with Microsoft Edge is required")
    with tempfile.TemporaryDirectory(prefix="r05-browser-probe-", ignore_cleanup_errors=True) as directory:
        root = Path(directory)
        tls, der = credentials(root)
        fixture, jobs = BrowserFixture(tls), {}
        fixture.seed(jobs)
        control = MockControl(tls, fixture, jobs, root)
        with ExitStack() as stack:
            fixture.start()
            stack.callback(fixture.stop)
            control.start()
            stack.callback(control.close)
            extension = prepare_extension(root, der, control, fixture)
            process = launch(args.edge, args.headless, root, der, extension)
            stack.callback(stop_process, process)
            if not control.finished.wait(45):
                trace = [(r["path"], r["outcome"]) for r in control.audit]
                raise TimeoutError(
                    f"Browser fixture timed out: logins={fixture.logins}, "
                    f"submissions={fixture.submissions}, control={trace}"
                )
            evidence = report(fixture, control, jobs, args.headless)
            serialized = json.dumps(evidence, ensure_ascii=False)
            if any(secret in serialized for secret in (*fixture.sessions, fixture.csrf, *fixture.accounts.values())):
                raise AssertionError("Synthetic credential present in sanitized evidence")
    if args.output:
        save_json(args.output, evidence)
    print(json.dumps(evidence, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O. This verification uses assertions.")
    main()
