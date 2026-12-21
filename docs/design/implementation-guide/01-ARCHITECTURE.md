# 시스템 아키텍처

> 현행 기준의 읽기용 파생 문서. [기준 원장](../api/IMPLEMENTATION-BASELINE.json) 우선. FILE-01 및 OpenAPI 17.5가 이전 wire보다 우선하며, DB는 수정 DDL 우선. 과거 로컬 실행기 및 이전 DB 계약은 적용하지 않는다.

## IMPLEMENTATION-RUNTIME-ARCHITECTURE-V03.json

[고정 원본](https://github.com/ik-e/chaja-you/blob/649cfb0a04fd07ca5e9f7157420cfae0bf6fbfac/docs/members/R01/workspace/api-design-20261216/IMPLEMENTATION-RUNTIME-ARCHITECTURE-V03.json)

- **status**: SELECTED_LOGICAL_BASELINE_IMPLEMENTATION_UNVERIFIED
- **source**: df5c3a069134ccd2e2294dc030329cc948667001
- **principle**: retain logical owners; separate code module, execution process and resource pool; no new business functions

## functions


- **id**: NF001
- **name**: Google 인증 증거 검증
- **status**: active
- **owner**: identity
- **resource**: network
- **execution**: application_core

- **id**: NF004
- **name**: 자체 세션 발급
- **status**: active
- **owner**: identity
- **resource**: local_code
- **execution**: application_core

- **id**: NF005
- **name**: 자체 세션 검증
- **status**: active
- **owner**: identity
- **resource**: local_code
- **execution**: application_core

- **id**: NF008
- **name**: 자체 세션 무효화
- **status**: active
- **owner**: identity
- **resource**: local_code
- **execution**: application_core

- **id**: NF006
- **name**: 대상별 접근 권한 검증
- **status**: active
- **owner**: identity
- **resource**: local_code
- **execution**: application_core

- **id**: NF002
- **name**: 자체 계정 생성
- **status**: active
- **owner**: identity
- **resource**: database
- **execution**: application_core

- **id**: NF003
- **name**: 폐기 계정 복원
- **status**: active
- **owner**: identity
- **resource**: database
- **execution**: application_core

- **id**: NF007
- **name**: 계정 정보 조회
- **status**: active
- **owner**: identity
- **resource**: database
- **execution**: application_core

- **id**: NF009
- **name**: 계정 논리 삭제 및 소유 객체 정리
- **status**: active
- **owner**: identity
- **resource**: database
- **execution**: application_core

- **id**: NF010
- **name**: 레슨 최초 생성
- **status**: active
- **owner**: lesson
- **resource**: database
- **execution**: application_core

- **id**: NF011
- **name**: 레슨 목록 조회
- **status**: active
- **owner**: lesson
- **resource**: database
- **execution**: application_core

- **id**: NF012
- **name**: 레슨 저장본 조회
- **status**: active
- **owner**: lesson
- **resource**: database
- **execution**: application_core

- **id**: NF013
- **name**: 레슨 작성·편집
- **status**: active
- **owner**: lesson
- **resource**: local_code
- **execution**: application_core

- **id**: NF014
- **name**: 편집본 저장
- **status**: active
- **owner**: lesson
- **resource**: database
- **execution**: application_core

- **id**: NF015
- **name**: 최신본 확정 저장
- **status**: active
- **owner**: lesson
- **resource**: database
- **execution**: application_core

- **id**: NF016
- **name**: 확인된 반영본 저장·동기화
- **status**: active
- **owner**: lesson
- **resource**: database
- **execution**: application_core

- **id**: NF017
- **name**: 개별 저장본 삭제
- **status**: active
- **owner**: lesson
- **resource**: database
- **execution**: application_core

- **id**: NF018
- **name**: 레슨 논리 삭제
- **status**: active
- **owner**: lesson
- **resource**: database
- **execution**: application_core

- **id**: NF019
- **name**: 자료 추가
- **status**: active
- **owner**: lesson
- **resource**: database
- **execution**: application_core

- **id**: NF020
- **name**: 자료 참조 변경
- **status**: active
- **owner**: lesson
- **resource**: database
- **execution**: application_core

- **id**: NF021
- **name**: 자료 참조 제거
- **status**: active
- **owner**: lesson
- **resource**: database
- **execution**: application_core

- **id**: NF023
- **name**: 외부 선택 정보 편집본 저장
- **status**: active
- **owner**: lesson
- **resource**: database
- **execution**: application_core

- **id**: NF073
- **name**: 레슨별 마지막 외부 관측 정보 제공
- **status**: active
- **owner**: lesson
- **resource**: database
- **execution**: application_core

- **id**: NF022
- **name**: 내부 저장 결과 확인
- **status**: active
- **owner**: lesson
- **resource**: database
- **execution**: application_core

- **id**: NF024
- **name**: 지원 플랫폼 목록 조회
- **status**: active
- **owner**: reference
- **resource**: database
- **execution**: application_core

- **id**: NF025
- **name**: 지원 업무·선행 조건 제공
- **status**: active
- **owner**: reference
- **resource**: database
- **execution**: application_core

- **id**: NF026
- **name**: Reference 조회
- **status**: active
- **owner**: reference
- **resource**: database
- **execution**: application_core

- **id**: NF027
- **name**: 외부 규격 관측
- **status**: active
- **owner**: reference
- **resource**: browser
- **execution**: reference_observation_via_owner

- **id**: NF028
- **name**: 규격 차이 비교
- **status**: active
- **owner**: reference
- **resource**: composition_or_cpu
- **execution**: application_core

- **id**: NF029
- **name**: Reference 변경 후보 생성
- **status**: active
- **owner**: reference
- **resource**: conditional_ai
- **execution**: core_via_ai_runtime

- **id**: NF030
- **name**: 검증된 Reference 변경 반영
- **status**: active
- **owner**: reference
- **resource**: database
- **execution**: application_core

- **id**: NF031
- **name**: 미수락 업무 목표 구성·변경·종료
- **status**: active
- **owner**: preparation
- **resource**: local_code
- **execution**: application_core

- **id**: NF032
- **name**: 업무 지원 조건 검증
- **status**: active
- **owner**: preparation
- **resource**: local_code
- **execution**: application_core

- **id**: NF033
- **name**: 필요 정보 식별
- **status**: active
- **owner**: preparation
- **resource**: composition_or_cpu
- **execution**: application_core

- **id**: NF034
- **name**: 플랫폼 입력 정보 변환
- **status**: active
- **owner**: preparation
- **resource**: conditional_ai
- **execution**: core_via_ai_runtime

- **id**: NF035
- **name**: 플랫폼 입력값 검증 및 부족 정보 식별
- **status**: active
- **owner**: preparation
- **resource**: composition_or_cpu
- **execution**: application_core

- **id**: NF036
- **name**: 정보 보완·대상 확인 요청 및 대안 제공
- **status**: active
- **owner**: preparation
- **resource**: composition_or_cpu
- **execution**: application_core

- **id**: NF037
- **name**: 업무 전용 보완값 적용
- **status**: active
- **owner**: preparation
- **resource**: local_code
- **execution**: application_core

- **id**: NF038
- **name**: 외부 정보와 적용안 비교
- **status**: active
- **owner**: preparation
- **resource**: composition_or_cpu
- **execution**: application_core

- **id**: NF039
- **name**: 적용안·영향 범위 제공
- **status**: active
- **owner**: preparation
- **resource**: local_code
- **execution**: application_core

- **id**: NF040
- **name**: 변경 승인 확보 및 범위 고정
- **status**: active
- **owner**: preparation
- **resource**: local_code
- **execution**: application_core

- **id**: NF041
- **name**: 외부 인증 필요 조건 판정
- **status**: active
- **owner**: external_access
- **resource**: local_code
- **execution**: application_core

- **id**: NF042
- **name**: 로컬 인증 이용 가능 확인
- **status**: active
- **owner**: external_access
- **resource**: browser
- **execution**: server_remote_browser

- **id**: NF043
- **name**: 로컬 인증 요청
- **status**: active
- **owner**: external_access
- **resource**: local_code
- **execution**: application_core

- **id**: NF044
- **name**: 현재 외부 계정 식별
- **status**: active
- **owner**: external_access
- **resource**: browser
- **execution**: server_remote_browser

- **id**: NF048
- **name**: 외부 권한 검증
- **status**: active
- **owner**: external_access
- **resource**: browser
- **execution**: server_remote_browser

- **id**: NF045
- **name**: 외부 등록물 목록 조회
- **status**: active
- **owner**: external_execution
- **resource**: browser
- **execution**: server_remote_browser

- **id**: NF046
- **name**: 외부 대상 정보 조회
- **status**: active
- **owner**: external_execution
- **resource**: browser
- **execution**: server_remote_browser

- **id**: NF047
- **name**: 외부 대상 식별
- **status**: active
- **owner**: external_execution
- **resource**: composition_or_cpu
- **execution**: application_core

- **id**: NF050
- **name**: 외부 등록 수행
- **status**: active
- **owner**: external_execution
- **resource**: browser
- **execution**: server_remote_browser

- **id**: NF051
- **name**: 외부 수정 수행
- **status**: active
- **owner**: external_execution
- **resource**: browser
- **execution**: server_remote_browser

- **id**: NF052
- **name**: 외부 삭제 수행
- **status**: active
- **owner**: external_execution
- **resource**: browser
- **execution**: server_remote_browser

- **id**: NF053
- **name**: 동일 공고 노출 갱신
- **status**: active
- **owner**: external_execution
- **resource**: browser
- **execution**: server_remote_browser

- **id**: NF057
- **name**: 외부 관측 사실 판정
- **status**: active
- **owner**: verification
- **resource**: composition_or_cpu
- **execution**: application_core

- **id**: NF058
- **name**: 승인값과 관측값 비교
- **status**: active
- **owner**: verification
- **resource**: composition_or_cpu
- **execution**: application_core

- **id**: NF059
- **name**: 실행과 외부 효과 대응 검증
- **status**: active
- **owner**: verification
- **resource**: composition_or_cpu
- **execution**: application_core

- **id**: NF060
- **name**: 목표 충족 판정
- **status**: active
- **owner**: verification
- **resource**: local_code
- **execution**: application_core

- **id**: NF061
- **name**: 기존 반영값과 신규 관측 비교
- **status**: active
- **owner**: verification
- **resource**: composition_or_cpu
- **execution**: application_core

- **id**: NF049
- **name**: 실행 조건 검증
- **status**: active
- **owner**: work_control
- **resource**: local_code
- **execution**: application_core

- **id**: NF054
- **name**: 자체 실행 자원 정리
- **status**: active
- **owner**: work_control
- **resource**: composition_or_cpu
- **execution**: application_core

- **id**: NF062
- **name**: 업무 수락
- **status**: active
- **owner**: work_control
- **resource**: database
- **execution**: application_core

- **id**: NF063
- **name**: 수락 업무 실행 시작
- **status**: active
- **owner**: work_control
- **resource**: composition_or_cpu
- **execution**: application_core

- **id**: NF065
- **name**: 개별 목표 종료 확정
- **status**: active
- **owner**: work_control
- **resource**: database
- **execution**: application_core

- **id**: NF056
- **name**: 사용자 직접 선행 절차 요청
- **status**: hold
- **owner**: work_control
- **resource**: local_code
- **execution**: disabled

- **id**: NF064
- **name**: 실행 시도 여부 판정
- **status**: active
- **owner**: work_control
- **resource**: local_code
- **execution**: application_core

- **id**: NF066
- **name**: 진행 상태 조회
- **status**: active
- **owner**: work_control
- **resource**: database
- **execution**: application_core

- **id**: NF067
- **name**: 개별 결과 제공
- **status**: active
- **owner**: work_control
- **resource**: local_code
- **execution**: application_core

- **id**: NF068
- **name**: 일괄 결과 집계
- **status**: active
- **owner**: work_control
- **resource**: local_code
- **execution**: application_core

- **id**: NF069
- **name**: 오류·영향 식별
- **status**: active
- **owner**: work_control
- **resource**: local_code
- **execution**: application_core

- **id**: NF070
- **name**: 후속 조치 안내
- **status**: active
- **owner**: work_control
- **resource**: local_code
- **execution**: application_core

- **id**: NF055
- **name**: 직접 절차 안내
- **status**: active
- **owner**: work_control
- **resource**: local_code
- **execution**: application_core

- **id**: NF071
- **name**: 유형별 작업기록 생성
- **status**: active
- **owner**: operations
- **resource**: database
- **execution**: application_core

- **id**: NF072
- **name**: 작업기록 조회
- **status**: active
- **owner**: operations
- **resource**: database
- **execution**: application_core

- **id**: NF074
- **name**: 운영 사건 식별
- **status**: active
- **owner**: incident
- **resource**: local_code
- **execution**: application_core

- **id**: NF075
- **name**: 운영 알림 전달
- **status**: active
- **owner**: incident
- **resource**: network
- **execution**: application_core

## runtimes


- **id**: api_core
- **owns**: request and domain decisions; short DB transactions; bounded AI client
- **deployment**: application server

- **id**: server_remote_browser
- **owns**: restricted browser commands and observation; isolated per user/work resource allocation; return browser resources after work; external authentication not managed by service
- **deployment**: Server-side isolated Playwright and browser per owner/work; direct user login via scoped remote viewer; no credential extraction, copying or separate storage; dispose at end.

- **id**: ai_runtime
- **owns**: three specialized agent adapters, quotas and model calls; proposals only
- **deployment**: in-process core SDK initially

- **id**: persistence
- **owns**: repositories, operations, transaction boundaries
- **deployment**: PostgreSQL plus core adapter

- **id**: observability
- **owns**: structured system logs, metrics, correlation, read-only business aggregates and safe notification; no business evidence ownership
- **deployment**: instrument core and worker; private Prometheus scrape and Grafana; stdout rotation
- **contract**: OBSERVABILITY-V01.md

- **id**: reference_observation
- **owns**: permitted reference observation without user credentials
- **deployment**: server-side HTTP/API or Playwright as needed; authenticated observation only in isolated authorized remote browser; no mandatory separate worker process

## limits

- **api**: bounded in-flight requests; reserve capacity for W04 and ordinary CRUD
- **ai**: global and per-account concurrency/token budgets; bounded timeout; no unrestricted tools
- **browser**: global/per-account/per-platform concurrency; exclusive browser resource and conflicting target; bounded resource allocation
- **db**: connection pool; no external calls in transaction
- **acceptance**: durable before 202; reject before acceptance if no capacity or durable dispatch; no blind retry after uncertain effect
- **measurement**: measure arrival rate, p50/p95 duration, queue wait, peak memory per browser, AI tokens and DB pool saturation; concurrency estimate arrival rate times mean duration; numeric limits not yet measured

## pending

- remote viewer and isolation implementation
- durable dispatch and crash recovery
- actual load measurement
- actual platform login and CRUD
- adapter implementation

## observability

- **source**: OBSERVABILITY-V01.md
- **businessEvidence**: Operations only
- **telemetry**: separate storage; no new business DB tables or public API

## physicalBaseline

- **status**: R01 approved baseline; implementation validation pending
- **frontend**: SPA/static hosting; CDN optional
- **core**: FastAPI/Uvicorn modular monolith
- **database**: PostgreSQL
- **ai**: in-process SDK initially
- **browser**: Server-side isolated Playwright and browser per owner/work; direct user login via scoped remote viewer; no credential extraction, copying or separate storage; dispose at end.
- **observability**: Prometheus/Grafana
- **dispatch**: Durable acceptance then server work control; no default broker; exclusive execution and crash recovery required.

### libraries

- FastAPI
- Uvicorn
- asyncio
- Pydantic
- psycopg
- Google Auth Library
- HTTPX
- Playwright
- model SDK
- Python logging

### deferred

- Celery
- Redis
- RabbitMQ
- custom worker polling/pairing/lease protocol
- additional DB tables
- **browserVerification**: Remote browser integration, isolation, disconnect and actual platform CRUD unverified; prior Windows tests historical only.
- **referenceObservation**: daily 00:00 and scoped change-triggered observation; skip overlapping run and report; no scheduled user listing
- **databaseAccess**: psycopg pool and in-process repositories; no independent adapter service
- **remoteBrowserContract**: REMOTE-BROWSER-TRANSPORT-V01.md

## necessityReview

- **status**: PARTIAL

### basis

- REQUIREMENTS-APPLICABILITY-V01.md
- REMOTE-BROWSER-TRANSPORT-V01.md
- OBSERVABILITY-V01.md
- EXTERNAL-WORK-COMMON-CONTRACT-20261220.md
- **rule**: Distinguish required capability from replaceable technology and independent deployment. No additional service without demonstrated need.

### findings

- User-work remote browser and server reference observation have different trust boundaries.
- Scheduler capability required; separate scheduler service not required.
- CDN optional; repository and AI wrapper in-process.
- MODULE-RUNTIME-BINDINGS-V01 is stale: references old runtime/interface versions, disables P4 and retains old Grant/browser RPC; do not use as current contract.

### unproven

- actual remote authenticated execution and secure transport
- durable acceptance and concurrency using existing DB
- reference scheduler overlap and failure handling
- file transfer/storage path
- session revocation mechanism
- load and operational telemetry
- **approvedPolicySource**: EXTERNAL-WORK-COMMON-CONTRACT-20261220.md

## remote_browser_integration

- **contract**: REMOTE-BROWSER-TRANSPORT-V01.md

### boundary

- D8
- D1
- D4
- D5
- D6
- D7
- **business_api**: openapi-v17.json (17.3.0)

### historical

- IMPLEMENTATION-RUNTIME-ARCHITECTURE-V01.json
- IMPLEMENTATION-RUNTIME-ARCHITECTURE-V02.json

## legacy_request_inventory

- **status**: Historical internal Q identifiers; not current HTTP routing

### requests


- **id**: Q01
- **mode**: sync
- **resource**: network/db

- **id**: Q02
- **mode**: sync
- **resource**: db

- **id**: Q03
- **mode**: sync_candidate
- **resource**: db/cleanup

- **id**: Q04
- **mode**: sync
- **resource**: db

- **id**: Q05
- **mode**: sync
- **resource**: db

- **id**: Q06
- **mode**: sync
- **resource**: db

- **id**: Q07
- **mode**: sync
- **resource**: db

- **id**: Q08
- **mode**: sync
- **resource**: db

- **id**: Q09
- **mode**: sync
- **resource**: db

- **id**: Q10
- **mode**: sync_bounded_candidate
- **resource**: conditional AI/browser

- **id**: Q11
- **mode**: sync_bounded_candidate
- **resource**: browser

- **id**: Q12
- **mode**: sync_bounded_candidate
- **resource**: browser

- **id**: Q13
- **mode**: durable_202
- **resource**: browser/conditional AI

- **id**: Q14
- **mode**: sync
- **resource**: db

- **id**: Q15
- **mode**: sync_bounded_candidate
- **resource**: browser

- **id**: Q16
- **mode**: sync_candidate
- **resource**: db/cleanup

- **id**: S01
- **mode**: scheduled_and_event_triggered
- **resource**: browser/conditional AI

- **id**: S02
- **mode**: internal
- **resource**: cleanup

### checks

- **functions**: 75
- **unique**: 75
- **held**: 1
- **requests**: 18

## current_http_requests


### sync

- A01
- A02
- A03
- A04
- L01
- L02
- L03
- L04
- L05
- L06
- L07
- P01
- W01
- W04

### async_acceptance

- W02
- W03
- I01
- **source**: SERVICE-API-DETAILED-CONTRACT-20261220.md
- **count**: 17
