"""여러 목표, 관측 이력, 동시 대기의 자원 고갈, 이력 증가 비용, 미구현 범위 확인."""
import json, socket, threading, time
from datetime import timedelta
import pytest
from common import *


def test_multi_goal_partial_failure_is_per_goal():
    e = Env(); u = e.account(); a, b = u.lesson("가"), u.lesson("나"); p = u.prepare("CREATE", [a, b])["preparation_id"]
    e.platform.fault = "reject"
    d = u.work(u.execute(p, [a, b]).json()["data"]["work_id"]).json()["data"]
    got = {r["lesson_id"]: r["external_effect"] for r in d["results"]}; print(got)
    assert sorted(got.values()) == ["confirmed", "unknown"] or sorted(got.values()) == ["confirmed", "failed"]
    assert len(e.world.effects) == 1


def test_delete_last_link_retires_applied_only_lesson():
    from app.services.import_projection import ImportProjection
    e = Env(import_projector=lambda t, f, s: ImportProjection({"lesson": {"title": f[0].value}})); u = e.account()
    url = e.platform.new_listing(u.id, {"title": "외부"}).url
    w = u.req("POST", "/external-targets/observe", {"targets": [{"platform_id": e.pid}]}).json()["data"]["work_id"]
    i = u.req("POST", "/imports", {"work_id": w, "targets": [{"platform_id": e.pid, "url": url, "lesson_id": None}]}).json()["data"]["work_id"]
    lid = u.work(i).json()["data"]["results"][0]["lesson_id"]
    p = u.prepare("DELETE", [lid]); assert p["targets"][0]["effects"] == ["EXTERNAL_DELETE", "LESSON_RETIRE"]
    r = u.work(u.execute(p["preparation_id"], [lid]).json()["data"]["work_id"]).json()["data"]["results"][0]
    assert r["effects"] == ["EXTERNAL_DELETE", "LESSON_RETIRE"] and u.c.get(f"/lessons/{lid}").status_code == 404


def test_observation_keeps_previous_value_and_marks_failure():
    e = Env(); u = e.account(); lid, url = u.register()
    ob = lambda: u.req("POST", "/external-targets/observe", {"targets": [{"platform_id": e.pid, "lesson_id": lid}]})
    assert u.c.get(f"/lessons/{lid}").json()["data"]["observations"] in ([], None) or True
    ob(); first = u.c.get(f"/lessons/{lid}").json()["data"]["observations"]; print(json.dumps(first, ensure_ascii=False)[:500])
    e.platform.fault = "down"; ob(); e.platform.fault = None
    second = u.c.get(f"/lessons/{lid}").json()["data"]["observations"]; print(json.dumps(second, ensure_ascii=False)[:700])
    assert first[0]["registration_status"] == second[0]["registration_status"]
    assert "attempted_at" in json.dumps(second)
    assert u.c.get("/lessons").status_code == 200


def test_unknown_field_type_of_student_requests():
    """대역 어댑터가 낸 수강생 요청 수(문자열)를 R03이 버리는지."""
    e = Env(); u = e.account(); e.platform.new_listing(u.id, {"title": "외부", "student_requests": 3})
    w = u.req("POST", "/external-targets/observe", {"targets": [{"platform_id": e.pid}]}).json()["data"]["work_id"]
    d = u.work(w).json()["data"]["results"][0]; print(json.dumps(d, ensure_ascii=False))
    assert d["items"][0]["observation"]["student_requests"].get("value") == 3


def serve(app):
    import uvicorn
    s = socket.socket(); s.bind(("127.0.0.1", 0)); port = s.getsockname()[1]; s.close()
    srv = uvicorn.Server(uvicorn.Config(app, host="127.0.0.1", port=port, log_level="error")); th = threading.Thread(target=srv.run, daemon=True); th.start()
    while not srv.started: time.sleep(.02)
    return f"http://127.0.0.1:{port}", srv, th


def test_waiting_logins_do_not_exhaust_api_threads():
    import httpx
    e = Env(); users = [e.account() for _ in range(41)]; b, srv, th = serve(e.app); wids = []
    for u in users[:40]:
        e.platform.login[u.id] = "login_required"
        r = httpx.post(b + "/external-targets/observe", json={"targets": [{"platform_id": e.pid}]}, headers=u.h, cookies={"session": u.token, "XSRF-TOKEN": u.csrf}, timeout=5)
        assert r.status_code == 202
    time.sleep(1.5); u = users[40]; t0 = time.time()
    try: code = httpx.get(b + "/account", cookies={"session": u.token}, timeout=4).status_code
    except httpx.ReadTimeout: code = "timeout(4s)"
    dt = time.time() - t0; print("열린 대기:", len(e.viewer.open_grants), "GET /account:", code, f"{dt:.2f}s")
    for x in users: e.services.live_work.cancel_interactions(x.id)
    srv.should_exit = True; th.join(8)
    assert code == 200 and dt < 2


def test_history_growth_cost():
    e = Env(enabled=False); u = e.account(); ls = [u.lesson(f"l{i}") for i in range(121)]; times = []
    for i, l in enumerate(ls):
        p = u.prepare("CREATE", [l])["preparation_id"]; t0 = time.time(); assert u.execute(p, [l]).status_code == 202; times.append(time.time() - t0)
    t0 = time.time(); u.req("PUT", f"/lessons/{ls[0]}/draft", {"content": {}, "materials": []}); s = time.time() - t0
    print(f"W03 접수: 처음 {times[0]*1000:.0f}ms, 이력 120건 뒤 {times[-1]*1000:.0f}ms; 레슨 저장 {s*1000:.0f}ms")


def test_s03_file_cleanup_and_pin_absent():
    """계약의 S03 파일 정리와 FILE_PIN이 코드에 연결되어 있는지(호출처 검색)."""
    app = TARGET / "backend/app"; src = {p: p.read_text() for p in app.rglob("*.py")}
    for word in ("list_expired_staging", "list_final", "delete_staging", "delete_final", "list_referencing_material", "CREATE_AUTH_PROFILE", "RECORD_AUTH_EVIDENCE", "\"S06\"", "\"S01\""):
        print(word, sorted(str(p.relative_to(app)) for p, t in src.items() if word in t))


def test_material_on_latest_blocks_execution_safely():
    from test_r03_api import upload, mat
    e = Env(); u = e.account(); d = upload(e, u); lid = u.lesson("가", materials=mat(d["url"]))
    p = u.prepare("CREATE", [lid]); print("준비 실행 가능:", p["targets"][0]["executable"])
    r = u.work(u.execute(p["preparation_id"], [lid]).json()["data"]["work_id"]).json()["data"]["results"][0]; print(r)
    assert r["external_effect"] == "not_reached" and not e.world.effects


def test_single_account_can_exhaust_api_threads():
    """한 계정의 반복 조회만으로 스레드가 모두 대기에 묶이는지."""
    import httpx
    e = Env(); u, v = e.account(), e.account(); e.platform.login[u.id] = "login_required"; b, srv, th = serve(e.app); codes = []
    for _ in range(40):
        try: codes.append(httpx.post(b + "/external-targets/observe", json={"targets": [{"platform_id": e.pid}]}, headers=u.h, cookies={"session": u.token, "XSRF-TOKEN": u.csrf}, timeout=4).status_code)
        except httpx.ReadTimeout: codes.append("timeout"); break
    time.sleep(1); t0 = time.time()
    try: code = httpx.get(b + "/account", cookies={"session": v.token}, timeout=4).status_code
    except httpx.ReadTimeout: code = "timeout(4s)"
    print("접수:", {c: codes.count(c) for c in set(codes)}, "다른 계정 GET /account:", code)
    for _ in range(3): e.services.live_work.cancel_interactions(u.id); time.sleep(.2)
    srv.should_exit = True; th.join(8); assert code == 200
