# TASK-075 — Caddy Origin PoC handoff
2026-12-22 | R01 → local Codex | branch r01/implementation-20261221
## 목적 및 기준
소유 도메인 없이 CloudFront 기본 viewer DNS → EC2 기본 public DNS → Caddy → mock API/Viewer 경로에서 공인 TLS 및 WSS 성립 여부 검증. DEPLOYMENT-DETAIL-V02.md, DEPLOYMENT-REVIEW-V03.md, SSO-PREFLIGHT-RESULTS.md 참조. Google SSO 기술 PASS 재검증 제외. Caddy는 후보이며 실패 시 Nginx 대체 확정 금지.
## 실행 전
현재 HEAD/main, AWS STS 계정/서울 리전, 기존 자원 inventory, Caddy/ACME 버전 및 CA의 EC2 DNS 발급 정책 확인. 기존 자원 수정 금지. 실제 AWS 자원 생성은 사용자 명시 승인 확인 후 진행. 예상 비용 및 최대 실행시간을 먼저 제시하고 승인받을 것. PAYG CloudFront, 최소 x86 EC2, encrypted root EBS, SSM 관리, SSH 금지, PoC 태그 및 종료 기한. RDS/S3/ALB/NAT/Route53/WAF/실제 플랫폼/Google 변경 제외. EIP는 필요성과 비용 확인 후 승인. 비밀값 로그/커밋 금지.
## 단계 및 합격 기준
| ID | 실행 | 합격 기준 |
|---|---|---|
| V01 | EC2 기본 DNS와 Caddy ACME, staging 먼저, 이후 production CA | 실제 공인 체인, SAN hostname 일치, 외부 trust store 검증, 만료 기록. staging/self-signed만으로 PASS 금지 |
| V02 | V01 성공 후 CloudFront PAYG custom origin HTTPS-only | 정상 HTTPS 응답, origin hostname/SNI 일치, 잘못된 인증서 거부, HTTP fallback 없음 |
| V03 | mock GET/POST, cookies/Authorization/Origin/query/body, error | 필요한 전달 및 응답 일치, dynamic caching disabled, 사용자별 응답 혼용 없음 |
| V04 | mock WSS echo 양방향, disconnect/reconnect | 101, 양방향 payload 일치, 재연결 성공; 실제 viewer grant 검증은 구현 단계 |
| V05 | direct origin 요청, 누락/오류 origin secret, 다른 distribution 경로 | 업무 요청 거부; CloudFront origin-facing prefix list + distribution-specific secret, secret 로그 금지; ACME challenge만 별도 허용 |
| V06 | ACME 갱신 경로 및 인증서 저장소 | 보안 경계 유지하며 staging 재발급/갱신 재현, Caddy reload 없이 적용 확인 가능한 범위 기록; 실제 만료 기반 자동 갱신 미관측은 PARTIAL |
| V07 | Caddy/container restart, EC2 reboot, stop/start | 인증서 storage 지속, DNS/IP 변화 및 복구 시간 기록; 주소 변경 시 자동 유지 PASS 금지, EIP 필요 여부 판단 |
| V08 | mock backend down, wrong cert/hostname (격리된 테스트) | 5xx 또는 TLS 거부, HTTP downgrade/비밀 노출 없음, 복구 후 정상 |
| V09 | 생성 자원/시간/전송량 및 가격 | 추가 도메인/ALB/NAT 없이 성립, 전체 PoC 예상 비용과 잔존 비용 구분; 실제 청구 미조회 UNKNOWN |
| V10 | 역순 삭제 및 독립 조회 | CF disable/delete 완료, EC2/EBS/EIP/SG/subnet/IGW/VPC 및 임시 IAM/SSM 등 생성 자원 잔존 없음 |
V01 실패 시 CF 생성하지 말고 중단·정리. CA rate limit 준수, 반복 production 발급 금지. HTTP-01은 public port 80 challenge 접근 필요; TLS-ALPN-01은 443 접근 필요. 선택한 challenge와 SG 규칙, challenge 외 요청 차단을 검증. SG prefix list만으로 특정 distribution 식별 불가. Caddy admin API 외부 노출 금지. ACME용 80 공개가 필요한 경우 업무 endpoint를 열지 말 것. DNS 제어권이 없는 EC2 기본 DNS의 발급 성공을 가정하지 말 것. IP SAN 인증서는 별도 후보이며 CloudFront hostname 검증 호환성 입증 없이 채택 금지.
## 증거 및 결과
같은 infra 디렉터리에 CADDY-PREFLIGHT-RESULTS.md 작성. V01~V10 각각 PASS/FAIL/PARTIAL/UNKNOWN/NOT_RUN, 실행 명령(비밀 제거), UTC 시각, 버전, 관측값, 기대값, 실패 원인, 자원 ID(민감정보 제외), 정리 조회 결과, 비용 가정, 남은 사항 기록. 필요 시 mock/Caddy 설정과 재현 스크립트 별도 파일로 커밋하되 인증서 private key, origin secret, token, AWS credential, 실제 사용자 데이터 금지. 실제 발급/갱신/재시작과 문서상 지원을 구분. 최종 verdict: 기술 성립/운영 성립/비용/정리 각각 분리.
## 종료 및 인계
실패해도 정리 수행; 삭제 지연은 완료까지 추적하고 미완료 명시. 기존 자원 삭제 금지. main merge, production 배포, API/DDL 변경, 기존 설계 확정 변경 금지. 결과만 R01 branch에 커밋하고 commit SHA 및 blockers 전달. R01은 병렬 IAM/monitoring/cost 설계 후 결과 통합 및 최종 검증.
