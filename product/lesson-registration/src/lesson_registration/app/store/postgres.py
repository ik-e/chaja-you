"""RB-03 local MOCK storage foundation.

The caller supplies a trusted authenticated owner and a database initialized from
the pinned RB-03 DDL. Command callbacks perform database work only, inside the
same transaction as the receipt. They must not commit or call external providers.
"""
from contextlib import contextmanager
from hashlib import sha256
import json
from uuid import UUID, uuid4

import psycopg
from psycopg.rows import dict_row
from psycopg.types.json import Jsonb

from ..errors import AppError


class ReceiptExpired(AppError):
    """410 COMMAND_RECEIPT_EXPIRED: the key is still recognised but its receipt is no longer served.

    Carries no lesson, work or other resource id and writes nothing. Expiry is a matter of time, not of whether the
    cleanup job has already run. Not in the legacy status table, which stays pinned by its own tests.
    """

    status = 410

    def __init__(self, kind):
        message = "결과 조회 기간이 끝났습니다. 이 키로는 결과를 다시 확인할 수 없습니다."
        Exception.__init__(self, f"COMMAND_RECEIPT_EXPIRED: {kind}")
        self.code, self.message, self.issues, self.current_revision = "COMMAND_RECEIPT_EXPIRED", message, None, None
        self.kind = kind

    def to_view(self):
        return {"code": self.code, "message": self.message}


def command_identity(kind, key):
    if not isinstance(kind, str) or not kind.strip():
        raise AppError("INVALID_REQUEST", "명령 종류를 확인해 주세요.")
    limit = 64 if kind == "DRAFT_SAVE" else 256
    if not isinstance(key, str) or not key.strip() or not 1 <= len(key) <= limit:
        raise AppError("INVALID_REQUEST", "명령 키를 확인해 주세요.")
    # Preserve spaces and transport-sensitive characters in the original key.
    return kind, key


class PostgresStore:
    def __init__(self, dsn, *, environment="mock"):
        if environment != "mock":
            raise ValueError("PostgresStore requires the mock environment")
        self._dsn = dsn

    @contextmanager
    def transaction(self):
        try:
            with psycopg.connect(self._dsn, row_factory=dict_row,
                                 connect_timeout=5) as conn:
                conn.execute("SET LOCAL lock_timeout = '5s'")
                conn.execute("SET LOCAL statement_timeout = '15s'")
                yield conn
        except psycopg.errors.IntegrityConstraintViolation:
            raise AppError("INVALID_REQUEST", "저장 조건을 확인해 주세요.") from None
        except psycopg.Error:
            raise AppError("RUNTIME_ERROR", "저장 결과를 확인한 뒤 다시 요청해 주세요.") from None

    @staticmethod
    def require_owner(conn, owner):
        try:
            owner = UUID(str(owner))
        except (ValueError, TypeError, AttributeError):
            raise AppError("UNAUTHENTICATED", "사용자 인증을 확인해 주세요.") from None
        account = conn.execute(
            "SELECT account_id, lifecycle FROM accounts WHERE account_id=%s FOR SHARE",
            (owner,),
        ).fetchone()
        if account is None or account["lifecycle"] != "ACTIVE":
            raise AppError("PERMISSION_DENIED", "현재 접근 권한이 없습니다.")
        return owner

    @staticmethod
    def require_lesson(conn, owner, lesson_id):
        lesson = conn.execute(
            "SELECT * FROM lessons WHERE owner_id=%s AND lesson_id=%s FOR UPDATE",
            (owner, lesson_id),
        ).fetchone()
        if lesson is None:
            raise AppError("NOT_FOUND", "레슨을 찾을 수 없습니다.")
        return lesson

    def command_result(self, owner, kind, key):
        kind, key = command_identity(kind, key)
        with self.transaction() as conn:
            owner = self.require_owner(conn, owner)
            row = conn.execute(
                "SELECT command_id, command_kind, state, receipt, confirmed_at, expires_at, "
                "(expires_at IS NOT NULL AND expires_at <= CURRENT_TIMESTAMP) AS past_expiry "
                "FROM command_records WHERE owner_id=%s AND command_kind=%s AND request_key=%s",
                (owner, kind, key),
            ).fetchone()
            if row is None:
                raise AppError("NOT_FOUND", "명령 기록을 찾을 수 없습니다.")
            return row

    def expire_receipts(self):
        """Cleanup: shrink receipts past their expiry to the minimal used-key record. Returns how many.

        Not needed for correctness (expiry is judged by time on every read); it only drops the stored result.
        """
        with self.transaction() as conn:
            return conn.execute(
                "UPDATE command_records SET state='expired', receipt=NULL, request_digest=NULL, target_scope=NULL "
                "WHERE state IN ('committed','rejected') AND expires_at IS NOT NULL "
                "AND expires_at <= CURRENT_TIMESTAMP").rowcount

    def execute_command(self, owner, kind, key, payload, scope, operation, *, stamp=False,
                        receipt_days=30):
        """Atomically commit one database operation and its historical receipt.

        Replays return stored results before invoking resource/version checks in
        operation. Reserved and expired records are returned without execution.
        Current authorization is checked on every call, including replays.
        With stamp=True the stored receipt also carries command_id, kind, state,
        confirmed_at and evidence_id (v0.3 ScopedReceipt) and expires_at is set.
        """
        kind, key = command_identity(kind, key)
        if not isinstance(payload, dict) or not isinstance(scope, dict):
            raise AppError("INVALID_REQUEST", "명령 입력을 확인해 주세요.")
        try:
            encoded = json.dumps({"payload": payload, "scope": scope}, sort_keys=True,
                                 ensure_ascii=False, separators=(",", ":"), allow_nan=False)
        except (TypeError, ValueError):
            raise AppError("INVALID_REQUEST", "명령 입력을 확인해 주세요.") from None
        digest = sha256(encoded.encode("utf-8")).hexdigest()
        with self.transaction() as conn:
            owner = self.require_owner(conn, owner)
            inserted = conn.execute(
                "INSERT INTO command_records(command_id,owner_id,command_kind,request_key,"
                "request_digest,state,target_scope) VALUES (%s,%s,%s,%s,%s,'reserved',%s) "
                "ON CONFLICT(owner_id,command_kind,request_key) DO NOTHING RETURNING command_id",
                (uuid4(), owner, kind, key, digest, Jsonb(scope)),
            ).fetchone()
            row = conn.execute(
                "SELECT *, (expires_at IS NOT NULL AND expires_at <= CURRENT_TIMESTAMP) AS past_expiry "
                "FROM command_records WHERE owner_id=%s AND command_kind=%s "
                "AND request_key=%s FOR UPDATE", (owner, kind, key),
            ).fetchone()
            if inserted is None:
                if row["state"] == "expired" or row["past_expiry"]:
                    raise ReceiptExpired(kind)  # any content: the used key answers 410, nothing is written
                if row["request_digest"] != digest:
                    raise AppError("IDEMPOTENCY_CONFLICT", "같은 키에 다른 입력이 사용됐습니다.")
                return {"state": row["state"], "receipt": row["receipt"],
                        "command_id": row["command_id"], "replayed": True}
            receipt = operation(conn)
            if not isinstance(receipt, dict):
                raise ValueError("command operation must return a receipt object")
            expires = "NULL"
            if stamp:
                now = conn.execute("SELECT CURRENT_TIMESTAMP AS now").fetchone()["now"]
                receipt = {"command_id": str(row["command_id"]), "kind": kind,
                           "state": "COMMITTED",
                           "confirmed_at": now.isoformat().replace("+00:00", "Z"),
                           "evidence_id": str(uuid4()), **receipt}
                expires = "CURRENT_TIMESTAMP + make_interval(days => %d)" % int(receipt_days)
            conn.execute(
                "UPDATE command_records SET state='committed',receipt=%s,"
                "confirmed_at=CURRENT_TIMESTAMP,expires_at=" + expires + " WHERE command_id=%s",
                (Jsonb(receipt), row["command_id"]),
            )
            return {"state": "committed", "receipt": receipt,
                    "command_id": row["command_id"], "replayed": False}
