# H02–H03 상위 아키텍처 V0.3
상태: H07 상위 설계 확정 (2026-12-24). 기존 계약 유지.
근거: 00-design-baseline V0.2, 01-architecture.json, 02-logical-functions-v01.json, 03-state-subject-inventory-v04.json; 배포 V07 [edc31512](https://github.com/ik-e/chaja-you/blob/edc31512d91918ef3262b47f7e725621489fa5b9/product/lesson-registration-next/infra/DEPLOYMENT-BASELINE-V07.md). 배포 브랜치 r01/implementation-20261221의 V07을 기준으로 채택. blob 034d7ae6d158246f5b5b8640aa2b998ac94721b1.

## 논리 구조
```mermaid
flowchart TD
 U[사용자 요청] --> R[Router]
 S[시스템 사건] --> R
 R --> F[Function]
 F --> D[Data]
 F --> E[Environment]
 E --> F
 D --> F
 F --> R
```
Router는 요청 및 사건 진입, Function은 상태 판정과 처리, Data는 영속 근거, Environment는 외부 및 실행 자원. 별도 workflow 계층이나 권한 객체를 강제하지 않는다.

| 처리 책임 후보 | 필요한 처리 | 근거 흐름 |
|---|---|---|
| 계정·인증 | 로그인, 요청 검증, 설정, 폐기 | A01–A05 |
| 레슨 | 스냅샷 관리, 조회, 반영 | L01–L07,W03,I01 |
| 플랫폼·레퍼런스 | 업무별 지원, 구조 관측 결과 검증, 버전 및 오류 관리 | P01,W01,S01,S02 |
| 파일 | 접근 허가, 객체 검증·확정, 보호 참조 확인 | F01,F02,L01,L04,L05,S03 |
| 준비·변환 | 변환, 승인 기준, 역변환 | W01,W03,I01 |
| 업무 처리 | 수락, 조회·변경·불러오기 실행, 종료, 복구 | W02–W04,I01,S04,S06 |
| 외부 상호작용 | 접근, 화면 연결, 구조·목록·상세 관측, 변경 및 검증, 유지 | W02,W03,I01,S01,S02,S07 |
| 기록 | 수락·시도·관측·종료 증거 및 원자성 | W01–W04,I01,S01–S07,A05 |
| 정리 | 연결·프로세스·프로필·파일 정리 | A03–A05,S03 |
| 운영 관측 | 로그·측정·알림 | S05 및 오류 경로 |

책임 목록은 패키지 분리 결정이 아니다. 업무 실행·파일 확정·구조 관측·정기 조회 종료 책임을 명시적으로 복원했다. 오류 차단 판정과 오류 해결은 별개이며, Viewer/프로필/프로세스 수명도 독립적이다.

## 책임 간 사용 관계
| 호출/사용 주체 | 필요한 협력 책임 | 목적 |
|---|---|---|
| 계정 | 기록, 정리, 외부 상호작용 | 동의 증거, 철회, Viewer 종료 |
| 레슨 | 파일, 기록 | 객체 확정, 관측 투영 |
| 준비 | 레슨, 플랫폼, 파일, 기록 | 승인 기준 및 자료 고정 |
| 업무 | 계정, 준비, 플랫폼, 외부 상호작용, 레슨, 기록, 정리 | 수락부터 종료·복구 |
| 플랫폼 | 외부 상호작용, 기록 | 구조 관측 및 오류 해결 |
| 정리 | 외부 상호작용, 파일, 기록 | 정확 자원 세대 정리 |
| 모든 오류 경로 | 운영 관측 | 안전 대응 및 알림 |

사용 관계이며 패키지 import 방향이 아니다. 각 책임은 필요한 Data/Environment에 직접 접근할 수 있다. 기록 책임을 모든 데이터 접근의 중간 계층으로 강제하지 않는다. AI 호출은 채택된 계약의 허용 범위에서만 수행한다.

## 물리 구조 (V07 기준)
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

| 논리 요소 | 물리 대응 | 제약 |
|---|---|---|
| Router | Caddy 뒤 API 및 scheduler | HTTPS/WSS, 동적 캐시 금지 |
| Function | API/work control, browser adapter | DB 트랜잭션 중 외부 I/O 금지, 안전 중단 |
| Data | RDS 4개 테이블, S3 객체, 런타임 상태, 프로필 | 기록 및 반영 원자성, 기존 계약 |
| Environment | 격리 브라우저/Viewer/EBS/S3/Google/AI | 브라우저에 AWS 자격증명·DB·IMDS 접근 금지 |
| 운영 관측 | private monitoring 및 독립 probe | 호스트 장애 시 외부 알림, 재쓰기 금지 |

## 미결정 및 검증
- 최신 배포 기준 edc31512 확인 완료. 배포 실행 검증과 별개.
- 사용자 스토리 원문 독립 대조 및 상태/흐름 문서와 양방향 검증 필요.
- 기존 purge 완료 전 신규 유지 프로필 금지, 업무별 지원 독립 판정 유지.
- S01/S06/S07 설계 포함과 운영 활성화는 별개. R01 결정: S01 정기/오류 관측, S06 동의 사용자 정기 조회 및 변경 알림, S07 정책 기반 인증 유지. release gate 유지.
- IAM 실제 정책, WSS 실제 제품 경로, Google backend, 격리·복구 시험 미입증.
- 상위 설계 승인 전 상세 함수/파일/SQL 확정 금지. API/DB 변경 없음.

## R01 범위 확정 (2026-12-24)
S01–S07 유지. S06은 동의 사용자 외부 등록물 정기 읽기 및 변경 알림 목적. 수동 업무 우선, 확정 관측 비교, 불명 시 이전값 유지. background_access 동의 범위 확인; review/student_requests의 비교 가능한 확정값 변경만 기존 기록에서 사용자 알림 파생. 별도 push/read receipt 없음. 운영 활성화 게이트 유지.

배포 관리: GitHub OIDC → ECR/SSM 및 CDK/CloudFormation; 독립 probe/alert 유지. 브라우저 직접 DB/IMDS/AWS 자격증명 접근 금지, 제어 IPC와 허용 egress만. V07의 drain/reconcile/rollback 및 scheduler fencing 유지. 업무 책임은 외부 상호작용의 실행 직전 관측과 준비의 승인 기준을 비교하여 승인 외 효과를 차단한다. 과거 END와 새 관측은 기록 책임에서 독립 보존한다.
