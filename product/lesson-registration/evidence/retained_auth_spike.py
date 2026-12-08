"""R01-only retained-auth boundary spike; synthetic local browser state only.

Uses Windows DPAPI CurrentUser protection for a disposable local evidence run.
This is not a product auth store, production key-management choice, or live
platform credential test. The positive case crosses a child-process boundary.
"""
from __future__ import annotations

import ctypes
from ctypes import wintypes
from datetime import datetime, timedelta, timezone
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from threading import Thread
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from uuid import uuid4


ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT))

ENTROPY = b"R01 synthetic auth evidence v1"
UI_FORBIDDEN = 0x1


class DATA_BLOB(ctypes.Structure):
    _fields_ = [("cbData", wintypes.DWORD), ("pbData", ctypes.POINTER(ctypes.c_byte))]


class DPAPI:
    """Small wrapper around the OS data-protection API; no crypto is reimplemented."""

    def __init__(self):
        if os.name != "nt":
            raise RuntimeError("this supporting spike requires Windows DPAPI")
        self.crypt32 = ctypes.WinDLL("crypt32", use_last_error=True)
        self.kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
        self.crypt32.CryptProtectData.argtypes = [ctypes.POINTER(DATA_BLOB), wintypes.LPCWSTR,
            ctypes.POINTER(DATA_BLOB), wintypes.LPVOID, wintypes.LPVOID, wintypes.DWORD,
            ctypes.POINTER(DATA_BLOB)]
        self.crypt32.CryptProtectData.restype = wintypes.BOOL
        self.crypt32.CryptUnprotectData.argtypes = [ctypes.POINTER(DATA_BLOB),
            ctypes.POINTER(wintypes.LPWSTR), ctypes.POINTER(DATA_BLOB), wintypes.LPVOID,
            wintypes.LPVOID, wintypes.DWORD, ctypes.POINTER(DATA_BLOB)]
        self.crypt32.CryptUnprotectData.restype = wintypes.BOOL
        self.kernel32.LocalFree.argtypes = [wintypes.HLOCAL]
        self.kernel32.LocalFree.restype = wintypes.HLOCAL

    @staticmethod
    def _blob(data: bytes):
        buffer = ctypes.create_string_buffer(data)
        blob = DATA_BLOB(len(data), ctypes.cast(buffer, ctypes.POINTER(ctypes.c_byte)))
        return blob, buffer

    def _call(self, function, data: bytes, *, protect: bool) -> bytes:
        source, source_buffer = self._blob(data)
        entropy, entropy_buffer = self._blob(ENTROPY)
        output = DATA_BLOB()
        description = wintypes.LPWSTR()
        if protect:
            ok = function(ctypes.byref(source), "R01 synthetic auth test state",
                          ctypes.byref(entropy), None, None, UI_FORBIDDEN, ctypes.byref(output))
        else:
            ok = function(ctypes.byref(source), ctypes.byref(description), ctypes.byref(entropy),
                          None, None, UI_FORBIDDEN, ctypes.byref(output))
        # Keep buffers alive through the native call.
        _ = source_buffer, entropy_buffer
        if not ok:
            raise OSError(ctypes.get_last_error(), "Windows data protection failed")
        try:
            return ctypes.string_at(output.pbData, output.cbData)
        finally:
            self.kernel32.LocalFree(output.pbData)
            if description:
                self.kernel32.LocalFree(description)

    def encrypt(self, data: bytes) -> bytes:
        return self._call(self.crypt32.CryptProtectData, data, protect=True)

    def decrypt(self, data: bytes) -> bytes:
        return self._call(self.crypt32.CryptUnprotectData, data, protect=False)


class AuthStateError(RuntimeError):
    def __init__(self, code: str):
        super().__init__(code)
        self.code = code


class DisposableAuthStore:
    """Synthetic-only opaque-reference store for the isolated R01 spike."""

    def __init__(self, directory: Path, cipher: DPAPI):
        self.directory = directory
        self.cipher = cipher
        self.directory.mkdir(parents=True, exist_ok=True)

    def _path(self, ref: str) -> Path:
        prefix, _, value = ref.partition(":")
        try:
            if prefix != "authref" or str(uuid4().__class__(value)) != value:
                raise ValueError
        except ValueError:
            raise AuthStateError("AUTH_STATE_MISSING") from None
        return self.directory / (value + ".bin")

    def save(self, *, owner: str, platform: str, environment: str, account: str,
             consent_ref: str, state: dict, ttl_seconds: int, consented: bool) -> str:
        if consented is not True or not consent_ref or ttl_seconds <= 0:
            raise AuthStateError("AUTH_CONSENT_REQUIRED")
        ref = "authref:" + str(uuid4())
        expiry = datetime.now(timezone.utc) + timedelta(seconds=ttl_seconds)
        record = {"schema_version": 1, "owner": owner, "platform": platform,
                  "environment": environment, "account": account,
                  "consent_ref": consent_ref, "expires_at": expiry.isoformat(),
                  "browser_state": state}
        plaintext = json.dumps(record, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
        encrypted = self.cipher.encrypt(plaintext)
        path = self._path(ref)
        temporary = path.with_suffix(".tmp")
        temporary.write_bytes(encrypted)
        temporary.replace(path)
        return ref

    def restore(self, ref: str, *, owner: str, platform: str, environment: str,
                account: str) -> dict:
        path = self._path(ref)
        try:
            encrypted = path.read_bytes()
            record = json.loads(self.cipher.decrypt(encrypted).decode("utf-8"))
        except FileNotFoundError:
            raise AuthStateError("AUTH_STATE_MISSING") from None
        except Exception:
            raise AuthStateError("AUTH_STATE_CORRUPT") from None
        if any(record.get(key) != expected for key, expected in {
                "owner": owner, "platform": platform, "environment": environment,
                "account": account}.items()):
            raise AuthStateError("AUTH_SCOPE_MISMATCH")
        if datetime.fromisoformat(record["expires_at"]) <= datetime.now(timezone.utc):
            raise AuthStateError("AUTH_STATE_EXPIRED")
        return record["browser_state"]

    def revoke(self, ref: str, *, owner: str) -> bool:
        path = self._path(ref)
        # Authenticate ownership before physical deletion.
        try:
            record = json.loads(self.cipher.decrypt(path.read_bytes()).decode("utf-8"))
        except FileNotFoundError:
            return False
        except Exception:
            raise AuthStateError("AUTH_STATE_CORRUPT") from None
        if record.get("owner") != owner:
            raise AuthStateError("AUTH_SCOPE_MISMATCH")
        path.unlink()
        return not path.exists()


def child_restore(directory: Path, ref: str, url: str) -> dict:
    store = DisposableAuthStore(directory, DPAPI())
    state = store.restore(ref, owner="owner-r01-synthetic", platform="kmong-mock",
                          environment="mock", account="account-r01-synthetic")
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        browser = p.chromium.launch()
        try:
            context = browser.new_context(storage_state=state)
            page = context.new_page()
            page.goto(url + "/dashboard", wait_until="domcontentloaded")
            page.wait_for_function("document.body.textContent.includes('SYNTHETIC_AUTH_OK:')")
            marker = page.locator("body").inner_text()
            if marker != "SYNTHETIC_AUTH_OK:account-r01-synthetic":
                raise RuntimeError("synthetic account identity mismatch")
            context.close()
        finally:
            browser.close()
    return {"restored": True, "identity_verified": True}


def main():
    if len(sys.argv) > 1 and sys.argv[1] == "restore-child":
        result = child_restore(Path(sys.argv[2]), sys.argv[3], sys.argv[4])
        print(json.dumps(result))
        return

    observations = {}

    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            if self.path == "/login":
                body = ("<html><body>synthetic login</body><script>"
                        "document.cookie='sid=synthetic-session-r01; path=/';"
                        "localStorage.setItem('account','account-r01-synthetic');"
                        "</script></html>").encode()
            else:
                body = ("<html><body>checking</body><script>"
                        "const ok=document.cookie.includes('sid=synthetic-session-r01') && "
                        "localStorage.getItem('account')==='account-r01-synthetic';"
                        "document.body.textContent=ok?"
                        "'SYNTHETIC_AUTH_OK:account-r01-synthetic':'SYNTHETIC_AUTH_DENIED';"
                        "</script></html>").encode()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, *_args):
            pass

    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    thread = Thread(target=server.serve_forever, daemon=True)
    thread.start()
    base_url = f"http://127.0.0.1:{server.server_port}"
    try:
        from playwright.sync_api import sync_playwright
        with TemporaryDirectory(prefix="r01-auth-spike-", dir=ROOT / ".local") as temp:
            directory = Path(temp)
            store = DisposableAuthStore(directory, DPAPI())
            with sync_playwright() as p:
                browser = p.chromium.launch()
                context = browser.new_context()
                page = context.new_page()
                page.goto(base_url + "/login", wait_until="domcontentloaded")
                page.wait_for_function("localStorage.getItem('account')==='account-r01-synthetic'")
                state = context.storage_state()
                ref = store.save(owner="owner-r01-synthetic", platform="kmong-mock",
                    environment="mock", account="account-r01-synthetic",
                    consent_ref="consent-r01-synthetic", state=state, ttl_seconds=900,
                    consented=True)
                context.close()
                browser.close()

            encrypted_path = store._path(ref)
            encrypted_bytes = encrypted_path.read_bytes()
            assert b"synthetic-session-r01" not in encrypted_bytes
            observations["encrypted_on_disk"] = True

            # New Python process and new Chromium context simulate service/runtime restart.
            child = subprocess.run([sys.executable, str(Path(__file__).resolve()),
                "restore-child", str(directory), ref, base_url], capture_output=True, text=True,
                timeout=45, check=True)
            child_result = json.loads(child.stdout.strip())
            assert child_result == {"restored": True, "identity_verified": True}
            observations["fresh_process_browser_restore"] = "pass"

            def blocked(code, action):
                try:
                    action()
                except AuthStateError as error:
                    assert error.code == code, error.code
                    return True
                return False

            observations["wrong_owner"] = blocked("AUTH_SCOPE_MISMATCH", lambda: store.restore(
                ref, owner="other-owner", platform="kmong-mock", environment="mock",
                account="account-r01-synthetic"))
            observations["wrong_account"] = blocked("AUTH_SCOPE_MISMATCH", lambda: store.restore(
                ref, owner="owner-r01-synthetic", platform="kmong-mock", environment="mock",
                account="other-account"))
            observations["missing_consent"] = blocked("AUTH_CONSENT_REQUIRED", lambda: store.save(
                owner="owner-r01-synthetic", platform="kmong-mock", environment="mock",
                account="account-r01-synthetic", consent_ref="", state={}, ttl_seconds=900,
                consented=False))
            observations["wrong_owner_revoke"] = blocked("AUTH_SCOPE_MISMATCH", lambda: store.revoke(
                ref, owner="other-owner"))

            expiring = store.save(owner="owner-r01-synthetic", platform="kmong-mock",
                environment="mock", account="account-r01-synthetic",
                consent_ref="consent-expiring-synthetic", state={}, ttl_seconds=1, consented=True)
            import time
            time.sleep(1.1)
            observations["expiry"] = blocked("AUTH_STATE_EXPIRED", lambda: store.restore(
                expiring, owner="owner-r01-synthetic", platform="kmong-mock", environment="mock",
                account="account-r01-synthetic"))

            corrupt = store.save(owner="owner-r01-synthetic", platform="kmong-mock",
                environment="mock", account="account-r01-synthetic",
                consent_ref="consent-corrupt-synthetic", state={"cookies": [], "origins": []},
                ttl_seconds=900, consented=True)
            corrupt_path = store._path(corrupt)
            altered = bytearray(corrupt_path.read_bytes())
            altered[len(altered) // 2] ^= 0x01
            corrupt_path.write_bytes(altered)
            observations["corruption"] = blocked("AUTH_STATE_CORRUPT", lambda: store.restore(
                corrupt, owner="owner-r01-synthetic", platform="kmong-mock", environment="mock",
                account="account-r01-synthetic"))
            observations["revoke_and_physical_delete"] = store.revoke(ref, owner="owner-r01-synthetic")

        assert all(value is True or value == "pass" for value in observations.values()), observations
        print(json.dumps({"candidate": subprocess.check_output(["git", "rev-parse", "HEAD"],
            cwd=REPO, text=True).strip(), "verdict": "pass", "scope": "synthetic local MOCK only",
            "protection": "Windows DPAPI CurrentUser, disposable evidence directory",
            "observations": observations, "real_account": "NOT_RUN", "product_runtime_integration": "NOT_RUN"},
            ensure_ascii=True, indent=2))
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=2)


if __name__ == "__main__":
    main()
