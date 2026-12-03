"""임시저장 응답이 끊긴 뒤의 서버 판정과 클라이언트 재조회 판정을 확인하는 독립 SQLite 모형.
R02 14:48 제안(자동저장·수동 임시저장 동일 경로, 영수증 없음, 초안 세대로 판정)을 기준으로 한다."""
import json
import sqlite3
from contextlib import closing


def canon(content):
    return json.dumps(content, sort_keys=True, ensure_ascii=False, separators=(",", ":"))


def open_db():
    db = sqlite3.connect(":memory:", isolation_level=None)
    db.execute("CREATE TABLE draft(id INTEGER PRIMARY KEY CHECK(id=1), generation INTEGER, content TEXT, save_token TEXT)")
    db.execute("CREATE TABLE writes(n INTEGER)")
    db.execute("INSERT INTO draft VALUES(1,7,?,?)", (canon({"total": 240000}), "t-init"))
    db.execute("INSERT INTO writes VALUES(0)")
    return db


def put_draft(db, generation, content, token):
    """서버 규칙. 반환: (상태코드, 본문)."""
    db.execute("BEGIN IMMEDIATE")
    cur_gen, cur_content, cur_token = db.execute("SELECT generation, content, save_token FROM draft").fetchone()
    if cur_gen == generation:
        db.execute("UPDATE draft SET generation=?, content=?, save_token=?", (generation + 1, canon(content), token))
        db.execute("UPDATE writes SET n=n+1")
        db.execute("COMMIT")
        return 200, dict(generation=generation + 1, content=content, save_token=token)
    if cur_gen == generation + 1 and cur_content == canon(content):
        db.execute("COMMIT")  # 직전 세대에서 같은 내용: 추가 쓰기 없이 현재 초안 반환
        return 200, dict(generation=cur_gen, content=json.loads(cur_content), save_token=cur_token)
    db.execute("COMMIT")
    return 409, dict(code="STALE_REVISION", has_open_draft=True,
                     conflicts=[dict(field="draft_generation", expected=generation, current=cur_gen)])


def get_draft(db, fail=False):
    if fail:
        raise ConnectionError("lookup failed")
    g, c, t = db.execute("SELECT generation, content, save_token FROM draft").fetchone()
    return dict(generation=g, content=json.loads(c), save_token=t)


def after_lost_response(db, sent, my_tokens, local_latest, lookup_fails=False):
    """클라이언트 재조회 판정. 반환: (판정, 로컬 입력 보존 여부)."""
    try:
        server = get_draft(db, fail=lookup_fails)
    except ConnectionError:
        return "unconfirmed_keep_local_retry_later", True  # 저장 완료를 표시하지 않는다.
    if server["content"] == sent:
        return "saved", True
    if server["save_token"] in my_tokens:  # 내 이전 저장이 먼저 반영됐고 그 뒤 입력이 더 있다.
        return f"rebase_on_{server['generation']}", True
    return "conflict_choose", True  # 다른 화면의 저장. 로컬 입력은 그대로 두고 사용자가 고른다.


def writes(db):
    return db.execute("SELECT n FROM writes").fetchone()[0]


def main():
    A = {"total": 200000}
    B = {"total": 220000}
    C = {"total": 230000}

    # 1) 저장은 끝났고 응답만 유실 → 같은 요청 재전송: 추가 쓰기 없이 현재 초안.
    with closing(open_db()) as db:
        assert put_draft(db, 7, A, "t-a")[0] == 200            # 응답을 못 받음
        assert writes(db) == 1
        status, body = put_draft(db, 7, A, "t-a")              # 같은 내용 재전송
        assert (status, body["generation"]) == (200, 8) and writes(db) == 1
        assert after_lost_response(db, A, {"t-a"}, A) == ("saved", True)
    print("1 PASS: lost response, same content resend -> 200, generation 8, writes=1; re-read says saved")

    # 2) 응답 유실 뒤 사용자가 더 입력(B) → 낡은 세대 7로 저장 시 409. 재조회하면 내 이전 저장(token)임을 알아 8 기준으로 이어 쓴다.
    with closing(open_db()) as db:
        put_draft(db, 7, A, "t-a")
        status, body = put_draft(db, 7, B, "t-b")
        assert status == 409 and body["conflicts"] == [dict(field="draft_generation", expected=7, current=8)]
        assert after_lost_response(db, B, {"t-a", "t-b"}, B) == ("rebase_on_8", True)
        assert put_draft(db, 8, B, "t-b")[0] == 200 and get_draft(db)["content"] == B and writes(db) == 2
    print("2 PASS: newer local input after lost response -> 409 once, own token recognised, rebase on 8 -> 200")

    # 3) 다른 화면이 C를 먼저 저장 → 내 재전송은 409, 재조회 결과는 충돌. 서버 값 유지, 로컬 입력 보존.
    with closing(open_db()) as db:
        put_draft(db, 7, C, "t-other")
        status, _ = put_draft(db, 7, A, "t-a")
        assert status == 409 and get_draft(db)["content"] == C and writes(db) == 1
        assert after_lost_response(db, A, {"t-a"}, A) == ("conflict_choose", True)
    print("3 PASS: other screen saved first -> 409, server keeps 230000, local input kept, user chooses")

    # 4) 재조회 자체가 실패 → 저장 완료를 표시하지 않고 로컬 입력을 보존, 서버 변경 없음.
    with closing(open_db()) as db:
        put_draft(db, 7, A, "t-a")
        before = writes(db)
        assert after_lost_response(db, A, {"t-a"}, A, lookup_fails=True) == ("unconfirmed_keep_local_retry_later", True)
        assert writes(db) == before
    print("4 PASS: lookup failed -> not shown as saved, local kept, no extra write")

    # 5) 다른 화면이 우연히 같은 내용을 저장해도 해로운 쓰기는 없다(내용이 같으면 같은 결과).
    with closing(open_db()) as db:
        put_draft(db, 7, A, "t-other")
        status, body = put_draft(db, 7, A, "t-a")
        assert status == 200 and body["generation"] == 8 and writes(db) == 1
    print("5 PASS: identical content from another screen -> 200 with no extra write")


if __name__ == "__main__":
    main()
