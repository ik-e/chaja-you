# TASK-075 배포·운영 설계 V01

상태: 사용자 승인 방향의 설계 초안. 실제 배포 및 외부 쓰기 승인 아님. 기존 구현 계약 변경 없음.
기준: docs/design/api/IMPLEMENTATION-BASELINE.json (blob 43410e9e35d812e4c1730c350b492e09a3d47a79), DB V12 corrected (blob ecf8668b79b006fbc70caef1547c843b8a4fedbd), AI runtime (blob 19ae9bdd60cd9b1f9f3a7802333079177da876d9), observability (blob 9830835c942c5dfa4da672ddf70faf95e8272bdb). 기존 계약 우선.

## 구조
```mermaid
flowchart TD
 U[사용자] --> I[HTTPS WSS 진입]
 I --> R[인증 및 Cell 라우팅]
 R --> C1[Cell 1 API 업무 Viewer 브라우저]
 R --> CN[Cell N]
 C1 --> D1[(Cell 1 RDS)]
 CN --> DN[(Cell N RDS)]
 G[공통 Reference 관리] --> C1
 G --> CN
 C1 --> M[중앙 관측 및 알림]
 CN --> M
```
초기 단일 Cell, 고정 라우팅. 사용자 간 상호작용 없음. Cell 내부 4개 테이블 유지, 사용자/업무/프로필 소유권 검증. 다중 Cell 도입 시 issuer/sub 기반 원자적 배정 및 재시도 안전한 계정 생성, 임의 장애 우회 금지. Cell 내부 API와 브라우저 독립 확장, 실행 위치와 Viewer grant 연결, 축소 전 drain 및 fencing. 사용자 이전은 초기 제외.

## 물리 구성 및 필요성
서울 리전 EC2, RDS PostgreSQL 17, S3 private, VPC/IGW, ECR, SSM, IAM, CDK/CloudFormation. 초기 단일 EC2에 API/Viewer/브라우저/관측 배치 후보, 역할별 격리 필수. RDS private, TLS, 백업 및 삭제 보호. S3 presigned FILE-01 준수. 프로필 암호화 root EBS, 동의 및 만료, 호스트 손실 시 재인증, 쿠키 복사 금지. ALB는 다중 API 필요 시, NAT는 private egress 필요 시, EIP는 고정 IP 필요 시, 글로벌 배정 저장소는 다중 Cell 필요 시 도입. 브라우저의 IMDS/DB/사설망 접근 차단, 목적지 allowlist 및 redirect/DNS/우회 검증. SG만으로 도메인 제한 불가.
A안 AWS 제공 도메인 CloudFront 기본 TLS 우선, B안 소유 도메인 및 ACM 대안. 원본 TLS/WSS 및 Google OAuth production 정책 검증 전 실제 민감 로그인 금지. A안 실패 시 B안 승인 요청. Private origin과 IGW egress 배치 정합성 미확정. 월 $150 목표, Budgets/CE 권한 제한으로 강제 상한 아님. 실제 요금/부하 미측정.

## Reference
S01 공통 관측/후보 생성/코드 검증/저장, AI 직접 DB 쓰기 금지. S06/S07 Cell별 기존 권한 및 스케줄 계약 유지. 데이터 갱신은 CD와 독립. homepage_url 그룹, reference.version 및 digest로 전파 식별; platforms.version은 스키마, platforms.id는 로컬 PK. 기존 generation 수정/삭제 금지. 신규 행 추가 및 기존 계약에 따른 사용 가능 버전 선택; DDL 자체는 활성화 정책을 보장하지 않음. 순차 적용, 동일 버전 동일 digest 재시도만 허용, 충돌/불명확 결과 재조회, 실패 시 후속 전파 중단 및 알림. 기존 업무 pin 및 STALE 계약 유지. 복원은 새 버전. 전파 기록 저장 위치 및 publication writer 권한은 다중 Cell 도입 전 확정. 중앙 장애 시 기존 유효 Reference 사용 가능 범위 유지.

## CD 수명주기
생성, 최초 배포, 변경, scale up/down/out/in, 복구, 해제. Global/Network/Cell Data/Cell Application/Observability stack 분리 후보. PR CI 단위/계약/PG/통합/장애/보안/CDK synth; main 이미지 digest ECR, OIDC 역할 분리, change set 검토 및 수동 운영 승인. Cell별 순차 배포, 내부 자원 rolling/drain, health 및 관찰 후 다음 Cell, 실패 시 중단/알림/호환 가능한 이전 이미지 복구. 단일 호스트 무중단 보장 없음. DB expand-migrate-contract, 구버전 호환 확인 후 파괴적 변경 별도 승인. Reference 전파와 스키마 변경 충돌 방지. 해제: 배정 차단→업무 drain→데이터/프로필 처리→라우팅 제거→앱→저장소 정책→네트워크→잔여 자원/비용 검증. 활성 사용자 Cell 해제 금지(이전 미지원). RDS/S3 기본 보존, 인증 프로필 폐기 의무 유지. 복구 DB는 격리 후 백업 이후 외부 효과 및 동의 철회 대조, 불명확 쓰기 재실행 금지.

## 관측
Cell별 Prometheus/구조화 로그/로컬 규칙, 중앙 Grafana 및 집계, Alertmanager 후보와 기존 HTTPS webhook(Discord 후보), 중복 억제/제한 재시도/복구 알림. 중앙 장애에도 로컬 관측 및 업무 유지, 독립 장애 감지/알림 경로 검증. cell_id bounded label, 사용자/업무 ID는 안전한 로그만. 비밀/쿠키/입력/화면 기록 금지. Operations는 업무 근거, 시스템 로그와 분리. API p95, 브라우저 메모리/대기, Viewer 전송, DB pool/lock, AI token/cost, Reference/배포 버전, 보안 및 폐기 실패. 임계치/관찰 기간 실측 후 결정.

## 검증 계획
| ID | 시험 | 합격 기준 | 상태 |
|---|---|---|---|
| V01 | DDL/AI Reference 계약 대조 | immutable generation, code writer, 버전 분리 | 정적 부분 확인 |
| V02 | Reference 두 Cell 전파 및 실패 주입 | 동일 digest, 기존 버전 보존, 후속 중단, 알림 | 미실행 |
| V03 | 사용자/Viewer 교차 Cell 접근 | 오배정/타인 grant 거부 | 미실행 |
| V04 | 프로필 만료/철회/호스트 손실 | 폐기 또는 격리, 재인증, 무단 재사용 없음 | 미실행 |
| V05 | 외부 효과 전후 장애 및 DB 복원 | 불명확 쓰기 재실행 없음, 결과 재조회 | 미실행 |
| V06 | 순차 업데이트/rollback/drain | 실패 확산 방지, 호환성, 업무 안전 | 미실행 |
| V07 | 자원 해제 | 데이터 보존 및 잔여 자원 확인 | 미실행 |
| V08 | 중앙/Cell 관측 장애 | 독립 관측, 알림 및 복구 | 미실행 |
| V09 | A/B 도메인 | HTTPS/WSS 원본 보호, Google production 정책 | 기술 SSO PASS; 원본 TLS/WSS 및 운영 정책 미검증 |
| V10 | CDK synth 및 IAM/네트워크 | 최소 권한, 의존성, 삭제 보호 | 미실행 |
| V11 | 부하/비용 | 실측 기반 용량 및 $150 목표 비교 | 미실행 |

미결: 실제 ingress TLS/SSO, egress enforcement, 다중 Cell directory/전파 내구성, 알림 채널 및 독립 감시, 백업 RPO/RTO, 용량/비용. 기존 API/DDL 변경은 별도 결정 필요. 실제 AWS 생성/외부 로그인/쓰기 금지. 문서 registry 및 CI 검증 후 정본 편입.

## 2026-12-22 SSO PoC 판정 동기화
SSO-PREFLIGHT-RESULTS.md 후속 실행 기록 기준: A안 기술 PASS, 운영 준비 PARTIAL. PAYG CloudFront 기본 HTTPS + private S3/OAC, WAF/정액제 없이 OAuth origin/domain 저장, Search Console HTML 소유권 확인, 실제 GIS ID token signature/aud/iss/exp 브라우저 검증 성공. A안을 기본 설계로 유지하고 B안은 대안. 제품 backend/session, production brand/publishing, origin TLS 및 Viewer WSS는 통합/공개 전 별도 게이트. 실제 민감 로그인/외부 쓰기 승인 아님. 비용 $0.0013 추정은 무료량 가정이며 청구 미확인. 임시 자원 정리는 로컬 Codex 담당으로 완료 증거 대기; 이 작업은 해당 결과 파일이나 AWS 자원을 수정하지 않는다.
