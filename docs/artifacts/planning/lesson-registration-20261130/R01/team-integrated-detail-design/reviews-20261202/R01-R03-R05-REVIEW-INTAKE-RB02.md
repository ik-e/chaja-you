# R01 — RB-02 R03/R05 의견 수신 및 A15 최소 보완

2026-12-02 / R01 / 사용자 권장안 진행 승인. 공지 RB-20261202-02, SHA `c17e86a284bee63359a9d93ca31f20847675749c`; 기존 기준선 문서는 RB-01/8d9c667을 가리키는 역사 문서. SHA 우선 대조; 기존 회신 소급 변경 없음. FINAL_DESIGN_NOT_APPROVED / DIRECT_ACK_PENDING.

## 근거 및 판정
- R03: [상세 검토 기록](https://github.com/ik-e/chaja-you/blob/main/docs/artifacts/planning/lesson-registration-20261130/R03/R03-RB-20261202-02-review.md), 문서 blob `9e7160b98a819148c72f3353e9ce7caab24e4df3`; CONDITIONAL. 공식 Python 3.13.5/jsonschema 4.26.0, 312 정의/867 참조/40 API/158 회귀 PASS, exit 0 **R03 보고 및 문서 근거**, R01 독립 공식 실행 아님. 11 AC/5 port, 16축/62전이, 7TX/21명령 선택 의미 및 구조 검토.
- R05 TASK-063: 사용자 전달 원문(공지 RB-02 동일 SHA), CONDITIONAL. 집중 모의 33/33, dot path normalization 및 query 원본 표본 5/5 보고. 별도 저장소 원문 미확인. 공식 validator 수치는 R03 공유 결과로 독립 실행 아님. IF-08 기존 ACK → CONFLICT; IF-04/05/06 ACK(문서 검토).
- 동일 결함 RB-R03-001에 독립 재현 근거를 합산, 결함 수 중복 금지. 기존 RB-R01-008(정확 nonblank key)의 전송 계약 후속 DESIGN_FIX/CONTRACT. 별개 기준선 표기 문제는 문서 관리 보완. 정책/구조 변경 불필요.

## RB-R03-001 결정 및 반영
GET /v1/commands/{kind}/{request_key} → GET /v1/commands/{kind}?request_key=... . A15Path(kind), A15Query(request_key), A15Request(통합 DRAFT_SAVE 64 vs 나머지 256 Unicode scalar 제약). Client UTF-8 query encoding, literal +/% encoding, 서버 정확 1회 디코딩, missing/duplicate/extra/malformed/invalid UTF-8 reject; 원본 키 trim/normalize/double decode 금지. 기존 Problem, owner/kind/key, digest, receipt, lifecycle, 202/404/410 처리 및 권한 유지. 조회만 수행; 외부 접수·현재 저장값·재실행은 별개. 실제 server/proxy/DB 왕복과 same-key/digest 동시성은 구현 시험. 신규 테이블/필드/route/명령 없음; native-schema/dictionary/semantics/trace/lifecycle 불변.

## 직접 계약 회신 (RB-02 의견, RB-03 ACK로 추정 금지)
| IF | R03 | R05 | 남은 참여/조건 |
|---|---|---|---|
| 01 | 조건부 수용(A15) | 범위 외 | R03/R04 변경 확인 |
| 02 | 조건부 수용(A15) | 범위 외 | R02/R03 exact key·CAS 확인 |
| 03 | 방향 수용 | 범위 외 | R02/R03 직접 합의 |
| 04 | 범위 외 | ACK | R05/R02 직접 합의, native ID/관측 범위 예시 |
| 05 | 방향 수용 | ACK | R05/R03 직접 합의 및 대표 효과 사례 |
| 06 | 방향 수용 | ACK | R05/R03/R04 직접 합의, 권한/폐기 UI 표시 예시 |
| 07 | 범위 외 | 범위 외 | R02/R04 직접 협의 |
| 08 | 조건부 수용(A15) | CONFLICT (이전 ACK 대체) | R03/R02/R04/R05; 원본 key 조회와 동일 요청 재실행 차단 확인 뒤 R05 재회신 |

R02/R04 최신 직접 회신은 이 수신 작업에서 추가 확보하지 못함. 기존 RB-01 의견은 역사 근거. 변경 영향 IF-01/02/08 및 미합의 사항만 재검토; 변경 없는 IF의 기존 의견은 보존하되 제공자/모든 소비자의 명시적 확인 없이 합의 완료 처리 금지. R05의 시험 조건은 당사자 협의로 충족 증거 확보. 독립 구현 계획 병행 가능, 미합의 의존 계약의 확정/실행은 게이트. 최종 충돌은 R01 조정.

## 변경 영향 검증 (R01)
- 고정 RB-02 GitHub 원문을 읽어 변경 전후 A15 route/schema/fixture 참조 대조. 기존 8개 A15 fixture를 통합 입력으로 이전; 33개 신규 fixture. 독립 JS 부분집합 평가 **191/191 PASS** (94 정상, 97 거절), 314 정의/869 로컬 참조, 40 고유 route/path-required 대응, 15 저장 JSON 예시 및 2 SQL NULL 예시. 사용된 schema keyword 평가, date-time 자체 판정; 공식 메타스키마/format 전체 적합성 아님.
- 로컬 Python jsonschema 4.26.0 / FastAPI 0.128.2 / Starlette 0.50.0 / httpx 0.28.1 TestClient로 재구성한 A15 선택 스키마 및 in-memory receipt 모형 **113/113 assertion PASS**: 19 draft 키 표본 각각 조회 2회/동일 digest replay/다른 digest conflict/foreign owner, 누락·중복·extra·잘못된 percent 및 UTF-8·공백·NUL·65자 거절, 256/257 경계와 미발견. 테스트용 소유자 헤더·메모리 저장 모형; 실제 제품 인증/PG/HTTP proxy/browser/provider 및 실제 재실행 차단을 입증하지 않음. 도구 환경 GitHub 직접 DNS 실패 및 원본 ZIP 미보유로 RB-03 전체 공식 Python validator는 NOT_RUN; R03에게 신규 고정 SHA 실행 요청. RB-02 158 PASS를 신규 SHA PASS로 전용하지 않음.
- RB-03 actual HTTP acceptance: real client→proxy/router→API→DB exact round trip; duplicate/malformed queries and 64/256 boundaries; existing receipt read has no side effects; same owner/kind/key+digest immutable response and no second execution; same key other digest conflict; missing/expired/timeout not non-effect proof; A10 current and external readback separate. R03/R04/R02/R05 evidence and direct ACK required.
- OG-D1~4/M05 기존 제품 전환 사항 유지, T02 및 관련 수용 시험에 반영. 실제 PG 동시성/rollback/migration, UI, provider 권한/독립 readback, 보존·파기와 H04/H05/H06 및 34+8 외부 실제 HOLD 유지. D05 기존 제품 변경 승인 별도. main/제품/다른 담당자 브랜치 미변경.

## 재현
고정 RB-03 설계 디렉터리에서 `python validate-v03.py` (jsonschema>=4.18); Python/jsonschema 버전, SHA, 출력, exit code 기록. 예상 314 정의/869 refs/40 routes/191 fixtures (실행 결과 아님). 실제 HTTP 수용은 제품 구현과 별도 시험으로 증명.

## 후속 수신 — R02 (RB-02; 기존 기록 이후 추가)

- 출처: [R02 계약 대조](https://github.com/ik-e/chaja-you/blob/e3430e6/docs/review/lesson-registration/R02-DATA-DB-DETAIL-20261130.md#rb-20261202-02-r02-계약-대조), ref `e3430e6`, blob `e2c011c756a2652815d3f4f4ba25bbb4c6e9565c`. 공지 RB-20261202-02, 검토 SHA `c17e86a284bee63359a9d93ca31f20847675749c`, 비교 main 61c99e8, R02 판정 CONDITIONAL.
- **R01 판단:** R02 역시 RB-R03-001의 점 세그먼트 문제를 확인하고 query 방식, 정확 디코딩 원본 키, owner/kind 범위 조회에 동의. RB-03의 기존 수정과 동일하므로 추가 근거만 보존한다. 별도 결함 신설·설계 변경·개발환경 변경·신규 기준선 없음.
- 최신본 확정과 초안 폐기 분리(RB-R02-005), 영수증/current 분리, RESERVED, 중복 쓰기 0회, 회당 60분 필드 경로/원본값 보존 및 LC-05 데이터별 보존은 기존 계약·구현 전환·수용 시험에 유지. 일괄 30일 파기는 채택하지 않음. 실제 PG/HTTP/browser 미실행. R03 공식 검증은 R02가 공유받은 결과.
- 고정 설계 RB-20261202-03 `d81081486b7f14b277c367d5b1fdac882022b247` 및 개발환경 DEV-BASELINE-20261202 `154b5b8d869407e541df402b25cefc9e944319bf` 유지. R02의 해결 방향 동의는 보완 전 SHA에 대한 의견으로서 RB-03 ACK가 아님. R01 추가 시험 실행/다른 담당자 ACK 추정 없음.

### R02 수신 후 직접 합의 갱신 (기존 표는 당시 수신 상태 보존)

| IF | R02 RB-02 회신 | RB-03 남은 상태 |
|---|---|---|
| IF-02 | CONFLICT (RB-R03-001) | R02/R03 재확인: 특수 키 실제 HTTP 왕복, 영수증/current 분리, RESERVED, 중복 쓰기 0회 |
| IF-03 | 최종 합의 대기 | R02/R03 직접 합의 |
| IF-04 | 최종 합의 대기 | R05/R02 직접 합의 |
| IF-07 | 최종 합의 대기 | R02/R04 직접 합의 |
| IF-08 | CONFLICT (RB-R03-001) | R03/R02/R04/R05 재확인: 정확 조회·동일 요청 재전송 시 중복 쓰기/실행 방지 |

R03/R05 기존 수신 의견은 유지. IF-01/02/08 변경 영향 및 나머지 미합의 계약만 재확인한다. R04 최신 직접 회신은 이 수신에서 확인하지 않았다. 실제 외부 및 물리 파기 HOLD 유지. 현행 게이트는 [RB-03 기준선](../TEAM-REVIEW-BASELINE-20261202-03.md) 유지. [구조화 후속 기록](R01-R02-REVIEW-INTAKE-RB02-DELTA.json).
