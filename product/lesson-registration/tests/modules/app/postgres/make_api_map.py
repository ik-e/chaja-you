"""Generate tests/modules/app/API-MAP-R04.md from a REAL run of the R03 server flow (examples are never hand-written).

    uv run --locked --python 3.12 --group app --with 'psycopg[binary]==3.2.10' \
        python product/lesson-registration/tests/modules/app/postgres/make_api_map.py

Starts a disposable PostgreSQL cluster, runs the kmong first-registration flow with the MOCK ports through the same
app the server uses, records each exchange and writes the guide. Values such as ids and times differ on every run.
"""
import json
from pathlib import Path
import sys
import unittest
from uuid import uuid4

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[4]))
from test_foundation import FoundationTests  # noqa: E402
from lesson_registration.app.pg_serve import build_app, build_services  # noqa: E402

from starlette.testclient import TestClient  # noqa: E402

OUT = Path(__file__).resolve().parents[1] / "API-MAP-R04.md"


class Holder(unittest.TestCase):
    """Only here to give the disposable cluster helper the class-cleanup hooks it expects."""


def main():
    FoundationTests.setUpClass.__func__(Holder)
    holder = Holder
    services = build_services(holder.dsn)
    client = TestClient(build_app(services), base_url="http://127.0.0.1", client=("127.0.0.1", 50000))
    owner, accounts = uuid4(), {}
    import psycopg
    with psycopg.connect(holder.dsn, autocommit=True) as conn:
        conn.execute("INSERT INTO accounts(account_id,issuer,subject,lifecycle) VALUES (%s,'mock',%s,'ACTIVE')",
                     (owner, str(owner)))
        account = uuid4()
        accounts["PL01"] = str(account)
        conn.execute("INSERT INTO external_accounts(external_account_id,owner_id,platform_id,environment,"
                     "identity_namespace,native_account_key,link_state,identity_evidence_id) "
                     "VALUES (%s,%s,'PL01','MOCK','ns','native-1','LINKED',%s)", (account, owner, uuid4()))
    headers = {"X-Mock-Owner": str(owner)}
    log = []

    def call(title, method, path, body=None, status_note=None, auth=True, params=None):
        r = client.request(method, path, json=body, headers=headers if auth else {}, params=params)
        shown = path if not params else path + "?" + "&".join(f"{k}={v}" for k, v in params.items())
        log.append({"title": title, "method": method, "path": shown, "body": body, "status": r.status_code,
                    "response": r.json() if r.content else None, "note": status_note})
        if r.status_code >= 400 and not title.startswith("E"):  # a documented happy path must really succeed
            raise SystemExit(f"step failed: {title}: {r.status_code} {r.text[:300]}")
        return r.json() if r.content else None

    lesson = str(uuid4())
    content = {"schema_version": "v2", "overrides": {}, "common": {
        "lesson.title": {"presence": "VALUE", "value": "피아노 레슨"},
        "lesson.price": {"presence": "VALUE", "value": 200000}}}
    call("0. 선택할 수 있는 플랫폼·목표 조회", "GET", "/v1/platforms", params={"platform_id": "PL01"})
    saved = call("1. 임시저장(처음 저장)", "PUT", f"/v1/lessons/{lesson}/draft", {
        "mode": "CREATE", "base_revision": 0, "draft_generation": 0, "edit_id": None, "save_token": "save-1",
        "trigger": "EXPLICIT", "content": content})
    edit = saved["receipt"]["edit_id"]
    call("2. 임시저장 이어서 수정", "PUT", f"/v1/lessons/{lesson}/draft", {
        "mode": "UPDATE", "base_revision": 0, "draft_generation": 1, "edit_id": edit, "save_token": "save-2",
        "trigger": "AUTO", "content": {**content, "common": {**content["common"], "lesson.price": {
            "presence": "VALUE", "value": 210000}}}})
    call("3. 편집본 조회", "GET", f"/v1/lessons/{lesson}/draft")
    call("4. 최신본으로 확정", "POST", f"/v1/lessons/{lesson}/latest", {
        "mode": "FROM_DRAFT", "request_key": "commit-1", "base_revision": 0, "draft_generation": 2, "edit_id": edit})
    call("5. 레슨 상세(최신본 포함)", "GET", f"/v1/lessons/{lesson}", params={"include_latest": "true"})
    call("6. 레슨 목록", "GET", "/v1/lessons", params={"view": "ALL", "limit": 20})
    goal = {"platform_id": "PL01", "goal_key": "kmong.product", "operation": "REGISTER",
            "external_account_id": accounts["PL01"], "target": {"kind": "NEW", "new_slot": "main", "path": "/product"}}
    created = call("7. 크몽 등록 업무 만들기(정보 준비)", "POST", "/v1/works", {
        "environment": "MOCK", "lesson_id": lesson, "goals": [goal], "request_key": "work-1"})
    work_id, g = created["receipt"]["work_id"], created["current_work"]["goals"][0]
    answered = call("8. 필요한 값 입력(입력 오류가 있던 목표 수정)", "PATCH", f"/v1/works/{work_id}", {
        "expected_selection_change_no": 1, "request_key": "edit-1", "edits": [{
            "action": "CHANGE", "goal_id": g["item"]["goal_id"], "prep_token": g["prep_token"],
            "answers": {"platform.category": {"presence": "VALUE", "value": "music"}}}]})
    g = answered["current_work"]["goals"][0]
    opened = call("9. 인증 열기", "POST", "/v1/access-contexts/authentication", {
        "action": "OPEN", "request_key": "auth-open-1", "scope": {
            "purpose": "WORK_GOAL", "work_id": work_id, "goal_id": g["item"]["goal_id"],
            "expected_selection_change_no": 2}})
    receipt = opened["receipt"]
    call("10. 인증 마치기", "POST", "/v1/access-contexts/authentication", {
        "action": "FINISH", "request_key": "auth-finish-1", "access_id": receipt["access_id"],
        "generation": receipt["generation"]})
    call("11. 인증 상태 조회(저장된 값만)", "POST", "/v1/access-contexts/authentication", {
        "action": "STATUS", "access_id": receipt["access_id"], "generation": receipt["generation"]})
    basis = g["review"]["basis"]
    call("12. 검토 내용 승인·수락", "POST", f"/v1/works/{work_id}/acceptance", {
        "expected_selection_change_no": 2, "request_key": "accept-1", "goals": [{
            "goal_id": g["item"]["goal_id"], "intent": "MUTATION_APPROVAL", "approve_scope": True,
            "review_scope_digest": basis["scope_digest"], "approve_information": True,
            "review_info_digest": basis["info_digest"], "prep_token": basis["prep_token"], "consents": []}]})
    call("13. 진행 중 상태 조회(수락 직후)", "GET", f"/v1/works/{work_id}")
    services["worker"].tick()  # the server's worker does this on its own; here we only wait for it
    call("14. 결과 조회(작업자 실행 뒤)", "GET", f"/v1/works/{work_id}")
    call("14b. 반영된 값 조회(접수 확인된 상품과 확인된 값)", "GET", f"/v1/lessons/{lesson}/applied")
    call("15. 레슨별 결과 집계", "GET", f"/v1/lessons/{lesson}/work-summary")
    call("16. 업무 이력", "GET", f"/v1/works/{work_id}/history", params={"limit": 5})
    call("17. 명령 영수증 조회(정확한 키)", "GET", "/v1/commands/WORK_ACCEPT", params={"request_key": "accept-1"})
    call("18. 업무 목록", "GET", "/v1/works", params={"limit": 10})
    call("19. 접근 철회(진행 중 작업 중단)", "POST", f"/v1/access-contexts/{receipt['access_id']}/revocations", {
        "generation": receipt["generation"], "request_key": "revoke-1"})
    impact = call("20. 레슨 관리 종료 영향 조회(철회 뒤의 현재 범위)", "GET", f"/v1/lessons/{lesson}/deletion-impact")
    call("21. 레슨 관리 종료", "POST", f"/v1/lessons/{lesson}/retirement", {
        "request_key": "retire-1", "impact_ref": impact["impact_ref"], "approved": True, "base_revision": 1})
    call("22. 종료 뒤 상태 확인", "GET", f"/v1/lessons/{lesson}/deletion-impact")
    other = str(uuid4())
    call("E0. (준비) 다른 레슨의 첫 임시저장", "PUT", f"/v1/lessons/{other}/draft", {
        "mode": "CREATE", "base_revision": 0, "draft_generation": 0, "edit_id": None, "save_token": "other-1",
        "trigger": "EXPLICIT", "content": content})
    call("E1. 저장 기준이 바뀐 경우(다른 창에서 이미 저장함)", "PUT", f"/v1/lessons/{other}/draft", {
        "mode": "UPDATE", "base_revision": 0, "draft_generation": 0, "edit_id": str(uuid4()), "save_token": "x",
        "trigger": "EXPLICIT", "content": content}, "오래된 `draft_generation`/`edit_id`로 저장하면 서버의 현재 기준을 그대로 알려 줍니다.")
    call("E1b. 없는 레슨", "GET", f"/v1/lessons/{uuid4()}/draft")
    call("E2. 같은 키에 다른 내용", "POST", f"/v1/lessons/{lesson}/latest", {
        "mode": "CREATE", "request_key": "commit-1", "content": content})
    call("E3. 사용자 헤더가 없는 경우", "GET", f"/v1/works/{work_id}", auth=False)
    call("E4. 잘못된 요청", "GET", "/v1/commands/WORK_ACCEPT")
    write(log, work_id)


def block(value):
    return "```json\n" + json.dumps(value, ensure_ascii=False, indent=2) + "\n```"


def write(log, work_id):
    out = ["# R03 API 연결표 (R04 화면용)", "",
           "R03의 PostgreSQL 서버가 실제로 응답한 내용으로 생성한 문서입니다(`postgres/make_api_map.py`). 정보 준비·인증·실행·판정은 "
           "MOCK이라 값은 예시이고, id와 시각은 실행마다 다릅니다. 기준 설계는 RB-03(`d81081486b7f14b277c367d5b1fdac882022b247`)이며 "
           "R04와의 직접 ACK(IF-01) 전에는 확정 계약이 아니라 **R03의 제안**입니다.", "",
           "## 1. 연결 방법", "",
           "- 서버: `LR_DATABASE_URL=... LR_ALLOWED_ORIGINS=<화면 주소> python -m lesson_registration.app.pg_serve` "
           "(자세한 설정은 `DEPLOY-PG.md`).",
           "- 사용자 식별: 모든 요청에 합성 헤더 `X-Mock-Owner: <계정 UUID>`. 이 서버는 loopback에서 온 요청만 받습니다. "
           "운영용 인증은 아직 없습니다.",
           "- 브라우저에서 호출하려면 화면의 출처(예: `http://127.0.0.1:5173`)를 `LR_ALLOWED_ORIGINS`에 정확히 적어야 합니다. "
           "허용되지 않은 출처는 403입니다. 허용 메서드는 GET, POST, PATCH, PUT, DELETE입니다.",
           "- 기존 `/v1/registrations`, `/v1/sources` 경로는 이 서버에서 404입니다(기존 SQLite 흐름을 쓰지 않습니다).",
           "- 쓰기 요청의 `request_key`(임시저장은 `save_token`)는 한 번의 사용자 행동마다 새로 만들고, **응답을 못 받았을 때 같은 키로 "
           "다시 보내면** 같은 영수증이 돌아옵니다. 다른 내용으로 같은 키를 쓰면 409 `IDEMPOTENCY_CONFLICT`입니다.", "",
           "## 2. 기존 경로 → 새 경로", "",
           "| 사용자 행동 | 새 경로 |", "|---|---|",
           "| 선택할 수 있는 플랫폼·목표 | `GET /v1/platforms[?platform_id=PL01]` (응답은 목록) |",
           "| 레슨 임시저장(자동·명시) | `PUT /v1/lessons/{id}/draft` |",
           "| 편집본 조회·복원 | `GET /v1/lessons/{id}/draft` |",
           "| 최신본 확정 | `POST /v1/lessons/{id}/latest` |",
           "| 편집본 폐기 | `DELETE /v1/lessons/{id}/draft?draft_generation=&edit_id=&request_key=` |",
           "| 레슨 목록·상세 | `GET /v1/lessons`, `GET /v1/lessons/{id}` |",
           "| 등록 업무 만들기·수정 | `POST /v1/works`, `PATCH /v1/works/{id}` |",
           "| 인증 | `POST /v1/access-contexts/authentication` (OPEN·FINISH·REFRESH·CLOSE·STATUS) |",
           "| 승인·수락 | `POST /v1/works/{id}/acceptance` |",
           "| 진행·결과 | `GET /v1/works/{id}`, `GET /v1/works`, `GET /v1/lessons/{id}/work-summary`, `GET /v1/works/{id}/history` |",
           "| 반영된 값(접수가 독립 확인된 상품과 그 값) | `GET /v1/lessons/{id}/applied` |",
           "| 명령 결과 확인 | `GET /v1/commands/{kind}?request_key=...` |",
           "| 작업 중단 | `POST /v1/access-contexts/{access_id}/revocations` |",
           "| 레슨 관리 종료 | `GET /v1/lessons/{id}/deletion-impact`, `POST /v1/lessons/{id}/retirement` |", "",
           "## 3. 화면 규칙", "",
           "1. **입력 오류 표시.** 업무 응답의 `goals[].issues[]`는 `code`, `field_path`(JSON Pointer), `blocking`, 선택적 `field_key`·`gate`를 "
           "가집니다. **문구(message)는 응답에 없습니다.** 화면이 `(code, field_path)`로 문구를 정해 `field_path`가 가리키는 입력칸 옆에 "
           "보여 주세요. 예: `/packages/0/minutes_per_session` → \"회당 수업 시간을 확인해 주세요.\" 사용자가 입력한 값은 서버가 바꾸지 "
           "않으므로 그대로 두면 됩니다.",
           "2. **다시 보여 줄 값.** 업무 수정 응답과 `GET /v1/works/{id}`가 항상 현재 상태를 줍니다. 화면 상태를 믿지 말고 응답으로 갱신하세요.",
           "3. **결과 표시.** `item.phase`(PREPARING·ACCEPTED·EXECUTING·VERIFYING·ENDED)와 `item.result`로 구분합니다.",
           "",
           "| 서버 값 | 화면에 보일 의미(권장) |", "|---|---|",
           "| `result=CONFIRMED` | 접수가 독립 확인됨(승인·공개와 다름) |",
           "| `result=FAILED` | 실패가 확인됨(일부만 반영됐을 수 있음, 확정된 효과 표시) |",
           "| `result=NOT_REACHED` | 보내지 않음 |",
           "| `result=UNKNOWN` | 결과 불명: 자동으로 다시 보내지 않음, 확인 중 |",
           "| `result=UNDETERMINED` + `phase`가 ACCEPTED·EXECUTING·VERIFYING | 진행 중 |",
           "| `effects[].attempt=UNKNOWN` | 보냈는지 아직 확정되지 않음 |",
           "| `next_action=AUTH_REQUIRED` / `PERMISSION_DENIED` | 인증 필요 / 작업 권한 미확인(직접 제출 안내 대상) |", "",
           "4. **닫기와 철회는 다릅니다.** 화면을 닫아도 수락된 작업은 서버에서 계속 진행됩니다. 인증 `CLOSE`는 시작 전 닫기 전용이며, "
           "수락된 목표에는 거절됩니다. 작업을 멈추려면 철회(`.../revocations`)만 쓰세요. 이미 보낸 요청은 취소되지 않습니다.",
           "5. **응답을 못 받았을 때.** 같은 `request_key`로 다시 보내거나 `GET /v1/commands/{kind}?request_key=...`로 영수증을 확인하세요. "
           "키는 가공하지 말고 원문 그대로 쿼리로 보냅니다(경로에 넣지 않습니다).", "",
           "## 4. 오류", "",
           "| 상태 | `code` | 의미 |", "|---|---|---|",
           "| 400 | `INVALID_REQUEST` | 요청 형식이 잘못됨 |", "| 401 | `UNAUTHENTICATED` | 사용자 헤더 없음 |",
           "| 403 | `PERMISSION_DENIED` | 허용되지 않은 출처 등 |", "| 404 | `NOT_FOUND` | 없거나 접근할 수 없음(존재 여부를 알리지 않음) |",
           "| 410 | `COMMAND_RECEIPT_EXPIRED` | 결과 조회 기간(30일)이 끝난 키: 영수증을 다시 주지 않고 같은 키로 다시 쓸 수도 없음(자원 id 미포함) |",
           "| 409 | `DRAFT_BASIS_CONFLICT` | 임시저장·확정·폐기의 기준이 바뀜(`has_open_draft`, `edit_id`, `draft_generation`, "
           "`current_latest_revision` 포함) |",
           "| 409 | `STALE_REVISION` | 업무 선택·준비 기준이 바뀜(`current_revision` 포함) |",
           "| 409 | `IDEMPOTENCY_CONFLICT` | 같은 키에 다른 내용 |",
           "| 409 | `INVALID_PHASE` | 지금 단계에서는 할 수 없음(종료된 레슨, 이미 수락된 업무 등) |",
           "| 409 | `APPROVAL_INVALID` | 승인한 영향 범위가 바뀜 |", "| 422 | `UNSUPPORTED_TARGET` 등 | 지원하지 않는 목표 |",
           "| 503 | `RUNTIME_ERROR` | 일시적 오류(결과를 확인한 뒤 다시 요청) |", "",
           "## 5. 실제 요청·응답 예", "",
           "아래는 한 번의 실제 실행 결과입니다(응답 상태 포함).", ""]
    for entry in log:
        out.append(f"### {entry['title']}")
        out.append("")
        out.append(f"`{entry['method']} {entry['path']}` → **{entry['status']}**")
        if entry["note"]:
            out.append(f"\n{entry['note']}")
        if entry["body"] is not None:
            out += ["", "요청:", block(entry["body"])]
        out += ["", "응답:", block(entry["response"]), ""]
    OUT.write_text("\n".join(out), encoding="utf-8")
    print(f"wrote {OUT} ({len(log)} exchanges)")


if __name__ == "__main__":
    try:
        main()
    finally:
        Holder.doClassCleanups()  # stops and removes the disposable cluster
