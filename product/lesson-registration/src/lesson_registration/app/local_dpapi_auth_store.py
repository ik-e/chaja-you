"""Explicit local MOCK auth-state store protected with Windows DPAPI CurrentUser.

This is a local demonstration implementation, not a selected production secret store or key policy.
It accepts only consented MOCK browser state and protects the complete record at rest with the OS.
"""
from __future__ import annotations

import ctypes
from ctypes import wintypes
from datetime import datetime, timedelta, timezone
import json
import os
from pathlib import Path
from uuid import UUID, uuid4

ENTROPY = b"lesson-registration local MOCK auth state v1"
UI_FORBIDDEN = 0x1


class AuthStateError(RuntimeError):
    def __init__(self, code: str):
        super().__init__(code)
        self.code = code


class DATA_BLOB(ctypes.Structure):
    _fields_ = [("cbData", wintypes.DWORD), ("pbData", ctypes.POINTER(ctypes.c_byte))]


class _Dpapi:
    def __init__(self):
        if os.name != "nt":
            raise RuntimeError("the local DPAPI auth store requires Windows")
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
        return DATA_BLOB(len(data), ctypes.cast(buffer, ctypes.POINTER(ctypes.c_byte))), buffer

    def _call(self, data: bytes, protect: bool) -> bytes:
        source, source_buffer = self._blob(data)
        entropy, entropy_buffer = self._blob(ENTROPY)
        output, description = DATA_BLOB(), wintypes.LPWSTR()
        if protect:
            ok = self.crypt32.CryptProtectData(ctypes.byref(source), "lesson-registration local MOCK state",
                ctypes.byref(entropy), None, None, UI_FORBIDDEN, ctypes.byref(output))
        else:
            ok = self.crypt32.CryptUnprotectData(ctypes.byref(source), ctypes.byref(description),
                ctypes.byref(entropy), None, None, UI_FORBIDDEN, ctypes.byref(output))
        _ = source_buffer, entropy_buffer
        if not ok:
            raise OSError(ctypes.get_last_error(), "Windows data protection failed")
        try:
            return ctypes.string_at(output.pbData, output.cbData)
        finally:
            self.kernel32.LocalFree(output.pbData)
            if description:
                self.kernel32.LocalFree(description)

    def protect(self, data: bytes) -> bytes:
        return self._call(data, True)

    def unprotect(self, data: bytes) -> bytes:
        return self._call(data, False)


class LocalDpapiAuthStateStore:
    """Opaque, owner/platform/environment/account-bound state in a caller-selected local directory."""

    def __init__(self, directory: str | Path, *, cipher=None):
        self.directory = Path(directory).expanduser().resolve()
        self.directory.mkdir(parents=True, exist_ok=True)
        self.cipher = cipher or _Dpapi()
        self._purge_expired()

    def _purge_expired(self):
        """Delete expired ciphertext opportunistically at startup without a background queue."""
        now = datetime.now(timezone.utc)
        for path in self.directory.glob("*.bin"):
            try:
                record = json.loads(self.cipher.unprotect(path.read_bytes()).decode("utf-8"))
                expires = datetime.fromisoformat(record["expires_at"])
                if expires.tzinfo is not None and expires <= now:
                    path.unlink(missing_ok=True)
            except Exception:
                # Corrupt/unreadable files are never restored; keep them for explicit diagnostics/revocation.
                continue

    def _path(self, ref: str) -> Path:
        prefix, _, value = ref.partition(":")
        try:
            valid = prefix == "authref" and str(UUID(value)) == value
        except (ValueError, TypeError, AttributeError):
            valid = False
        if not valid:
            raise AuthStateError("AUTH_STATE_MISSING")
        path = (self.directory / (value + ".bin")).resolve()
        if path.parent != self.directory:
            raise AuthStateError("AUTH_STATE_MISSING")
        return path

    def save(self, *, owner: str, platform: str, environment: str, account: str,
             consent_ref: str, state: dict, ttl_seconds: int, consented: bool) -> str:
        if (consented is not True or not consent_ref or environment != "mock" or not platform or not account
                or isinstance(ttl_seconds, bool) or not isinstance(ttl_seconds, int) or ttl_seconds <= 0):
            raise AuthStateError("AUTH_CONSENT_REQUIRED")
        ref = "authref:" + str(uuid4())
        record = {"schema_version": 1, "owner": owner, "platform": platform,
                  "environment": environment, "account": account, "consent_ref": consent_ref,
                  "expires_at": (datetime.now(timezone.utc) + timedelta(seconds=ttl_seconds)).isoformat(),
                  "browser_state": state}
        encrypted = self.cipher.protect(json.dumps(record, ensure_ascii=False,
            separators=(",", ":")).encode("utf-8"))
        path = self._path(ref)
        temporary = path.with_suffix(".tmp")
        temporary.write_bytes(encrypted)
        temporary.replace(path)
        return ref

    def _record(self, ref: str) -> tuple[Path, dict]:
        path = self._path(ref)
        try:
            record = json.loads(self.cipher.unprotect(path.read_bytes()).decode("utf-8"))
        except FileNotFoundError:
            raise AuthStateError("AUTH_STATE_MISSING") from None
        except Exception:
            raise AuthStateError("AUTH_STATE_CORRUPT") from None
        if not isinstance(record, dict) or record.get("schema_version") != 1:
            raise AuthStateError("AUTH_STATE_CORRUPT")
        return path, record

    def restore(self, ref: str, *, owner: str, platform: str, environment: str, account: str) -> dict:
        path, record = self._record(ref)
        if any(record.get(key) != wanted for key, wanted in {
                "owner": owner, "platform": platform, "environment": environment, "account": account}.items()):
            raise AuthStateError("AUTH_SCOPE_MISMATCH")
        try:
            expires = datetime.fromisoformat(record["expires_at"])
        except (KeyError, TypeError, ValueError):
            raise AuthStateError("AUTH_STATE_CORRUPT") from None
        if expires.tzinfo is None:
            raise AuthStateError("AUTH_STATE_CORRUPT")
        if expires <= datetime.now(timezone.utc):
            path.unlink(missing_ok=True)
            raise AuthStateError("AUTH_STATE_EXPIRED")
        state = record.get("browser_state")
        if not isinstance(state, dict):
            raise AuthStateError("AUTH_STATE_CORRUPT")
        return state

    def revoke(self, ref: str, *, owner: str) -> bool:
        path = self._path(ref)
        if not path.exists():
            return True  # deletion may have completed before a DB status update was interrupted
        try:
            _, record = self._record(ref)
        except AuthStateError as exc:
            if exc.code != "AUTH_STATE_CORRUPT":
                raise
            # Corrupt ciphertext cannot be restored; remove it to complete a trusted DB-authorized revoke.
            path.unlink(missing_ok=True)
            return not path.exists()
        if record.get("owner") != owner:
            raise AuthStateError("AUTH_SCOPE_MISMATCH")
        path.unlink(missing_ok=True)
        return not path.exists()
