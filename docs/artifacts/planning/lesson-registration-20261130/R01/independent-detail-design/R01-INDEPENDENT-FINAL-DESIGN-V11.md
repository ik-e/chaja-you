# 차자유 R01 독립 상세 설계 v0.11 — 최종 검토본

2026-12-02 · **독립 후보 설계 검토 완료, 팀 통합 검증 대기**. 제품 구현/실제 실행 승인 아님.
검증 대상: `12c6e7fbd4a6135f9a92f63ce5a338198a1f08eb`. [활성 인덱스](r01-independent-active-design-index-v11.json) · [검증 결과](r01-independent-final-validation-v11.json) · [재현 코드](r01-independent-u15-final-check.cjs) · [작업 원장](r01-independent-semantic-work-units-v01.json).

## 1. 목적과 범위

개별 레슨 강사가 같은 정보를 여러 외부 플랫폼에 반복 입력·수정하는 부담을 줄인다. 레슨 정보 작성·재사용, 정확한 플랫폼별 준비·검증, 명시 승인 후 허용된 외부 업무, 결과와 실패 대응을 지원한다. 플랫폼마다 지원 여부·대행 허용·관측 근거가 별개이며, 미확인 실제 경로는 활성화하지 않는다. 기획 F01~29, 공통 스토리 48개, 행동 349개, 상태 전이 원본 62개에 연결한다. 26개 행동은 보류 24, 조건부 로컬 복구 1, 제외 1로 분리한다.

## 2. 논리 구조

아래 화살표는 논리적 의존·호출 방향이며 실제 배포 서비스 수 또는 고정 실행 순서가 아니다.

```mermaid
flowchart TD
  UI[AC01 Web UI / Viewer] --> HTTP[AC02 HTTP / OWN identity]
  HTTP --> CO[AC03 Application coordinator]
  CO --> KNOW[AC04 Rule registry]
  CO --> PREP[AC05 Preparation]
  CO --> RESULT[AC06 Evidence evaluation]
  CO --> STORE[AC07 Restricted transaction gateway]
  STORE --> DB[AC10 Relational store / private bytes]
  CO --> EXEC[AC08 Runtime facade]
  EXEC --> REMOTE[AC09 Isolated browser / adapters]
  EXEC --> CO
  OPS[AC11 Operations / evidence] --> CO
```

| 책임 | 역할 | 권한 경계 |
| --- | --- | --- |
| AC01 | Web UI / VIEWER client | no canonical state; local unsaved edit only; no external credential collection |
| AC02 | HTTP / own identity / composition | authenticated caller and exact input; no effect completion authority |
| AC03 | CO / work and lesson application | CO authorizes state transitions; STORE makes them durable |
| AC04 | KNOW / profile registry | pinned registry and rules; no automatic actual activation |
| AC05 | PREP / data preparation | deterministic typed validation and candidate facts, not approval/actual fact |
| AC06 | RESULT / qualified evidence evaluation | pure evaluator proposes result, not writer |
| AC07 | STORE / restricted transaction gateway | atomic commits and conditional guards, no browser execution |
| AC08 | EXEC / runtime facade and dispatch broker | scoped runtime context, permit and observation; no lifecycle writer outside STORE |
| AC09 | Isolated remote browser / platform adapters | trusted operation observation subject to qualification; no product state authority |
| AC10 | Durable relational store and private material bytes | persist approved scoped data/evidence via STORE, no client/public direct access |
| AC11 | Operations / evidence / bounded housekeeping | operational record and exact allowed safety transition requests; no automatic business effects |

내부 계약 I1 규격 조회, I2 적용 정보 준비, I3 인증, I4 정확 효과/조회 실행, I5 근거 평가. 실행기/판정기는 정본 상태를 직접 쓰지 않는다. AC03의 판단과 AC07의 제한된 트랜잭션을 통해 정본을 변경한다. 상세 입출력·책임은 [단일 독립 계약](r01-independent-purpose-first-v11.json) 참조.

## 3. 데이터

| 테이블 | 역할 | 컬럼 수 |
| --- | --- | ---: |
| accounts | 자체 이용 계정 식별·소유·권리 제한 | 6 |
| lessons | 레슨별 독립 통합 입력과 편집본·최신본·반영본 | 9 |
| materials | 불변 내부 자료 객체와 권리/파기 예약 | 10 |
| external_accounts | 검증 외부 계정의 소유별 관리 연결과 전역 정규 식별 | 10 |
| external_targets | 정확 외부 대상과 개별 레슨 관리 연결 정본 | 11 |
| works | 한 요청의 목표 선택·준비·승인·수락과 목표별 현재 실행/효과 상태 통합 | 12 |
| access_contexts | 접근 문맥 식별·기대/검증 계정·권한·만료·폐기; exact multiple work/goal scopes in scope JSONB | 14 |
| command_records | 내부 변경/수락 명령의 단일 재확인 영수증 | 11 |
| history | 독립 운영 사건·관측·판정·근거·계측 원장; 기존 R02 history 보완 | 14 |
| 합계 | | 97 |

레슨당 한 행의 copies에 DRAFT/LATEST/APPLIED를 독립 관리한다. 없는 본은 만들지 않고, 반영본은 정확 외부 대상별 확인값만 관리한다. 임시저장과 외부 관측은 서로의 값을 덮지 않는다. 수락 입력·영수증·관측·판정 근거는 목적별 최소 정보만 보존한다. 이전 구현 호환만을 위한 별도 관계, 원본 전체 버전 누적, 파생 집계 전용 관계는 독립 후보에 추가하지 않는다.

[DDL](r02-independent-native-schema-v11.sql) · [컬럼별 타입·의미·필수/범위·예시·부하·제약](r02-independent-native-dictionary-v11.json) · [저장 구조 사전](r02-independent-native-structures-v11.json) · [교환 스키마](r01-independent-native-schema-v11.json). 9개 관계는 현재 후보이며 전역 최소성이나 실제 부하 검증을 주장하지 않는다.

## 4. 사용자 흐름과 UI

```mermaid
flowchart TD
  A[자체 인증] --> B[내 레슨 목록/상세]
  B --> C[작성 및 임시저장/복원]
  C --> D[명시 최신본 확정]
  D --> E[플랫폼 및 정확 업무 선택]
  B --> E
  E --> F[필요 정보 준비·보완 및 외부 인증]
  F --> G[비교·검토 및 명시 요청]
  G --> H[목표별 수락 판단]
  H --> I[허용된 실행 또는 직접 안내]
  I --> J[독립 관측 및 결과 표시]
  J --> K[필요한 후속 조회 또는 신규 명시 요청]
```

정보가 필요 없는 조회·인증·대상 업무에는 가짜 레슨이나 불필요한 입력을 요구하지 않는다. 실패한 준비는 영향을 받는 목표에 한정하며, 수락 전 종료와 수락 후 결과를 구분한다. 실제 외부 업무는 HOLD 조건을 만족하기 전 실행하지 않는다.

| UI 문맥 | 화면 역할 |
| --- | --- |
| UI01 | 자체 인증 |
| UI02 | 내 레슨 목록 |
| UI03 | 레슨 상세 |
| UI04 | 레슨 작성·편집 |
| UI05 | 외부 업무 준비 공간 |
| UI06 | 외부 업무 목록 |
| UI07 | 업무 진행·결과 상세 |
| UI08 | 설정·연결 관리 |

공통 UI 영역 4개는 기존 문맥에 재사용된다. 별도 배포 화면 수 또는 시각적 최종 디자인 확정이 아니다. [스토리·행동·API·UI 연결](r01-independent-native-trace-v11.json).

## 5. API

40개 논리 후보. 요청/응답, 오류, 조건, 소비자 및 트랜잭션은 [계약](r01-independent-purpose-first-v11.json)과 [교환 스키마](r01-independent-native-schema-v11.json)에 정의한다. 기존 H1~H9 형식의 이관 문제는 [별도 전환 경계](R01-INDEPENDENT-TRANSITION-BOUNDARY-V11.md)에서 다루며 실제 기존 endpoint를 삭제하지 않는다.

| ID | Method | Path | 목적 |
| --- | --- | --- | --- |
| W01 | POST | `/v1/works` | 업무 요청 및 목표 선택·준비 생성 |
| W02 | PATCH | `/v1/works/{work_id}` | 미수락 목표 선택·준비 변경 |
| W03 | POST | `/v1/access-contexts/authentication` | 외부 인증 및 접근 문맥 처리 |
| W04 | POST | `/v1/works/{work_id}/acceptance` | 명시 업무 수락 |
| W05 | GET | `/v1/works/{work_id}` | 저장된 업무 상세·진행·결과 조회 |
| W06 | GET | `/v1/works` | 저장된 업무 목록 |
| A01 | POST | `/v1/accounts` | 자체 계정 생성 |
| A02 | POST | `/v1/sessions` | 자체 로그인 |
| A03 | POST | `/v1/account-recovery` | 자체 접근 복구 |
| A04 | DELETE | `/v1/sessions/current` | 현재 자체 세션 로그아웃 |
| A05 | GET | `/v1/account` | 자체 계정·이용 설정 조회 |
| A06 | PATCH | `/v1/account` | 자체 계정·이용 설정 변경 |
| A07 | GET | `/v1/lessons` | 활성 레슨 통합 목록 |
| A09 | GET | `/v1/lessons/{lesson_id}` | 정확 레슨 존재 및 최신본 조회 |
| A10 | GET | `/v1/lessons/{lesson_id}/draft` | 편집본 및 편집 기준 조회 |
| A11 | PUT | `/v1/lessons/{lesson_id}/draft` | 자동·명시 임시저장 |
| A12 | POST | `/v1/lessons/{lesson_id}/latest` | 명시 최신본 확정 저장 |
| A13 | DELETE | `/v1/lessons/{lesson_id}/draft` | 정확 편집본 폐기 |
| A14 | POST | `/v1/materials` | 레슨 자료 확보 및 필요한 권리 확인 |
| A15 | GET | `/v1/commands/{kind}/{request_key}` | 내부 명령 결과 확인 |
| A16 | GET | `/v1/platforms` | 플랫폼별 지원 업무 및 제약 조회 |
| A17 | GET | `/v1/lessons/{lesson_id}/work-summary` | 레슨별 업무 결과 요약 |
| A18 | GET | `/v1/lessons/{lesson_id}/applied` | 레슨별 마지막 독립 확인값 |
| A19 | GET | `/v1/external-accounts` | 자체 계정의 외부 연결 목록 |
| A20 | POST | `/v1/external-accounts` | 검증된 외부 계정 연결 |
| A21 | POST | `/v1/external-accounts/{account_id}/disconnection` | 외부 계정 연결 해제 |
| A22 | POST | `/v1/target-discovery` | 준비 중 명시적 대상 탐색 |
| A23 | POST | `/v1/lessons/{lesson_id}/targets` | 정확 외부 등록물과 레슨 연결 |
| A24 | POST | `/v1/lessons/{lesson_id}/targets/{target_id}/disconnection` | 레슨과 외부 대상 연결 해제 |
| A25 | GET | `/v1/works/{work_id}/history` | 업무 관련 이력·근거 조회 |
| A26 | GET | `/v1/lessons/{lesson_id}/deletion-impact` | 레슨 관리 종료 영향 조회 |
| A27 | POST | `/v1/lessons/{lesson_id}/retirement` | 레슨 관리 종료 |
| A28 | GET | `/v1/account/deletion-impact` | 자체 계정 삭제 영향 조회 |
| A29 | POST | `/v1/account/retirement` | 자체 계정 삭제 요청 |
| A30 | POST | `/v1/access-contexts/{access_id}/revocations` | 정확 외부 접근 철회 |
| A31 | GET | `/v1/targets/{target_id}/deletion-impact` | 외부 대상 삭제 영향 조회 |
| A32 | GET | `/v1/targets/{target_id}/observations/latest` | 정확 대상의 저장 관측 조회 |
| A33 | GET | `/v1/external-accounts/{account_id}/disconnection-impact` | 외부 계정 연결 해제 영향 확인 |
| A34 | GET | `/v1/lessons/{lesson_id}/targets/{target_id}/disconnection-impact` | 레슨과 외부 대상 연결 해제 영향 확인 |
| A35 | POST | `/v1/lesson-structure` | 플랫폼 선택 전 정보 후보 구조화 |

## 6. 내부 처리 및 상태

| 트랜잭션 | 책임 |
| --- | --- |
| TX01A | 자체 계정 및 설정 |
| TX01B | 저장본·자료 참조·명령 |
| TX02A | 준비·승인 |
| TX02B | 개별 목표 수락 |
| TX03A | 인증·효과 전 실행 보호 |
| TX04A | 관측·판정·반영 |
| TX05A | 삭제·정리 |

수락 전 준비/선택과 수락 후 실행/결과는 분리한다. 적용 가능한 변경 승인과 수락은 기본 TX02B에서 처리하고, 수락한 정확 입력을 고정한다. 외부 I/O는 DB 잠금 밖에서 처리하며 실제 효과 전 정확 범위·권한·permit 및 durable fence가 필요하다. 불명은 실패나 미실행으로 추정하지 않으며 같은 효과를 자동 재실행하지 않는다. 조회, 관측, 효과 판정, 반영값, 운영 사건과 정리 완료는 서로 독립이다. 명령 영수증의 확정과 응답 전달/외부 결과도 별개다. 삭제의 논리적 수락과 실제 파기 및 외부 삭제를 구별한다.

[계약의 U01~U15 경계](r01-independent-purpose-first-v11.json) · [상태 전이 원본 추적](r03-independent-service-process-detail.json) (원본 연결용, 과거 API 표현은 v0.11 정본 우선) · [외부 목표·지원 근거](r05-independent-external-integration.json) (34+8 실제 HOLD, 과거 표현은 v0.11 우선).

## 7. 서비스 가치와 운영

- SV-C-038 업무 부담 감소: 동일한 업무 목적을 정확하고 안전하게 달성하는 데 필요한 사용자의 실질적인 시간과 수고가 감소한다.
- SV-C-039 업무 목적 달성: 사용자가 의도한 승인된 범위의 레슨 관리 업무를 필요한 결과까지 수행할 수 있다.
- SV-C-040 이용 편의성: 사용자가 필요한 업무를 쉽게 이해하고 수행하며 불필요한 학습·기억·판단·조작 부담을 줄일 수 있다.
- SV-C-041 정확성: 사용자 정보·대상·의도와 서비스의 저장·외부 업무 효과·관측 결과가 서로 정확하게 일치한다.
- SV-C-042 안전성: 사용자의 권한·승인·통제권·자료 권리와 정보가 보호되며 허용되지 않은 접근·실행 또는 중복 효과가 발생하지 않는다.
- SV-C-043 신뢰성: 서비스가 이용에 필요한 성능과 안정성을 제공하고 문제가 발생해도 정확하게 처리·복구할 수 있다.
- SV-C-044 지속 제공 가능성: 서비스 가치와 품질을 확인하고 문제에 대응하며 감당할 수 있는 비용과 변경 부담으로 제공을 지속할 수 있다.

71개 측정 지표, 적용 시 필수 조건 30개, 수치 목표 후보 6개(미설정), 대응 유형 4개(자동 활성화 없음). 동일 업무 목적/정확성/안전을 충족한 기존 방식과 비교하되, 전체 배정 기회와 미수락·실패·불명·이탈·결측도 함께 보존한다. 안전/정확성 필수 위반을 시간 절감으로 상쇄하지 않는다. 실제 사용자 자료 수집이나 가치 달성 주장은 없음. [평가·운영 계약](r01-independent-operations-evaluation-v01.json).

## 8. 검증과 잔여 경계

최신 고정 snapshot 1,286/1,286 정적·선택 모의 검사 통과, 동일 결과 재실행 확인. 14개 이전 작업 기록은 대조했으며 그 모든 시험을 새로 실행한 것이 아니다. 실제 22개 제품 수용 시험은 미실행이다. 공식 전체 JSON Schema 검증, PG DDL/동시성/권한/부하, HTTP/browser/provider, 실제 값 및 사용자 실측은 미검증. Node/Git CLI 실행은 별도 확인 필요; 동일 검사 함수는 연결 환경에서 실행했다.

| 보류 | 주제 | 책임 |
| --- | --- | --- |
| H01 | 내부 재시도 허용목록·횟수·타임아웃 | R03·R01 |
| H02 | 새 외부 인증/공식 위임, 외부 접근 종료 | R05·R03·R01 |
| H03 | 수락 전 승인 철회 | R03·R04·R01 |
| H04 | 진행 업무와 삭제 충돌·보존/파기·정리 순서 | R02·R03·R01 |
| H05 | 운영 알림 채널/임계치/보존 | R01·R03 |
| H06 | 무변경 완료·실제 플랫폼 효과·허용·읽기 경로 | R05·R02·R03·R04 |
| H07 | DB/ERD·API/Port/UI 및 기존 계약 영향 | R02·R03·R04·R05 |

HOLD01 로컬 복구 조건부 비활성 유지. 실제 플랫폼 34+8 목표 미확인 활성화 금지. 팀 직접 인터페이스 합의 8건은 다음 단계이며 공통 정책을 변경하지 않는다.

## 9. 팀 통합 검증 진입

비교 목적은 독립안 우선 채택이 아니라 기획 적합성·기능 충분성·구조 필요성·부분 설계 정합성이다. IF별 제공자/소비자의 실제 최신 원본을 고정해 양방향 계약·상태·데이터·오류·책임을 검증하고 직접 합의한다. 기존 구현 이관은 별도 위험/근거를 기록한다. 공통 정책 변경은 사용자 결정에 회부하고, 실제 제품 실행 승인과 분리한다.

| IF | 계약 | 제공자 | 소비자 |
| --- | --- | --- | --- |
| IF-01 | UI–API | R03 | R04 |
| IF-02 | API–DB | R02 | R03 |
| IF-03 | 정보 준비–API | R02 | R03 |
| IF-04 | 플랫폼 규격–데이터 | R05 | R02 |
| IF-05 | Coordinator–실행기 | R05 | R03 |
| IF-06 | 인증 뷰어–UI/API | R05 | R04,R03 |
| IF-07 | 필드–UI | R02 | R04 |
| IF-08 | 오류·복구·P2 확장 | R03 | R02,R04,R05 |

독립 후보 검토 완료는 팀 전체 상세 설계 채택, 최소 구조의 수학적 증명, 실제 외부 실행 또는 구현 준비 완료 선언이 아니다.
