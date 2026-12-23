"""W01·W03·W04·S04: 원자성, 펜싱, 응답 유실, 결과 불명, 복구."""
import threading, json
from datetime import timedelta
from concurrent.futures import ThreadPoolExecutor
import pytest
from common import *
from app.services.change_work import ChangeWorkService
from app.services.work_recovery import sweep_unresolved_work


def ops(e, where="true"):
    return sql(e.db, f"SELECT id,type,action,record_refs,data FROM operations WHERE {where} ORDER BY id")


def test_create_update_delete_happy_and_w04_schema():
    e = Env(); u = e.account()
    lid, url = u.register("피아노")
    assert u.req("PUT", f"/lessons/{lid}/latest", {"content": {"lesson": {"title": "바이올린"}}, "materials": []}).status_code == 200
    p = u.prepare("UPDATE", [lid]); w = u.execute(p["preparation_id"], [lid]).json()["data"]["work_id"]
    r = u.work(w).json()["data"]["results"][0]
    assert (r["external_effect"], r["applied_update"]) == ("confirmed", "confirmed")
    assert e.platform.listings[url].content["title"] == "바이올린"
    p = u.prepare("DELETE", [lid]); w = u.execute(p["preparation_id"], [lid]).json()["data"]["work_id"]
    r = u.work(w).json()["data"]["results"][0]
    assert r["external_effect"] == "confirmed" and not e.platform.listings
    assert "applied" not in u.c.get(f"/lessons/{lid}").json()["data"] or u.c.get(f"/lessons/{lid}").json()["data"]["applied"] is None
    from app.schemas.contract import CONTRACT
    CONTRACT.validate_response("W04", 200, u.work(w).json())


def test_same_selection_idempotent_even_after_expiry_partial_409():
    e = Env(); u = e.account(); a, b = u.lesson("가"), u.lesson("나")
    p = u.prepare("CREATE", [a, b])["preparation_id"]
    w1 = u.execute(p, [a, b]).json()["data"]["work_id"]
    assert u.execute(p, [b, a]).json()["data"]["work_id"] == w1
    assert u.execute(p, [a]).status_code == 409
    e.clock_offset = timedelta(hours=2)
    assert u.execute(p, [a, b]).json()["data"]["work_id"] == w1
    assert len(e.world.effects) == 2


def test_concurrent_execute_same_preparation_single_effect():
    e = Env(); u = e.account(); l = u.lesson(); p = u.prepare("CREATE", [l])["preparation_id"]
    with ThreadPoolExecutor(8) as ex:
        rs = list(ex.map(lambda _: u.execute(p, [l]), range(8)))
    assert {r.status_code for r in rs} == {202} and len({r.json()["data"]["work_id"] for r in rs}) == 1
    assert len(e.world.effects) == 1


def test_concurrent_two_preparations_same_lesson_single_effect():
    e = Env(); u = e.account(); l = u.lesson()
    ps = [u.prepare("CREATE", [l])["preparation_id"] for _ in range(4)]
    with ThreadPoolExecutor(4) as ex:
        rs = list(ex.map(lambda p: u.execute(p, [l]).status_code, ps))
    assert len(e.world.effects) == 1, rs
    assert rs.count(202) == 1 and set(rs) <= {202, 409}


def test_duplicate_dispatch_same_work_single_effect():
    e = Env(); u = e.account(); l = u.lesson(); p = u.prepare("CREATE", [l])["preparation_id"]
    svc = ChangeWorkService(e.services, True)
    import uuid as U
    wid, _ = svc.accept_execution(u.id, "r1", p, [(U.UUID(l), e.pid)])
    # 서로 다른 프로세스를 흉내 내려고 LiveWork를 나눈 서비스 두 개로 동시에 실행
    from dataclasses import replace
    from app.services.work_runtime import LiveWork
    others = [ChangeWorkService(replace(e.services, live_work=LiveWork()), True) for _ in range(4)]
    with ThreadPoolExecutor(4) as ex:
        list(ex.map(lambda s: s.run(u.id, wid), others))
    assert len(e.world.effects) == 1
    assert u.work(wid).json()["data"]["results"][0]["external_effect"] == "confirmed"


def test_response_lost_is_unknown_never_rewritten_and_blocks_retry():
    e = Env(); u = e.account(); l = u.lesson(); p = u.prepare("CREATE", [l])["preparation_id"]
    e.platform.fault = "lose_response"
    w = u.execute(p, [l]).json()["data"]["work_id"]
    r = u.work(w).json()["data"]["results"][0]
    assert r["external_effect"] == "unknown" and r["applied_update"] == "not_required" and r["error"]
    assert u.execute(p, [l]).json()["data"]["work_id"] == w
    # 새로 준비해 다시 실행해도 외부 효과는 하나
    p2 = u.prepare("CREATE", [l])["preparation_id"]; w2 = u.execute(p2, [l])
    print("재시도:", w2.status_code, u.work(w2.json()["data"]["work_id"]).json()["data"]["results"] if w2.status_code == 202 else w2.text)
    assert len(e.world.effects) == 1
    assert any(i.event_class.value == "external_effect_unknown" for i in e.incidents)


@pytest.mark.parametrize("mode", ["lost", "dropped", "refused"])
@pytest.mark.parametrize("n", range(1, 8))
def test_commit_fault_at_every_step(mode, n):
    """접수부터 종료까지 n번째 커밋마다 유실·미반영·거부를 넣는다. 효과는 최대 1회, 결과는 사실과 모순되지 않아야 한다."""
    e = Env(); u = e.account(); l = u.lesson(); p = u.prepare("CREATE", [l])["preparation_id"]
    e.factory.arm(**{mode: {n}})
    r = u.execute(p, [l]); e.factory.arm()
    assert r.status_code in (202, 503), r.text
    assert len(e.world.effects) <= 1
    if r.status_code == 503:
        r = u.execute(p, [l]); assert r.status_code == 202
    w = r.json()["data"]["work_id"]; s = u.work(w)
    if s.status_code != 200:
        e.clock_offset = timedelta(minutes=5); sweep_unresolved_work(e.services); s = u.work(w)
    d = s.json()["data"]; got = d["results"][0]
    print(mode, n, r.status_code, got["external_effect"], got["applied_update"], len(e.world.effects))
    assert len(e.world.effects) <= 1
    if got["external_effect"] == "confirmed": assert len(e.world.effects) == 1
    if got["external_effect"] in ("not_reached", "failed"): assert len(e.world.effects) == 0


def test_db_down_after_effect_no_rewrite_then_recovery_unknown():
    e = Env(); u = e.account(); l = u.lesson(); p = u.prepare("CREATE", [l])["preparation_id"]
    real = e.commands.execute
    def execute(cmd, ref):
        out = real(cmd, ref); e.factory.arm(refused=set(range(1, 40))); return out
    e.commands.execute = execute
    w = u.execute(p, [l]).json()["data"]["work_id"]; e.factory.arm()
    assert len(e.world.effects) == 1 and u.work(w).status_code == 503
    assert sweep_unresolved_work(e.services) == []           # 기한 전에는 손대지 않음
    e.clock_offset = timedelta(minutes=3); assert sweep_unresolved_work(e.services) == []   # 유예 시간
    e.clock_offset = timedelta(minutes=5); assert sweep_unresolved_work(e.services) == [w]
    r = u.work(w).json()["data"]["results"][0]
    assert r["external_effect"] == "unknown" and len(e.world.effects) == 1
    # 늦게 돌아온 작업자는 닫힌 권한으로 다시 쓸 수 없다
    from app.ports.external import WriteCommand
    from app.ports.types import CreateTarget, Purpose
    import uuid as U
    claim = ops(e, "action='CREATE_EXTERNAL'")[0][0]
    e.world.used_claims.clear()
    late = real(WriteCommand(claim, w, u.id, CreateTarget(e.pid, U.UUID(l)), Purpose.CREATE, 1), {})
    assert late.reason_code == "claim_unverified" and len(e.world.effects) == 1


def test_w04_get_has_no_side_effect_and_isolated():
    e = Env(); u, v = e.account(), e.account(); lid, _ = u.register()
    w = ops(e, "action='W03'")[0][0]; before = len(ops(e))
    for _ in range(3): assert u.work(w).status_code == 200
    assert v.work(w).status_code == 404 and v.work(w).json() == v.work(99999999).json()
    assert len(ops(e)) == before


def test_other_account_cannot_use_preparation_or_lesson():
    e = Env(); u, v = e.account(), e.account(); l = u.lesson(); p = u.prepare("CREATE", [l])["preparation_id"]
    assert v.execute(p, [l]).status_code == 404
    d = v.prepare("CREATE", [l]); assert "preparation_id" not in d and d["targets"][0]["errors"][0]["code"] == "LESSON_NOT_FOUND"
    assert v.c.get(f"/lessons/{l}").status_code == 404
    assert v.req("PUT", f"/lessons/{l}/draft", {"content": {}, "materials": []}).status_code == 404
    assert v.req("DELETE", f"/lessons/{l}").status_code == 404
    assert v.req("POST", "/external-targets/observe", {"targets": [{"platform_id": e.pid, "lesson_id": l}]}).status_code == 422


def test_stale_basis_and_no_consent():
    e = Env(); u = e.account(); l = u.lesson(); p = u.prepare("CREATE", [l])["preparation_id"]
    u.req("PUT", f"/lessons/{l}/latest", {"content": {"lesson": {"title": "변경"}}, "materials": []})
    assert u.execute(p, [l]).status_code == 409
    n = e.account(consent=False); l2 = n.lesson(); p2 = n.prepare("CREATE", [l2])["preparation_id"]
    r = n.work(n.execute(p2, [l2]).json()["data"]["work_id"]).json()["data"]["results"][0]
    assert r["external_effect"] == "not_reached" and r["error"]["code"] == "CONSENT_REQUIRED" and not e.world.effects


def test_external_disabled_closes_without_effect():
    e = Env(enabled=False); u = e.account(); l = u.lesson(); p = u.prepare("CREATE", [l])["preparation_id"]
    r = u.work(u.execute(p, [l]).json()["data"]["work_id"]).json()["data"]
    assert r["status"] == "ended" and r["results"][0]["error"]["code"] == "EXTERNAL_EXECUTION_DISABLED" and not e.world.effects


def test_lesson_edit_blocked_during_claim_and_retire_blocked():
    e = Env(); u = e.account(); l = u.lesson(); p = u.prepare("CREATE", [l])["preparation_id"]; seen = {}
    real = e.commands.execute
    def execute(cmd, ref):
        seen["edit"] = u.req("PUT", f"/lessons/{l}/latest", {"content": {"lesson": {"title": "중간"}}, "materials": []}).status_code
        seen["retire"] = u.req("DELETE", "/account").status_code
        seen["del"] = u.req("DELETE", f"/lessons/{l}").status_code
        return real(cmd, ref)
    e.commands.execute = execute
    w = u.execute(p, [l]).json()["data"]["work_id"]
    assert seen == {"edit": 409, "retire": 409, "del": 409}
    assert u.work(w).json()["data"]["results"][0]["applied_update"] == "confirmed"


@pytest.mark.parametrize("exc", [KeyError("k"), RuntimeError("secret-token-abc"), RecursionError()])
def test_unexpected_exception_from_adapters(exc, caplog):
    e = Env(); u = e.account(); l = u.lesson(); p = u.prepare("CREATE", [l])["preparation_id"]
    real = e.commands.execute
    def execute(cmd, ref): real(cmd, ref); raise exc
    e.commands.execute = execute
    w = u.execute(p, [l]).json()["data"]["work_id"]
    assert u.work(w).json()["data"]["results"][0]["external_effect"] == "unknown" and len(e.world.effects) == 1
    assert "secret-token-abc" not in caplog.text


def test_unknown_create_scope_permanently_blocks():
    """결과 불명 뒤 사용자가 다시 등록하려 할 때 해소 경로가 있는지 관찰."""
    e = Env(); u = e.account(); l = u.lesson(); e.platform.fault = "lose_response"
    p = u.prepare("CREATE", [l])["preparation_id"]; u.execute(p, [l])
    e.platform.listings.clear()                    # 외부에는 실제로 아무것도 없음
    codes = []
    for days in (0, 1, 30):
        e.clock_offset = timedelta(days=days)
        token, csrf = e.codec.issue(u.id, e.clock()); u.c.cookies.set("session", token); u.c.cookies.set("XSRF-TOKEN", csrf); u.h["X-CSRF-Token"] = csrf
        p = u.prepare("CREATE", [l])["preparation_id"]; r = u.execute(p, [l])
        codes.append((r.status_code, r.status_code == 202 and u.work(r.json()["data"]["work_id"]).status_code))
    print(codes, len(e.world.effects))
    assert len(e.world.effects) == 1


def test_import_projector_exception_leaves_work_until_recovery():
    def boom(*a): raise RuntimeError("bad projector")
    e = Env(import_projector=boom); u = e.account(); e.platform.new_listing(u.id, {"title": "외부"})
    w = u.req("POST", "/external-targets/observe", {"targets": [{"platform_id": e.pid}]}).json()["data"]["work_id"]
    d = u.work(w).json()["data"]; print(json.dumps(d, ensure_ascii=False)[:600]); url = d["results"][0]["items"][0]["url"]
    r = u.req("POST", "/imports", {"work_id": w, "targets": [{"platform_id": e.pid, "url": url, "lesson_id": None}]})
    print(r.status_code, r.text)
    wid = ops(e, "action='I01'")[0][0]; print("직후 W04:", u.work(wid).status_code, "알림:", [i.event_class.value for i in e.incidents])
    e.clock_offset = timedelta(minutes=5); print("복구:", sweep_unresolved_work(e.services), u.work(wid).status_code)
    assert u.work(wid).status_code == 200


def test_import_happy_idempotent_overlap():
    from app.services.import_projection import ImportProjection
    e = Env(import_projector=lambda t, f, s: ImportProjection({"lesson": {"title": f[0].value}})); u = e.account()
    a, b = (e.platform.new_listing(u.id, {"title": t, "review": "1"}).url for t in "가나")
    w = u.req("POST", "/external-targets/observe", {"targets": [{"platform_id": e.pid}]}).json()["data"]["work_id"]
    t = lambda *us: {"work_id": w, "targets": [{"platform_id": e.pid, "url": x, "lesson_id": None} for x in us]}
    r1 = u.req("POST", "/imports", t(a)).json()["data"]["work_id"]
    assert u.req("POST", "/imports", t(a)).json()["data"]["work_id"] == r1
    assert u.req("POST", "/imports", t(a, b)).status_code == 409
    assert u.work(r1).json()["data"]["results"][0]["result"] == "confirmed"
    v = e.account(); assert v.req("POST", "/imports", t(b)).status_code == 404
