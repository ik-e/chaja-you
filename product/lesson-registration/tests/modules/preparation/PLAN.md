# TASK-049 · 등록 정보 준비 모듈 계획

- 담당 R02 · 2026-11-25 · 상태 모의 구현·합성 시험 진행, 실제 모델 시험 전
- 최신 적용 공통 기준 `16e9d95107ef8ffac8c58e3b8fd30643044e7658`; 아래 이전 기록은 해당 시점의 이력이다.
- 작업 브랜치 `r02/product-preparation` · 공통 계약 CS-01·CS-02, I2 `PrepareInput → Preparation`
- 목표는 기존 레슨 자료의 사실을 출처와 함께 정리하고, 플랫폼 모의 프로필의 누락·충돌을 사용자에게 확인받는 것이다.

## 경계와 담당자 협의

I2는 `PreparationPort.prepare(request)` 동기 함수다. 입력은 `source`, `profile`, `answers`이며 출력은 `ready`, `values`, `facts`, `issues`, `provenance`다. 결과가 준비 완료일 때 R03은 프로필 값 스키마를 다시 확인한다. 원문 Source는 보존하고 R03이 정규화한 ResolvedAnswer를 받아 현재 등록 준비에 반영한다.

- R03에는 사용자 답변과 원본 사실이 충돌할 때 어떤 `field`와 `conflict` 이슈를 반환해야 `FACT_CONFLICT`로 연결되는지, 모델 중단과 안전 오류의 전달 형태 및 제한 시간을 예제와 함께 확인한다.
- R01의 PR #44 D05는 동기 포트 유지, DB 트랜잭션 밖의 제한된 호출, 늦은 결과 무시를 제안한다. PR은 아직 열려 있다. timeout·revision 및 모델 취소 방식은 확정되지 않았다.
- R03의 독립 서버는 `MODEL_UNAVAILABLE`과 일반 예외를 준비 차단 이슈로 저장하며 스키마가 잘못된 응답은 `RUNTIME_ERROR`로 판정한다. 특정 예외와 응답 지연의 실제 연결은 R02·R03이 공동 시험한다.
- R04·R05와 모의 프로필의 필수 항목과 오류 표시를 맞춘다. 크몽 3단계는 현재 모의 프로필에 한정한다. 단일 모드는 R02 화면에서 가능한 것으로 확인했지만 이 mock 프로필에 없는 상태이며 임의로 빈 패키지를 채우지 않는다. 숨고 mock은 서비스 설정이며 견적·결제를 다루지 않는다.

## 구현 순서

1. 고정 스키마와 Profile 필드를 공통 `SchemaCatalog`로 검증한다. 유효하지 않은 입력이나 허용되지 않은 profile에는 안전한 오류를 반환한다.
2. 모델 호출 인터페이스를 담당 영역에 두고 합성 원문에서 사실 후보·근거 locator·질문을 받는다. 원문에 없는 가격, 단위, VAT, 제공 범위는 자동 확정하지 않는다. provider 선택·접근 환경·비용·의존성은 확인 후 기록한다.
3. 사실과 출처를 검증하고 승인 값과 선택한 프로필 필드를 대조한다. 누락과 출처 불명, 서로 다른 가격·단위·VAT는 issue로 남기며 blocking issue가 있으면 `ready=false`다. 계산·변환은 근거와 단위가 명확하고 프로필 규칙에 맞을 때만 후보로 낸다.
4. 정규화된 사용자 답변을 적용한 뒤 재검사한다. 원본 사실과의 충돌을 숨기거나 임의로 한쪽을 선택하지 않는다. 사실 수정과 현재 요청에만 적용되는 선택을 CS-02에 맞춰 구별한다.
5. 합성 후보로 정상·누락·충돌·잘못된 모델 응답·모델 불가·timeout·늦은 결과·사용자 재답변을 시험한다. 실제 모델 시험은 승인된 환경과 합성 자료에서 별도 수행한다.
6. 공통 계약, R03 연결 및 AT-01·T5-08·T6-02 제품 시험은 동일한 후보·계약·입력에서 별도로 관측한다. 준비 모듈의 단독 통과와 전체 제품 통과를 구별한다.

## 합성 사례와 완료 기준

[사례 목록](../../../fixtures/source/preparation-cases.json)에 각 입력의 기대 관측값을 정리했다. 실사용자 원본·사진은 포함하지 않는다. 모델 원문을 근거로 오인하지 않도록 인용과 데이터 원본을 대조한다.

- AC1 실제 모델의 사실·근거·질문 생성과 크몽·숨고 프로필 검증. 현재 미실행.
- AC2 가격·단위·VAT 누락과 충돌을 유지하고 임의 값 생성 금지. 현재 구현·시험 전.
- AC3 재현 명령, 합성 자료, 유지보수 인계. 12/4는 인계 후보 목표이며 담당자 가용성과 공수 확인 전.

## 환경 및 검증 기록

- 임시 worktree macOS, Python 3.12.16, `uv` 0.13.10. 제품 lock 기준 `uv sync --locked --python 3.12` 성공.
- `uv run --locked --python 3.12 python dev.py doctor` 통과. 계약 핀·소유권·합성 이미지 확인.
- `uv run --locked --python 3.12 python dev.py test r02-preparation` 통과. **초기 replay 1개**이며 준비 모듈의 실제 기능이나 실제 모델 시험을 뜻하지 않는다.
- 현재 환경에서 일반적인 주요 모델 API 키 환경변수 및 로컬 Ollama는 확인되지 않았다. 실제 모델 사용 경로와 비용·승인된 시험 환경은 미확인이다. 비밀값은 조회·기록하지 않았다.
- 변경된 공통 계약·의존성은 없다. 담당 영역 내부의 세부 설계와 fixture만 준비한다.

## 확인할 결정과 예상 공수

- 실제 모델 provider, 모델명·버전, 이용 가능한 인증·비용 한도 및 승인된 합성 데이터 사용 환경을 확인해야 실제 모델 시험과 AC1 완료를 판단할 수 있다.
- I2 timeout 시간, PortFailure와 blocking issue 매핑, 수정·원본 충돌의 세부 기준, 늦은 결과 폐기는 R03과 예제로 확인한다. 변경이 공통 경계에 영향을 주면 R01에 대안과 영향 범위를 제시한다.
- 담당자의 실제 가용성·모델 환경·공통 접점 확인 전이어서 인일 추정과 12/4 완료 가능성은 미확인이다.

## 모의 구현 진행 기록 · 2026-11-25

- 공통 기준 `8a2615ac370a714528588978f1f5ffc7fd8116b2`를 작업 브랜치에 병합했다. R02 영역에 `PreparationProvider`를 추가했다. 호출자가 모델 추출기를 주입하며 공통 I2·SchemaCatalog를 사용한다. 공통 파일 변경은 없다.
- 추출 후보는 원문에서 그대로 확인되는 문자열·정수만 사실 후보로 보존한다. 서로 다른 후보나 사용자 답변은 충돌로 남기고 blocking issue를 반환한다. 정상화된 사용자 답변만 실제 값으로 옮기는 **보수적인 임시 방식**을 적용했다. 이는 각 후보의 추가 확인이 필요해 강사의 직접 시간을 늘릴 수 있으며, 최종 승인 1회 흐름과의 적합성은 R03·R01 검토가 필요하다.
- 크몽·숨고의 pin 된 모의 프로필을 검증하고, 크몽 오프라인 지역과 모의 선택지·3개 패키지·이미지 크기를 검사한다. 패키지의 가격·VAT와 원문을 세부적으로 대조할 수 없어 크몽은 해당 확인 이슈를 차단 상태로 유지한다. 테스트 결과는 실제 플랫폼의 현재 규칙을 확인한 것이 아니다.
- 실제 모델 연결이 아직 없어 FakeExtractor 합성 입력만 사용했다. 복합 자료에 대한 모델 직접 추출, `/packages/0/...` 등 중첩 답변, 세부 가격·단위·VAT 별 질문, 단일 패키지 mock, timeout·늦은 결과 폐기와 provider 연동은 **미구현**이다. 중첩 답변은 임의 처리하지 않고 blocking `unsupported`로 남긴다. 부분 구현을 AC1·AC2·AC3 완료로 간주하지 않는다.
- `uv run --locked --python 3.12 python dev.py test r02-preparation`: 18개 통과(bootstrap 1개 포함). 이 중 R03 Coordinator와 합성 PREP 연결의 정상 답변·모델 불가 저장을 시험했다. `uv run --locked --all-groups --python 3.12 python dev.py test r03-app`: 191개 통과. 실제 모델 시험과 AT-01·T5-08·T6-02 전체 제품 판정은 미실행이다.
- 확인 요청: 실제 모델 provider/버전·승인된 인증 및 비용 환경, 추가 확인 방식의 사용자 경험, 사용자 수정 충돌 및 중첩 경로 처리, 호출 timeout·이전 응답 폐기 책임. 팀의 응답과 가용성을 알 수 없어 잔여 공수와 12/4 인계 가능성은 미확정이다.

### R03과 확인할 중첩 필드 사례

- 재현: 합성 원문에 패키지 정보가 없는 상태에서 3개 패키지를 `/packages`에 답변한 뒤, `/packages/0/amount_vat_included_krw`만 수정한다.
- 관측: R03 `Coordinator._merge_answers`는 겹치는 이전 `/packages` 답변을 제거하고 새 중첩 답변만 I2에 전달한다. `PrepareInput`에는 이전 `Preparation.values`가 없으므로 현재 원문과 남은 답변만으로 기존 두 패키지를 복원할 근거가 없다. 구현은 추측 없이 `unsupported`와 `ready=false`를 반환한다. `test_r03_nested_edit_without_parent_answer_stays_blocked`로 재현했다.
- 확인 요청: R03에 H5 중첩 수정 시 부모 값 보존, 전체 부모 값으로 수정, 또는 공통 계약 보완 중 어떤 방식이 CS-02에 맞는지 사례·영향 범위와 함께 검토를 요청한다. R02가 R03 코드나 공통 계약을 변경하지 않았다. 원문에 가격 정보가 없는 사례에서도 수정 후 나머지 패키지 값이 유지되는지 공동 시험이 필요하다.

## 후속 작업 · 패키지 후보와 모델 연결 후보

- PR #48 병합 후 기준 `22cbb4f4fff546faae6c75104c782d73b2cdb158`을 반영했다. 크몽 모의 패키지의 가격·회당 시간·횟수·작업 기간·수정 횟수·기간에 대해 `/packages/0/amount_vat_included_krw` 형태의 원문 후보와 정확한 인용을 보존한다. 같은 필드의 원문 후보끼리 또는 확인된 패키지 값과 다르면 각 근거를 유지하고 충돌 이슈로 차단한다.
- 임시 모델 연결 후보로 OpenAI Responses API 구조화 출력을 사용한 선택적 추출기를 추가했다. 모델·API 인증·timeout을 호출자가 명시해야 하고 자동 연결하지 않는다. 외부 호출을 하지 않는 모의 HTTP 시험으로 요청·정상 응답·오류·거절을 확인한다. 공통 의존성 변경은 없다. 사용을 결정하거나 실제 모델을 시험한 기록은 아직 없다.
- 근거: [OpenAI Responses API](https://developers.openai.com/api/reference/resources/responses/methods/create) · [구조화 출력](https://developers.openai.com/api/docs/guides/structured-outputs). 모델 종류와 비용, 승인된 합성 데이터 시험 환경은 확인 중이다. 사용자 원문을 외부 모델로 보내는 운영 조건은 별도 검토한다.
- 기존 `/packages` 전체 답변과 중첩 수정이 겹칠 때 R03이 이전 답변을 제거하는 문제는 그대로 남아 있다. VAT 포함 여부의 독립 근거, 하위 필드 확인 반영, timeout·늦은 응답 처리는 미구현이다. 크몽은 패키지 원문 대조가 완성될 때까지 준비 완료를 차단한다.
- `uv run --locked --python 3.12 python dev.py test r02-preparation`: 28개 통과(bootstrap 1개 및 합성 provider/HTTP 시험). 실제 모델, 실플랫폼, 전체 제품 AT-01·T5-08·T6-02 시험은 미실행이다.

### 실제 모델 합성 smoke 실행 조건

운영사와 팀의 시험 조건이 정리된 뒤, 실행 환경에서 `OPENAI_API_KEY`와 `OPENAI_MODEL`을 설정하고 `product/lesson-registration/`에서 아래 명령을 실행한다. 비용이 발생할 수 있다. 테스트는 코드에 고정된 가상 텍스트만 전송한다. 키나 실제 강사 자료는 파일·명령 인자·로그에 넣지 않는다. 실제 시험은 아직 수행하지 않았다.

```sh
PYTHONPATH=.:src uv run --locked --python 3.12 python tests/modules/preparation/model_smoke.py
```

공통 등록 애플리케이션과의 실제 provider 조립, 다른 모델과의 비용·성능 비교, 패키지별 VAT 포함 여부 검증 및 사용자 전체 조건 승인은 이 smoke의 범위 밖이다. mock-only 조건의 명시적 합성 입력 확인은 실행자의 책임이다.

## 공동 기준 적용 및 준비 흐름 보완 · 2026-11-25

- PR #44가 병합된 main `16e9d95107ef8ffac8c58e3b8fd30643044e7658`을 병합했다. D05 협의는 필요하지만 기준 적용 자체를 추가 승인 대기하지 않는다. 이전 절의 'PR 열림', '모든 후보 재확인', '크몽 전체 차단'은 당시 이력이다.
- 원문에 정확히 존재하고 값과 인용이 일치하는 자유 텍스트 네 항목(title, description, process, preparation)만 direct 사실·provenance와 함께 준비 값에 넣는다. 실제 문맥과 항목의 의미가 맞는지는 최종 검토와 실제 모델 평가가 필요하다. 원문 불일치, 문맥이 추가된 인용, 선택지·복합 데이터는 자동 확정하지 않는다. 최종 승인 단계는 그대로다.
- 사용자가 명시적으로 VAT 포함 계약 필드를 채운 정상 3개 패키지는 더 이상 무조건 재확인하지 않는다. 가격·시간 등 추출된 원문 후보가 입력과 다르면 충돌 차단한다. 인용에 VAT 별도/불포함/제외가 명시돼 있어도 VAT 포함 입력과 충돌 처리한다. 원문만 있는 가격은 패키지나 VAT 포함 값으로 자동 생성하지 않는다. 모델이 원문이나 VAT 표현을 인용하지 못한 경우의 탐지 성능은 미검증이며 실제 모델 평가가 필요하다.
- R03의 실제 Coordinator와 합성 I2를 연결해 원문 제목의 준비, 원문과 상충하는 수정의 `FACT_CONFLICT` 및 기존 revision 보존, 모델 실패 저장을 확인했다. 부모 패키지 답변 뒤 중첩 수정 시 다른 패키지 정보 보존 문제는 재현 상태이며 `unsupported`와 `ready=false`로 멈춘다. R03과 D05 처리 방식을 협의해야 한다.
- R01 방향은 OpenAI API 후보 모델을 같은 합성 입력·품질 기준으로 비교하고 비용을 평가하는 것이다. R01이 실험 접근·예산을 준비 중이므로 실제 호출과 모델 선택은 아직 하지 않았다. OpenAI 응답·거절 시험은 가짜 HTTP다. 동기 호출 제한시간·늦은 revision 폐기는 R03과 실제 연결 검증 전이다.
- `uv run --locked --all-groups --python 3.12 python dev.py test r02-preparation`: 합성 단위·연동 시험 32개 및 별도 bootstrap replay 통과. 실제 모델/플랫폼이나 AT-01·T5-08·T6-02 전체 제품 gate 통과를 의미하지 않는다.
- `uv run --locked --all-groups --python 3.12 python dev.py test r03-app`: R03 독립 시험 191개 및 bootstrap replay 통과. R02 실제 모델 provider의 timeout·late revision 통합 시험을 대신하지 않는다.

## 실제 모델 합성 실험 및 추가 안전 보완 · 2026-11-25

- PR #49·#50을 main에 반영한 뒤 `094e4d2c5dd3fbb8e9c9352296f87d90cd659308`에서 후속 작업했다. 사용자 제공 키를 보호된 임시 입력으로 받아 OpenAI Responses API에 고정 합성 텍스트만 전송했다. 시험 후 임시 키 파일은 삭제했다. 실제 플랫폼·개인정보는 사용하지 않았다.
- `model_compare.py --run`은 명시적으로만 실행하며 같은 합성 5개 사례(명시 제목, 가격 미제공, 가격 후보 충돌, VAT 별도, 숨고 정보 누락)를 두 모델에 각각 1회 보낸다. 성공·실패·오류, API 응답 토큰 수와 경과 시간을 저장한다. 하나의 소규모 관측으로 운영 모델을 확정하거나 전체 제품 품질로 일반화하지 않는다.
- 반복 실험 중 모델이 제목 라벨이 없는 본문을 제목으로 제안하는 사례가 관측돼, 원문에 등장한다는 사실만으로 자동 반영하지 않고 인접한 명시적 항목 라벨을 요구하도록 보완했다. 별칭 가격은 근거 후보로만 취급하며, 입력한 패키지가 있을 때 원문에 VAT 별도나 복수 금액이 드러나면 모델이 누락해도 확인을 요구한다. 이 제한적 규칙이 모든 표현을 찾는다는 보장은 없다.
- 최종 후보의 5개 사례 각 1회 관측: `gpt-6-luna` 3개 통과·2개 `RUNTIME_ERROR`, `gpt-5.6-luna` 4개 통과·1개 `RUNTIME_ERROR`. 양쪽 모두 가격 충돌 사례에서 오류가 발생해 모델 선택·AC1 완료를 보류한다. 각 모델은 입력 5,071 토큰을 썼고 출력은 각각 2,155·1,281 토큰이었다. 이는 마지막 10회 호출의 사용량이며 앞선 실험·진단이나 실제 청구액의 합계가 아니다.
- 별도 I2 단위 시험에서는 부모 패키지 전체와 하위 수정이 **동시에 입력으로 제공되는 경우** 수정한 값만 바꾸고 형제 패키지 및 입력 원본을 보존한다. 현재 R03은 중첩 수정 시 부모 답변을 제거하므로 이 조건이 충족되지 않는다. 기존 통합 경계는 여전히 차단되고 D05 협의가 필요하다.
- 독립 `r02-preparation` 합성 시험 44개와 bootstrap replay 및 담당 영역 변경 검사를 통과했다. 실제 모델 평가 결과는 실패를 포함하며, timeout·late revision, 완전한 가격·단위·VAT 검증, AT-01·T5-08·T6-02, 전체 제품 수용 및 12/4 인계는 미완료다.
- 참조: [GPT-6 Luna](https://developers.openai.com/api/docs/models/gpt-6-luna), [GPT-5.6 Luna](https://developers.openai.com/api/docs/models/gpt-5.6-luna), [구조화 출력](https://developers.openai.com/api/docs/guides/structured-outputs). 비용은 실제 사용량과 해당 계정의 청구 조건에 따라 달라진다.

## D05 R03 협의 제안 · 2026-11-25

- 목표: H5 부분 수정에도 삭제 의도가 없는 패키지와 기존 facts/provenance를 보존하고 원본 충돌·오류 시 기존 revision을 잃지 않는다. 제안이며 R03 합의·실제 결합 전이다.
- 권장: 기존 I2 계약을 유지하고 R03이 기존 `/packages` 부모 답변과 새 leaf 답변을 함께 I2에 전달한다. R02는 복사한 부모에 leaf만 적용하고 전체 결과를 반환한다. `/packages`가 없는 leaf는 추측하지 않고 `unsupported` blocking으로 반환한다. R03은 지원 불가한 부분 수정 또는 패키지 누락을 기존 revision/preparation/answers를 유지하며 거부하는 방식을 검토한다. 변경이 어렵다면 H5에서 기존 부모를 정확히 보존한 전체 `/packages` 답변으로 정규화하는 대안을 비교한다.
- 사례 A: 부모 패키지 3개가 있고 `/packages/0/amount_vat_included_krw`만 수정하면 나머지 2개와 수정하지 않은 필드, facts/provenance가 그대로인지 검증한다. 사례 B: 원문과 수정 금액이 충돌하면 해당 leaf `conflict`·blocking을 반환하고 R03은 `FACT_CONFLICT`로 매핑해 이전 revision을 유지한다. 부모가 없는 leaf도 조용히 일부만 저장하지 않는다.
- timeout/동시성 권장: 30초는 현재 추출기의 시험 설정으로만 제안하고 운영값은 측정 후 정한다. R02는 timeout을 `MODEL_UNAVAILABLE`로 안전하게 전달한다. R03은 호출 시작 revision을 기준으로 종료 후 CAS해 오래된 결과를 버린다. H4 신규 요청의 model_unavailable 이슈 저장과 H5 실패 시 이전 preparation/answers 보존을 어떻게 함께 표현할지는 R03과 실제 응답·저장 예제로 확정한다. timeout이 원격 모델 작업 자체를 취소한다고 가정하지 않는다.
- 완료 기준: 두 담당 구현을 실제로 연결한 정상 수정, 충돌, 부모 부재, timeout, 다른 revision의 선행 저장, 늦은 결과 미반영 시험과 커밋·재현 명령을 함께 기록한다. 현행 mock-only·공통 스키마를 바꾸지 않으며, 변경이 불가피할 때만 R01에 근거와 영향을 전달한다.

## R01 리뷰 반영 및 자기 성찰 후보 · 2026-11-25

- 지원하지 않는 모델 필드가 있으면 임의 내용을 출력하지 않고 `unsupported`로 차단하되, 정상 후보의 사실·근거는 보존한다. 원문 숫자가 같은 것만으로 금액·분·회·일을 동일시하지 않도록 숫자 바로 옆 단위를 요구한다. 단위가 없거나 다르면 원문 후보를 확정하지 않고 차단한다. 라벨 문맥과 VAT 별도/가격 대안에 대한 합성 반례를 보강했으며 모든 자연어 표현을 포괄한다고 주장하지 않는다.
- `BoundedReflectionExtractor`는 명시 주입되는 **미채택 실험 후보**다. 근거가 있는 후보의 지원 불가 필드만 교정기에 한 번 제안하고, 원래 후보의 값·인용을 추가·삭제·변경하는 수정은 받아들이지 않는다. 원본 누락·충돌은 보정하지 않으며 결과는 기존 PREP 검증을 다시 통과해야 한다. 실제 모델/API나 앱에는 자동 연결하지 않는다.
- 가짜 추출기·교정기 A/B에서 유효 근거 보존, 형식 교정 1회 제한, 값·인용 변경 거절, 원본 가격 충돌 보존, 모델 timeout 차단을 시험했다. 이는 합성 코드 시험이며 실제 모델 자기 성찰 A/B 결과나 DLV-06 완료가 아니다.
- 최신 main `089b8a4` 적용 후 `uv run --locked --all-groups --python 3.12 python dev.py test r02-preparation`에서 55개 및 bootstrap replay 통과, `dev.py check-changes r02-preparation --base 089b8a4` 통과. 실제 모델 재시험은 R01에 제안한 비용·사례 검토 전 실행하지 않았다.

## 후속 실험 자료와 deadline 후보

- [실험·비용 제안 원본](https://github.com/ik-e/chaja-you/blob/codex/task049-model-run-record/docs/artifacts/planning/R02-TASK-049-EXPERIMENT-20261125.json)에 고정 합성 사례 10개, 2모델×2회(최대 40호출), 정답·안전 기준, 추정 비용과 중단 조건을 제시했다. 입력·사례는 `fixtures/source/model-evaluation-cases.json`에 고정하고 SHA-256을 확인한다. 시험 도구의 $0.20은 **제안된 추정액 중단 기준**이며 실제 청구의 하드 상한이나 승인된 예산이 아니다. 추가 실제 호출은 검토 대기 중이다.
- `DeadlineExtractor`는 명시 주입용 후보로, 설정한 시간이 지나면 `TimeoutError`를 반환해 PREP의 `MODEL_UNAVAILABLE`로 연결한다. 느린 원격 호출을 취소한다고 가정하지 않고, wrapper당 미완료 worker를 하나로 제한하며 늦은 결과는 다음 호출에 재사용하지 않는다. 가짜 지연/후속 호출 테스트는 통과했다. 앱 조립과 H4/H5 저장·revision CAS는 R03과 공동 시험 전이다. 운영 timeout은 미확정이다.
- R03은 부모·leaf 동시 전달, unsupported 시 기존 상태 보존, H4 실패 이슈 저장 및 H5 실패 상태 보존을 제안하고 담당 구현을 준비 중이다. `FACT_CONFLICT` HTTP 409라는 전달 내용은 현재 고정 계약·R03 구현의 422와 달라 422 유지안을 전달했다. 실제 구현·공동 시험 전 완료로 보지 않는다.
- `PYTHONPATH=.:src .venv/bin/python tests/modules/preparation/d05_integration_probe.py`는 R02 실제 provider와 R03 `089b8a4` 조합의 별도 안전 통합 probe다. 최초 관측: 5개 중 늦은 revision 미덮어쓰기 1개 통과, 부분 수정 패키지 누락 1개 오류, 원문 충돌·부모 부재·H5 timeout 시 기존 상태 보존 3개 실패. 이는 현재 알려진 미완료 경계이며 독립 R02 CI의 성공으로 감추지 않는다. R03 수정 SHA 반영 후 같은 명령을 재실행한다.

### 2026-12-03 크몽 MOCK 회당 시간 인계

| 범위 | 준비 모듈 | v0.3 소비 계약 |
| --- | --- | --- |
| 요금제 전체 오류 | `issues[].field = /packages` | `field_key = platform.packages`, `field_path = /packages` |
| 특정 요금제의 회당 시간 오류 | `issues[].field = /packages/{index}/minutes_per_session` | `field_key = platform.packages`, `field_path`에 원본 경로를 유지. `blocking = true`, `gate = INFORMATION` |
| 회당 60분 보존 | 준비 결과 `ready = false`, 회당 60분 유지, “회당 수업 시간을 확인해 주세요.” | 해당 인덱스의 시간 칸 옆에 문구를 표시. 사용자가 수정하기 전까지 입력을 유지. |

PR #79의 R02 독립 MOCK 검증 범위다. 이 표는 요금제 오류 전달에 한정한다. 저장본에서 `source.raw_text`와 구조화 답변을 만드는 전체 계약은 동일 합성 요청·결과를 확인한 뒤 합의한다. 자료 필수 시나리오에는 빈 `asset_refs`로 준비 완료를 판정하지 않는다.
