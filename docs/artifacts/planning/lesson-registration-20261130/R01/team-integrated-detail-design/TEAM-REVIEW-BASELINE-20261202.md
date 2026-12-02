# 팀 통합 상세 설계 — 검토용 기준선 및 병렬 검증 운영

> **역사 기록:** 아래는 RB-20261202-01의 원래 지침이다. RB-02 공지 SHA와 A15 수정 근거는 [R03/R05 수신 기록](reviews-20261202/R01-R03-R05-REVIEW-INTAKE-RB02.md)을 따른다. 현재 기준선은 [RB-20261202-03](TEAM-REVIEW-BASELINE-20261202-03.md). 기존 기록의 SHA/판정은 소급 변경하지 않는다.

2026-12-02 / R01 / RB-20261202-01
**REVIEW_BASELINE_FIXED / FINAL_DESIGN_NOT_APPROVED / TEAM_ACK_PENDING**

- 고정 상세 후보 v0.3: `8d9c667bc293058574bb0aa99f102aa0408d56e4` ([고정 설계 트리](https://github.com/ik-e/chaja-you/tree/8d9c667bc293058574bb0aa99f102aa0408d56e4/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design)).
- 운영 브랜치: `r01/team-integrated-detail-design-20261202`. 이 기준선 지침과 리뷰 기록은 이후 별도 커밋이며, 고정 설계 원본을 변경하지 않는다.
- 검토 기준선 지정은 최종 설계 승인, 기존 제품 계약 D05 변경 승인, 구현 수용, 배포 또는 실제 외부 실행 승인이 아니다.

## 1. 목적·정본

기획의 반복 입력·등록/변경·결과 확인 부담 감소와 확정 정책에 맞춰 기능 충족, 구조적 간결성, 의미/계약 정합성을 검증한다. 기존 팀원안/독립안의 수량이나 형식을 맞추는 작업이 아니다. 공통 C01~08/D01~12, 승인 LC-01~05 및 SV 기준 우선. 활성 v0.3 상세 후보와 명시 범위의 고정 공통 원장/독립 기반 정의를 사용한다. 과거 v0.1/v0.2/integration-v01은 역사 근거이며 활성 계약을 덮지 않는다. 충돌은 각 파일의 책임과 정책 우선권으로 판정, 모호하면 결함 등록.

| 구분 | 고정 파일 | 의미 |
|---|---|---|
| 정본 안내 | [README.md](https://github.com/ik-e/chaja-you/blob/8d9c667bc293058574bb0aa99f102aa0408d56e4/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/README.md) | 활성 파일 및 우선권 |
| 정책·객체 생애주기 | [lifecycle-v03.json](https://github.com/ik-e/chaja-you/blob/8d9c667bc293058574bb0aa99f102aa0408d56e4/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/lifecycle-v03.json) | LC-01~05/CP-11·12·14, 48 객체 |
| 스토리·동작·흐름·상태 | [semantics-v03.json](https://github.com/ik-e/chaja-you/blob/8d9c667bc293058574bb0aa99f102aa0408d56e4/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/semantics-v03.json) | 고정 공통 원장과 범위 한정 오버레이 |
| 논리 API/TX/AC/I | [contract-v03.json](https://github.com/ik-e/chaja-you/blob/8d9c667bc293058574bb0aa99f102aa0408d56e4/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/contract-v03.json) | 40 API/7 TX/11 AC/5 port |
| 추적 | [trace-v03.json](https://github.com/ik-e/chaja-you/blob/8d9c667bc293058574bb0aa99f102aa0408d56e4/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/trace-v03.json) | 48 story/349 action/8 UI context/4 panel |
| 물리 데이터 사전 | [dictionary-v03.json](https://github.com/ik-e/chaja-you/blob/8d9c667bc293058574bb0aa99f102aa0408d56e4/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/dictionary-v03.json) | 9 관계/97 컬럼 |
| 교환/저장 스키마 | [exchange-v03.json](https://github.com/ik-e/chaja-you/blob/8d9c667bc293058574bb0aa99f102aa0408d56e4/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/exchange-v03.json) | 309 정의/840 refs |
| DDL | [native-schema-v03.sql](https://github.com/ik-e/chaja-you/blob/8d9c667bc293058574bb0aa99f102aa0408d56e4/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/native-schema-v03.sql) | 물리 후보 |
| 화면 검증 | [R04-INTERACTION-CHECKLIST.md](https://github.com/ik-e/chaja-you/blob/8d9c667bc293058574bb0aa99f102aa0408d56e4/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/R04-INTERACTION-CHECKLIST.md) | 28 장면 |
| 공식 validator | [validate-v03.py](https://github.com/ik-e/chaja-you/blob/8d9c667bc293058574bb0aa99f102aa0408d56e4/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/validate-v03.py) | 공식 실행 미완료 |
| 회귀 데이터 | [schema-regression-v03.json](https://github.com/ik-e/chaja-you/blob/8d9c667bc293058574bb0aa99f102aa0408d56e4/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/schema-regression-v03.json) | 39 사례 |

검토 근거: [종합 OG](https://github.com/ik-e/chaja-you/blob/8d9c667bc293058574bb0aa99f102aa0408d56e4/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/OVERALL-INTEGRATION-REVIEW-20261202.md) · [AT06/08](https://github.com/ik-e/chaja-you/blob/8d9c667bc293058574bb0aa99f102aa0408d56e4/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/TRANSACTION-RECEIPT-REVIEW-20261202.md) · [SC](https://github.com/ik-e/chaja-you/blob/8d9c667bc293058574bb0aa99f102aa0408d56e4/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/SCHEMA-CONTRACT-REVIEW-20261202.md) · [DR/RC](https://github.com/ik-e/chaja-you/blob/8d9c667bc293058574bb0aa99f102aa0408d56e4/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/DRAFT-RETIREMENT-REPAIR-20261202.md) · [CI](https://github.com/ik-e/chaja-you/blob/8d9c667bc293058574bb0aa99f102aa0408d56e4/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/COMPONENT-INTEGRATION-REVIEW-20261202.md) · [SF](https://github.com/ik-e/chaja-you/blob/8d9c667bc293058574bb0aa99f102aa0408d56e4/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/STORY-FLOW-INTEGRATION-REVIEW-20261202.md) · [EX](https://github.com/ik-e/chaja-you/blob/8d9c667bc293058574bb0aa99f102aa0408d56e4/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/EXTERNAL-CONTRACT-INTEGRATION-REVIEW-20261202.md).
기반 원장: semantics-v03 source/ref, lifecycle-v03 sources, contract-v03 active_files. 
이번에 재확인한 활성 6개 blob:
- contract-v03.json `3276662a302c563c8482b8a1fbeace81495a69d2`
- semantics-v03.json `591744f950b3369adb21404e3cb5fbfadbbde6ca`
- trace-v03.json `48595615f71a2741699150e180dca4744f90cd99`
- lifecycle-v03.json `a74ea4dcd232d5cef3d7857ee4185d2a461a87a8`
- dictionary-v03.json `8f4dcd5fa26be2d9b9383264bf5365d6cc692bc4`
- exchange-v03.json `73c092f21db5e44e6f09449643ffd617bc3835f1`

## 2. 병렬 작업·변경 관리

- 전 역할은 고정 commit SHA 사용. 움직이는 branch HEAD/main을 기준으로 대체하지 않는다. 기존 팀 설계/제품 비교 시 비교 SHA 별도 기록.
- 기준선 설계 파일 직접 수정 및 같은 파일 동시 수정 금지. 역할별 독립 리뷰는 `reviews-20261202/R0N.md` 또는 각자 담당 브랜치의 별도 기록에 남기고 커밋 링크를 R01에게 제출. 운영 문서의 동시 수정 금지. 새 canonical TASK 배정·다른 팀원 브랜치 변경은 자동 승인되지 않음.
- R01은 동일 기준에서 남은 의미/기획/구조 검증과 분류를 병렬 진행. 발견 결함은 우선 기록하고 심각한 것은 즉시 공유. 보완은 결과 통합 후 R01이 별도 커밋에 반영, 변경 목록과 영향 범위/재검증 SHA 공유. 영향받은 계약만 재검증.
- 권장 시간 배분: 전달 직후 시작, 독립 검토 60~90분; 실제 회신 기한은 R01과 팀원 가용 시간으로 정한다. 시간 경과로 합의/완료 추정 금지.

## 3. 공통 판정 기준

| ID | 기준 |
|---|---|
| V01 | 기획/가치: F01~29, 사용자 목적, 필요한 정상·오류 기능 누락/범위 초과 |
| V02 | 의미/단위: 주체·정확 객체·동작·상태·권한·입출력·식별자의 독립 구별 |
| V03 | 연결: 스토리→동작→상태/흐름→UI/API/port→DB/외부 근거→결과 일관성 |
| V04 | 경계/안전: 명시 승인·고정 수락·권한/격리, CAS/멱등/불명/부분 효과 및 근거 보호 |
| V05 | 구조/최소성: 중복 책임/사실/저장/상태/계약, 불필요한 추상화·데이터 변경/부하; 수량 자체로 판정 금지 |
| V06 | 오류/후속: 실패·불명·비적용·미시도, 현재/과거·관측/확정 구별 및 안전한 복귀 |
| V07 | 구현 전환: 유지/수정/제거/추가 대상, 영향 계약, 선행 의존성과 별도 수용 시험 |
| V08 | 검증 근거: 고정 SHA·파일/ID·재현·예상/실제·판정, 정적/합성/실제 제품/실제 외부 구분 |

## 4. 역할별 집중 검증

| 역할 | 검증 범위 | 우선 확인 |
|---|---|---|
| R01 | 목적/기능/정책/전체 의미·간결성·팀 검토 통합 | F01~29/RQ01~08, 48 story, 3본/LC, 사용자 가치, OG-D1~4, 최종 결정 |
| R02 | DB/데이터 의미·제약·변경·부하/정보 준비 | DDL/사전/Store_*, 3본, CAS/token/receipt, 정확 계정·대상·필드 근거, 공유/종료, 가격·단위·필수 항목, AT06 동작별 DB 경계와 이관 |
| R03 | API/내부 흐름·상태·TX/AC/port·오류/안전 | 40 API·21 명령, A11/12/13/15/17/18/26/27·W04/05, DR/RC/AT/SC, H1~H9, 공식 스키마 실행 |
| R04 | 사용자 스토리/UI/UX/화면과 API 소비 | 48 story/349 action/28 UI 장면; UI-17/18/23/26~28, 복원/저장/충돌/승인/직접 제출/불명·후속/삭제, 가격·단위, 영수증/current 표시 |
| R05 | 외부 플랫폼 기능·인증·실행/관측·허용/증거 | 7 플랫폼 34+8 목표, 크몽 최초 등록 MVP 경로, 정확 target/account/binding, 접수/심사/공개 구별, 실제 권한·readback, H6/H8 viewer/generation/폐기, I4/I5 fence/부분/불명 |

R03 공식 검증(가능한 환경에서): 고정 SHA의 해당 디렉터리에서 `python validate-v03.py` (jsonschema>=4.18). 버전/실행 SHA/출력/실패 위치 기록. R02는 Store_*와 예시도 확인. 공식 전체 실행은 현재 NOT_RUN. 실제 PG/HTTP/browser/provider 시험 별도; 검토만으로 실제 외부 쓰기/자동 모니터링/SNS 재사용 활성화 금지.

## 5. 인접 계약 직접 합의

| IF | 제공자 | 소비자 | 내용 |
|---|---|---|---|
| IF-01 | R03 | R04 | UI–API 요청/응답/오류/후속·영수증/current, H6/H8 |
| IF-02 | R02 | R03 | DB–API ID/정본·CAS·TX/claim·참조/이관 |
| IF-03 | R02 | R03 | 정보 준비–API source/rule/값/근거·부족/충돌 |
| IF-04 | R05 | R02 | 플랫폼–데이터 native ID/필드/단위·규칙·허용·완료 근거 |
| IF-05 | R05 | R03 | 실행기–조정기 고정 입력·권한·효과/permit·관측·오류/정리 |
| IF-06 | R05 | R03/R04 | 인증–API/UI viewer·owner/generation·폐기/상태 |
| IF-07 | R02 | R04 | 필드–UI 의미·필수/조건·단위·권리·변경 범위 |
| IF-08 | R03 | R02/R04/R05 | 오류·복구 결과/근거·불명/부분·재시도 금지·기존 결과·종료 |

제공자 및 모든 영향 소비자가 각각 ACK / CONFLICT / NOT_REVIEWED + 검토 SHA/계약 ID/근거 제출. 일방 ACK/회신 없음은 합의 아님. 수정 계약은 영향 참여자 재확인.

## 6. 회신 형식 (역할별 독립 기록)

```text
역할 / 검토 기준 SHA / 비교 SHA(있으면) / 검토 시각
총평: PASS | CONDITIONAL | BLOCKED | NOT_REVIEWED
검토 범위: V/US/API/TX/AC/I/IF/상태/필드 ID
결함별: RB-R0N-001 (역할 내 번호)
분류: BLOCKER | DESIGN_FIX | CONTRACT | IMPLEMENTATION | HOLD
근거: 고정 파일/라인/ID, 비교 근거
재현/예상/실제: 정적 판정 또는 시험 환경·로그
영향: 기능/상태/데이터/IF/관련 역할 및 최소 변경 제안
미검증/제약: NOT_RUN 및 사유
검증 결과: PASS/FAIL/NOT_RUN, commit/환경/증거
IF별: ACK | CONFLICT | NOT_REVIEWED + 근거
```

결함 없어도 범위/근거/미검증/IF별 상태 회신. 이미 보고된 결함은 참조 ID 활용.

## 7. 통합 및 확정 게이트

- BLOCKER: 기획/정책/권한·안전·필수 기능 위배 또는 통합 불가. 확정 전 해결/재검증.
- DESIGN_FIX: 설계 내부 정합성/중복 책임/잘못된 제약. 확정 전 보완 또는 R01의 명시 조건부 수용.
- CONTRACT: 제공자 및 모든 영향 소비자 직접 합의. 미합의 의존 구현은 게이트.
- IMPLEMENTATION: 실제 SQL lock/부하·migration·HTTP/UI 등 구체 구현/수용 단계 이관, 책임·선행 조건·시험 명시. 설계 모순이나 필수 IF 미합의를 이관으로 숨기지 않음.
- HOLD: 외부 지원/허용/readback, H04 물리 폐기·법/백업, H05 운영 활성화 등 범위·해제 조건 유지.

R01 종합 의미 검토, 전 역할 회신, 필수 IF 직접 합의, 설계 확정 저해 결함 해소/변경 영향 검증 및 잔여 실제 수용/HOLD 명시 후 상세 최종 승인 판단. 공식 validator 결과도 확인, 미실행/실패 상태 명시. 실제 구현 수용·출시 승인은 별도.

## 8. 알려진 검증 경계

SC 309 정의/840 refs/40 API 구조, 39/39 집중 회귀, 12/12 커밋 후 확인. AT 13/13 정적·24/24 합성. 기존 부분 시험 합산/재실행 아님. 공식 validator, 실제 PG/HTTP/browser/provider, SQL 동시성/부하·가치 실측·IF 직접 ACK 미완. OG-D1~4 제품 차이, H01~07/HOLD01 및 실제 외부 34+8 HOLD 유지(LC 확정 범위는 활성 정책 우선). 9/97·40·7·11·5는 현재 후보 수량, 최소성 입증 아님.
