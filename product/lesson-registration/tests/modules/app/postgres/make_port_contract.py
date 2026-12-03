"""Generate tests/modules/app/PORT-CONTRACT-R05.md from a REAL run: the exact requests R03 hands to R05's ports
(runtime, executor, observer) and the answers it expects. Examples are recorded, never hand-written.

    uv run --locked --python 3.12 --group app --with 'psycopg[binary]==3.2.10' \
        python product/lesson-registration/tests/modules/app/postgres/make_port_contract.py
"""
import copy
import json
from pathlib import Path
import sys
import unittest
from uuid import uuid4

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[4]))
from test_foundation import FoundationTests  # noqa: E402
from lesson_registration.app.mock_ports import MockExecutor, MockObserver, MockRuntime  # noqa: E402
from lesson_registration.app.pg_serve import build_app, build_services  # noqa: E402
from lesson_registration.app.rule_evaluator import RuleEvaluator  # noqa: E402

from starlette.testclient import TestClient  # noqa: E402

OUT = Path(__file__).resolve().parents[1] / "PORT-CONTRACT-R05.md"


class Holder(unittest.TestCase):
    """Gives the disposable-cluster helper the class-cleanup hooks it expects."""


class Recorder:
    def __init__(self, inner, log, name):
        self.inner, self.log, self.name = inner, log, name

    def __getattr__(self, method):
        target = getattr(self.inner, method)

        def call(request):
            shown = copy.deepcopy({k: v for k, v in request.items() if not callable(v)})
            shown.update({k: "<callable>" for k, v in request.items() if callable(v)})
            reply = target(request)
            self.log.append((self.name, method, shown, copy.deepcopy(reply)))
            return reply
        return call


def block(value):
    return "```json\n" + json.dumps(value, ensure_ascii=False, indent=2) + "\n```"


def main():
    FoundationTests.setUpClass.__func__(Holder)
    log = []
    # a Recorder for each port, wrapped around the same mock implementations the server uses
    base = build_services(Holder.dsn)
    store = base["store"]
    runtime, executor = Recorder(MockRuntime(store), log, "runtime"), Recorder(MockExecutor(), log, "executor")
    observer = Recorder(MockObserver(), log, "observer")
    services = build_services(Holder.dsn, runtime=runtime, executor=executor, evaluator=RuleEvaluator(observer))
    client = TestClient(build_app(services), base_url="http://127.0.0.1", client=("127.0.0.1", 50000))
    import psycopg
    owner, account = uuid4(), uuid4()
    with psycopg.connect(Holder.dsn, autocommit=True) as conn:
        conn.execute("INSERT INTO accounts(account_id,issuer,subject,lifecycle) VALUES (%s,'mock',%s,'ACTIVE')",
                     (owner, str(owner)))
        conn.execute("INSERT INTO external_accounts(external_account_id,owner_id,platform_id,environment,"
                     "identity_namespace,native_account_key,link_state,identity_evidence_id) "
                     "VALUES (%s,%s,'PL01','MOCK','ns','native-1','LINKED',%s)", (account, owner, uuid4()))
    h, lesson = {"X-Mock-Owner": str(owner)}, str(uuid4())
    client.post(f"/v1/lessons/{lesson}/latest", headers=h, json={
        "mode": "CREATE", "request_key": "c1", "content": {"schema_version": "v2", "overrides": {}, "common": {
            "lesson.title": {"presence": "VALUE", "value": "피아노 레슨"}}}})
    r = client.post("/v1/works", headers=h, json={"environment": "MOCK", "lesson_id": lesson, "request_key": "w1",
                                                  "goals": [{"platform_id": "PL01", "goal_key": "kmong.product",
                                                             "operation": "REGISTER",
                                                             "external_account_id": str(account),
                                                             "target": {"kind": "NEW", "new_slot": "m", "path": "/p"}}]})
    work_id, g = r.json()["receipt"]["work_id"], r.json()["current_work"]["goals"][0]
    r = client.patch(f"/v1/works/{work_id}", headers=h, json={
        "expected_selection_change_no": 1, "request_key": "e1", "edits": [{
            "action": "CHANGE", "goal_id": g["item"]["goal_id"], "prep_token": g["prep_token"],
            "answers": {"platform.category": {"presence": "VALUE", "value": "music"}}}]})
    g = r.json()["current_work"]["goals"][0]
    opened = client.post("/v1/access-contexts/authentication", headers=h, json={
        "action": "OPEN", "request_key": "o1", "scope": {"purpose": "WORK_GOAL", "work_id": work_id,
                                                         "goal_id": g["item"]["goal_id"],
                                                         "expected_selection_change_no": 2}}).json()["receipt"]
    client.post("/v1/access-contexts/authentication", headers=h, json={
        "action": "FINISH", "request_key": "f1", "access_id": opened["access_id"], "generation": opened["generation"]})
    basis = g["review"]["basis"]
    client.post(f"/v1/works/{work_id}/acceptance", headers=h, json={
        "expected_selection_change_no": 2, "request_key": "a1", "goals": [{
            "goal_id": g["item"]["goal_id"], "intent": "MUTATION_APPROVAL", "approve_scope": True,
            "review_scope_digest": basis["scope_digest"], "approve_information": True,
            "review_info_digest": basis["info_digest"], "prep_token": basis["prep_token"], "consents": []}]})
    services["worker"].tick()
    write(log)


def first(log, name, method):
    return next(entry for entry in log if entry[0] == name and entry[1] == method)


def write(log):
    open_, verify = first(log, "runtime", "open"), first(log, "runtime", "verify")
    execute, observe = first(log, "executor", "execute"), first(log, "observer", "observe")
    doc = ["# R03 ↔ R05 포트 계약 (실행에서 기록한 요청·응답)", "",
           "R03 서버가 R05의 인증·실행·관측에 **실제로 넘기는 요청과 기대하는 응답**을 한 번의 실제 실행에서 기록해 생성한 문서입니다"
           "(`postgres/make_port_contract.py`). 값(id, 시각)은 실행마다 다릅니다. 기준은 R05가 ACK한 IF-05/06/08(`PLAN.md`)이며 "
           "R05 코드가 이 형태에 맞춰졌는지는 공동 시험에서 확인합니다.", "",
           "R05 코드(`r05/product-remote`, `r05/product-kmong`)의 마지막 커밋은 11/25이고 이전 구조의 인터페이스"
           "(`RemoteRuntime.authenticate/execute`, 저장소를 받는 `ExecutionGateway`, `KmongAdapter` K1~K7)를 씁니다. "
           "아래 세 포트는 그 위에 얹는 **얇은 겉면(facade)**이면 됩니다. 이름 대응은 시그니처만 보고 적은 추정이며 R05가 확정합니다:", "",
           "| R03 포트 | R05 쪽에서 맞춰질 후보 |", "|---|---|",
           "| `runtime.open` / `runtime.verify` | `RemoteRuntime.authenticate`의 OPEN / FINISH |",
           "| `executor.execute` | `KmongAdapter.run(gateway)`와 K1~K7 단계 실행 |",
           "| `observer.observe` | `KmongAdapter.observe_goal`(읽기 전용 확인) |", "",
           "## 1. 인증 `runtime`", "",
           "### `open(request)` — 사람이 로그인할 화면을 연다(자격 증명은 R03이 받지 않음)", "",
           "요청:", block(open_[2]), "응답: 빈 객체 `{}` 면 됩니다. 예외는 OPEN 실패(R03이 그대로 오류로 돌려줌)입니다.", "",
           "### `verify(request)` — 사람이 로그인을 마친 뒤 독립 확인", "", "요청:", block(verify[2]), "응답:", block(verify[3]), "",
           "- `outcome`: `VERIFIED`, `BLOCKED`, `UNKNOWN`. 그 밖의 값은 R03이 거절합니다.",
           "- `native_account_key`: 로그인된 크몽 계정의 안정 식별자. R03은 연결된 외부 계정(`expected_account_id`)의 키와 같을 때만 "
           "계정 일치로 인정합니다(다르면 BLOCKED).",
           "- `permission`: `GRANTED`(이 목표를 실행할 권한 확인), `DENIED`, `NOT_APPLICABLE`. 쓰기 목표는 `GRANTED`만 실행됩니다. "
           "계정이 맞아도 권한을 확인하지 못했으면 `GRANTED`를 주지 마세요(실행기 호출 없이 보류됩니다).",
           "- `session_usage`: 실제로 쓸 수 있는 세션이 있으면 `USABLE`. 비밀(쿠키·토큰)은 응답에 넣지 않습니다.", "",
           "### 세션 정리 보고(R05 → R03)", "",
           "접근이 차단되거나 종료되면 R05가 정리 결과를 R03에 알립니다: `PgAuth.record_cleanup(owner, access_id, generation, outcome, "
           "evidence_id)`. `outcome`은 `PENDING`·`FAILED`·`UNKNOWN`·`DISPOSED`이고 **`DISPOSED`만 근거 ID가 필수이며 최종**입니다. "
           "정리 보고는 차단을 풀지 못합니다. R05의 종료 응답 `{closed, cleanup, evidence_id}`가 이 값에 대응합니다.", "",
           "## 2. 실행 `executor`", "", "### `execute(request)`", "", "요청(`permit_check`는 호출 가능한 함수):", block(execute[2]),
           "응답(실행 보고):", block(execute[3]), "",
           "- **전송 직전에 `request['permit_check']()`를 호출하세요.** 예외(`AUTH_REQUIRED`, `PERMISSION_DENIED`)가 나면 **보내지 말고** "
           "`{\"attempted\": false, \"outcome\": \"NOT_REACHED\"}`를 반환합니다. 그러면 R03이 시도 없음(`NOT_ATTEMPTED`)으로 기록해 "
           "\"미도달\" 판정이 가능합니다. 통과한 뒤의 철회는 이미 나간 효과로 보고 불명으로 둡니다.",
           "- 보냈다면 `attempted: true`와 `outcome`(`RETURNED`·`ERROR`·`UNKNOWN`), 선택적으로 `evidence_ref`.",
           "- 응답이 없거나 예외·시간 초과면 R03은 **시도 불명(UNKNOWN)** 으로 처리하고 **자동으로 다시 실행하지 않습니다.**",
           "- `attempt_id`는 한 목표의 한 번의 시도입니다. 같은 `attempt_id`로 두 번 보내지 마세요(R03도 같은 목표를 두 번 선점하지 않습니다).",
           "- `frozen`은 강사가 승인한 값으로 고정된 입력입니다. 여기에 없는 값을 만들어 넣지 마세요. `kind=READ`면 조회만 하고 변경 요청을 "
           "보내지 않습니다.", "",
           "## 3. 관측 `observer` (접수의 독립 확인, 읽기 전용)", "", "### `observe(request)`", "", "요청:", block(observe[2]), "응답:",
           block(observe[3]), "",
           "- **읽기 전용**입니다. 어떤 값도 바꾸거나 다시 제출하지 않고, 비밀을 응답에 넣지 않습니다.",
           "- `native_target`: 관측한 상품을 가리키는 정확한 식별 정보. 없으면 R03은 이 관측으로 확정하지 않습니다(`TARGET_NOT_IDENTIFIED`).",
           "- `facts`: `obs.*` 사실 목록. 크몽 접수는 `obs.submission = SUBMITTED`(PRESENT)입니다. 각 사실에 UUID `anchor_ref`가 있어야 합니다. "
           "접수는 승인·심사·공개와 다릅니다(`obs.review`·`obs.visibility`는 별개 사실).",
           "- `evidence_refs`: 근거 UUID 목록. 비어 있으면 확정하지 않습니다(`EVIDENCE_INSUFFICIENT`).",
           "- 접수가 안 보이거나(`NOT_SUBMITTED`·누락) 조회가 실패(`BLOCKED`·`ERROR`)하면 R03은 **불명**으로 두고 실패로 단정하지 않으며 "
           "자동 재제출하지 않습니다. 한 번 안 보인다고 일어나지 않았다는 증거는 아니기 때문입니다.",
           "- 승인한 제목과 관측한 제목이 다르면 불명(`DISPUTED`)입니다.", "",
           "## 4. 시험", "",
           "R03 쪽은 이 형태를 가짜 포트로 모두 시험했습니다(`test_exec`, `test_agreements`, `test_rule_evaluator`). "
           "실제 R05 코드로 같은 시험을 통과시키는 것이 공동 검증입니다. 필요한 입력·출력이 바뀌면 이 문서를 다시 생성합니다."]
    OUT.write_text("\n".join(doc) + "\n", encoding="utf-8")
    print("wrote", OUT)


if __name__ == "__main__":
    try:
        main()
    finally:
        Holder.doClassCleanups()
