# 통합 테스트 결과서

| 항목 | 값 |
|---|---|
| 문서 상태 / 버전 | Step 5 검토용 초안 / revision-20261229 0.1 |
| 배포 URL / 확인 시각 | https://drt2b3ypckvmm.cloudfront.net/ / smoke 2026-12-29 11:59 KST, UI 사례별 시각은 고정 QA 기록 참조 |
| 소스 SHA | 실제 AWS 개발 배포 `acdf410cc1db2abccd405c3567b98e41eeef00bd`; 합성/부하 시험별 기준은 표에 분리 |
| 배포 이미지 태그 | `api-<SHA>`, `worker-<SHA>`에서 digest 고정 배포. digest 문자열은 제공 증거에 없어 미기재 |
| 환경·기간·상태 | AWS 개발 UI/업무 기록, 2026-12-29; 합성 DB/ASGI 및 HTTP 시험 분리. 사례별 PASS/FAIL/BLOCKED/미검증 |

## 1. 예외 테스트 결과

고정 QA는 개발 배포의 관측 결과이며 전체 API 예외 커버리지로 환산하지 않는다.

| 시험 ID | 요구/화면/API | 조건 및 실제 결과 | 상태 |
|---|---|---|---|
| QA-06 | S-02 저장 / 레슨 수정 | 숫자 입력에 focus된 상태에서 저장 click 1회: GET은 관측됐으나 PUT 없음. reload 시 이전 65,000원. Tab으로 blur 후 저장하면 66,500원 반영 | FAIL (특정 조작) |
| QA-08 | S-02 동시 수정 / 레슨 버전 충돌 | 두 탭 각각 입력 확정 후 다른 값 저장, 두 번째 탭에 비교 modal, 서버 내용을 선택해 66,600원 유지 | PASS (조건 제한 있음) |
| QA-15 | S-04/S-05 크몽 인증 / W02 | 신규 로그인 요구, 취소 후 이전 결과 보존. 새 인증·새 목록은 미검증 | PASS/미검증 구분 |
| QA-18/19 | 플랫폼 READ | 뮬 조회 경로 미검증, 로그인 요청 미시작; 힙합LE 외부 접근 실패, 재로그인 요청하지 않음 | BLOCKED |
| QA-20 | 프람피 W03 | W02 취소는 정상. W03 만료가 화면에 로그인 완료로 오표시; W03 취소 미지원 | FAIL / 미지원 |
| QA-21/26 | 힙합플레이야 READ | 기존 D8 HTTP 429, 이후 접근 실패 및 상태 미확정. 재시도하지 않음 | BLOCKED/미검증 |
| QA-22/23 | 인증/세션 | 로그아웃 후 보호된 URL 로그인 요구. 같은 계정 재로그인 재시도는 성공했으나 첫 기기확인 후 LOGIN_CSRF_INVALID 관측. 다른 계정 격리는 미검증 | PASS 및 결함 관측 |
| QA-30 | 외부 UPDATE / W03 | HTTP 200 접수 후 파일 입력 단계 응답 유실, `effect=unknown`, 최종 `EXTERNAL_EFFECT_UNKNOWN`; 재실행 안 함 | FAIL (외부 효과 미확인), 안전 보호 PASS |
| 배포 smoke | `/`, `/health`, `/ready`, `/release.json` | 각 HTTP 200, 기대 release SHA 일치 | PASS 4/4 (read-only) |

원문별 시각·제약은 [QA-CLOUD](https://github.com/ik-e/chaja-you/blob/140464fd0e0bc775e1e689ea8e2b3eeecddf3f11/docs/submissions/evidence-20261229/QA-CLOUD-20261229.md), [QA-LOGIN](https://github.com/ik-e/chaja-you/blob/140464fd0e0bc775e1e689ea8e2b3eeecddf3f11/docs/submissions/evidence-20261229/QA-LOGIN-20261229.md)에서 확인한다.

## 2. 결함 조치 및 재검증

현재 고정 QA 기록은 발견 시점의 결과다. 개발 중인 수정에 대한 배포 후 재시험 evidence가 없으므로 결함을 Closed로 바꾸지 않는다.

| 결함 ID | 현상 / 관련 기능 | 발견 근거 | 상태 | 종료에 필요한 증거 |
|---|---|---|---|---|
| DEF-UI-01 | S-02에서 입력 focus 상태로 저장 click 시 PUT이 발생하지 않는 경우 | QA-06 | Open (수정/통합 재시험 대기) | 직접 click 1회→레슨 수정 API 1회→reload 후 값 일치, 키보드 및 충돌 회귀 |
| DEF-WORK-01 | W03 만료를 로그인 완료/처리 완료처럼 표시; W03 취소 범위 없음 | QA-20, QA-LOGIN | Open | 만료·취소·복수 대상 정책, 내부/외부 상태 구분, 배포 후 동일 케이스 재실행 |
| DEF-PLAT-01 | 프람피 보완값 W01 미반영 / 일부 READ 경로 미검증 | QA-OBSERVATIONS, QA-18/19 | Open 또는 미검증 | 플랫폼별 고정 입력·응답 및 UI 결과 비교; 실제 외부 계정·허용 범위 안에서만 시험 |
| DEF-AUTH-01 | Google 기기 확인 뒤 최초 로그인에서 LOGIN_CSRF_INVALID | QA-23 | Open (원인 미확정) | request/cookie/redirect 안전 로그 분석과 같은 환경 회귀. CSRF 통제 완화 금지 |
| DEF-KMONG-01 | 외부 CREATE는 존재 확인됐지만 가격 상세 독립 관측 실패; UPDATE 응답 유실 후 effect unknown | QA-27~31 | Open / 안전 차단 유지 | 독립 READ로 변경 필드 입증, 안전한 미변경 파일 처리, 외부 상태 확인. UNKNOWN 재실행 금지 |
| DEF-PERF-01 | 격리 D20_LONG ASGI p95 2.202s가 2s 목표 초과 | load fixture `D20_LONG` | Open (성능 목표 미달) | 동일 조건의 승인된 후속 측정 및 원인/목표 결정 |

수정 전후 코드는 별도 개발 변경이 완료·배포됐다는 고정 기록이 없으므로 SHA `acdf410...`을 관측 기준으로 쓴다. 수정 브랜치의 결과나 로컬 시험은 배포 검증 완료로 간주하지 않는다.

## 3. 연계 증빙

| 연결 ID | 업무/요구 영역 | 소스·계약 | 증빙 | 범위 |
|---|---|---|---|---|
| INT-LESSON | 레슨 저장·복원·파일 | `product/lesson-registration-next/frontend/src/ui/lesson/`, backend lesson/material routes 및 Postman runtime smoke/branch collection | QA-01~08, QA-13~14, frontend unit tests 및 API test assets | UI 실관측과 자동 fixture를 구분. QA-06 FAIL |
| INT-WORK | 준비·조회·실행·상태 | preparation service, work APIs; W01/W02/W03/W04 contracts | QA-09~12, QA-15~21, QA-27~31, Postman W01/W03-ready assets | 상태 접수·외부 효과 독립 판정. 실제 외부 쓰기 제한 |
| INT-AUTH | 로그인·계정 격리 | identity/session APIs, DB account scope constraints | QA-22/23, backend identity/Postgres/session tests | 기존 fixture의 시험은 실계정 2개 격리와 구분 |
| INT-DEPLOY | 실제 개발 릴리스 | `.github/workflows/r01-dev-deployment.yml`, CDK stacks, compose.dev | run 52433008908 / 52436818570, 4-path smoke | 실제 배포 성공, 기능 통합/인증 QA 아님 |
| INT-LOAD | 처리량/지연 | load fixture plan and summaries at evidence commit | public GET A and isolated C/D report | A SHA `5bb1dd1`; C/D fixture; not same as acdf authenticated QA |
| INT-TEAM | R02/R03·코디네이터 QA | fixed `QA-OBSERVATIONS.md` | 팀 관찰 요약, QA-CLOUD detailed cases | 요약의 원작성자별 독립 검증 및 수정후 재시험은 별도 확인. 자료에 없는 owner별 시험 ID는 만들지 않음 |

Postman/Newman collection/environment 파일은 소스 저장소에 있으나, 이번 고정 evidence는 각 컬렉션의 최신 실행 원본/통합 집계 결과를 모두 제공하지 않는다. 따라서 파일의 존재를 Newman pass 수치로 바꾸지 않는다. DB 제약은 schema와 PostgreSQL tests가 계약 근거이며, AWS QA는 별도 실제 환경 결과다. 상세 추적은 [구현·시험 추적표](05-implementation-test-trace.md).

## 4. E2E 테스트 명세 및 결과

| 케이스 | 사용자 흐름 | 검증 결과 | 분류 |
|---|---|---|---|
| E2E-01 | 로그인→레슨 목록→초안 저장→새로고침 복원 | QA-01/02 PASS | 실제 AWS dev UI |
| E2E-02 | 미디어 업로드→미리보기/저장 후 재조회 | QA-03/04 PASS | 실제 AWS dev UI, 시험용 파일 |
| E2E-03 | 레슨 변경→플랫폼별 준비 결과→승인 전 중단 | QA-05~12 PASS 범위와 QA-06 FAIL 구분 | 실제 AWS dev UI, 외부 등록 없음 |
| E2E-04 | 플랫폼 READ→내부 레슨 import→중복 연결 표시 | QA-16/17 PASS(흐름), field parity 미검증 | 실제 AWS dev UI; 외부 등록물은 읽기만 |
| E2E-05 | 로그아웃→보호 URL→동일 계정 재로그인 | QA-22 PASS, QA-23 최초 CSRF 오류 및 재시도 성공 | 실제 AWS dev; 타 계정 격리 미검증 |
| E2E-06 | W03 실행→응답 유실→W04 결과/안전 차단 | QA-30 unknown, 자동 재실행 금지 | 실제 외부 쓰기 시도 1건, 성공/실패 미확정. 재시도 없음 |
| E2E-07 | 20 VU 10분 서비스 흐름 부하 | 요청 200/200, 기대 응답 1600/1600, duplicate 0; ASGI p95 2.202s | 격리 합성/fixture; 실제 브라우저 아님; 목표 fail |

20 VU 시험은 virtual users이며 20개의 브라우저 세션 동시 실행을 뜻하지 않는다. 외부 로그인 대기, 파일/S3 실사용 규모, 외부 플랫폼 쓰기 성공률은 포함하지 않는다.

## 5. 결함 관리

기록은 시험 결과를 PASS/FAIL/BLOCKED/UNKNOWN/미검증으로 분리한다. 내부 작업 수락(HTTP 202/200), DB applied 저장, 외부 effect confirmed, 외부 독립 재조회는 서로 다른 관측이다. QA-27 CREATE의 외부 항목 존재와 QA-28 가격 field 관측 실패는 따로 유지한다. QA-30 응답 유실은 외부 효과 `unknown`으로 남기고 QA-31 삭제를 우회하지 않은 차단도 기록한다.

A·B 수정 진행 상태를 근거 없이 닫지 않는다. 해당 개발 변경을 이 초안에서 특정 branch/PR에 귀속할 자료가 없어, 관측된 연관 결함을 Open으로 두고 통합/배포 후 갱신 대상으로 지정한다. 변경 코드 SHA, 같은 시험 ID의 재실행 증거, 이전 결과와 새 결과가 모두 있어야 상태를 갱신한다.

## 6. 요약

- 실제 AWS 개발 배포가 배포 SHA `acdf410...`로 반영되었고 네 개 read-only smoke 경로가 모두 통과했다.
- 레슨 저장/복원, media preview, 준비 화면, 플랫폼 READ/import 및 인증 흐름 일부를 실제 UI에서 관측했다. 기능별 조건 및 미검증 경계가 있다.
- QA-06 저장 click 누락, QA-20 W03 만료 오표시, QA-23 최초 CSRF 오류, QA-30 외부 쓰기 효과 미확인을 성공 결과와 함께 숨기지 않았다.
- 외부 CREATE/UPDATE/DELETE 전반의 지원·실검증은 플랫폼별로 다르다. 게시글형 역변환은 범위에서 제외한다. 모든 플랫폼 CRUD가 검증된 것으로 주장하지 않는다.
- 격리 D20_LONG은 요청/기대응답 모두 완료되었으나 p95 목표 2초를 넘었다. 이를 무중단/자동확장 성능 증거로 사용하지 않는다.
- 최종 통합 QA 이후 수치·결함 상태·캡처·코드 SHA를 갱신할 수 있도록 현재 문서는 검토용 초안이다.
