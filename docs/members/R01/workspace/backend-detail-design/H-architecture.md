# 상위 논리 아키텍처 — API 중심 기준

R01 채택 (2026-12-24). 기존 4분류/10책임 구조를 대체한다. 상세 의미 검증 및 물리 코드 설계는 미완료. 기존 API/DB/배포 계약 유지.

# API 중심 논리 아키텍처 후보

상태: 채택된 논리 구조; 상세 계약 검증 진행. 기존 API/DB 변경 없음. 모듈은 역할 기준으로 분리하고 데이터·환경은 별도 분류 축으로 사용하지 않는다. 인증 후 대상별 권한은 해당 업무 모듈에서 재검증한다. 화살표는 논리적 요청/결과 관계이며 직접 호출이나 DB 접근 권한을 확정하지 않는다.

```mermaid
flowchart LR
 FE[프론트엔드] <--> R[API 라우팅]
 R <-->|인증 요청/검증 결과| A[계정 관리]
 R <-->|레슨 요청/결과| L[레슨 관리]
 R <-->|플랫폼 요청/결과| P[플랫폼 관리]
 R <-->|업무 요청/접수·상태| W[대행 업무]
 R <-->|파일 요청/권한| F[파일 관리]
 W <-->|레슨 조회·반영| L
 W <-->|플랫폼 기준·변경 후보| P
 W <-->|실행 명령·증거| X[외부 연동]
 W <-->|자료 검증·준비| F
 L <-->|자료 검증·확정| F
 A <-->|폐기·정리 의무| L
 A <-->|접근 차단·정리| W
 A <-->|연결 종료| X
 A <-->|계정·Operations R/W| DB[(DB)]
 L <-->|레슨·Operations R/W| DB
 P <-->|플랫폼·Operations R/W| DB
 W <-->|업무·Operations R/W| DB
 L <-->|관측 기록 R| DB
 F <-->|파일 R/W| S[파일 저장소]
 FE <-->|서명된 업로드·다운로드| S
 A <-->|인증 증거| G[Google]
 X <-->|외부 조회·변경| EXT[외부 플랫폼]
 FE <-->|한정 Viewer grant·동일 출처 WSS| V[백엔드 Viewer 인증·중계]
 V <-->|중계| X
 W <-->|후보 입력·결과| AI[AI 서비스]
```

## API별 흐름

| API | 진입 | 처리 | 협력 | 데이터 |
|---|---|---|---|---|
| A01 POST /auth/google | 라우팅 → 계정 로그인 검증 | 계정: Google 증거 검증 → 계정 확인/생성 → 세션 발급 | Google 인증 | accounts R/W |
| A02 GET /account | 라우팅 → 계정 인증 및 요청 범위 검사 | 계정: 인증 → 계정 조회 | — | accounts R |
| A03 DELETE /account | 라우팅 → 계정 인증 및 요청 범위 검사 | 계정: 인증 → 신규 효과 차단 → 계정·레슨 폐기 및 정리 의무 확정 | 레슨 관리; 자원 정리 | accounts W; lessons W; operations W |
| A04 DELETE /auth/session | 라우팅 → 계정 인증 및 요청 범위 검사 | 계정: 인증 → 세션 제거 → 원격 화면 종료 | 외부 연동 | 세션 W; 연결 상태 W |
| L01 POST /lessons | 라우팅 → 계정 인증 및 요청 범위 검사 | 레슨: 내용 검증 → 파일 확정 → 저장 | 파일 관리 | lessons W; operations W |
| L02 GET /lessons | 라우팅 → 계정 인증 및 요청 범위 검사 | 레슨: 목록 조회 → 관측 결과 조합 | 기록 조회 | lessons R; operations R |
| L03 GET /lessons/{lesson_id} | 라우팅 → 계정 인증 및 요청 범위 검사 | 레슨: 상세 조회 → 관측 결과 조합 | 기록 조회 | lessons R; operations R |
| L06 DELETE /lessons/{lesson_id} | 라우팅 → 계정 인증 및 요청 범위 검사 | 레슨: 소유 범위 확인 → 논리 폐기 | — | lessons R/W; operations W |
| L04 PUT /lessons/{lesson_id}/draft | 라우팅 → 계정 인증 및 요청 범위 검사 | 레슨: 초안 검증 → 파일 확정 → 저장 | 파일 관리 | lessons R/W; operations W |
| L07 DELETE /lessons/{lesson_id}/draft | 라우팅 → 계정 인증 및 요청 범위 검사 | 레슨: 소유 범위 확인 → 초안 제거 | — | lessons R/W; operations W |
| L05 PUT /lessons/{lesson_id}/latest | 라우팅 → 계정 인증 및 요청 범위 검사 | 레슨: 최신본 검증 → 파일 확정 → 저장 | 파일 관리 | lessons R/W; operations W |
| P01 GET /platforms | 라우팅 → 계정 인증 및 요청 범위 검사 | 플랫폼: 지원 정보 조회 → 목록 반환 | — | platforms R |
| W01 POST /preparations | 라우팅 → 계정 인증 및 요청 범위 검사 | 대행 업무: 대상 수집 → 변환/영향 산출 → 승인 기준 저장 | 레슨 관리; 플랫폼 관리; 파일 관리 | lessons R; platforms R; operations R/W |
| W02 POST /external-targets/observe | 라우팅 → 계정 인증 및 요청 범위 검사 | 대행 업무: 조회 범위 확정 → 접수 → 비동기 외부 조회 → 결과 기록 | 플랫폼 관리; 외부 연동 | platforms R; operations R/W; 외부 R |
| W03 POST /executions | 라우팅 → 계정 인증 및 요청 범위 검사 | 대행 업무: 승인 재검증 → 접수 → 비동기 실행 → 결과 확인 → 반영 | 레슨 관리; 플랫폼 관리; 파일 관리; 외부 연동 | lessons R/W; platforms R; operations R/W; 외부 R/W |
| W04 GET /works/{work_id} | 라우팅 → 계정 인증 및 요청 범위 검사 | 대행 업무: 기록 및 실행 상태 조회 → 결과 반환 | 외부 연동(필요 시 제한된 Viewer 권한) | operations R; 실행 상태 R |
| I01 POST /imports | 라우팅 → 계정 인증 및 요청 범위 검사 | 대행 업무: 출처/목적지 확인 → 접수 → 비동기 외부 읽기 → 역변환 → 저장 | 외부 연동; 플랫폼 관리; 레슨 관리; 파일 관리 | operations R/W; platforms R; lessons R/W; 외부 R |
| A05 PATCH /account/settings | 라우팅 → 계정 인증 및 요청 범위 검사 | 계정: 인증 → 설정 변경 → 정리 의무 확정 | 외부 연동 | accounts R/W; operations W |
| F01 POST /materials/uploads | 라우팅 → 계정 인증 및 요청 범위 검사 | 파일: 업로드 조건 검증 → 단기 POST 권한 반환 | 파일 저장소 | 파일 권한 발급; 객체 쓰기는 사용자 직접 수행 |
| F02 GET /materials/{file_id} | 라우팅 → 계정 인증 및 요청 범위 검사 | 파일: 소유 레슨 참조 확인 → 단기 GET 권한 반환 | 레슨 관리; 파일 저장소 | lessons R; 파일 R |

## 비동기 및 내부 처리

W02/W03/I01: 접수 영속화 후 응답, 이후 실행 및 결과 기록, W04로 조회. 외부 효과와 내부 반영은 분리하며 확인된 효과만 반영한다. 계정 폐기/동의 변경 및 레슨 반영의 원자성은 기존 계약 유지. S01/S02는 플랫폼과 대행 업무의 오류 대응, S03은 자원 소유 모듈의 정리, S04는 대행 업무 복구, S05는 공통 운영 처리, S06/S07은 조건부 내부 처리로 기존 활성화 제한 유지. Operations는 각 모듈이 자신의 처리 범위에서 기록하는 공통 저장 대상이다. 별도 기록 서비스·대행 업무 경유를 강제하지 않는다. 외부 인증 상호작용은 백엔드 Viewer 인증·중계를 통하며, 파일 서명 URL 직접 전송과 구분한다.

## 검증 범위

20 API 전부 매핑, 27 기존 흐름 중 7 내부 흐름 배치. 상세 분기·상태 전이·필드 타입·트랜잭션 검증은 미완료. 기존 상세 자료는 검증 근거로 유지.

## 물리 배포 기준 (변경 없음)

```mermaid
flowchart TD
 U[사용자] --> CF[CloudFront HTTPS/WSS]
 CF --> ST[Private static S3 OAC]
 CF --> C[Caddy HTTPS EIP]
 C --> A[API / work control / scheduler / Viewer auth and relay]
 A -->|Private IPC| W[Browser Worker]
 W --> B[Isolated browser]
 B --> P[Controlled egress proxy]
 P --> X[External platforms]
 A --> DB[(Private RDS PG17)]
 A --> M[(Private materials S3)]
 U -->|Presigned HTTPS| M
 A --> G[Google / AI]
 A --> O[Private monitoring]
 H[Independent probe] --> CF
 H --> N[Alert]
```
Seoul 단일 Cell, EC2 x86, 암호화 EBS, RDS Single-AZ, ECR/SSM/OIDC/CloudFormation. 별도 broker/Redis/NAT/ALB 기본 제외. API와 scheduler는 동일 논리 실행 환경, 배포 목표는 API 인증·중계 → private IPC → Browser Worker → 격리 브라우저. 통합 코드 main.py 153–194의 worker 경로 근거; 직접 Viewer 경로도 존재하나 배포 목표와 구분. 실제 IPC 격리 및 WSS 제품 시험은 release gate.


V07 배포 경계, private IPC, 격리, IAM, WSS 및 release gate 유지. S01/S06/S07 기존 계약과 활성화 제한 유지. 과거 구조는 Git 이력 참조.
