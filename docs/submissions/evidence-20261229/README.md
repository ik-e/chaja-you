# 최종 제출용 시험 근거 (2026-12-29 KST)

이 폴더는 Step 3~5 제출 문서의 근거 스냅샷이다. 이미 제출한 Step 1/2 문서와 기존 설계 원본, 제품 코드, 배포 설정을 변경하지 않는다. 공개 저장소용으로 인증정보·개인정보·계정 식별정보·운영 명령 식별자를 제외하고 보존한다. 합성 입력/출력 및 실측 수치는 유지하며 원본/공개본 SHA-256은 [SOURCE-MANIFEST.json](SOURCE-MANIFEST.json)에 기록했다.

| 제출 항목 | 근거 | 확인된 내용 | 한계 |
|---|---|---|---|
| Step 3 모델/도구/서비스 평가 | [AI 시험 보고서](ai/README.md), [점수 CSV](ai/scores.csv), [모델 실호출](ai/w03-aws-matrix-actual.json), [가이드 대조](ai/GUIDE-COVERAGE.md) | W03 시나리오 12/12 (실호출 9, 호출 차단 3), 생성 31회 | 공식 BFCL 30+팀 30 새 평가 미실행 |
| Step 3 자기성찰/Step 4 오류 대응 | [비교 시험](ai/w03-paired-timings.json), [서비스 fixture](ai/w03-live-service-fixture.json), [오류 주입](ai/w03-supplement-fault-injection.json) | OFF not_reached/ON confirmed/응답 손실 unknown, 합성 저장 최대 1회, 추가 오류 주입 4/4 | 실제 외부 플랫폼 자동 복구, 정식 자기성찰 초안-재검토 A/B, 운영 경보 수신 미검증 |
| Step 4 가드레일 | [보안 시나리오](ai/w03-security-cases.json), [회귀 시험](ai/free-regressions-summary.json), [manifest](ai/manifest.json) | 차단 10/10, 기대 오류 코드 9/10, 회귀 합계 198 통과 | 보안 실모델 침투 시험 또는 전체 OS/네트워크 격리 검증으로 확대 해석 금지 |
| Step 5 연동/부하 | [부하 보고서](load/README.md), [공개 HTTP 원시 측정](load/public/requests.csv), [격리 PG 20 VU 장기 시험](load/fixture/D20_LONG/summary.json) | AWS 공개 GET 120/120, 격리 ASGI 200/200 업무, 1600/1600 응답, 중복 0 | 20 VU 10분 p95 2.202초로 2초 목표 실패. 실제 브라우저 20개 및 전체 시스템 부하 미실행 |
| Step 5 배포/CI | [CI·배포 관측](ci/README.md), [QA 상태](QA-OBSERVATIONS.md) | 실제 개발 배포와 후보 CI 분리, 사용자 화면 QA 관측 | 실제 운영 규모 확장 미검증 |

## 작성 시 주의
- 모델 실호출은 AWS 모델 연결을 이용했지만 외부 플랫폼 대신 합성 fixture로 검증했다. 생성 31회, 입력 33,168 / 출력 3,062 토큰, 보수적 비용 추정 $0.018115 (실청구 미확인). 로컬 폐기 키는 HTTP 401. 실제 외부 등록·수정·삭제는 본 AI 시험에서 0건이다.
- 공식 사이트 권한 미확인 동작은 시연/문서에서 모의로 표시한다. 일상 변환 A2는 AI 기능으로 집계하지 않는다. MA 자동 관측은 제외한다.
- 20 VU 격리 시험의 W03 응답 시간은 ASGI TestClient가 백그라운드 작업 종료까지 포함한 시간이며 실제 wire HTTP 202 응답 시간과 다르다. 공개 HTTP A 시험과 PG 격리 C/D 시험을 혼합 집계하지 않는다.
- 미충족 가이드 항목은 NOT_RUN 또는 미검증으로 기록한다. 원본 측정 파일을 우선한다.
- 최종 발표/제출 본문은 별도 작업에서 작성한다. 이 아카이브 자체는 제출 승인 또는 제품 완료 판단이 아니다.

## 재현 범위
[AI 합성 fixture 재현 코드](ai/repro/) 및 [부하 fixture 재현 코드](load/reproduce/)는 참고용이며 실행 중인 Workflow가 아니다. 전체 AWS 브리지·계정/운영 명령·인증 데이터, 개인 식별이 가능한 QA 원본은 공개본에 넣지 않았다. 기존 로컬 원본 압축본은 변경하지 않았다.

## Deployment status update (11:59 KST)
[Verified development deployment](ci/DEPLOYMENT-VERIFIED-20261229.md): candidate acdf410c deployed, public URL/health/ready/release checks passed. Earlier queued snapshot is retained as historical evidence.
