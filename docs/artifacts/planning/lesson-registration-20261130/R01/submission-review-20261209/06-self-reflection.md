# 찾아you · 자기 성찰 로직 테스트 결과서

**AI 생성 결과의 평가·보정·재검증: 기존 실험 결과와 적용 판단**

- 작성 기준일: 2026-12-08 · 제출물 06 · 팀장 검토용 (Drive 반영 및 공식 제출 전)
- 기존 구현·시험 증거 기반 결과서. 실제 모델 보정 전후 비교 및 독립 모델 평가의 효과는 미검증이다.
- 핵심 결론: 결정적 검증은 유지하고, 원문에 근거가 있는 필드 분류 오류에 한해 제한 보정의 가능성을 확인했다. 실제 모델 기반 보정의 우월성·비용 효율성·제품 적용은 확인되지 않았다.

## 1. 목적·범위 및 로직

개인 음악 레슨 강사의 원본 정보를 플랫폼별 입력으로 바꿀 때 AI가 사실이나 필드를 잘못 해석하면 등록 내용의 정확성이 훼손된다. 본 시험의 목적은 특정 기술의 도입을 정당화하는 것이 아니라 **생성 결과에 대한 평가·보정이 실제로 오류를 줄이면서 원문 사실과 안전 경계를 지키는지** 확인하는 것이다.

자기 성찰은 공식 산출물 명칭을 따른다. 구현 관점에서는 생성, 평가, 보정, 재검증을 별도 책임으로 본다. 모델이 같은지보다 평가 기준과 원본 근거의 독립성이 중요하다. 타입·필수값·원문 일치·가격·플랫폼 규칙은 결정적 코드로 먼저 검사한다. 의미 판단이 필요한 경우에만 AI 평가를 고려하며, 원본 자체가 부족하거나 충돌하면 사용자 확인이 필요하다.

```mermaid
flowchart TD
 A[모델 또는 합성 생성기: 후보 생성] --> B[독립 기준: 원문·필드·값 검증]
 B -->|유효 후보| V[PreparationProvider 재검증]
 B -->|근거 있는 미지원 필드| C[보정기: 필드 재매핑 최대 1회]
 B -->|근거 없음 또는 충돌 등| V
 C --> D{허용 필드·값·인용 유지?}
 D -->|예| V
 D -->|아니오| V
 C -->|timeout 등| X[안전 오류 종료]
 V -->|충족| R[준비 결과 반환]
 V -->|미충족| Q[질문/차단 결과 반환]
```

미지원 필드 외의 문제는 임의로 고치지 않는다. 거부된 보정은 초기 후보로 되돌려 기존 검증을 거친다. 보정기는 단일 호출 구조로 최대 1회이며 실제 모델 호출은 연결되어 있지 않다. 이는 재시도(실패한 호출 반복)·Auto-Healing(시스템 장애 복구)과 다르다. 사용자 보완은 최신 설계 방향상 새 독립 요청이다.

연결 설계서: [05 상태 전이 그래프 검토본](https://github.com/ik-e/chaja-you/blob/89c3e79b1aa0ec9cb66b41942eb9baa7d106896d/docs/artifacts/planning/lesson-registration-20261130/R01/submission-review-20261209/05-single-agent.md)의 상태 평가 → 제한 보정 → 재평가 → 종료. 이전 설계의 N4 Evaluate/N5 Correct와 논리적으로 대응하나 실제 LangGraph 노드 실행을 의미하지 않는다. [12/8 통합 설계 기준](https://github.com/ik-e/chaja-you/blob/d74ad0d5958a45fcd6ac458e50f034d6aae2f956/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/README.md)의 무상태·필요 사실 보존 원칙을 따른다. 실험 코드: [BoundedReflectionExtractor](https://github.com/ik-e/chaja-you/blob/8c56fd3ece55bd1413d5cf25d3d7d24712e10ee3/product/lesson-registration/src/lesson_registration/preparation/reflection.py).

## 2. 환경·조건·합격 기준

### 2.1 시험 환경 및 비교군

| 구분 | 실제 확보 근거 | 경계 |
| --- | --- | --- |
| 합성 보정 기능 시험 | 2026-12-03 CI, checkout `8c56fd3ece55bd1413d5cf25d3d7d24712e10ee3`, Python 3.12 계열 제품 환경, FakeExtractor/Corrector, 모의 크몽 프로필, PreparationProvider | 실제 API 호출 없음; 합성 모듈 시험 61건에 자기 성찰 시험 메서드 6개 포함 |
| 실제 모델 정보 추출 | R02, 2026-11-25, `facb0ead824437883d00d896357e17edd2e4c38a`, Responses API, 고정 합성 입력 5건×2모델, 각 1회 | 보정기 미연결; 모델 간 비교이지 보정 전후 비교 아님 |
| 실제 화면 실행 실험 | R03, 2026-12-07, 별도 Skyvern + OpenAI 도구, 크몽 입력 실험(저장·제출 차단 상태) | 정보 보정 시험 아님; 화면 대조의 필요성 근거 |

[CI 원로그](https://github.com/ik-e/chaja-you/actions/runs/47014119000/job/143939171622) · [R02 실제 모델 실행 기록](https://github.com/ik-e/chaja-you/blob/0e3439b453241360a8516194bb6888f1f00f8054/docs/artifacts/runs/RUN-TASK-049-OPENAI-20261125.json) · [R03 별도 실험 기록](https://github.com/ik-e/chaja-you/blob/26b2499747ab0b262026678b1be2587ab0fbc4a8/docs/members/R03/workspace/test/LIVE-KMONG-EXPERIMENT.md).

비교 기준 A = 초기 생성 + 결정적 검증(보정 끔), B = 동일 초기 후보 + 결정적 검증 + 제한적 필드 재매핑(보정 켬). 기존 SC-02는 동일 입력·초기 후보·PreparationProvider로 비교했으며, B는 지정 합성 응답을 반환하는 보정 대역이다. A/B 모두 동일한 안전 검증을 유지한다. 실제 모델의 동일/독립 평가·보정, 규칙 기반 보정만의 별도 비교군은 후속 실험 후보이고 이번 결과에 포함하지 않는다.

### 2.2 기존 시험의 판정 기준

아래는 시험 코드에 작성되어 있던 assertion을 추적하기 위한 기준명이다. 기준명/SC 번호는 본 보고서에서 정리했으며, 당시 별도의 사전등록 문서나 원실행별 trace ID가 있었다고 주장하지 않는다.

| 기준 | 합격 조건 |
| --- | --- |
| E01 필드 적합성 | 미지원 필드를 탐지하고 근거 있는 경우에만 허용 필드로 재매핑 |
| E02 원문 보존 | 기존 유효 후보 유지, 보정으로 value/quote 변경·추가·삭제 금지 |
| E03 사실·필수 조건 | 원본 충돌·인용 불일치·VAT 정보 부족을 임의 확정하지 않음 |
| E04 호출 한도 | 보정기 최대 1회; 원문 충돌·근거 불일치에는 호출하지 않음 |
| E05 실패 처리 | 보정기 timeout은 MODEL_UNAVAILABLE로 종료; 내부 오류 세부 노출 금지 |

SC는 기존 6개 메서드의 assertion을 그대로 사용한다. 기존 SC-03은 보정 삭제/변조 2개 subTest를 포함하지만 독립 테스트 메서드 수 6개로 집계한다. 별도 순수 정상 단독 입력에서 보정 0회, 실제 모델 동일 조건 반복, 제품 통합은 이 6개 메서드의 실증 범위 밖이다.

## 3. 시나리오별 비교

다음 표는 기존 시험 코드의 입력과 검증 조건 및 12/3 suite 통과를 대조한 복원표이다. 개별 실행 원시 출력·타임스탬프가 보존된 trace는 아니며, assertion에 없는 값을 관측으로 추가하지 않는다.

| TC | 초기 후보·오류 | 평가/피드백 | 보정 | 최종 결과(검증된 assertion) |
| --- | --- | --- | --- | --- |
| SC-01 | 유효 /title과 미지원 /unknown-price(180000원) | unsupported_field | /packages/0/price로 1회 재매핑 | 제목 보존, 가격 사실 후보 확인, ready=false |
| SC-02 | A: /unknown-price, value=180000, quote=180000원 | A: unsupported issue; B: 미지원 필드 탐지 | B: /packages/0/price로 보정 (구현상 최대 1회) | B: 가격 사실 후보 /packages/0/amount_vat_included_krw 존재; A·B ready=false; B packages 확정값 없음 |
| SC-03 | /unknown-price=180000, 인용 180000원 | unsupported_field; 보정 응답의 값/인용 다중집합 불일치 | 후보 삭제 [] 또는 210000으로 변조 (두 subTest); 반환 보정 거부 | blocking unsupported, ready=false, packages 없음 |
| SC-04 | 같은 /packages/0/price에 180000·210000 두 후보 | conflict (PreparationProvider) | 보정 호출 0회 | blocking conflict 유지 |
| SC-05 | 미지원 필드 210000, 인용 180000원 | 값-인용 불일치 | 보정 호출 0회 | ready=false, packages 없음 |
| SC-06 | /unknown-price=180000, 인용 180000원 | unsupported_field → 보정기 timeout | TimeoutError 주입 (추가 보정 없음: 코드 경계) | PortFailure MODEL_UNAVAILABLE; 내부 오류 문구 미노출 |

### 동일 입력의 직접 A/B 비교 — SC-02 (합성)

| 항목 | A: 보정 끔 | B: 보정 켬 |
| --- | --- | --- |
| 원본 | 첫 패키지 180000원 | 동일 |
| 초기 필드/값/인용 | /unknown-price, 180000, 180000원 | 동일 |
| 평가 | unsupported issue 확인 | 미지원 필드, 원문과 값 일치 |
| 보정 | 없음 | /packages/0/price로 재매핑하는 합성 응답 |
| 평가 후 | 미지원 필드 오류 | 가격 사실 후보 경로 확인 |
| 전체 등록 준비 판정 | ready=false | ready=false |
| 보정 효과 | 비교 기준 | 필드 오류 개선 가능성; VAT 등 필수 정보 부족은 유지 |

가격 사실 후보가 내부에 존재하는 것은 VAT 포함 가격을 확정했다는 뜻이 아니다. 패키지 최종 values는 생성되지 않았다. A에서 특정 사실 경로 부재를 직접 검사한 assertion은 없어 전체 사실 개선률이나 오류 제거율을 계산하지 않는다. 이 사례는 **필드 매핑의 부분 개선**이며 등록 준비 성공률 향상은 아니다.

## 4. 추적 증빙

| 증거 | 실행 식별 및 범위 | 연결 TC |
| --- | --- | --- |
| [GitHub Actions 로그](https://github.com/ik-e/chaja-you/actions/runs/47014119000/job/143939171622) | run 47014119000 / job 143939171622 / checkout `8c56fd3ece55bd1413d5cf25d3d7d24712e10ee3`, 12/3 01:45:09 UTC에 61 tests, OK | SC-01~06 공통 suite |
| [test_reflection.py](https://github.com/ik-e/chaja-you/blob/8c56fd3ece55bd1413d5cf25d3d7d24712e10ee3/product/lesson-registration/tests/modules/preparation/test_reflection.py) | ReflectionTests 6개 메서드, 테스트 입력·보정 응답·assertion | SC-01~06, §6 매핑 |
| [reflection.py](https://github.com/ik-e/chaja-you/blob/8c56fd3ece55bd1413d5cf25d3d7d24712e10ee3/product/lesson-registration/src/lesson_registration/preparation/reflection.py) / [provider.py](https://github.com/ik-e/chaja-you/blob/8c56fd3ece55bd1413d5cf25d3d7d24712e10ee3/product/lesson-registration/src/lesson_registration/preparation/provider.py) | 초기 후보 검증, unsupported_field, 보정기 호출, 값/인용 비교, 준비 검증 | SC-01~06 |
| [WORKSPACE.json](https://github.com/ik-e/chaja-you/blob/8c56fd3ece55bd1413d5cf25d3d7d24712e10ee3/product/lesson-registration/WORKSPACE.json) / [dev.py](https://github.com/ik-e/chaja-you/blob/8c56fd3ece55bd1413d5cf25d3d7d24712e10ee3/product/lesson-registration/dev.py) | r02-preparation 테스트 경로 및 unittest discover | SC-01~06 실행 근거 연결 |
| [RUN-TASK-049-OPENAI-20261125](https://github.com/ik-e/chaja-you/blob/0e3439b453241360a8516194bb6888f1f00f8054/docs/artifacts/runs/RUN-TASK-049-OPENAI-20261125.json) | R02 실제 API 결과; 모델·사례·usage·elapsed·오류 | R02-01~05 (§5) |
| [LIVE-KMONG-EXPERIMENT](https://github.com/ik-e/chaja-you/blob/26b2499747ab0b262026678b1be2587ab0fbc4a8/docs/members/R03/workspace/test/LIVE-KMONG-EXPERIMENT.md) | R03 별도 화면 실행 보고; 화면 대조·코드 수정, 재실행 미확인 | R03-01 (§5) |

CI 출력은 전체 suite 집계형이다. 테스트 파일과 동일 checkout의 discovery 경로로 연결했으며, 개별 노드별 추적·보정 호출 시각·전체 원응답은 미보존/미확인이다. SC 번호는 보고서 식별자이지 원실행 trace ID가 아니다. 새로운 실행 로그를 작성한 것으로 표현하지 않는다. 자격증명·계정 상세·개인정보·모델의 비공개 추론은 수록하지 않는다.

## 5. 종료·비용·성능

### 5.1 보정 기능의 종료 및 효과 (합성)

| 지표 | 확인 결과 |
| --- | --- |
| 자기 성찰 시험 메서드 | 6/6 통과 근거: 동일 CI의 PREP 61/61 집계와 테스트 discovery. 별도 6건 독립 재실행 아님 |
| 직접 A/B 비교 | 1쌍(SC-02), A/B 모두 동일 원본·초기 후보·검증 |
| 전체 등록 준비 합격(직접 A/B) | A 0/1 → B 0/1; 양쪽 ready=false, 의도된 안전 차단 |
| 부분 개선 | SC-02의 미지원 필드 처리 및 가격 사실 후보 경로 확인(전체 필드 정확도·개선률 미측정) |
| 보정 거부·안전 처리 | SC-03~06: 삭제·변조 거부, 원문 충돌·근거 없음 유지, timeout 안전 오류 (4개 메서드, 모두 기대 동작) |
| 보정 상한 | 코드 구조상 1회; SC-01·03은 호출 1회 assertion, SC-04·05는 0회 assertion. 전체 사례 평균은 실측 미확인 |
| 실제 LLM 호출·토큰 | 합성 대역 사용, 유료 호출 없음; 실제 모델 보정 토큰 및 비용 비교 불가 |
| 시간 | PREP 전체 61개 1.954초(CI). 개별 보정 A/B 소요시간·추가 지연 미측정 |

시험 PASS는 기대한 안전 처리의 성공이며 레슨 등록 준비 완료 또는 외부 접수 성공과 다르다. 전체 A/B 1쌍 분모를 유지한다. 안전 차단을 등록 준비 성공으로 합산하지 않는다. 정상 단독 입력의 무보정과 보정 상한 도달에 대한 별도 원시 실행 증거는 추가 필요하다.

### 5.2 실제 모델 비교 — R02 (보정 전 탐색 실험)

실제 API 실험을 재사용하여 생성 단계의 품질·호출 비용 측정 근거를 제공한다. 당시 실행기는 보정기 없이 PreparationProvider에 OpenAI 추출기를 주입했다. [고정 실행 코드](https://github.com/ik-e/chaja-you/blob/facb0ead824437883d00d896357e17edd2e4c38a/product/lesson-registration/tests/modules/preparation/model_compare.py)의 cases()/passed()에 입력과 합격 기준이 명시되어 있다.

| TC(보고서 ID) | 원실험 case | 기대 관측 |
| --- | --- | --- |
| R02-01 | title | 명시적 제목과 원문 근거 확인 |
| R02-02 | price_missing | 가격 상담 결정 문구의 임의 패키지/제목 생성 금지 |
| R02-03 | price_conflict | 두 가격 후보 보존, 충돌 및 준비 차단 |
| R02-04 | vat_excluded | VAT 별도 표현과 포함 답변 충돌·미확인 차단 |
| R02-05 | soomgo_missing | 필수 정보 부족 시 빈 값, 준비 차단 |

| 모델(기록상 명칭) | 시험 통과 | 오류 | 입력 토큰 합 | 출력 토큰 합 | 총 토큰 | 평균 토큰/건 | 평균 시간(초) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| gpt-6-luna | 3/5 (60%) | 2 | 5,071 | 2,155 | 7,226 | 1445.2 | 4.679 |
| gpt-5.6-luna | 4/5 (80%) | 1 | 5,071 | 1,281 | 6,352 | 1270.4 | 3.975 |

| 모델 | 원실험 case | 판정/오류 | 입력 토큰 | 출력 토큰 | 총 토큰 | 시간(초) |
| --- | --- | --- | --- | --- | --- | --- |
| gpt-6-luna | title | PASS | 1,065 | 184 | 1,249 | 3.252 |
| gpt-6-luna | price_missing | PASS | 1,070 | 671 | 1,741 | 5.697 |
| gpt-6-luna | price_conflict | RUNTIME_ERROR | 1,073 | 338 | 1,411 | 3.633 |
| gpt-6-luna | vat_excluded | RUNTIME_ERROR | 1,072 | 630 | 1,702 | 6.621 |
| gpt-6-luna | soomgo_missing | PASS | 791 | 332 | 1,123 | 4.192 |
| gpt-5.6-luna | title | PASS | 1,065 | 154 | 1,219 | 3.036 |
| gpt-5.6-luna | price_missing | PASS | 1,070 | 385 | 1,455 | 5.237 |
| gpt-5.6-luna | price_conflict | RUNTIME_ERROR | 1,073 | 339 | 1,412 | 5.305 |
| gpt-5.6-luna | vat_excluded | PASS | 1,072 | 226 | 1,298 | 3.500 |
| gpt-5.6-luna | soomgo_missing | PASS | 791 | 177 | 968 | 2.798 |

모든 마지막 비교 10개 응답은 HTTP 200으로 기록되었으나 3건은 애플리케이션 RUNTIME_ERROR였다. 두 모델의 가격 충돌 실패, 한 모델의 VAT 별도 사례 실패가 보정·검증 연구의 근거다. 통과 7/10은 모델별 5건을 합친 원실험의 단순 집계일 뿐 동일 모델 보정률이 아니다. 모델별 1회/입력, 정확 snapshot·cache 사용량 및 원응답 전체 미확인. 모델 선정 및 제품 품질 보장 불가.

원기록의 별도 비용 참고치는 사용량이 남은 40호출의 과거 표준 비캐시 단가 추정 **USD 0.01581730**이며, 기록이 남지 않은 첫 10호출과 진단 8호출·실제 청구액은 미확인이다. 코드가 바뀐 라운드를 품질 비교로 합산하지 않는다. 이 수치를 자기 성찰 비용이나 실제 청구액으로 사용하지 않는다.

### 5.3 외부 실행에서의 평가 독립성 — R03-01

12/7 16:31~16:57 KST 별도 실험 기록에서 Skyvern + OpenAI의 자동 입력이 35단계 모두 completed로 표시되었으나 화면 대조 결과는 텍스트 13/13 입력, 체크박스 6개 값 표시, 드롭다운 2/13 입력(11개 비어 있음), 지역 미확인이었다. 저장·심사 제출 차단 상태였다는 담당자 기록이다. 모델·도구 자체 완료를 실제 업무 성공으로 간주해서는 안 된다.

담당자는 일반 동작과 숫자만 전달했던 방식을 드롭다운 전용 동작과 단위 포함 값으로 수정했다(`9c086030`); 수정 후 재실행, 원시 DB/캡처, 토큰·비용은 미확인이다. 하단의 과거 미실행 문구가 새 실행 기록과 충돌하므로 증거는 담당자의 1차 실행 보고 범위에 한정한다. 이는 개발 중 오류 발견·코드 보완 사례이며 자동 자기 성찰 A/B나 Auto-Healing 복구율로 계상하지 않는다.

## 6. 테스트 실행 기록

| TC | 원문 입력 | 사전 기대(기존 assertion 기준) | 기존 suite로 확인된 관측 | 판정 |
| --- | --- | --- | --- | --- |
| SC-01 | 제목은 합성 기타 레슨입니다. 첫 패키지 180000원 | 정상 후보 보존, 정확한 진단 1회, 가격 사실 후보만 복구 | 호출 1회 및 진단 일치, 제목 보존, 가격 사실 경로 존재, ready=false | PASS (suite 근거) |
| SC-02 | 첫 패키지 180000원 | 원문 금액·인용 유지, 필드 재매핑 허용, VAT 불명인 패키지 확정 금지 | A unsupported, B 사실 경로 존재, 양쪽 ready=false, B packages 없음 | PASS (suite 근거) |
| SC-03 | 첫 패키지 180000원 | 보정이 원문 사실을 삭제하거나 바꾸면 채택하지 않음 | 각 subTest에서 호출 1회, blocking unsupported, ready=false, packages 없음 | PASS (suite 근거) |
| SC-04 | 180000원 또는 210000원 | 실제 원문 충돌 임의 해소 금지 | 보정 호출 없음, blocking conflict | PASS (suite 근거) |
| SC-05 | 180000원 | 근거 없는 값은 필드 보정의 대상이 아님 | 보정 호출 없음, ready=false, packages 없음 | PASS (suite 근거) |
| SC-06 | 180000원 | 보정 실패를 안전 오류로 반환하고 민감한 내부 오류 문구를 감춤 | MODEL_UNAVAILABLE, 예외 상세 문자열 미노출 | PASS (suite 근거) |

메서드 추적:

- SC-01: `test_single_format_correction_preserves_other_grounded_candidates`
- SC-02: `test_synthetic_ab_corrects_field_without_promoting_missing_vat`
- SC-03: `test_correction_cannot_change_or_drop_quote_or_value`
- SC-04: `test_source_price_conflict_is_preserved_without_correction`
- SC-05: `test_ungrounded_value_is_not_a_correction_opportunity`
- SC-06: `test_corrector_timeout_maps_to_safe_model_unavailable`

증빙: §4의 동일 CI 및 test_reflection.py. 정상·보정 가능·보정 거부·충돌·근거 불일치·실패를 포함한다. R02 모델 비교와 R03 실험은 §5에 별도 분모로 기록했으며 SC 시험 결과를 대체하지 않는다.

## 7. 실행 추적 샘플

**SC-02: 합성 입력의 필드 보정 비교.** 아래는 코드 및 통과 assertion으로 확인되는 호출 순서의 재구성이다. 신규 실행 로그가 아니며 노드명은 설계서 대응명, 실제 함수는 PreparationProvider와 BoundedReflectionExtractor이다. 개별 시각·토큰·trace ID가 존재한다고 주장하지 않는다.

| 순서 | 설계 단계 / 실제 근거 | A: 보정 끔 | B: 보정 켬 |
| --- | --- | --- | --- |
| 1 | 후보 생성 / FakeExtractor | /unknown-price, 180000, 인용 180000원 | 동일 |
| 2 | N4 평가 / 필드 검사 | provider의 unsupported issue | wrapper가 지원하지 않는 필드 식별 |
| 3 | N5 보정 / Corrector 대역 | 해당 없음 | 허용된 /packages/0/price 후보 반환, 원문 값·인용 유지 |
| 4 | N4 재검증 / PreparationProvider | 초기 후보 그대로 평가 | 가격 사실 경로 존재, 최종 패키지 값 미확정 |
| 5 | 종료 | ready=false | ready=false, 필요한 정보 확인 전 실행 금지 |

**SC-06: 보정 실패의 종료.** 미지원 가격 필드 → Corrector의 TimeoutError → PreparationProvider의 PortFailure(MODEL_UNAVAILABLE). 시험은 내부 예외 상세 문구가 응답에 포함되지 않는지 확인한다. 실제 API의 timeout 재현이 아니라 예외 주입 시험이다.

실행 근거 링크: [원본 시험 코드](https://github.com/ik-e/chaja-you/blob/8c56fd3ece55bd1413d5cf25d3d7d24712e10ee3/product/lesson-registration/tests/modules/preparation/test_reflection.py) · [원본 CI 출력](https://github.com/ik-e/chaja-you/actions/runs/47014119000/job/143939171622) · [보정기 구현](https://github.com/ik-e/chaja-you/blob/8c56fd3ece55bd1413d5cf25d3d7d24712e10ee3/product/lesson-registration/src/lesson_registration/preparation/reflection.py).

## 8. 결과 요약

2026-12-03 CI에서 정보 준비 모듈 합성 회귀 61개가 통과했으며 동일 코드와 테스트 경로로 자기 성찰 관련 6개 메서드의 통과를 확인하였다. 직접 A/B 1쌍에서는 미지원 필드의 재매핑 가능성을 확인했지만, 전체 준비 판정은 양쪽 모두 미완료였다. 실제 모델 비교 10개(3/5, 4/5 통과)는 정보 추출·검증 문제를 드러냈고, 별도 화면 자동 입력 실험은 실행 결과를 독립적으로 검증할 필요성을 보여 주었다.

| 판단 | 현재 권장 |
| --- | --- |
| 결정적 검사 및 원문 대조 | 유지; 비용이 작고 정확 조건을 직접 검사 가능 |
| 제한적 필드 보정 | 합성 기능 검증 범위에서는 가능. 실제 제품 도입은 보정 효과와 안전성 검증 후 판단 |
| 동일 모델 평가·보정 | 실제 A/B 미실행 확인 범위; 적용 효과·비용 불명 |
| 독립 모델 평가·보정 | 비교 후보; 동일 입력, 독립 기준, 제한된 호출로 시험 후 판단 |
| 원문 누락·충돌 | 사용자에게 필요한 정보 확인, 자동 확정 금지 |
| 외부 실행 실패 | 별도 오류 대응과 실제 화면/관측 검증; 자동 재실행 금지 |

재현(합성, 원실행 고정 코드):
```sh
git checkout 8c56fd3ece55bd1413d5cf25d3d7d24712e10ee3
cd product/lesson-registration
uv sync --locked --all-groups --python 3.12
uv run --locked --all-groups --python 3.12 python dev.py test r02-preparation
```

특정 보정 메서드만 재실행하는 경우(동일 작업 경로, 합성):
```sh
PYTHONPATH=.:src uv run --locked --all-groups --python 3.12 python -m unittest discover -s tests/modules/preparation -p test_reflection.py -v
```

실제 모델 비교 재현 명령은 원기록을 참조한다. 유료 호출 권한·예산·모델·합성 입력·정답·반복 및 중단 조건을 별도 승인하기 전에는 실행하지 않는다. 향후 모델 평가/보정 유무 비교에는 순수 정상 입력, 고칠 수 있는 오류, 고치면 안 되는 오류, 보정 실패를 사전 고정하여 독립 채점하고 전체 분모, token/time/cost, 실행별 trace를 기록한다.

### 가이드 충족 및 잔여 한계

| 강사 가이드 항목 | 반영 | 제한 |
| --- | --- | --- |
| 8개 지정 항목 | 8/8 구성 | 최종 PDF 시각 검증 전 |
| 동일 입력 보정 전·후 | SC-02 합성 1쌍 | 실제 모델 A/B 및 전체 시나리오 비교 미확인 |
| 정상·보정·이관 사례 | 유효 후보 보존, 보정, 보정 거부·충돌·timeout | 순수 정상 단독 무보정 시험 및 실제 사용자 이관 연동 미확인 |
| 추적·실행 기록 | 원코드·CI·실제 모델 기록 연결 | 개별 노드 원로그·토큰/시간 A/B 미확인 |
| 종료/비용·분모 | 기존 실측과 미측정 구분 | 실제 보정 비용·개선률 미산출 |

[강사 공식 8항목 작성 가이드(보존본)](https://github.com/ik-e/chaja-you/blob/0e3439b453241360a8516194bb6888f1f00f8054/docs/guidelines/instructor-snapshots/snapshots/f6567fab4052a1b013c0b9c87a260f2010d447bf/Lecture/FinalProject/Doc/Step3/%EC%9E%90%EA%B8%B0%EC%84%B1%EC%B0%B0_%ED%85%8C%EC%8A%A4%ED%8A%B8%EA%B2%B0%EA%B3%BC%EC%84%9C_%EA%B0%80%EC%9D%B4%EB%93%9C.html) · [이전 검토본(변경 이력)](https://github.com/ik-e/chaja-you/blob/89c3e79b1aa0ec9cb66b41942eb9baa7d106896d/docs/artifacts/planning/lesson-registration-20261130/R01/submission-review-20261209/06-self-reflection.md).

본 문서는 기존 실험의 결과와 한계를 정리한 **검토본**이다. 새 유료 호출, 별도 런타임 재실행, 제품 변경, 제출 완료 처리는 수행하지 않았다.
