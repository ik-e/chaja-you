# 12/30 플랫폼·인증·계정 UI 회귀 검증

- 개발 기준: `e0de0c130a0f3da3ef25a4a43dc62f2d9d5f808f`
- 통합 후보: [a2dee52c](https://github.com/ik-e/chaja-you/commit/a2dee52ca9e2feed863c40ac202eadc17208ecf0)
- 후보 [CI 52688929174](https://github.com/ik-e/chaja-you/actions/runs/52688929174): 14:43 KST 진행 중. 실제 AWS 반영 전.

| 검증 항목 | 관측 |
|---|---|
| 플랫폼 카드 UX | 목록 필터·체크박스·일괄작업 스티키 바 및 별도 상세/가격 수정/등록 버튼 제거. 카드별 불러오기·수정·삭제 |
| 연결된 등록물 불러오기 | 정확 대상 W02, 손실 없이 대응되는 변경값만 편집본 반영, 사용자 저장 전 DB 미변경 |
| 미연결 불러오기 | I01 한 대상, 미확인 대상/게시글형 차단, 이중 클릭·응답 유실·새로고침 동일 요청 복구, 중복 편집본 없음 |
| 수정·삭제 | W02 정확 대상 확인 및 W01 기존 승인 경계 유지. 모호한 연결의 변경 버튼 차단. 프람피 W01에 동일 대상 상세 관측 번호 연결. 크몽 저장/반영본에서 금액 외 차이 없을 때만 기존 가격 범위 선택 |
| 인증 | W02 선택적 allow_login=false 추가. 진입 확인은 뷰어를 만들지 않음, 실제 인증 누락일 때만 로그인 하기, 403/429·불확실 분리, 기존 접속 차단 플랫폼 자동 접근 제외 |
| 계정 | 로그아웃·탈퇴 주의사항 통합, 기존 확인 경계 유지. 상단 화면 모드 밝게/어둡게/기기 설정 순환 |
| 로컬 반영 | PostgreSQL 데이터·프로필·브라우저 워커 유지, API만 재시작, health/ready 200, 새 JS 제공 확인 |
| 백엔드 | 신규 진입 probe 및 관련 외부조회/로그인/S06 회귀 50/50 통과(격리 harness). 전체 로컬 단독 실행은 완료하지 않았으며 오류 원인은 미확정 |
| 프론트 | 단위 167/167, 별도 모의 브라우저 80/80 + I01/가격범위 11/11, 총 91/91 통과. 계정·테마 포함 |
| 실사이트 | 사용자 직접 로컬 QA의 초기 숨고 확인 HTTP 200 및 login_required(로컬과 AWS 세션 별개). 본 검증에서 도구가 실제 외부 플랫폼 등록·수정·삭제를 실행한 건수 0 |

실제 외부 플랫폼 로그인 유지 및 실환경 반영 결과는 별도 사용자 QA와 개발 배포 후 검증 사항이다. UI mock 성공을 외부 플랫폼 쓰기 성공으로 집계하지 않는다.

## CI 재검증 (14:50 KST)

- 초도 CI 브라우저 회귀: 90/91 통과. 숨고 활동명 시험에서 `platform loaded` 3초 대기 실패. 로컬에서도 동일 재현.
- 직전 빈 목록 시험은 조회결과가 보이는 순간 종료하여 비동기 L02 refresh 장애 주입이 소비되지 않은 채 다음 시험으로 넘어갈 수 있었음. 최초 refresh 완료, 새 W02 및 L02 요청 소비 확인 후 결과를 검사하도록 수정. 인증 계정 화면 마운트도 기다림. 기존 검증 항목과 제품 코드 변경 없음.
- 수정 후 플랫폼 모의 브라우저 회귀 22/22 통과. 새 후보 [110665f3](https://github.com/ik-e/chaja-you/commit/110665f305e162cbfb999d2c8e74c97c9372686f), [CI 52689740866](https://github.com/ik-e/chaja-you/actions/runs/52689740866) 진행 중. 통과한 정확한 후보만 개발 배포한다. 기존 AWS 버전 유지.
## AWS development deployment (2026-12-30 15:31 KST)

- Approved candidate 110665f305e162cbfb999d2c8e74c97c9372686f; exact dev branch fast-forward verified. Candidate CI 52689740866, dev product CI 52691403636, dev validation 52691403758: success.
- Image publish 52693239027: offline and publish_images success. Deploy 52694678382: offline and deploy_dev success.
- Public development /health and /ready HTTP 200, ready=true, X-Deployment-Release exact candidate SHA; root HTTP 200 with matching deployment-release meta and versioned main.js HTTP 200.
- Scope: approved platform/account UI only. No new local operation flow, current I01 UI issue, external platform write or production deployment.
