"""R03 효과 펜스 독립 모형: 외부 쓰기 전에 unknown을 먼저 기록하면 어느 시점에 죽어도 재실행 0회인지 확인한다.
제품 코드와 분리된 임시 SQLite 모형이며 실제 플랫폼을 호출하지 않는다."""
import sqlite3
import tempfile
from contextlib import closing
from pathlib import Path


class Crash(Exception):
    pass


class Platform:
    """외부 플랫폼 대역. 쓰기 호출 횟수만 센다."""
    def __init__(self):
        self.writes = 0


def open_db(path):
    db = sqlite3.connect(path, isolation_level=None)
    db.execute("""CREATE TABLE IF NOT EXISTS effects(
        effect_key TEXT PRIMARY KEY, effect TEXT NOT NULL, unknown_reason TEXT, fenced INTEGER NOT NULL)""")
    return db


def dispatch(db, platform, key, crash_at=None, response_lost=False, permission="granted"):
    """반환: (결과, 이번 호출에서 외부 쓰기 여부)"""
    if permission != "granted":
        return "not_attempted", False  # 작업 권한 미확인이면 효과 기록 없이 시작하지 않는다.
    db.execute("BEGIN IMMEDIATE")
    row = db.execute("SELECT effect FROM effects WHERE effect_key=?", (key,)).fetchone()
    if row:
        db.execute("COMMIT")
        return row[0], False  # 같은 키 재전송·재시작: 현재 상태만 반환한다.
    # 외부 쓰기 전에 unknown과 펜스를 먼저 커밋한다.
    db.execute("INSERT INTO effects VALUES(?,?,?,1)", (key, "unknown", "response_lost"))
    db.execute("COMMIT")
    if crash_at == "after_intent":
        raise Crash
    platform.writes += 1
    if crash_at == "after_write":
        raise Crash
    if response_lost:
        return "unknown", True
    db.execute("UPDATE effects SET effect='confirmed', unknown_reason=NULL, fenced=0 WHERE effect_key=?", (key,))
    return "confirmed", True


def resolve(db, key, verdict):
    """읽기 조회 결과로만 unknown을 판정한다. 펜스가 풀리는 유일한 경로."""
    assert verdict in ("confirmed", "none_confirmed")
    db.execute("UPDATE effects SET effect=?, unknown_reason=NULL, fenced=0 WHERE effect_key=? AND effect='unknown'",
               (verdict, key))


def main():
    with tempfile.TemporaryDirectory() as directory:
        path = Path(directory) / "fence.sqlite"
        for crash_at in ("after_intent", "after_write"):
            p = Platform()
            key = f"E-{crash_at}"
            with closing(open_db(path)) as db:
                try:
                    dispatch(db, p, key, crash_at=crash_at)
                except Crash:
                    pass
                else:
                    raise AssertionError("crash injection missed")
            with closing(open_db(path)) as db:  # 프로세스 재시작
                for _ in range(3):  # 재개·재시도·같은 키 재전송
                    assert dispatch(db, p, key) == ("unknown", False)
            assert p.writes == (0 if crash_at == "after_intent" else 1), (crash_at, p.writes)
        p = Platform()
        with closing(open_db(path)) as db:
            assert dispatch(db, p, "E-lost", response_lost=True) == ("unknown", True)
            assert dispatch(db, p, "E-lost") == ("unknown", False) and p.writes == 1
            resolve(db, "E-lost", "confirmed")  # 늦은 증거
            assert dispatch(db, p, "E-lost") == ("confirmed", False) and p.writes == 1
            assert dispatch(db, p, "E-none", response_lost=True) == ("unknown", True)
            resolve(db, "E-none", "none_confirmed")  # 미발생 입증
            assert dispatch(db, p, "E-none") == ("none_confirmed", False) and p.writes == 2  # 같은 키는 재실행하지 않는다
            assert dispatch(db, p, "E-none-v2") == ("confirmed", True) and p.writes == 3  # 새 승인의 새 키만 실행한다
            before = p.writes
            assert dispatch(db, p, "E-denied", permission="unverified") == ("not_attempted", False)
            assert p.writes == before
            assert db.execute("SELECT COUNT(*) FROM effects WHERE effect_key='E-denied'").fetchone()[0] == 0
    print("PASS: unknown-first fence (crash before/after write), same-key replay 0 writes, late evidence, none_confirmed needs new key, permission gate")


if __name__ == "__main__":
    main()
