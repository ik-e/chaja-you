# 발견 사항 (잠정)

- D01 계정 전환 시 편집·업무·조회 상태 격리 — 정적 문제 후보 확인; 실행 재현 미실시
- D02 로그아웃 응답 유실 시 자동 재요청 계약 차이; 수동 복구 존재 — 정적 문제 후보 확인; 실행 재현 미실시
- D03 폐기 계정 상태 정리; 로그인 경로 초기화 확인, 추가 검증 — 추가 검증; 실행 재현 미실시
- D04 삭제된 저장본 충돌 처리 — 추가 검증; 실행 재현 미실시
- D05 내부 파일 URL 출처 판단 — 추가 검증; 실행 재현 미실시
- D06 API 응답 구조 검증 책임 — 추가 검증; 실행 재현 미실시
- D07 탈퇴 결과 확인 시 계정 식별 불가 — 정적 문제 후보 확인; 실행 재현 미실시
- D08 원격 브라우저 새 창 종료 — 추가 검증; 실행 재현 미실시
- D09 일회용 주소 재사용 — 추가 검증; 실행 재현 미실시
- D10 전역 이벤트 리스너 해제 — 정적 문제 후보 확인; 실행 재현 미실시
- D11 동의 철회와 삭제 완료 안내 — 추가 검증; 실행 재현 미실시
- D12 신규 생성 결과 불명 상태 영속성 — 추가 검증; 실행 재현 미실시
- D13 신규 레슨 중복 생성 가능성 — 추가 검증; 실행 재현 미실시

모니터링 제외 판정 철회. D02 수동 재요청 존재 확인. D03 확정 판정 철회.

- D14 I01 결과 불명 복구 시 CONFLICT/UNPROCESSABLE/NOT_FOUND를 미접수 증거로 취급. 완료 후 재요청 계약 대조 필요 (platforms.js showUnknown).
- D15 W02 응답 유실 시 업무 ID 복구 없이 재조회 허용. 중복 조회/접수 계약 대조 필요 (look/showFailure).

## 추가 판정
D14: 기존 요청 검색에 종료 상태 필터 없음. 동일 대상 재접수 복구 구현 확인; accepted() 및 시험 확인 전 최종 PASS 보류.
D15: W02 신규 요청 생성 확인. 외부 쓰기 없음; 비용/동시성 및 계약 위반 여부 추가 검증.

- D16 work-desk.js seen(id) removes persisted session and works list but retains in-memory session, approved and records maps. Potential stale state/memory retention; intentional history access and navigation behavior require verification. P2 candidate.

- D17 work-targets.js uses exact platform_id for links, backend groups reference rows by anchor. Verify L03 normalizes platform IDs; if normalized, close candidate.

D17 follow-up: L03 no normalization; I01 anchor storage confirmed. Not a confirmed defect; verify other write paths and reference updates.

- D18 lesson-schema.js readForm settle(): material target on omitted empty row is moved to parent object rather than explicitly detached. Verify intended material-link semantics and user notice; candidate only.

- D19 onboarding.js, panels.js, shell.js: observers/media listeners lack explicit disposal; related to D10, runtime accumulation unverified.
- D20 guide.js: hard-coded 30-minute preparation validity; compare backend configuration and contract before verdict.

- D21 pages.css .ob-part.is-waiting hides content with opacity:0 under no-preference motion; onboarding.js relies on IntersectionObserver to reveal. Candidate P2: verify supported browsers and failure fallback; not reproduced.

- D22 Dockerfile FROM nginx:alpine floating base tag; reproducibility/supply-chain improvement candidate, check R01 image policy.
- D23 handoff and progress documents retain earlier draft/test counts and unresolved D-1/IF-UI-07. Historical records not inherently defects; final handoff needs current status.

D18 follow-up: lesson-files.test.mjs explicitly expects blank/deleted product material links to move to lesson root. Reclassify as policy-confirmation item, not accidental implementation defect. D01/D07/D12/D13 coverage gaps remain candidates pending full test bodies.

- D24 mock-preparations.mjs imports production frontend draft-recovery.describe to derive mock W01 inputs/changes. Correlated oracle may mask formatting/field omission errors; independent backend contract fixtures needed. Test-quality candidate, not confirmed product defect.

### Static adjudication batch 1
D05 CONFIRMED_STATIC: internalFileId accepts arbitrary HTTP(S) host with materials/UUID path. Unit test only rejects unrelated external paths, not matching path on another host. Security impact conditional on server authorization; confirm canonical URL contract before fix.
D01/D07: account.test.mjs expiry and retirement-unknown test bodies do not switch account identity. Coverage gap confirmed in those cases; product impact remains subject to cross-account verification.

## 2026-12-23 R01 최종 범위 재분류
기존 합의 설계와의 일치 여부만 수정 요청 기준으로 적용. 대상 PR #156, 55f9508c. 정적 검토이며 독립 실행 미수행.
- R04 보완 요청: D01 계정 전환 시 이전 사용자 상태 격리, D07 탈퇴 응답 유실 후 동일 계정 확인(필요 시 R01 API 협의).
- R04 추가 확인: D21 지원 브라우저 온보딩 콘텐츠 표시.
- R01 통합 검증: D08 새 창 접근 권한 회수, D09 재연결 권한과 동의 기반 외부 인증 유지 구분.
- 유지: D02 D03 D04 D11 D14 D15 D17 D20. D20 준비 유효기간 30분 기본값 유지 방향; 설정 변경 시 안내 일치 필요. 최적 시간 실측 근거 없음.
- 범위 제외: D05 D06 D10 D12 D13 D16 D18 D19 D22 D23 D24 (기존 설계 불일치 미확정 또는 별도 품질 개선).
- 집계 2+1+2+8+11=24. 이전 후보 판정은 이 재분류로 대체. 제품 코드 변경 및 병합 없음. Discord 전달은 R01 사용자 담당.
