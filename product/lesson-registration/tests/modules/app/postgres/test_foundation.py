"""Run explicitly with psycopg[binary]==3.2.10 against a disposable cluster."""
import concurrent.futures
import os
from pathlib import Path
import secrets
import subprocess
import sys
import tempfile
import unittest
from uuid import uuid4

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "src"))
from lesson_registration.app.store.postgres import PostgresStore, ReceiptExpired
from lesson_registration.app.errors import AppError
import psycopg

DESIGN = "d81081486b7f14b277c367d5b1fdac882022b247"
DDL = "docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/native-schema-v03.sql"


class FoundationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory(prefix="r03-pg-foundation-")
        cls.addClassCleanup(cls.tmp.cleanup)
        folder = Path(cls.tmp.name)
        binary = Path(os.environ.get("PG_BIN", r"C:\Program Files\PostgreSQL\14\bin"))
        password = secrets.token_hex(24)
        pwfile = folder / "password"
        pwfile.write_text(password, encoding="ascii")
        cls.data = folder / "data"
        subprocess.run([str(binary / "initdb.exe"), "-D", str(cls.data), "-U", "r03",
                        "--pwfile=" + str(pwfile), "-A", "scram-sha-256", "-E", "UTF8",
                        "--no-locale"], check=True, stdout=subprocess.DEVNULL)
        pwfile.unlink()
        # Pick a free loopback port. Startup fails safely if another process wins it.
        import socket
        with socket.socket() as sock:
            sock.bind(("127.0.0.1", 0))
            port = sock.getsockname()[1]
        ctl = str(binary / "pg_ctl.exe")
        subprocess.run([ctl, "-D", str(cls.data), "-l", str(folder / "server.log"),
                        "-o", f"-h 127.0.0.1 -p {port}", "-w", "start"], check=True,
                       stdout=subprocess.DEVNULL)
        cls.addClassCleanup(subprocess.run, [ctl, "-D", str(cls.data), "-m", "fast", "-w", "stop"],
                            check=True, stdout=subprocess.DEVNULL)
        cls.dsn = f"host=127.0.0.1 port={port} user=r03 password={password} dbname=postgres"
        ddl = subprocess.check_output(["git", "show", f"{DESIGN}:{DDL}"], cwd=ROOT).decode("utf-8")
        with psycopg.connect(cls.dsn, autocommit=True) as conn:
            conn.execute(ddl)
        cls.store = PostgresStore(cls.dsn)

    def setUp(self):
        self.owner = uuid4()
        self.lesson = uuid4()
        with self.store.transaction() as conn:
            conn.execute("INSERT INTO accounts(account_id,issuer,subject,lifecycle) "
                         "VALUES (%s,'mock',%s,'ACTIVE')", (self.owner, str(self.owner)))
            conn.execute("INSERT INTO lessons(lesson_id,owner_id,lifecycle) VALUES (%s,%s,'ACTIVE')",
                         (self.lesson, self.owner))

    def operation(self, conn):
        row = self.store.require_lesson(conn, self.owner, self.lesson)
        value = row["draft_generation"] + 1
        conn.execute("UPDATE lessons SET draft_generation=%s WHERE lesson_id=%s", (value, self.lesson))
        return {"generation": value}

    def execute(self, key="key", payload=None, operation=None):
        return self.store.execute_command(self.owner, "DRAFT_SAVE", key, payload or {"value": 1},
                                          {"lesson_id": str(self.lesson)}, operation or self.operation)

    def test_schema(self):
        with self.store.transaction() as conn:
            row = conn.execute("SELECT count(DISTINCT table_name) AS tables,count(*) AS columns "
                               "FROM information_schema.columns WHERE table_schema='public'").fetchone()
        self.assertEqual(row, {"tables": 9, "columns": 97})

    def test_rollback_removes_write_and_reservation(self):
        def fail(conn):
            self.operation(conn)
            raise RuntimeError("injected")
        with self.assertRaises(RuntimeError):
            self.execute(operation=fail)
        self.assertEqual(self.execute()["receipt"], {"generation": 1})

    def test_replay_retains_history_after_other_write(self):
        first = self.execute()
        self.execute("other")
        replay = self.execute()
        self.assertEqual(first["receipt"], replay["receipt"])
        self.assertTrue(replay["replayed"])
        with self.store.transaction() as conn:
            self.assertEqual(self.store.require_lesson(conn, self.owner, self.lesson)["draft_generation"], 2)

    def test_concurrent_same_command_writes_once(self):
        with concurrent.futures.ThreadPoolExecutor(max_workers=6) as pool:
            results = list(pool.map(lambda _: self.execute(), range(6)))
        self.assertEqual(sum(not r["replayed"] for r in results), 1)
        self.assertTrue(all(r["receipt"] == {"generation": 1} for r in results))

    def test_changed_input_conflicts(self):
        self.execute()
        with self.assertRaises(AppError) as caught:
            self.execute(payload={"value": 2})
        self.assertEqual(caught.exception.code, "IDEMPOTENCY_CONFLICT")

    def test_owner_isolation(self):
        with self.store.transaction() as conn:
            with self.assertRaises(AppError) as caught:
                self.store.require_lesson(conn, uuid4(), self.lesson)
            self.assertEqual(caught.exception.code, "NOT_FOUND")
        with self.assertRaises(AppError):
            self.store.command_result(uuid4(), "DRAFT_SAVE", "key")

    def test_exact_key_and_limit(self):
        key = " a/b?x=%+한글 "
        saved = self.execute(key)
        self.assertEqual(self.store.command_result(self.owner, "DRAFT_SAVE", key)["command_id"], saved["command_id"])
        for bad in ("", "  ", "a" * 65):
            with self.assertRaises(AppError):
                self.execute(bad)

    def test_revoked_owner_cannot_replay(self):
        self.execute()
        with self.store.transaction() as conn:
            conn.execute("UPDATE accounts SET lifecycle='DELETED' WHERE account_id=%s", (self.owner,))
        with self.assertRaises(AppError) as caught:
            self.execute()
        self.assertEqual(caught.exception.code, "PERMISSION_DENIED")

    def test_expired_and_reserved_never_execute(self):
        first = self.execute()
        with self.store.transaction() as conn:
            conn.execute("UPDATE command_records SET state='expired',receipt=NULL,request_digest=NULL,"
                         "target_scope=NULL,expires_at=CURRENT_TIMESTAMP WHERE command_id=%s",
                         (first["command_id"],))
        with self.assertRaises(ReceiptExpired) as ctx:  # the used key is recognised and never executes again
            self.execute()
        self.assertEqual((ctx.exception.code, ctx.exception.status), ("COMMAND_RECEIPT_EXPIRED", 410))
        self.execute("pending")
        with self.store.transaction() as conn:
            conn.execute("UPDATE command_records SET state='reserved',receipt=NULL,confirmed_at=NULL "
                         "WHERE owner_id=%s AND request_key='pending'", (self.owner,))
        self.assertEqual(self.execute("pending")["state"], "reserved")


if __name__ == "__main__":
    unittest.main()
