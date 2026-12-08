# 4개 핵심 테이블부터 재개 — 물리 후보 비교 (2026-12-08)

상태: 독립 후보 / 실제 PostgreSQL 미실행 / 팀 미채택. 기준 `339d057bbc`.
R01의 요청은 기존 4개 테이블에서 설계를 이어 가는 것이다. 기존 20개 후보를 지우거나 기존 구조를 강제로 4개에 맞추지 않는다. 원래의 4개안과 판단 D01~D18은 기준 커밋의 원장에 보존되어 있다.

## 1. 출발점과 실제 정보
- accounts: 서비스 계정 식별·이용 상태·설정·외부 연결. 최신 A6의 Google SSO 방향 때문에 기존 login_id/password_hash 후보를 재사용하지 않음. 강사 등록용 프로필은 레슨 소속. 외부 비밀은 격리 환경.
- lessons: 동일 id의 DRAFT/LATEST/APPLIED 0..1 논리본, 레슨 소유·이용 상태, 자료 및 연결. 기존 (id,copies) PK와 단일 content 컬럼 안은 보존. 이번 **물리 대안**은 id 한 행에 공통 생명주기를 두고, 같은 PostgreSQL composite 타입의 draft_content/latest_content 두 독립 슬롯을 둔다. APPLIED는 관계별 확인된 사실 집합이며 연결만 확인되면 사실 없음. 이 방식은 공통 소유·상태 중복을 제거하지만 같은 행 잠금 비용은 검증할 대상이다. 독립 슬롯 변경, 토큰 조건 및 자료 보호는 SQL/transaction 실험 전 미보장. 토큰은 과거 버전 보존용 revision이 아니다.
- platforms: 6개 컬럼. 지원 여부는 실제 가용성/실행 승인과 별개. PL02 충돌 및 실제 지원 범위 미결, 초기 데이터 미생성.
- operation_records: REQUEST/APPROVAL/START/END 네 사건. 대상+행동 operation, 관련 사건, 종료 결과. 사전 계정 주체 및 기록/발생 시각을 구별한다. 관계 배열은 원래 후보를 유지하되 참조 의미/무결성은 검증 필요. 로그는 제어 정본 아님.

내용 필드는 공통 안정 스칼라를 composite의 typed field로 명시, 함께 저장되는 가변 복합값만 JSONB. 19개 의미 후보와 243 조사 묶음은 기존 분석 원본으로 추적; 실제 공통 필수값/7개 네이티브 폼 정확 제약은 미확정. 첨부 실물은 객체 저장소, 인증 비밀·실행 자원은 격리 환경, 정책은 versioned config. DB 테이블 수와 모든 저장소 수는 같지 않다.

## 2. 4개안의 구체적인 미충족 정보와 추가 후보
| 후보 | 내용 | 현재 판단 |
|---|---|---|
| B0 | 원래 4개, (id,copies) | 보존, 독립 제어 미정 |
| B1 | 4개, 단일 레슨 aggregate | DDL Part A, 제어 미충족, 외부 실행 금지 |
| B1E | 4개에 명령/작업 map까지 내장 | 사전 계정 명령, cross-owner 보호, 수명/경합 부담 미검증. 불가능 증명 아님 |
| B2 | 4개 + commands + works | DDL Part B, 후속 우선 비교 후보 |
| B3/B4 | 기존 9개/직전 20개 | 동일 조건 비교 대상 유지 |

commands는 요청 중복 판단과 receipt의 정본(T01/T02)이다. 계정 생성 이전 명령에 기존 account_id가 없고, 로그에 제어를 넣으면 D07 위반이다. 독립 영수증/동시성 제약을 명시하기 위한 추가 후보이다.
works는 지속적인 외부 작업에 한해 목표, 고정 승인값, 시도, 미해결 효과, 관측, 판정, 반영 상태를 소유(T03~T10)한다. 계정 전체나 레슨 전체를 매번 덮지 않는다. 확인된 외부 효과와 내부 반영 실패는 독립한다. 모든 요청을 작업 행으로 만들지 않는다.
효과 충돌 보호는 우선 works.open_effects 안에서 같은 실제 외부 계정 전체의 transaction gate + overlap scan으로 비교한다. 계정별 락 또는 work ID별 락만으로는 충분하지 않다. **DB 락은 외부 실행 fencing을 보장하지 않는다.** 충돌 키/범위 정확성, 실제 진입 제어 및 진행성은 여전히 검증 대상이다.

자료·연결·권한·접근 상태·시도·관측·기록 참조를 별도 테이블로 나누는 것은 이번에 보류한다. 각 JSONB 묶음의 정본, owner, key, 참조, 보존·변경 규칙은 [비교 및 CRUD 매핑](db-four-core-comparison-v01.json)의 TX1~TX8 및 분리 재검토 기준에 기록한다. JSONB 내부 구조에 대한 실행 가능한 제약과 actual PG 시험 없이 안전하다고 주장하지 않는다. 6개도 확정 수량이 아니다.

## 3. 관계 (물리 FK는 실선 관계에 한정; 내부 참조는 별도 검증)
```mermaid
erDiagram
  accounts ||--o{ lessons : owns
  accounts ||--o{ operation_records : relates
  accounts ||--o{ commands : owns
  accounts ||--o{ works : owns
  lessons o|--o{ works : target
  commands o|--o{ works : initiates
  platforms ||--o{ works : platform
```
사전 계정 command/record는 account FK가 NULL이고 정확 preaccount_ref를 사용. 계정 생성 후 근거 연결 검증 필요. 레슨의 자료와 관계, 계정 내부 권한 등의 JSON 참조는 FK 아님. 자료를 보호하는 실제 참조 및 효과 겹침 범위는 transaction 계약으로 구현/검증해야 한다.

## 4. 검증과 잔여 과제
- 최신 41개 의미 데이터/59개 동작(55 W+4 RC)/19개 공통 의미 후보 전수 위치 매핑. 4개안에서 제어 위치 미충족 및 별도 저장소 표시.
- 정적 참조/수량 검사 9/9; 직접 실행한 reference fixture 14/14, 약화 대조 포함. 실제 PostgreSQL 검증 아님.
- 원본 PG01~14에 연결. PG14 비교는 4/6/9/20 각 구조를 동일 시나리오로 시험해야 함. 6개 후보의 최소성·DB 실행·실제 동시성·성능·정확 플랫폼 제약 미검증. PostgreSQL 엔진/클라이언트 및 psycopg가 현재 실행 환경에 없음.
- 다음: (1) JSONB 내부 형태 및 typed content 정확 제약 보완 (2) 빈 PG14 환경에서 Part A/B 설치, 실제 SQL과 트랜잭션/잠금/장애 검증 코드 (3) 기존 9개와 20개 및 가능한 4개 확장안을 동일 기준 비교 (4) 필요한 분리만 선택. P04 실제 검증 미실행, P05 실제 비교 미실행, P06 HOLD.

[DDL 후보](db-four-core-schema-v01.sql) · [구조·매핑·시험 결과](db-four-core-comparison-v01.json) · [재현 가능한 참조 모델](db-four-core-reference-v01.js)

기존 제품/main/팀 계약/독립 검증 요청/실제 외부 실행은 변경하지 않음. 단일 레슨 행과 commands/works 분리는 작성자 선택이며 사용자 승인이나 팀 채택을 뜻하지 않는다.
