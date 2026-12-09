# 중간 발표 전 제출 6종 — 강사 가이드 체크리스트 재검증

2026-12-09 · [OUTPUT-GUIDE](https://github.com/ik-e/chaja-you/blob/5c3c1eb634870f811b98cbb05d2f732c7c126928/docs/guidelines/instructor-snapshots/snapshots/f6567fab4052a1b013c0b9c87a260f2010d447bf/Lecture/FinalProject/OUTPUT-GUIDE.md) 및 12/2 보존 원본 HTML 6종 기준. 원고는 5c3c1eb6에 고정. 정본에 없는 설계·계획·결과를 추가하지 않는다.

PASS는 원고/기존 근거에서 해당 항목의 존재와 의미를 확인한 것, PARTIAL은 일부 충족, GAP은 요구 근거/설계 부족, FIT_OPEN은 미채택 기술의 교육상 대체 인정 미확인, UNVERIFIED는 직접 검증하지 못한 항목이다. 전체 가이드·제품 수용 또는 PDF 시각 검수 PASS를 뜻하지 않는다.

| 문서 | PASS | PARTIAL | GAP | FIT_OPEN | UNVERIFIED |
| --- | ---: | ---: | ---: | ---: | ---: |
| [01-planning.md](./01-planning.md) | 6 | 4 | 0 | 0 | 1 |
| [02-wbs.md](./02-wbs.md) | 0 | 7 | 4 | 0 | 0 |
| [03-api.md](./03-api.md) | 0 | 8 | 0 | 0 | 0 |
| [04-db.md](./04-db.md) | 3 | 2 | 1 | 2 | 0 |
| [05-single-agent.md](./05-single-agent.md) | 2 | 4 | 1 | 0 | 0 |
| [06-self-reflection.md](./06-self-reflection.md) | 1 | 6 | 0 | 0 | 0 |
| 전체 52 | 12 | 31 | 6 | 2 | 1 |

## 1. 01-planning.md

[가이드 원문](https://github.com/ik-e/chaja-you/blob/5c3c1eb634870f811b98cbb05d2f732c7c126928/docs/guidelines/instructor-snapshots/snapshots/f6567fab4052a1b013c0b9c87a260f2010d447bf/Lecture/FinalProject/Doc/Step1/기획서_잘_쓰는_법.html) · [고정 원고](https://github.com/ik-e/chaja-you/blob/5c3c1eb634870f811b98cbb05d2f732c7c126928/docs/artifacts/planning/lesson-registration-20261130/R01/submission-review-20261209/01-planning.md)

| 체크 항목 | 판정 | 근거 | 잔여 |
| --- | --- | --- | --- |
| 문제를 한 문장으로 말할 수 있다 | PASS | §1 첫 문장과 부담 표 | — |
| Must 기능이 5개 이하다 | PASS | §2 상위 핵심 기능 3개 | 개별 Should/Could는 미정 |
| 타깃 사용자가 구체적인 한 사람이다 | PASS | §1 가상 개인 기타 강사 | 실제 조사 대상과 구분 |
| 요구사항마다 확인 기준이 있다 | PARTIAL | §2 F01–29 기대 출력, 공통 조건, TASK 연결 | 기능별 독립 시험 ID·합격 기준 연결 부족 |
| 수치와 주장에 근거나 출처가 있다 | PARTIAL | §1 조사와 플랫폼 근거; §3 목표 미정 | 개별 주장 전수 원천 검증 및 대표성 미확인 |
| 구성도 한 장으로 흐름이 보인다 | PASS | §1 시스템 구성 그림 | 최종 시각 검수 별도 |
| Before / After 시나리오가 있다 | PASS | §1 비교 표 | 목표와 실측 구별 |
| 성공 지표와 측정 방법이 있다 | PARTIAL | §3 원본 평가 7개 및 수치 목표 후보 6개 | 기준값·목표 및 실제 평가 미정 |
| 기존 방식과의 차이가 표로 보인다 | PASS | §1 기존 방식/범용 AI/전용 서비스 비교 | 우월성 실증 아님 |
| 일정·담당자·리스크 대응이 있다 | PARTIAL | §3 WBS 및 CP/EP 위험 대응 표 | 전체 일정·위험별 담당·영향 미정 |
| 팀 밖 사람에게 5분 설명했을 때 질문 없이 이해 | UNVERIFIED | 외부 독자 검토 미확인 | 독자 검증 필요 |

## 2. 02-wbs.md

[가이드 원문](https://github.com/ik-e/chaja-you/blob/5c3c1eb634870f811b98cbb05d2f732c7c126928/docs/guidelines/instructor-snapshots/snapshots/f6567fab4052a1b013c0b9c87a260f2010d447bf/Lecture/FinalProject/Doc/Step1/WBS_잘_쓰는_법.html) · [고정 원고](https://github.com/ik-e/chaja-you/blob/5c3c1eb634870f811b98cbb05d2f732c7c126928/docs/artifacts/planning/lesson-registration-20261130/R01/submission-review-20261209/02-wbs.md)

| 체크 항목 | 판정 | 근거 | 잔여 |
| --- | --- | --- | --- |
| 하위를 다 끝내면 상위가 끝난다 | PARTIAL | §3 TASK-066–070 의존 및 완료 조건 | 전체 100% 분해 미확정 |
| 모든 작업에 담당자가 1명이다 | PARTIAL | §3 현재 5 TASK 단일 owner | 전체 미래 배정 미정 |
| 겹치는 작업이 없다 | PARTIAL | §3 UI/API/Runtime/통합 분담 | 전체 중복 검증 불가 |
| 한 사람에게 일이 몰리지 않았다 | GAP | §3 공수·가용량 미정 | 부하 판단 불가 |
| 작업이 1~3일 크기다 | GAP | §3 현재 기간 미정; 이전 계획 일부 3일 초과 | 실제 기간 분해 필요 |
| 마감 앞에 검토 시간이 있다 | GAP | §4 마감 | 검토 시간 미정 |
| 작업 이름만으로 할 일이 보인다 | PARTIAL | §3 TASK 제목·조건 | 전체 하위 작업 및 독자 확인 미완 |
| 핵심 경로를 알고 있다 | PARTIAL | §3 066→067/068/069→070 | 전체 자원 기반 경로 미계산 |
| 테스트·문서·발표 준비가 들어 있다 | PARTIAL | §1/3/4 계획·마감·시연 검증 | 최신 전체 배정 미정 |
| 버퍼가 따로 잡혀 있다 | GAP | §3 기간 미정 | 버퍼 미확인 |
| 팀원 한 명이 갑자기 빠져도 인계가 보인다 | PARTIAL | §3 담당·선행·검증 조건 | 전체 대체 담당·인계 미정 |

## 3. 03-api.md

[가이드 원문](https://github.com/ik-e/chaja-you/blob/5c3c1eb634870f811b98cbb05d2f732c7c126928/docs/guidelines/instructor-snapshots/snapshots/f6567fab4052a1b013c0b9c87a260f2010d447bf/Lecture/FinalProject/Doc/Step2/API설계문서_작성법.html) · [고정 원고](https://github.com/ik-e/chaja-you/blob/5c3c1eb634870f811b98cbb05d2f732c7c126928/docs/artifacts/planning/lesson-registration-20261130/R01/submission-review-20261209/03-api.md)

| 체크 항목 | 판정 | 근거 | 잔여 |
| --- | --- | --- | --- |
| 구현할 API가 모두 목록 표에 있고 요구사항 ID와 연결된다 | PARTIAL | §2 목표 경로, 기존 v1 40개 상세, v2 30개 신규 후보 | 실제 등록 구성 전체·요구 연결 미확정 |
| 서버 주소·인증·오류 형식·/docs·변경 이력이 있다 | PARTIAL | §1, API 상세 목차 §2 | 운영 주소/SSO/신규 HTTP 오류 및 docs 미정 |
| 구현할 API마다 상세 명세와 필드 명세 표가 있다 | PARTIAL | §3, 기존 v1 40개, v2 6 입출력+3 입력, 105 합성 예시 기록 | 21 전체 wire 및 3 응답·8칸 완전성 부족; 표준 validator 미실행 |
| 형식 오류(422)와 권한·승인 오류(403)를 나눠 적었다 | PARTIAL | §4 기존 실제 HTTP 공통 매핑 | 목표 상태·승인 충돌 매핑 미정 |
| 202를 쓰는 API는 작업 상태·결과·실패 조회가 있다 | PARTIAL | 기존 업무/수락/조회 상세와 목표 기록 조회 후보 | 신규 수락·조회·실패 wire 미정 |
| Tool마다 성공·실패 출력과 실패 후 처리가 있다 | PARTIAL | §5 내부 호출 책임 및 Extractor 계약 | LLM 직접 Tool 미채택; 포트별 상세 연결 미완 |
| 타임아웃·재시도·중복 실행 방지 규칙이 있다 | PARTIAL | §6 자동 재시도 0·효과 보호 | 경로별 제한시간·경합 검증 미완 |
| ID 형식이 같고 필드와 DB 컬럼 대응이 분명하다 | PARTIAL | §3 식별자와 DB 내부 타입/기록 | 공개 wire 저장/응답 매핑 미정 |

## 4. 04-db.md

[가이드 원문](https://github.com/ik-e/chaja-you/blob/5c3c1eb634870f811b98cbb05d2f732c7c126928/docs/guidelines/instructor-snapshots/snapshots/f6567fab4052a1b013c0b9c87a260f2010d447bf/Lecture/FinalProject/Doc/Step2/DB스키마설계서_작성법.html) · [고정 원고](https://github.com/ik-e/chaja-you/blob/5c3c1eb634870f811b98cbb05d2f732c7c126928/docs/artifacts/planning/lesson-registration-20261130/R01/submission-review-20261209/04-db.md)

| 체크 항목 | 판정 | 근거 | 잔여 |
| --- | --- | --- | --- |
| ERD 그림과 관계 명세 표가 서로 일치한다 | PASS | §1 두 FK 및 논리 참조 | 최종 렌더 별도 |
| 모든 컬럼에 타입·제약·의미가 적혀 있다 | PASS | §2 28컬럼, DDL 링크 | 후보 물리 명세 |
| 모든 테이블에 기본키와 created_at이 있다 | PASS | §1/2 4테이블 | 후보 DDL |
| API 설계 문서와 필드명·ID 형식이 같다 | PARTIAL | §2 내부 타입 및 API | 실제 공개 wire/저장 호환 미정 |
| 벡터 차원·인덱스 연산자·임베딩 모델이 적혀 있다 | FIT_OPEN | §3 pgvector 미채택 명시 | 교육상 대체 인정 미확인 |
| 테이블마다 역할별 RLS 표가 있다 | GAP | §4 operations 기록 writer 정책 | 역할별 SQL/권한/시험 미정 |
| Redis 키 이름 규칙과 TTL이 적혀 있다 | FIT_OPEN | §5 Redis 미채택·운영 세션 미정 | 교육상 대체 인정·세션 수명 미정 |
| 문서의 SQL을 실제로 실행해 확인했다 | PARTIAL | §6 DB28 14/14, 기존 migration/PG 별도 근거 | 전체 이관/권한/성능 미실행; 이번 재실행 아님 |

## 5. 05-single-agent.md

[가이드 원문](https://github.com/ik-e/chaja-you/blob/5c3c1eb634870f811b98cbb05d2f732c7c126928/docs/guidelines/instructor-snapshots/snapshots/f6567fab4052a1b013c0b9c87a260f2010d447bf/Lecture/FinalProject/Doc/Step3/단일에이전트_상태전이그래프_설계서_가이드.html) · [고정 원고](https://github.com/ik-e/chaja-you/blob/5c3c1eb634870f811b98cbb05d2f732c7c126928/docs/artifacts/planning/lesson-registration-20261130/R01/submission-review-20261209/05-single-agent.md)

| 체크 항목 | 판정 | 근거 | 잔여 |
| --- | --- | --- | --- |
| 아홉 칸이 모두 있고 예시 값은 우리 값으로 바꿨다 | PASS | §1–9 코드 및 프로젝트 타입 | 형식 충족, 기술 충족 별개 |
| 그림·표의 전이가 서로 일치한다 | PASS | §2 그림, §8 설명용 전이 표 | 실제 StateGraph 아님 |
| 모든 노드에 성공·실패 전이, 반복에는 상한 | PARTIAL | §2/8 기존 호출/검사/오류 및 반복 없음 | 전체 실제 예외/전이별 시험 미확인 |
| 도구 이름·재시도·타임아웃이 API 문서와 같다 | PARTIAL | §3/5/8 Extractor, API §5/6 | 제품 timeout/포트 계약 미정 |
| State 필드가 DB·체크포인트 이름과 같다 | GAP | §6/7 기존 Preparation/후보 분리 | 실제 StateGraph/체크포인트 미구현 |
| 추론 원문 비공개·요약 기록 정책이 있다 | PARTIAL | §4 원문 비공개·결과 데이터 | 노드별 trace 미검증 |
| 정상·오류·사람 이관 종료가 구분된다 | PARTIAL | §9 Preparation/PortFailure, 후보 상태 | 실제 목표 그래프 종료·연결 미검증 |

## 6. 06-self-reflection.md

[가이드 원문](https://github.com/ik-e/chaja-you/blob/5c3c1eb634870f811b98cbb05d2f732c7c126928/docs/guidelines/instructor-snapshots/snapshots/f6567fab4052a1b013c0b9c87a260f2010d447bf/Lecture/FinalProject/Doc/Step3/자기성찰_테스트결과서_가이드.html) · [고정 원고](https://github.com/ik-e/chaja-you/blob/5c3c1eb634870f811b98cbb05d2f732c7c126928/docs/artifacts/planning/lesson-registration-20261130/R01/submission-review-20261209/06-self-reflection.md)

| 체크 항목 | 판정 | 근거 | 잔여 |
| --- | --- | --- | --- |
| 여덟 칸이 모두 있고 예시 값은 우리 값으로 바꿨다 | PASS | §1–8 실제 합성 시험 | 형식 충족 |
| 합격 기준을 시험 전에 썼다 | PARTIAL | §2 고정 시험 assertion의 E01–E05b 설명 | 별도 사전 승인 미확인 |
| 시나리오에 정상·탐지 후 보정·이관 사례가 있다 | PARTIAL | §3/6 SC-01–06 보정·차단·예외 | 정상 단독/의미 오류/명시 이관 부족 |
| 초기 응답과 최종 응답을 같은 입력으로 비교했다 | PARTIAL | §3 SC-02 1쌍, 양쪽 ready 0/1 | 가이드 팀 적용 3–5개 입력 비교 부족 |
| 종료 사유·전체/통과/이관 수·토큰·시간이 있다 | PARTIAL | §5 6메서드/61 집계, 보정 상한, A/B 0/1 | 종료별 집계·평균 반복·시간·실제 비용 미측정 |
| 추적 로그나 화면이 첨부되고 비밀 값은 지웠다 | PARTIAL | §4 CI 집계, §7 설명용 순서 | 개별 실행 ID·원시 trace 미확보 |
| TC 번호가 3·4·6·7칸에서 같다 | PARTIAL | SC-02 §3/6/7, §4 코드/CI | 모든 TC 원시 trace 연결 없음 |

## 보완 사항

기획: 채택 평가 원본 합격 조건 7개 및 위험 대응 CP/EP 연결. WBS: 기간/기한 별도 표기, 실제 독립 GAP 및 상태 구별. API: 미채택 HTTP 상태 가안 제거, 실제 공통 매핑과 목표 미정 구별. DB: 가이드 6절 순서 복원 및 기존 DDL default·identity 명시. 단일 에이전트: 기존 코드 설명용 전이 표 추가. 자기 성찰: 제거된 가상 노드 참조 수정, 사전 기준/시험 집계/재현 조건 명시.

R05는 기준 후보 05592441에서 T69-03 새 레슨 인증 재사용 및 T69-04 관찰 프레임 GAP을 보고했다. R03 게시 수정 후보 55f55aaa의 자체 재실행은 PASS 1·GAP 0·FAIL 0(59초)이며, R05 독립 재검증·R04 최종 대조·TASK-070 통합 판정은 남았다. [R05 근거](https://github.com/ik-e/chaja-you/blob/ecb12aab97457c9affab8d6c7e26d992649e5af3/docs/artifacts/runs/RUN-TASK-069-AUTH-MOCK-20261209.json) · [R03 근거](https://github.com/ik-e/chaja-you/blob/c2670be20604ca19ecaba7b4bbcbdf6a1220b63c/docs/artifacts/evaluations/EVIDENCE-TASK-068-20261209.json) · [Draft PR #98](https://github.com/ik-e/chaja-you/pull/98).

## 잔여와 한계

전체 현행 WBS 확정, 신규 공개 21개 입출력·3개 응답, 정확 HTTP/DB 연결, 권한·운영·성능 검증, 단일 에이전트 교육 적합성, 충분한 자기 성찰 비교·원시 추적을 원고만으로 충족할 수 없다. 강사 제공 HTML 체크리스트 52개 대조이며 샘플 DOCX 별도 양식·최신 강사 공지 직접 확인, 모든 문장의 원천 재검증, 전 API의 8칸 완전성 입증, 표준 JSON Schema 검증기, 실제 테스트 재실행, GitHub/PDF 시각 검수 및 Drive/대시보드 확인은 하지 않았다. 후속 07–09 전체 가이드 및 발표 자료는 별도다.

[기계 판독 기록](./midterm-guide-compliance-recheck-20261209.json). 공식 제출 승인 및 PDF 동기화 미완료.
