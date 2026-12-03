# OG — 팀 통합 상세 설계 종합 검토 (R01)
2026-12-02 / 검토 기준 c7bfa10de7f16020af929500cafefe44199f4a27 / 정책 LC-01~05 승인 유지 / 상세 후보 최종 검토 대기.
## 정본과 권위
README.md의 V0.3 활성 파일을 단일 통합 상세 후보로 사용한다. 고정 공통 원장 + semantics의 적용범위 있는 오버레이, lifecycle의 확정 LC 정책, contract의 논리 API/TX/AC/I, exchange의 wire와 Store_* 제약, dictionary와 native-schema-v03.sql의 물리 후보, trace의 연결, R04 checklist가 각자의 권위다. 공통·독립 원장은 역사/근거 및 명시적으로 재사용하는 기반 정의; integration-v01은 당시 팀 의견/검토 원장. 정본이 과거 V0.1 및 수정 전 DDL을 지칭하는 메타데이터 오류를 보완했다. 원래 근거 및 정책은 변경하지 않음.
## 기획·기능
기획 proposal-v1.2.json (5b764ef) F01~29, 고정 독립 목적검토 r01-independent-purpose-audit-v01.json(a478488e) RQ01~08 및 48개 story, 실제 활성 계약을 대조. 29개 기능의 기존 story→API 연결이 존재한다. 이는 설계 추적 범위이며 해당 기능이 제품에서 모두 성립한다는 증명은 아니다.
| 목적 | 설계 연결 | 남은 실제 확인 |
|---|---|---|
| P01 반복 원본/입력 | F01~11, A35 선택 구조화, A10~14, U04/09, W01/02 | 비정형 입력 정확성, 두 플랫폼 공통 재입력 제거, 가격 부분 override·단위·권리 |
| P02 반복 등록/수정/갱신 | F12~21, A16/19~24, W01~04, I1~4, 34+8 후보 | 실제 지원/대행·계정 권한·native ID, 범위 승인, 정확 등록/변경; H06 |
| P03 확인·후속 대응 | F22~29, W05/06, A15/17/18/25/32, I5 | 실제 연결 기반 완전 모집단, 개별 관측 근거/불명과 늦은 확인, 실 UI |
## RQ01~08 재검토
| ID | 설계 판단 | 실제 잔여 |
|---|---|---|
| RQ01 | A35 선택적 플랫폼 독립 정보 구조화, 명시 A11/12, 별도 원본 저장소 없음 | 실제 자료/모델 실패/두 플랫폼 사용성 |
| RQ02 | QuerySpec STATUS/EFFECT/DISCOVERY 구별, prior_effect/prior_query_ref와 EX-01, 저장 GET 외부 호출 없음 | 정확 이전 효과/조회, 재시작/실제 결과 |
| RQ03 | ComparisonItem before_kind, U12/APPLIED field anchor, 현재/과거/불명/MOCK 구별 | 부분 관측, 오래된 관측, UI 실제 표시 |
| RQ04 | U04/U09 정확 scope override; PricePatch의 currency/basis guard, VALUE/CLEAR/inherit 독립 | 실제 6회×120분, 단위 오류, 부분 값 변경/가격 변환 |
| RQ05 | 공유 profile/child scope와 binding incarnation, protected refs, 정확 필드별 anchor | 두 레슨/다른 계정/해제·종료/공유 영향 경합 |
| RQ06 | selection/preparation/accepted_inputs/current_state의 서로 다른 가변성, 정확 수락 동결, 영수증. 한 work의 수락 집합 1회 고정(이후 새 독립 work; 기존 승인 범위 확대 금지) | 실제 재시도·경합·공통 입력 재사용/부하; 제품 계약 차이 |
| RQ07 | 9관계/97필드·40논리 API·11AC·5port 유지; 실물 배치/최소성 미입증 | 실제 read/write/lock 경계, hot JSONB/claim/ref 인덱스, 기존 API 소비자 migration |
| RQ08 | U15/SV 7 평가 기준, 71 metrics, 30 필수 조건; 목표/알림 비활성 | 동일 목적/정확·안전 충족 여부, 순부담 시간·비용·실측·운영 근거 |
## 구조적 간결성
각 관계 독립 사실/수명: accounts(소유/자체 권리), lessons(3 현재 저장 슬롯), materials(재사용 불변 자료·권리), external_accounts(정확 계정 연결), external_targets(대상/관리 binding), works(요청·동결 범위·현재 상태), access_contexts(세대/권한/폐기), command_records(멱등 영수증), history(독립 사건·관측·근거). 별도 버전/등록 본문/승인/집계/목표별 관계/로그 중복 테이블을 추가할 근거 없음. 11 AC는 논리 역할이며 별도 서버 강제 아님. 40 API는 논리 소비 계약, 물리 HTTP 수 최적화는 실제 소비자/권한/성능 검증 후. 7 TX는 유형이며 TX02A/B·TX05A의 9개 참조 테이블 전체를 항상 잠그거나 쓰지 않음. AT06/08 남음. 최소성 증명/실제 PG 실행 아님.
## 종합 정적 검사 (20/20)
현재 GitHub 활성 JSON/DDL 직접 읽어 JS 검사: DDL 이름/사전 컬럼 순서 및 수(3), 828 schema refs와 route schemas(2), provider refs/route-TX/TX-table(3), story/API 및 UI/API 양방향(2), F01~29의 story→API 존재(1), 48 객체 action refs(1), Store_ field schema refs(1), IF/외부 HOLD(1), 3슬롯(1), read runtime 없음 및 쓰기 gateway(2), 40 API/11 AC/5 port ID(3). 모두 통과. 이전 18/20/22/15/23/12/33 등 부분 결과는 독립 기록, 재실행하거나 합산하지 않음. 공식 JSON Schema 전체, PG/HTTP/browser/provider 실검증 또는 모든 상태 조합 검증 아님.
## 새 팀 근거 및 구현 차이
확인한 브랜치: main d4a35ab (통합은 main과 1개 뒤/12개 앞 at c7bfa10), R02 jangsangok 2ae86c2, R03 lesson-draft-api d36ef02, R04 akaraywon 27fc6e6, R05 a090852b. R02 2ae86c2가 R03 07ddf2b159d29179902116aa62a478f0c6d625d5을 별도 근거로 보고. 해당 커밋 diff/lessons.py/시험 기록 확인: 새 토큰 필수, 기존 NULL 읽기, 실제 has_open_draft, 대상별 반영값, 다른 계정 거절. R03 보고 264 모듈 시험·변이 3개 감지(임시 SQLite/합성), R01 재실행 아님. R04 tip은 일일 기록, 실제 브라우저 결과 확인 못함.
| 차이 | 근거 및 수용 조건 |
|---|---|
| OG-D1 A11 | 07ddf2b save_draft가 현재 generation=요청+1 및 동일 content로 기존 저장 반환(토큰/명령 digest 비교 없음); 같은 값 다른 창/키를 이전 요청 성공으로 오인할 수 있음. 기존 ACTIVE 검사도 replay 앞. 정확 명령 영수증/키/토큰·edit/basis, replay-before-stale, 동일 값 no-change/legacy 첫 token normalization 검증. |
| OG-D2 A12 | L7 시험에서 confirm이 DRAFT 닫는 것이 제품 기대. 통합 U05는 선택 LATEST만 저장, DRAFT 독립 유지, A13만 폐기. 직접 LATEST 저장 및 명시 폐기·UI 소비자와 함께 맞출 것. |
| OG-D3 A18 | record_applied 부분 merge 후 confirmed_at/registration_id를 row 단위 새 값으로 갱신; 확인되지 않은 필드의 이전 값과 개별 확인시점/근거가 구별되어야 함. target_id 문자열 vs 내부 UUID, account namespace/binding 및 actual identity 검증, 오래된/다른 필드 근거 보존. |
| OG-D4 A26/27/W04/A17 | 제품 retire는 항상 DELETING 및 draft 닫음, 기존 30일 purge·업무 목록 주입. LC/RC 직접 관리 종료·하위 조건부·정확 수락 경합·종료 후 결과 읽기·실제 연결 기준 미충족. |
위는 제품 전환 작업/IF 시험 대상이지 새로운 서비스 정책이 아님. 제품 코드/기존 API 제거/일괄 migration 없음.
## 확정·수용 게이트
OG-01 R01 논리 상세 후보 최종 검토: 단일 정본 및 이 기록으로 검토 진입. 현재 R01 승인 정책 보존, 상세안 승인/팀 ACK 추정 금지.
OG-02 R02/R03/R04/R05 직접 IF-01~08 합의 및 제품 전환 매핑(OG-D1~4, 기존 H1~H9와 네이티브 계약, D05 별도 승인); 실제 UI 결과/권한/세션.
OG-03 실제 DB/HTTP 및 공식 전체 JSON Schema, 권한, CAS/멱등/경합/응답 유실, DR/RC/AT06/08, PG load/migration; 9/97 최소성은 근거 없으면 유지.
OG-04 H02/H06: 플랫폼별 정확 기능/허용/권한/실제 완료 근거 및 독립 readback/실제 egress; 확인된 정보 가이드와 실제 실행 구별. 12/08 MVP 크몽 목표는 실제 접수/확인 검증 없이는 달성 선언 금지. H04 데이터별 물리 폐기/법·백업, H05 알림·운영 조건 별도.
OG-05 U15 서비스 가치/정확·안전/순부담 실제 측정과 사용자 평가; 수치/성공 주장 금지.
R01 종합 정적 검토 완료, 최종 상세 후보 승인 및 실제 수용 미완. 통합 브랜치만, main 및 제품 변경 없음. 새로운 공통 정책 판단 없음.
