# R01 — 팀 회신 전 구현 전환·공통 준비

2026-12-02 / R01 / INDEPENDENT_PREPARATION_COMPLETE_ACTIVATION_PENDING.
R01 사용자 보고: 디스코드 기준선 전달 완료. 수신/계약 ACK는 대기. 실제 구현 개시·신규 TASK 활성화·배포 승인과 분리한다. [구조화 원장](R01-IMPLEMENTATION-READINESS-20261202.json) · [기존 개발 기준](DEV-BASELINE-20261202.md) · [RB-03 고정 원본](https://github.com/ik-e/chaja-you/tree/d81081486b7f14b277c367d5b1fdac882022b247/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design) · [R02 포함 검토 이력](https://github.com/ik-e/chaja-you/blob/a1272285c29429baedf79b68e34603fff342dfe8/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/reviews-20261202/R01-R03-R05-REVIEW-INTAKE-RB02.md).

## W01 단계 및 TASK 전환 준비
main `61c99e845dde2aaa299dbdbe5577b478bc75c3e0`, 현재 PHASE-20261126-01 / TASK-055~059 활성, TASK-048~054 신규 실행 보류 확인. 다음 단계 의도: 핵심 사용자 흐름을 동일 RB-03 계약과 MOCK 외부 경계에서 구현/통합하고 실제 권한·효과 증거를 별도 검증한다. 기존 7개 package/owner 및 소유 경로 재사용, 담당자는 내부 기술·계획·작업 순서를 선택한다.

| 이전 TASK | 담당 | package | 후속 범위 후보 |
|---|---|---|---|
| TASK-048 | R01 | common | common contract pins, integration/test/deploy R01 |
| TASK-049 | R02 | r02-preparation | data preparation + data rules R02, PG boundary with R03 |
| TASK-050 | R03 | r03-app | app/API/PG store R03, owner agreement |
| TASK-051 | R04 | r04-web | UI/Viewer consumer R04 |
| TASK-052 | R04 | r04-soomgo | Soomgo mock adapter R04 |
| TASK-053 | R05 | r05-remote | remote runtime R05 |
| TASK-054 | R05 | r05-kmong | Kmong mock adapter R05 |

055~059의 기존 결과는 소급 완료하지 않는다. R01 058의 설계 산출물은 RB-03 연결, 공식 validator/IF 및 정산 대기. R02/R04/R05 독립 조사·R03 행동 도출의 기존 근거/미확인 의무를 보존한다. 048~054 역시 결과·브랜치·남은 의무 유지. 새로운 phase 및 후속 TASK ID는 현재 main/열린 PR/활성 브랜치/예약 번호를 재확인한 후 등록; 기존 owner 결과·TASK 직접 수정하지 않음. 현 CURRENT와 Phase/TASK 포인터 변경 없음.

활성화 순서: 공식 검증/필수 계약 충돌 정리 → R01 승인 → 기존 작업 정산 및 후속 TASK/phase/current.json 일관 갱신 → tools/project_docs.py 생성·check → 공통 파일 반영 및 팀원에게 기준 SHA 안내. 팀 계획/필수 의존성 근거에 따라 배정·일정 조정. 미합의 계약에는 실행/병합 승인 없음.

## W02/W03 공통 제품 기준 및 로컬 준비
기존 제품은 11/24 pin과 legacy dev.py를 사용하므로 이를 RB-03 런타임 계약으로 가장하지 않는다. [공통 pin 검사](../../../../../../product/lesson-registration/contracts/RB03-PREPARATION.md)와 별도 실행기 `product/lesson-registration/contracts/check_rb03.py` 준비. DEV-BASELINE JSON의 11개 고정 blob을 git show로 확인하고, 임시 디렉터리에서 원래 공식 validator를 선택 실행한다. 기존 4 legacy pin·dev.py·fixture·stub·CI·lock 그대로. 실제 RB-03 provider 구현, shared fixtures, HTTP route 및 schema 소비 코드는 관련 IF 합의/owner 이후 전환한다. WORKSPACE에 다음 기준 참조만 추가(비활성; old pins 불변). 
- 로컬 도구 probe: Git 2.47.3, Python 3.13.5, uv 0.10.0, jsonschema 4.26.0; Python 3.12/제품 lock 재현 아님. GitHub 원격 DNS 해석 실패; Docker/psql 없음, psycopg 미설치. 실제 제품 checkout/install/doctor/test 및 공식 전체 RB-03 Python 미실행.
- 검사기 py_compile 및 합성 Git 저장소 정상 확인·공식 호출 흉내·오류 거절 총 6/6. 실제 RB-03 실행 아님. 기존 A15 합성 모형 재실행 113 assertion PASS, 실제 제품 시험 아님. 재현 `python product/lesson-registration/evidence/check_rb03_synthetic.py`.
- 로컬 checkout 후 정확 설계/환경 ref fetch, 해당 preparation branch의 제품 경로에서 `uv sync --locked --python 3.12` 및 기존 [LOCAL-SETUP](LOCAL-SETUP.md) 검증. 신규 pin만 `uv run --locked --python 3.12 python contracts/check_rb03.py --validate`. 공식 결과는 실제 SHA/환경/exit 기록; 191 예상 fixture, PASS를 미리 주장하지 않음.

## W05 MVP 범위 및 W06 통합 시험 준비
12/8 크몽 최초 등록 목표 유지. 실제 최초 등록과 기존 외부 임시저장 제출, 합성 사이트 신규 등록을 서로 구분한다. **12/8 먼저 MOCK 단일 플랫폼 전체 흐름을 실제 내부 모듈로 연결하는 개발 목표**를 둔다. 실제 크몽 최초 등록 목표는 허용/권한/보안/독립 실제 접수 증거가 충족될 때에만 달성이다. 1/4 최종 목표 유지; 기획 V1.2 §11.4의 복수 플랫폼 원본 재사용/대표 갱신/통합 확인 가치에 맞춰 숨고를 다음 후보로 계획하되 권한·실제 범위·공수 재확인. 7개 플랫폼 조사 범위는 그대로, 전 플랫폼 구현을 필수로 확대하지 않는다. 목표일 달성이나 추가 범위 승인 없음.

| 통합 검증 | 흐름 | 주요 API | 관련 역할 | 판정 조건 |
|---|---|---|---|---|
| M1 | own and lesson | A01/A02/A07/A09/A10/A11/A12/A13/A14/A15 | R02/R03/R04 | Actual PG + HTTP + browser: exact persisted latest/draft/receipt and UI, wrong owner/stale blocked; A15 original special Unicode key exact, repeated/malformed rejected, RESERVED not success. No inferred external applied value. |
| M2 | prepare and compare | A16/A35/W01/W02/A09/A14 | R02/R03/R04/R05 | Exact field provenance and validated values; missing/uncertain fields block applicable admission or guide, 60min/price input preserved; only selected work/target/override changes; old replay shape not evidence. |
| M3 | external access | W03/A19/A20/A22/A23/A30 | R03/R04/R05 | Correct owner/generation/scope, same-origin viewer, no secret persisted, blocked wrong account/unverified permission, old viewer input denied; no external actual calls, cleanup status explicit. |
| M4 | review and acceptance | W01/W02/W04/A15/W05 | R02/R03/R04/R05 | Exact immutable approval, one admitted effect per authorized scope, no approval reuse/extra effect; zero not completed and remainder not silently accepted; no new effect on replay. |
| M5 | synthetic creation and observation | W04/W05/W06/A17/A18/A25/A32 | R02/R03/R04/R05 | Observed exact MOCK receipt and field evidence stored, current/applied independent, no effect asserted from transport or input copy, stored GET no provider call. No ACTUAL or real MVP claim. |
| M6 | failure and reconciliation | A15/W05/W06/A17/A18/A25/A32 | R02/R03/R04/R05 | Internal receipt versus external result independent, no second write/submission, preserved UNKNOWN/claim, exact later authorized observation only; UI action guide not completion. |
| M7 | lifecycle and isolation | A26/A27/A10/A11/A15/W04/W05/A17/A30 | R02/R03/R04/R05 | Retire-first blocks new work, accept-first retains exact existing evidence/protection; no automatic physical purge, no secret/session leakage; no cross-owner or mock-to-actual promotion. |
| M8 | user value and release distinction | A09/A16/W05/W06/A17/A18 | R01/R02/R03/R04/R05 | Record active user time, re-entry/corrections, completion evidence, uncertainty, execution cost if measured; no invented threshold or real user/value claim. Actual first registration separately requires provider authorization and independent actual evidence. |

각 케이스의 상세 시나리오 및 IF는 JSON 원장 참조. 기존 RB-03 trace/계약·UI 28장면·OG-D1~4/M05·수용 원장에 연결하는 **통합 최소 흐름 후보**이지 전체 40 route 및 48 story를 대체하거나 삭제하지 않는다. 기존 제품 22 gate 및 오래된 fixtures를 신계약 통과로 간주하지 않는다. 실제 통합 시작 후 동일 commit/artifact, 실행 명령·데이터 환경·기대/관측·PASS/FAIL/NOT_RUN·근거·남은 위험 기록. 내부 실제 HTTP/PG/browser와 외부 mock 분리, 모의 성공 fallback 금지. 실제 효과/비용/가치/안전은 별도, 모의 PASS로 승격 금지. 7개 package 공통 의존 순서만 연결하고 내부 구현 일정은 owner 협의.

## W07 강사 VM 및 W08 AWS 사전 준비
실제 SSH 정보 미확인, 자원 변경 없음. 접속이 허용되면 읽기 전용 확인: `cat /etc/os-release`, `uname -m`, `getconf _NPROCESSORS_ONLN`, `free -h`, `df -h`, `command -v docker`, `docker --version`, `docker compose version`, `id`; 운영자 허용 범위에서 외부 연결/포트 정책·설치/실행 권한 확인. 실제 비밀·개인 IP/접속키는 기록하지 않음. 테스트 DB/자료/설정/브라우저 profile 분리, loopback/접근 제한, MOCK, 본인 시험 자원만 삭제. Docker 설치/VM 사용 권한·용량 확인 전 배포 없음.

AWS 기본 방향 기존 유지: EC2/Compose, RDS PostgreSQL, ECR, IAM/Secrets Manager, VPC/SG/HTTPS/WSS. 앱/원격 브라우저 컨테이너 경계 및 동시성은 측정 후 결정. R01/R05 session cleanup·resource budget, R02/R03 PG major/driver/migration, R03/R04 origin과 health 접점이 입력이다. AWS region/instance/storage/백업·복구·롤백·비용, TLS 진입점·보안 그룹/네트워크 상세는 해당 입력 확보 후 최종 확정. 운영 secrets와 일시적인 외부 auth를 구분, 후자는 영속화 금지. 같은 이미지 digest를 검증 후 배포; 실패 시 이전 검증 이미지와 호환 가능한 DB 복구 경로 검증, 무조건 DB rollback/데이터 폐기 금지. AWS/VM 리소스 미생성, 실제 비용·용량 미확정. 기존 DEPLOYMENT-DIRECTION 기준 유지.

## 다음 행동과 제약
R01: checker 및 준비 결과 확인, 팀 IF/공식 validator 및 로컬 회신 수신 후 phase/TASK 활성화와 실제 공통 통합 실행으로 전환. VM 접근 허용 정보가 오면 독립 점검. 12/8 목표에 대한 가용성/잔여 추정은 owner 회신 없이 확정하지 않음.
main, 제품 런타임 코드, CI, lock, CURRENT, TASK 원본과 팀원 파일 미변경. 실제 외부/유료 모델/H04/H05/H06 및 34+8 HOLD 유지.
