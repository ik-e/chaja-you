"""Disposable PostgreSQL: apply V12 baseline, load the 6 candidates through the real CHECK/triggers. No external access."""
import json, os, shutil, subprocess, sys, tempfile, time
from urllib.parse import urlsplit
import psycopg
from psycopg.types.json import Jsonb

WT = sys.argv[1]
BIN = r"C:\Program Files\PostgreSQL\14\bin"
DDL = os.path.join(WT, "product/lesson-registration-next/database/schema/001-baseline.sql")
CAND = os.path.join(WT, "docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/"
                    "db-integration-20261212/reference-v05-six-platform-review/v06.3-condition-review")
PORT = 55433
tmp = tempfile.mkdtemp(prefix="task072_pg_")
data = os.path.join(tmp, "data")
env = {**os.environ, "PGCLIENTENCODING": "UTF8"}
D = subprocess.DEVNULL


def run(*a, **k):
    return subprocess.run([os.path.join(BIN, a[0]), *a[1:]], env=env, **k)


try:
    run("initdb.exe", "-D", data, "-U", "postgres", "-A", "trust", "-E", "UTF8", stdout=D, stderr=D, check=True)
    run("pg_ctl.exe", "-D", data, "-o", f"-p {PORT}", "-l", os.path.join(tmp, "log.txt"), "-w", "start", stdout=D, stderr=D, check=True)
    with psycopg.connect(f"host=127.0.0.1 port={PORT} user=postgres dbname=postgres", autocommit=True) as c:
        ddl = open(DDL, encoding="utf-8").read()
        try:
            c.execute(ddl)
            print("DDL 적용: OK (PostgreSQL 14)")
        except Exception as e:
            print("DDL 적용 실패:", type(e).__name__, str(e).splitlines()[0]); raise SystemExit(2)
        sch = c.execute("select string_agg(distinct table_schema, ',') from information_schema.tables where table_name='platforms'").fetchone()[0]
        print("platforms schema:", sch)
        c.execute(f"set search_path to {sch.split(',')[0]}, public")
        for name in ["kmong", "soomgo", "prompie", "mule", "hiphopplaya", "hiphople"]:
            pages = json.load(open(os.path.join(CAND, f"{name}.candidate.json"), encoding="utf-8"))
            u = urlsplit(pages[0]["page_url"]); home = f"{u.scheme}://{u.netloc}"
            try:
                row = c.execute("INSERT INTO platforms (version,name,is_supported,homepage_url,reference) VALUES (1,%s,false,%s,%s) RETURNING id,is_supported",
                                (name, home, Jsonb({"version": 1, "pages": pages}))).fetchone()
                print(f"  적재 OK  {name:12} id={row[0]} is_supported={row[1]} home={home}")
            except Exception as e:
                print(f"  적재 거절 {name:12} {type(e).__name__}: {str(e).splitlines()[0]}")
        n = c.execute("select count(*) from platforms where reference is not null").fetchone()[0]
        print("reference 행 수:", n)
        # negative / immutability checks
        def expect_fail(label, sql, args=()):
            try:
                c.execute(sql, args); print(f"  [예상과 다름] {label}: 성공함")
            except Exception as e:
                print(f"  거절 확인 OK  {label}: {str(e).splitlines()[0]}")
        expect_fail("reference UPDATE 불변", "UPDATE platforms SET reference = %s WHERE name='mule'", (Jsonb({"version": 1, "pages": [{"page_url": "https://x.example/", "items": []}]}),))
        expect_fail("DELETE 금지", "DELETE FROM platforms WHERE name='mule'")
        expect_fail("동일 (homepage_url, version) 중복", "INSERT INTO platforms (version,name,is_supported,homepage_url,reference) SELECT 1,name,false,homepage_url,reference FROM platforms WHERE name='mule'")
        expect_fail("page_url 중복 reference", "INSERT INTO platforms (version,name,is_supported,homepage_url,reference) VALUES (1,'dup',false,'https://dup.example',%s)",
                    (Jsonb({"version": 1, "pages": [{"page_url": "https://dup.example/a", "items": []}, {"page_url": "https://dup.example/a", "items": []}]}),))
        expect_fail("알 수 없는 루트 키", "INSERT INTO platforms (version,name,is_supported,homepage_url,reference) VALUES (1,'k',false,'https://k.example',%s)",
                    (Jsonb({"version": 1, "pages": [{"page_url": "https://k.example/a", "items": []}], "extra": 1}),))
        c.execute("UPDATE platforms SET is_supported=true WHERE name='mule'")
        print("  is_supported UPDATE 허용 확인 OK:", c.execute("select is_supported from platforms where name='mule'").fetchone()[0])
finally:
    run("pg_ctl.exe", "-D", data, "-m", "fast", "-w", "stop", stdout=D, stderr=D)
    shutil.rmtree(tmp, ignore_errors=True)
    print("일회용 클러스터 정리 완료:", not os.path.exists(tmp))
