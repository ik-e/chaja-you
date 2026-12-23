# TASK-075 정합성 및 필요충분성 검증 V01
정적 검토이며 실행 합격 아님. DEPLOYMENT-DESIGN.md 보완.
근거: main REMOTE-BROWSER-TRANSPORT-V01.md blob bb3700725095e23851ff42d01df9cbe4e414f3bb; SESSION-LIFECYCLE-CONTRACT-V01.md blob aa01b36f4599d7d6c04e50930b9f1cb1b1c589dc; IMPLEMENTATION-RUNTIME-ARCHITECTURE-V03.json blob 6b6cc93ef20db82c4cb9acb6149d6052cdf9648c (기능 목록 검토). 경로 docs/members/R01/workspace/api-design-20261216/.

## 계약 대조
| 계약 | 배포 책임 | 정적 판정 / 남은 검증 |
|---|---|---|
| NF001~009 identity | Cell API, Google, DB | 유지; 다중 Cell 배정 원자성, 자체 세션 검증 및 무효화 공유 방식 미정 |
| NF010~023 lesson, FILE-01 | Cell API/RDS/S3 | 유지; presigned 소유권, 객체 범위 검증 |
| NF024~030 reference | 단일 Cell 기존 owner; 다중 Cell 공통 전파 | 신규 전파 계약 필요, S01 중복 방지 |
| NF031~040 preparation | Cell API/AI | 유지; 버전 pin 및 quota |
| NF041~053 external | 격리 브라우저 | 유지; egress, 프로필 위치, fencing |
| NF057~061 verification | Cell core | 유지; 외부 효과 불명확 시 read-only |
| NF062~070 work control | Cell core/DB | durable acceptance, capacity, restart 시험 |
| NF071~072 operations | Cell DB | 기존 업무 증거 유지, 시스템 지표 별도 |
| NF074~075 incident | 로컬 감지 및 통합 전달 | 독립 알림 및 전달 실패 시험 |

## 분산 실행 계약 후보 (기존 wire 변경 아님)
- W04 same-origin URL, owner/work/platform/browser/expiry grant, Origin 검증, 단일 사용 연결, 재연결은 fresh W04. Cell 및 호스트 라우팅은 서버 검증; URL/클라이언트 선택을 신뢰하지 않음. Viewer 입력과 Playwright 상호 배제, 종료/만료/로그아웃 시 revoke. 화면/입력 로그 금지.
- 프로필 키는 cell/account/stable platform anchor; native encrypted profile, 동의 없으면 temporary. 단일 호스트 초기 lock과 DB durable evidence; 다중 호스트 도입 전 account/platform exclusive lease 및 account revocation gate의 분산 fencing 검증. stale executor 명령 거부, 만료만으로 기존 실행 종료를 가정하지 않음. 호스트 손실 시 재인증; purge 미확인 상태 신규 retained profile 금지.
- A05 unknown commit이면 background dispatch hold, 매 명령 consent/lease 확인. S06 daily dedup, S07 known policy/expiry, S03 purge generation, S04 authorized read-only. S01 공통화는 다중 Cell 전환 시에만.
- 202 이전 durable acceptance; DB transaction 안에서 외부 호출 금지. capacity 부족 시 수락 전 거절, 수락 후 복구 경로 확보. API/W04/CRUD capacity reserve. 다중 API 세션/락/작업 dispatch 구현은 계약 변경 검토 전 활성화 금지.

## 자원 필요성
| 자원 | 초기 판정 | 도입/검증 조건 |
|---|---|---|
| EC2 | 필요 후보 | API/브라우저/Viewer 격리 및 부하 |
| RDS PG17 | 채택 | TLS/private/backup/restore |
| S3 | 채택 | FILE-01 실제 checksum/presigned |
| VPC/SG/IGW | 필요 후보 | 경로 및 egress 검증 |
| CloudFront | A/B 후보 | TLS/WSS/SSO 통합 통과 |
| ECR/CDK/CF/SSM/IAM | 채택 방향 | digest/OIDC/least privilege/synth |
| Prometheus/Grafana | 채택 | 독립 관측 및 알림 |
| ALB | 보류 | 다중 API 또는 origin 요구 입증 |
| NAT/EIP | 보류 | private egress 또는 고정 IP 필요성 |
| DynamoDB directory | 보류 | 다중 Cell 원자적 배정 필요 |
| Redis/Celery/broker | 보류 | durable dispatch 실측 실패 시 검토 |
| 별도 profile EBS/EFS | 제외 초기 | 사용자 결정 유지 |
| Cognito | 보류 | 직접 Google 인증 불충족 시 별도 결정 |

## 실행 게이트 및 순서
G0 로컬 compose/PG/모의 플랫폼, 실제 외부 쓰기 비활성. G1 CDK synth 및 정책 테스트(A/B config, private DB, no public admin, retain data, no static keys). G2 로컬 통합: W04 grant replay/cross-owner/Origin, A05 revoke race, S06 dedup, S07 expiry, effect 전후 fault, purge failure, resource exhaustion. G3 AWS 임시 환경은 별도 승인 후 HTTPS/WSS/SSO, egress, S3, 비용 검증. G4 배포/복구/해제 시험 및 실제 부하 측정. G5 다중 Cell 모의 전파/배정/순차 업데이트/독립 관측; 실제 다중 Cell 증설 별도 승인. G6 실제 외부 로그인/쓰기 및 retained/unattended 활성화는 기존 release gates 및 별도 승인 후.
모든 시험은 입력/전후 상태/부작용/근거 기록. 실패/unknown은 합격 아님. G1 데이터 Stack 부분 synth/4 tests PASS (PREFLIGHT-RESULTS.md); G3 SSO 부분 PASS. 전체 게이트는 미완료. 전체 모듈 I/O 및 FILE-01 원문 대조, CI/문서 registry 검증 남음. RPO/RTO, retention, alert threshold, capacity, 원본 TLS/SSO, 실제 egress enforcement 미확정. 실제 배포 금지.

## 2026-12-22 SSO PoC 판정 동기화
SSO-PREFLIGHT-RESULTS.md 후속 실행 기록 기준: A안 기술 PASS, 운영 준비 PARTIAL. PAYG CloudFront 기본 HTTPS + private S3/OAC, WAF/정액제 없이 OAuth origin/domain 저장, Search Console HTML 소유권 확인, 실제 GIS ID token signature/aud/iss/exp 브라우저 검증 성공. A안을 기본 설계로 유지하고 B안은 대안. 제품 backend/session, production brand/publishing, origin TLS 및 Viewer WSS는 통합/공개 전 별도 게이트. 실제 민감 로그인/외부 쓰기 승인 아님. 비용 $0.0013 추정은 무료량 가정이며 청구 미확인. 임시 자원 정리는 로컬 Codex 담당으로 완료 증거 대기; 이 작업은 해당 결과 파일이나 AWS 자원을 수정하지 않는다.
