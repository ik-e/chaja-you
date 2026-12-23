"""DDL 제약, UnitOfWork, 초기 Reference 적재."""
import json, threading, time, uuid
from concurrent.futures import ThreadPoolExecutor
import psycopg, pytest
from common import *
from app.adapters.platform_seed import load_seeds, seed_all, load_read_roles
from app.adapters.browser.reference_profile import read_profiles
from app.ports.repositories import RepositoryRejected, RepositoryUnavailable
from app.ports.types import NewOperation, OperationType as T


@pytest.fixture(scope="module")
def db(): return fresh_db("r5")


def fac(db, **k): return PostgresUnitOfWorkFactory(PostgresSettings(dsn(db), **k))
def acc(db): return sql(db, "INSERT INTO accounts(version,google_sub) VALUES(1,%s) RETURNING id", ("g" + uuid.uuid4().hex,))[0][0]
def bad(db, q, p=()):
    with pytest.raises(psycopg.Error) as x: sql(db, q, p)
    return x.value.sqlstate
def op(a, t, action=None, refs=(), data=None): return NewOperation(a, 3, t, action, tuple(refs), data or {})


def test_ddl_identical(): assert (TARGET / "database/schema/001-baseline.sql").read_bytes() == (TARGET.parent / "criteria/db-v12-schema-corrected.sql").read_bytes()


def test_append_only_and_unique(db):
    a, b = acc(db), acc(db); f = fac(db)
    with f() as u:
        r = u.operations.append(op(a, T.REQUEST, "W03")); assert u.operations.append(op(a, T.RESPONSE, None, (r,)))
        assert u.operations.append(op(a, T.RESPONSE, None, (r,))) is None
        t = u.operations.append(op(a, T.TASK, "EXTERNAL_GOAL", (r,))); d = {"outcome": "SUCCESS"}
        assert u.operations.append(op(a, T.END, None, (t,), d)) and u.operations.append(op(a, T.END, None, (t,), d)) is None
        assert u.commit() is CommitOutcome.COMMITTED
    assert bad(db, "UPDATE operations SET data='{}' WHERE id=%s", (r,)) and bad(db, "DELETE FROM operations WHERE id=%s", (r,))
    assert bad(db, "INSERT INTO operations(account_id,version,type,record_refs,data) VALUES(%s,3,'RESPONSE',ARRAY[%s]::bigint[],'{}')", (b, t))
    with f() as u:
        with pytest.raises(RepositoryRejected): u.operations.append(op(b, T.END, None, (t,), {"outcome": "SUCCESS"}))


def test_claim_single_winner_under_race(db):
    a = acc(db); f = fac(db)
    with f() as u: r = u.operations.append(op(a, T.REQUEST, "W03")); u.commit()
    gate = threading.Barrier(8)
    def go(_):
        with f() as u:
            gate.wait(); x = u.operations.append(op(a, T.TASK, "CREATE_EXTERNAL", (r,), {"execution_claim": True, "goal_index": 0, "scope_key": "s", "platforms_version": 1}))
            return x if u.commit() is CommitOutcome.COMMITTED else None
    with ThreadPoolExecutor(8) as ex: got = [x for x in ex.map(go, range(8)) if x]
    assert len(got) == 1


def test_identity_and_reference_guards(db):
    a, b = acc(db), acc(db); l = uuid.uuid4()
    sql(db, "INSERT INTO lessons(id,version,account_id,draft) VALUES(%s,1,%s,'{}')", (l, a))
    assert bad(db, "UPDATE accounts SET google_sub='x' WHERE id=%s", (a,)) and bad(db, "UPDATE lessons SET account_id=%s WHERE id=%s", (b, l)) and bad(db, "DELETE FROM accounts WHERE id=%s", (a,))
    p = sql(db, "INSERT INTO platforms(version,name,homepage_url,reference) VALUES(1,'n','https://g.example','{\"version\":1,\"pages\":[{\"page_url\":\"https://g.example/\",\"items\":[]}]}') RETURNING id")[0][0]
    assert bad(db, "UPDATE platforms SET reference=NULL WHERE id=%s", (p,)) and bad(db, "UPDATE platforms SET homepage_url='https://h.example' WHERE id=%s", (p,)) and bad(db, "DELETE FROM platforms WHERE id=%s", (p,))


def test_observe_unprotected_paths(db):
    """DDL이 막지 않는 것(고정본의 한계인지 분류용)."""
    a = acc(db); sql(db, "UPDATE accounts SET retired_at=clock_timestamp(),updated_at=clock_timestamp() WHERE id=%s", (a,))
    print("폐기 취소 허용:", sql(db, "UPDATE accounts SET retired_at=NULL WHERE id=%s", (a,)))
    n = sql(db, "INSERT INTO platforms(version,name,homepage_url) VALUES(1,'n','https://null.example') RETURNING id")[0][0]
    print("참조 없는 anchor 행 삭제 허용:", sql(db, "DELETE FROM platforms WHERE id=%s", (n,)))
    d2 = fresh_db("r5t"); acc(d2); print("operations TRUNCATE 허용:", sql(d2, "TRUNCATE operations"))


def test_uow_rollback_commit_and_unknown(db):
    f = fac(db)
    with f() as u: u.accounts.create("rollback-me")
    assert sql(db, "SELECT count(*) FROM accounts WHERE google_sub='rollback-me'")[0][0] == 0
    with f() as u:
        u.accounts.create("killed"); pid = u._conn.info.backend_pid; sql(db, "SELECT pg_terminate_backend(%s)", (pid,)); time.sleep(.2)
        assert u.commit() is CommitOutcome.UNKNOWN
    assert sql(db, "SELECT count(*) FROM accounts WHERE google_sub='killed'")[0][0] == 0
    # 서버가 COMMIT 단계에서 거부(지연 제약): 되돌림이 증명되어 NOT_COMMITTED
    d2 = fresh_db("r5c"); sql(d2, "CREATE TABLE t(a int UNIQUE DEFERRABLE INITIALLY DEFERRED)"); 
    with fac(d2)() as u:
        u._conn.execute("INSERT INTO t VALUES(1),(1)"); assert u.commit() is CommitOutcome.NOT_COMMITTED
    # 오류 뒤 커밋: 서버는 ROLLBACK으로 답한다. COMMITTED라고 하면 안 된다
    with f() as u:
        u.accounts.create("aborted")
        with pytest.raises(RepositoryRejected): u.operations.append(op(None, T.END, None, (999999999,), {"outcome": "SUCCESS"}))
        out = u.commit()
    print("오류 난 트랜잭션의 commit():", out, "저장:", sql(db, "SELECT count(*) FROM accounts WHERE google_sub='aborted'")[0][0])
    assert out is not CommitOutcome.COMMITTED


def test_lock_serializes_and_is_bounded(db):
    f = fac(db, lock_timeout_ms=400)
    with f() as u:
        u.lock_scope("k"); t0 = time.time()
        with f() as v:
            with pytest.raises(RepositoryUnavailable): v.lock_scope("k")
        assert .3 < time.time() - t0 < 2
        with f() as w: w.lock_scope("other"); w.lock_account(1)
    with f() as v: v.lock_scope("k")


def test_idle_and_statement_timeouts_mapped(db):
    f = fac(db, idle_in_transaction_ms=300, statement_timeout_ms=300)
    with f() as u:
        u.accounts.get(1); time.sleep(.8)
        with pytest.raises(RepositoryUnavailable): u.accounts.get(1)
    with f() as u:
        from app.adapters.postgres.errors import mapped_errors
        with pytest.raises(RepositoryUnavailable), mapped_errors(): u._conn.execute("SELECT pg_sleep(2)")
    with pytest.raises(RepositoryUnavailable) as x:
        with PostgresUnitOfWorkFactory(PostgresSettings("host=127.0.0.1 port=1 user=u password=hunter2 dbname=d"))(): pass
    assert "hunter2" not in str(x.value) and x.value.__suppress_context__


def test_connection_not_leaked(db):
    f = fac(db); n = lambda: sql(db, "SELECT count(*) FROM pg_stat_activity WHERE datname=%s", (db,))[0][0]; b = n()
    for _ in range(20):
        try:
            with f() as u: u.accounts.get(1); raise ValueError
        except ValueError: pass
    time.sleep(.3); assert n() <= b


def test_seed_idempotent_concurrent_schema_unsupported():
    d = fresh_db("r5s"); f = fac(d)
    with ThreadPoolExecutor(4) as ex: rs = list(ex.map(lambda _: seed_all(f), range(4)))
    print(rs[0]); rows = sql(d, "SELECT homepage_url,count(*),bool_or(is_supported) FROM platforms GROUP BY 1"); assert len(rows) == 6 and all(c == 1 and not s for _, c, s in rows)
    assert set(seed_all(f).values()) == {"unchanged"}
    from jsonschema import Draft202012Validator
    s = json.loads(next((TARGET.parent / "criteria").rglob("json-values.schema.json")).read_text()); v = Draft202012Validator({**s, "$ref": "#/$defs/PlatformReference"})
    assert not [(x.key, e.message[:80]) for x in load_seeds() for e in v.iter_errors(x.reference)]
    with f() as u: profs = read_profiles(u.platforms.list_all(), load_read_roles())
    print("읽기 프로필:", len(profs))
