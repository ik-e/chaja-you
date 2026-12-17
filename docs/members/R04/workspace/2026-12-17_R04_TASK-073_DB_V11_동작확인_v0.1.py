#!/usr/bin/env python3
"""DB V11 동작 확인 v0.1 (R04, TASK-073 A2 변환 설계가 기대는 동작만 시험).

임시 폴더에 PostgreSQL을 새로 띄워 R01의 V11 schema.sql을 그대로 적용하고 16건을 확인한 뒤 모두 지운다.
기존 DB·저장소 파일·외부 플랫폼에는 접근하지 않는다. 레슨 값은 전부 합성 데이터다.

필요: PostgreSQL 실행 파일(initdb·pg_ctl·psql), `git fetch origin`으로 받은 R01 V11 커밋
실행: python3 docs/members/R04/workspace/2026-12-17_R04_TASK-073_DB_V11_동작확인_v0.1.py
"""
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
PLAN = "docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/db-integration-20261212"
V11_COMMIT = "d1bd072c81a9f6b3f5e74b4439ad23afd7a6a660"
SCHEMA_BLOB = "644b6676b8fd8c0959771df5975d4643fd6c8c83"
REFDIR = ROOT / PLAN / "reference-v05-six-platform-review/v06.3-condition-review"
PLATFORMS = ["kmong", "taling", "soomgo", "prompie", "mule", "hiphopplaya", "hiphople"]
LESSON_ID = "00000000-0000-4000-8000-{:012d}"
HOME = "https://prompie.com/"
U1, U2 = "https://prompie.com/lesson/1001", "https://prompie.com/lesson/1002"


def sh(cmd, **kw):
    return subprocess.run(cmd, capture_output=True, text=True, **kw)


def lit(obj):
    return "'" + json.dumps(obj, ensure_ascii=False).replace("'", "''") + "'::jsonb"


def canon(obj):
    return hashlib.sha256(json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def main():
    for tool in ("initdb", "pg_ctl", "psql"):
        if not shutil.which(tool):
            sys.exit(f"[ERROR] {tool} 없음: PostgreSQL 실행 파일이 필요합니다")
    src = sh(["git", "-C", str(ROOT), "cat-file", "-p", SCHEMA_BLOB])
    if src.returncode != 0:
        sys.exit(f"[ERROR] V11 schema.sql을 읽을 수 없음(git fetch origin 필요): {src.stderr.strip()}")

    # 유닉스 소켓 경로는 길이 제한이 있어 짧은 임시 폴더를 쓴다
    tmp = Path(tempfile.mkdtemp(prefix="v11_", dir="/tmp"))
    data = tmp / "d"
    env = dict(os.environ, PGHOST=str(tmp), PGUSER="tester", PGDATABASE="postgres", PGCONNECT_TIMEOUT="10")
    results = []

    def sql(*stmts):
        cmd = ["psql", "-qAt", "-v", "ON_ERROR_STOP=1", "-c", "SET search_path=chaja_db_review_v11,pg_catalog"]
        for s in stmts:
            cmd += ["-c", s]
        r = sh(cmd, env=env)
        lines = r.stdout.strip().splitlines()
        return r.returncode == 0, (lines[-1] if lines else ""), r.stderr.strip().splitlines()[:1]

    def check(no, name, ok, detail=""):
        results.append(bool(ok))
        print(f"{'PASS' if ok else 'FAIL'}  DB-{no:02d} {name}" + ("" if ok else f"  -> {detail}"))

    try:
        r = sh(["initdb", "-D", str(data), "-U", "tester", "-A", "trust", "--no-sync", "--encoding=UTF8", "--locale=C"])
        if r.returncode != 0:
            sys.exit(f"[ERROR] initdb 실패: {r.stderr.strip()[:300]}")
        r = subprocess.run(["pg_ctl", "-D", str(data), "-o", f"-c listen_addresses='' -k {tmp}", "-l", str(tmp / "log"), "-w", "start"],
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        if r.returncode != 0:
            sys.exit("[ERROR] 임시 PostgreSQL 시작 실패")
        print(sql("SELECT version()")[1].split(" on ")[0])

        ddl = sh(["psql", "-q", "-v", "ON_ERROR_STOP=1"], env=env, input=src.stdout)
        cols = sql("SELECT count(DISTINCT table_name)||'/'||count(*) FROM information_schema.columns WHERE table_schema='chaja_db_review_v11'")[1]
        check(1, "schema.sql 적용, 테이블 4개·컬럼 32개", ddl.returncode == 0 and cols == "4/32", (ddl.stderr[:200], cols))

        cands = {p: json.loads((REFDIR / f"{p}.candidate.json").read_text(encoding="utf-8")) for p in PLATFORMS}
        vr = [sql(f"SELECT valid_platform_reference({lit({'version': 1, 'pages': c})})||'/'||valid_platform_reference({lit(c)})")[1]
              for c in cands.values()]
        check(2, "Reference 후보 7개는 {version, pages}로 통과하고 V10 배열 형태는 거부", vr == ["true/false"] * 7, vr)
        dg = [canon(json.loads(sql(f"SELECT (({lit({'version': 1, 'pages': c})})->'pages')::text")[1])) == canon(c) for c in cands.values()]
        check(3, "pages의 digest가 jsonb 저장 전후로 같음(7개)", all(dg), dg)

        pages1 = cands["prompie"]
        pages2 = json.loads(json.dumps(pages1))
        pages2[0]["items"] = []

        def plat(v, pages):
            return (f"INSERT INTO platforms(version,name,is_supported,homepage_url,reference) VALUES(1,'prompie',true,'{HOME}',"
                    f"{lit({'version': v, 'pages': pages})}) RETURNING id")
        id1, id2 = sql(plat(1, pages1))[1], sql(plat(2, pages2))[1]
        check(4, "같은 homepage_url + 같은 version은 거부", not sql(plat(2, pages1))[0])
        id3 = sql(plat(3, pages1))[1]
        same = sql(f"SELECT (SELECT reference->'pages' FROM platforms WHERE id={id1})=(SELECT reference->'pages' FROM platforms WHERE id={id3})")[1]
        check(5, "복구용 새 버전(v3 = v1 pages 복사)은 저장되고 pages가 v1과 같음", id3 and same == "t" and len({id1, id2, id3}) == 3, (id3, same))
        check(6, "저장된 세대의 reference 수정·행 삭제 거부",
              not sql(f"UPDATE platforms SET reference=NULL WHERE id={id1}")[0] and not sql(f"DELETE FROM platforms WHERE id={id1}")[0])

        sql("INSERT INTO accounts(version,google_sub) VALUES(1,'synthetic-sub')")
        seq = [0]
        base = {"profile": {"activity_name": "합성 강사"}, "lesson": {"title": "합성 보컬 레슨"}}

        def ap(pid, url, rid=1, title="이전 제목"):
            return {"platform_id": int(pid), "url": url, "record_id": rid, "content": {"lesson": {"title": title}}}

        def les(applied, materials=(), latest=base):
            seq[0] += 1
            lid = LESSON_ID.format(seq[0])
            a = "NULL" if applied is None else lit(applied)
            return lid, sql(f"INSERT INTO lessons(id,version,account_id,latest,applied,materials) VALUES('{lid}',1,1,{lit(latest)},{a},{lit(list(materials))})")[0]

        def mat(target, url="https://example.com/a"):
            return [{"url": url, "targets": [target]}]

        check(7, "등록물 2건의 반영본 배열과 외부 URL(http, # 포함) 자료 저장",
              les([ap(id1, U1), ap(id1, U2, 2)], mat("/latest/lesson", "https://example.com/v#t=10") + mat("/latest/profile", "http://example.com/a?x=1"))[1])
        check(8, "V10 반영본 객체와 빈 배열은 거부", not les({"content": {}, "applied_refs": []})[1] and not les([])[1])
        check(9, "같은 platform_id + 같은 url 중복은 거부", not les([ap(id1, U1), ap(id1, U1, 2)])[1])
        check(10, "[DB가 막지 않음] 같은 등록물 URL이 다른 세대 id로 두 번 저장됨", les([ap(id1, U1), ap(id3, U1, 2)])[1])
        check(11, "[DB가 막지 않음] 없는 platform_id(999)를 가리키는 반영본이 저장됨", les([ap(999, U1)])[1])
        check(12, "V10 자료 경로(/applied/content/…)와 없는 index 경로는 거부",
              not les([ap(id1, U1)], mat("/applied/content/lesson"))[1] and not les([ap(id1, U1)], mat("/applied/1/content/lesson"))[1])
        lid, _ = les([ap(id1, U1), ap(id1, U2, 2)], mat("/applied/0/content/lesson"))
        ok, url, _ = sql(f"UPDATE lessons SET applied=applied-0 WHERE id='{lid}'", f"SELECT applied#>>'{{0,url}}' FROM lessons WHERE id='{lid}'")
        check(13, "[DB가 막지 않음] 앞 원소를 지우면 자료 경로가 오류 없이 다른 등록물을 가리킴", ok and url == U2, (ok, url))
        check(14, "[DB가 막지 않음] 답변 없는 FAQ 행도 SQL은 받아들임(JSON Schema 검증이 따로 필요)",
              les(None, latest={"lesson": {"faq": [{"question": "악기가 없어도 되나요?"}]}})[1])
        check(15, "금액 없이 note만 있는 가격 저장", les(None, latest={"lesson": {"packages": [{"pricing": {"note": "별도 문의"}}]}})[1])
        before = sql(f"SELECT updated_at FROM lessons WHERE id='{lid}'")[1]
        after = sql(f"UPDATE lessons SET latest={lit({'lesson': {'title': '바뀐 제목'}})} WHERE id='{lid}'", f"SELECT updated_at FROM lessons WHERE id='{lid}'")[1]
        check(16, "[DB가 막지 않음] latest를 바꿔도 updated_at은 저절로 바뀌지 않음", before and before == after, (before, after))
    finally:
        subprocess.run(["pg_ctl", "-D", str(data), "-m", "immediate", "stop"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        shutil.rmtree(tmp, ignore_errors=True)
    print(f"\n합계: {sum(results)}/{len(results)}  ([DB가 막지 않음] 5건은 쓰기 모듈이 따로 검사해야 하는 동작임을 확인한 것)")
    return 0 if len(results) == 16 and all(results) else 1


if __name__ == "__main__":
    sys.exit(main())
