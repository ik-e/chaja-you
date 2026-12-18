"""TASK-072 v0.8 저장·복구 절차를 실제 PostgreSQL + DB V11 schema.sql로 시험 (R03, 2026-12-18).

계약 정리 5.2절 V-1(동시 저장), V-3(저장 불명 후 재시도), V-4(복구 경합)의 DB 부분을 검증한다.
- 임시 폴더에 일회용 클러스터를 initdb로 만들고(trust 인증, 별도 포트) 시험 후 삭제한다.
  사용자 PC에서 실행 중인 기존 PostgreSQL 서비스와 데이터에는 접근하지 않는다.
- V11 schema.sql은 git(R01 브랜치)에서 읽는다.
- 저장 절차는 v0.8 저장·복구 초안 5.1절(그룹 advisory lock + 최대 버전 재확인 + INSERT)을 그대로 구현한다.

필요: PostgreSQL 바이너리(initdb, pg_ctl), psycopg 3
실행: python -I TASK-072_v0.8-v11-postgres-save-tests-20261218.py
"""
from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
import tempfile
import threading
import time
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
V11_REF = "origin/r01/db-reference-minimal-20261216"
V11_SQL = ("docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/"
           "db-integration-20261212/db-review-v11/schema.sql")
PG_BIN = Path(os.environ.get("PG_BIN", r"C:\Program Files\PostgreSQL\14\bin"))
PORT = int(os.environ.get("TASK072_PG_PORT", "55433"))
URL = "https://example-platform.test"

try:
    import psycopg
    HAVE = (PG_BIN / "initdb.exe").exists() or (PG_BIN / "initdb").exists()
    SKIP = None if HAVE else f"initdb not found in {PG_BIN}"
except ImportError as exc:
    SKIP = f"psycopg missing: {exc}"


def digest(pages) -> str:
    raw = json.dumps(pages, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
    return "sha256:" + hashlib.sha256(raw).hexdigest()


def pages(label: str):
    return [{"page_url": f"{URL}/new", "items": [
        {"locator": {"fixed": "css=#title"},
         "actions": [{"type": "INPUT", "value_type": "string",
                      "constraints": [{"kind": "string_length", "value": {"max": 30 if label == "v1" else 40}}]}]}]}]


class Stale(Exception):
    pass


def save_version(conn, base_version: int, base_row_id: int, new_pages, *, lock=True, hold: threading.Event | None = None,
                 started: threading.Event | None = None) -> int:
    """5.1절 저장 절차. 성공 시 새 행 id, 기준이 바뀌었으면 Stale."""
    with conn.transaction():
        cur = conn.cursor()
        if lock:
            cur.execute("SELECT pg_advisory_xact_lock(hashtextextended(%s, 0))", (URL,))
        cur.execute("SELECT max((reference->>'version')::bigint) FROM platforms "
                    "WHERE homepage_url=%s AND reference IS NOT NULL", (URL,))
        if cur.fetchone()[0] != base_version:
            raise Stale("base moved")
        cur.execute("INSERT INTO platforms (version, name, is_supported, homepage_url, reference) "
                    "SELECT 1, name, is_supported, homepage_url, jsonb_build_object('version', %s::bigint, 'pages', %s::jsonb) "
                    "FROM platforms WHERE id=%s RETURNING id",
                    (base_version + 1, json.dumps(new_pages, ensure_ascii=False), base_row_id))
        new_id = cur.fetchone()[0]
        if started:
            started.set()
        if hold:
            hold.wait(5)
        return new_id


class PostgresCluster(unittest.TestCase):
    """V11 저장·재시작 시험에서 공유하는 일회용 클러스터."""
    @classmethod
    def setUpClass(cls):
        cls.tmp = Path(tempfile.mkdtemp(prefix="task072_pg_"))
        data = cls.tmp / "data"
        cls.addClassCleanup(cls.cleanup_cluster, cls.tmp)
        run = lambda *a: subprocess.run([str(PG_BIN / a[0]), *a[1:]], check=True, capture_output=True, timeout=30)
        run("initdb", "-D", str(data), "-U", "postgres", "-A", "trust", "-E", "UTF8", "--locale=C")
        # Windows: 출력 파이프를 잡으면 서버가 핸들을 물고 있어 멈추므로 DEVNULL로 보낸다
        subprocess.run([str(PG_BIN / "pg_ctl"), "-D", str(data), "-o", f"-p {PORT} -c listen_addresses=localhost",
                        "-l", str(cls.tmp / "log.txt"), "-w", "start"],
                       check=True, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                       timeout=60)
        cls.dsn = f"host=127.0.0.1 port={PORT} user=postgres dbname=postgres connect_timeout=5"
        sql = subprocess.run(["git", "show", f"{V11_REF}:{V11_SQL}"], cwd=HERE, capture_output=True, check=True).stdout
        with psycopg.connect(cls.dsn, autocommit=True) as c:
            c.execute(sql.decode("utf-8"))

    @staticmethod
    def cleanup_cluster(tmp):
        if tmp.resolve().parent != Path(tempfile.gettempdir()).resolve() or not tmp.name.startswith("task072_pg_"):
            raise ValueError(f"일회용 클러스터 경로가 아닙니다: {tmp}")
        data = tmp / "data"
        if (data / "postmaster.pid").exists():
            subprocess.run([str(PG_BIN / "pg_ctl"), "-D", str(data), "-m", "fast", "-w", "stop"],
                           check=True, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                           stderr=subprocess.DEVNULL, timeout=60)
        shutil.rmtree(tmp)

    @staticmethod
    def open_connection(dsn):
        conn = psycopg.connect(dsn, autocommit=True)
        try:
            conn.execute("SET search_path = chaja_db_review_v11, pg_catalog")
        except Exception:
            conn.close()
            raise
        return conn

    def connect(self):
        return self.open_connection(self.dsn)

    def setUp(self):
        with self.connect() as c:
            # 시험마다 같은 그룹을 새로 만든다(행 삭제 금지 트리거 때문에 그룹 URL을 바꾼다)
            global URL
            URL = f"https://example-{self._testMethodName.replace('_', '-').lower()}.test"
            cur = c.execute("INSERT INTO platforms (version, name, is_supported, homepage_url, reference) "
                            "VALUES (1, %s, false, %s, %s::jsonb) RETURNING id",
                            ("예시", URL, json.dumps({"version": 1, "pages": pages("v1")}, ensure_ascii=False)))
            self.v1_id = cur.fetchone()[0]

    def max_version(self, c):
        return c.execute("SELECT max((reference->>'version')::bigint) FROM platforms WHERE homepage_url=%s",
                         (URL,)).fetchone()[0]


@unittest.skipIf(SKIP, SKIP or "")
class V11PostgresSave(PostgresCluster):
    def test_D1_normal_save_becomes_max_and_copies_name_is_supported(self):
        with self.connect() as c:
            new_id = save_version(c, 1, self.v1_id, pages("v2"))
            self.assertEqual(self.max_version(c), 2)
            row = c.execute("SELECT name, is_supported, reference FROM platforms WHERE id=%s", (new_id,)).fetchone()
            self.assertEqual(row[0:2], ("예시", False))
            self.assertEqual(digest(row[2]["pages"]), digest(pages("v2")))

    def test_D2_concurrent_save_with_lock_second_gets_stale(self):
        hold, started = threading.Event(), threading.Event()
        result = {}

        def first():
            with self.connect() as c:
                result["a"] = save_version(c, 1, self.v1_id, pages("v2"), hold=hold, started=started)

        t = threading.Thread(target=first)
        t.start()
        self.assertTrue(started.wait(5))
        with self.connect() as c2:
            def second():
                try:
                    result["b"] = save_version(c2, 1, self.v1_id, pages("v2b"))
                except Stale:
                    result["b"] = "STALE"
            t2 = threading.Thread(target=second)
            t2.start()
            time.sleep(0.5)
            self.assertTrue(t2.is_alive(), "두 번째 저장은 advisory lock에서 대기해야 함")
            hold.set()
            t.join(5)
            t2.join(5)
        self.assertIsInstance(result["a"], int)
        self.assertEqual(result["b"], "STALE")
        with self.connect() as c:
            self.assertEqual(self.max_version(c), 2)

    def test_D3_concurrent_save_without_lock_unique_index_blocks_duplicate(self):
        hold, started = threading.Event(), threading.Event()
        result = {}

        def first():
            with self.connect() as c:
                result["a"] = save_version(c, 1, self.v1_id, pages("v2"), lock=False, hold=hold, started=started)

        t = threading.Thread(target=first)
        t.start()
        self.assertTrue(started.wait(5))
        with self.connect() as c2:
            def second():
                try:
                    result["b"] = save_version(c2, 1, self.v1_id, pages("v2b"), lock=False)
                except psycopg.errors.UniqueViolation:
                    result["b"] = "UNIQUE_VIOLATION"
            t2 = threading.Thread(target=second)
            t2.start()
            time.sleep(0.5)
            hold.set()
            t.join(5)
            t2.join(5)
        self.assertEqual(result["b"], "UNIQUE_VIOLATION")
        with self.connect() as c:
            n = c.execute("SELECT count(*) FROM platforms WHERE homepage_url=%s AND (reference->>'version')::int=2",
                          (URL,)).fetchone()[0]
            self.assertEqual(n, 1)

    def test_D4_save_unknown_lookup_and_retry_cannot_duplicate(self):
        with self.connect() as c:
            save_version(c, 1, self.v1_id, pages("v2"))  # 커밋됐지만 응답을 잃었다고 가정
            row = c.execute("SELECT reference FROM platforms WHERE homepage_url=%s AND (reference->>'version')::int=2",
                            (URL,)).fetchone()
            self.assertEqual(digest(row[0]["pages"]), digest(pages("v2")))  # M07C FOUND_SAME_DIGEST
            with self.assertRaises(Stale):  # 같은 base로 재시도해도 최대 버전 재확인에서 막힘
                save_version(c, 1, self.v1_id, pages("v2"))
            with self.assertRaises(psycopg.errors.UniqueViolation):  # 잠금·확인 없이 같은 버전을 강행해도 유일 인덱스가 막음
                c.execute("INSERT INTO platforms (version,name,is_supported,homepage_url,reference) "
                          "VALUES (1,'예시',false,%s,%s::jsonb)", (URL, json.dumps({"version": 2, "pages": pages("v2")})))

    def test_D5_restore_is_new_version_with_previous_pages(self):
        with self.connect() as c:
            v2 = save_version(c, 1, self.v1_id, pages("v2"))
            v3 = save_version(c, 2, v2, pages("v1"))  # 직전 pages 복사
            self.assertEqual(self.max_version(c), 3)
            ref3 = c.execute("SELECT reference FROM platforms WHERE id=%s", (v3,)).fetchone()[0]
            ref1 = c.execute("SELECT reference FROM platforms WHERE id=%s", (self.v1_id,)).fetchone()[0]
            self.assertEqual(digest(ref3["pages"]), digest(ref1["pages"]))
            self.assertNotEqual(ref3["version"], ref1["version"])
            self.assertEqual(c.execute("SELECT count(*) FROM platforms WHERE homepage_url=%s", (URL,)).fetchone()[0], 3)

    def test_D6_restore_race_second_restorer_sees_already_restored(self):
        with self.connect() as c:
            v2 = save_version(c, 1, self.v1_id, pages("v2"))
            save_version(c, 2, v2, pages("v1"))  # 다른 작업이 먼저 복구
            with self.assertRaises(Stale):
                save_version(c, 2, v2, pages("v1"))
            cur_max = c.execute("SELECT reference FROM platforms WHERE homepage_url=%s "
                                "ORDER BY (reference->>'version')::int DESC LIMIT 1", (URL,)).fetchone()[0]
            self.assertEqual(digest(cur_max["pages"]), digest(pages("v1")))  # MV-28 ALREADY_RESTORED 판정 근거

    def test_D7_saved_reference_is_immutable_and_undeletable(self):
        with self.connect() as c:
            with self.assertRaises(psycopg.errors.RaiseException):
                c.execute("UPDATE platforms SET reference=jsonb_set(reference,'{version}','9') WHERE id=%s", (self.v1_id,))
            with self.assertRaises(psycopg.errors.RaiseException):
                c.execute("DELETE FROM platforms WHERE id=%s", (self.v1_id,))

    def test_D8_sql_rule_rejects_duplicate_page_url_and_extra_keys(self):
        with self.connect() as c:
            dup = {"version": 2, "pages": pages("v2") + pages("v2")}
            with self.assertRaises(psycopg.errors.CheckViolation):
                c.execute("INSERT INTO platforms (version,name,is_supported,homepage_url,reference) VALUES (1,'예시',false,%s,%s::jsonb)",
                          (URL, json.dumps(dup)))
            extra = {"version": 2, "pages": pages("v2"), "revision_id": "r2"}
            with self.assertRaises(psycopg.errors.CheckViolation):
                c.execute("INSERT INTO platforms (version,name,is_supported,homepage_url,reference) VALUES (1,'예시',false,%s,%s::jsonb)",
                          (URL, json.dumps(extra)))


if __name__ == "__main__":
    unittest.main(verbosity=2)
