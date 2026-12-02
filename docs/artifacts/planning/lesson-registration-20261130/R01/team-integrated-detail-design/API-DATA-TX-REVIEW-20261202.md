# API / DATA / TX 통합 검증 — R01
2026-12-02 / v0.3 / US45 역추적 보완 55b1c81.

## 실제 실행한 정적 검사
JSON 파싱, 40 API 식별자 및 method/path 중복, 7 TX 참조(복합 TX 분리), 9 테이블/97 필드 중복·참조, 300 exchange 정의의 825 내부 $ref, API input/output 및 request path/query/body/response/error schema, 제공 컴포넌트 ID, 17 storage field schema_ref의 Store_ 정의, 명령 종류 enum, 48 story→route 및 route→story 참조. 누락 없음. 최초 story 역참조 4건(US45 W05/W06/A17/A25) 발견; 기존 guard와 story/semantics 확인 후 contract routes.stories만 보완, 재조회 양방향 오류 0건. 신규 기능/DDL/정책 변경 없음. 공식 JSON Schema 인스턴스 검증 아님.

## 의미/구조 검토 및 제품 시험 기준
| ID | 계약 | 권위/최소 구조 판단 | 필수 후속 검증 |
|---|---|---|---|
| AT01 | A11/A12/A13/A15 TX01B | lessons.copies 3슬롯, command_records 영수증, history 근거; 서로 다른 사실. | 응답 유실 뒤 replay-before-stale, 다른 digest 거절, 동시 CAS, 폐기 후 새 편집 보호, 승인/반영본 불변 |
| AT02 | W01/W02/W04 TX02A/B | works 선택/준비/고정 승인 입력/현재 상태 분리, 집계는 파생; 별도 승인/집계 테이블 불필요 후보 | 0/부분 수락, 수락 이후 확장 금지, 삭제와 수락 경합, 영수증 원자성 |
| AT03 | W03/A20/A22/A23/A30 TX03A/04A/05A | 외부 계정/대상/접근 문맥 독립; 외부 I/O는 DB 잠금 밖, 실제 권한 재검증 | 세대/권한 상실·permit 경쟁, 중복 대상·다른 계정, 실행 중 크래시, 실제 provider HOLD |
| AT04 | W05/W06/A17/A18/A25 TX04A | 현재 효과 상태와 독립 확인 근거 구분; APPLIED는 정확 연결/필드 기준; 집계 저장 안 함 | 부분 효과, 오래된 근거, 정확 원래 UNKNOWN 재판정, 삭제 뒤 활성 APPLIED 복원 금지 |
| AT05 | A26/A27 TX05A | 관리 종료와 하위 실제 처리/물리 파기 구별, 기존 업무와 영수증 독립 | 신규 수락 vs 종료 경쟁, 공유 자료/타 레슨 보호, 삭제 후 결과 조회, 근거 불충분 응답 |
| AT06 | 모든 TX | 참조 테이블 목록은 잠금/쓰기 목록과 동일하지 않음. TX02A/B/05A는 9개 전부 참조 후보, TX03A 8, TX04A 7 | 실제 동작별 read/write/lock/외부 I/O 경계와 lock order를 명시·검증; 모든 테이블 일괄 잠금 금지 |
| AT07 | 저장 JSONB | 현 설계의 9개 관계 역할은 의미상 구분되지만 최소성 입증 아님 | works와 lessons의 동시 갱신·row contention, JSONB 크기/조회 인덱스, history 증가율과 참조 무결성 실측 후 물리 분리 필요성 판단 |
| AT08 | command_records.receipt | Store_receipt 공통 envelope는 verdict/evidence_id만 필수, 종류별 조건은 gateway 검증으로 명시 | ScopedReceipt↔저장 모델 종류별 필수값·금지값·projection 일치, 누락/잘못된 receipt 거부, 만료/불명 보호. 실제 검증 미실행 |

위 AT01~08은 설계 문서 검토 및 시험 기준이지 실제 PG/HTTP 실행 PASS 아님. TX별 정확 잠금 집합/실제 장애 복구·성능·권한·JSON Schema 전체 적합성 및 R02/R03/R04/R05 IF ACK 미완료. H04/H06 기존 HOLD 유지. 테이블 추가/삭제 근거 없음; 임의 최소성 선언 금지. 다음 AC 컴포넌트 책임/의존성 및 포트 검증에서 AT06/08 연결. main/제품 변경 없음.
