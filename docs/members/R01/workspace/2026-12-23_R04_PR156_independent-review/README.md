# PR #156 독립 검증 체크포인트

R04: 55f9508c3f2857888764658681bb6de00a8b707e. R01 비교 기준: 1ab93307 (이전 조회 기준). 기록 작성 시 브랜치 HEAD: 1ab93307d6f40fb1a54cfa2e2bf7a18f638d9247.

V01 기준 부분 확인; V02 133개 목록 확보, 상세 검토 진행 중; V03 계약 부분 확인; V04~V06 미완료; V07 보류.

계획: V01 정본/결정 확정 → V02 파일 전수 → V03 API/데이터 계약 → V04 정상/예외/복구 → V05 UI/UX → V06 독립 시험/통합 → V07 판정. 제품 변경 없이 검증하고 최종 PR 리뷰에 근거 연결.

기존 대화에서 복원한 기록은 보수적으로 PARTIAL 처리. 다음: 플랫폼 조회·불러오기 및 업무 제어 흐름, 이후 미검토 파일 및 시험. 자동 모니터링은 범위에 포함(S01/S06/S07).

추가 검토: platforms.js 전체 원문, D14/D15 후보. 다음: I01/W02 최신 계약 대조 및 업무 준비/승인/실행 흐름.

V03-01 I01/W02 백엔드 대조, work-run.js 정적 검토. 다음: W01/W03 준비·승인, work-state/results/desk 및 시험.

V02-08 work-state/results/desk full source, work.js targeted W01/W03 review. D16 candidate. Next: W03 backend admission, work-targets and UI review/results, then remaining files.

V03-02 W03 admission static cross-check; V02-09 four work UI/core files. D17 candidate. Next: L03 projection and remaining core/UI files, then tests.

V03-03 L03/I01 ID comparison; V02-10 six common modules reviewed. Next: remaining schema/fields and UI components, CSS/HTML/tests.

V02-11 lesson-schema, fields, option-list, overlays/work full source. D18 candidate. Next remaining UI modules and CSS/HTML; field-by-field OpenAPI comparison pending.

V02-12 seven remaining UI JS files full source. D19/D20 candidates. Next CSS/HTML/deployment and test files. All JS files have at least partial review; full verification pending.

V02-13 CSS eight files targeted rule review (not full source except style.css); D21 candidate. Next HTML/deployment/docs and test code; visual and accessibility runtime checks pending.

V02-14 nine HTML/deployment/document files reviewed (four R04 docs targeted only). D22/D23 candidates. Next 57 test/support files. No execution yet.

V02-15 unit test inventory: 18 files, 100 named tests; targeted extraction only. No new confirmed defects. Next integration/E2E/live/support/gallery inventory and full assertion review.

V02-16 integration/E2E declaration inventory: 18 files, 13 integration + 146 E2E tests. D18 intentional behavior, policy confirmation pending. Next live/support/gallery 21 files.

V02-17 remaining 21 live/support/gallery files targeted review; all 133 PARTIAL, none NOT_RUN at file inventory level. D24 correlated mock oracle candidate. Next prioritize full assertion/contract review and independent execution.

Static deep review batch 1: D05 confirmed classifier mismatch; D01/D07 account test body coverage gap. Full static review remains open. Next API error semantics and account identity contract.

## 2026-12-23 R01 최종 범위 재분류
기존 합의 설계와의 일치 여부만 수정 요청 기준으로 적용. 대상 PR #156, 55f9508c. 정적 검토이며 독립 실행 미수행.
- R04 보완 요청: D01 계정 전환 시 이전 사용자 상태 격리, D07 탈퇴 응답 유실 후 동일 계정 확인(필요 시 R01 API 협의).
- R04 추가 확인: D21 지원 브라우저 온보딩 콘텐츠 표시.
- R01 통합 검증: D08 새 창 접근 권한 회수, D09 재연결 권한과 동의 기반 외부 인증 유지 구분.
- 유지: D02 D03 D04 D11 D14 D15 D17 D20. D20 준비 유효기간 30분 기본값 유지 방향; 설정 변경 시 안내 일치 필요. 최적 시간 실측 근거 없음.
- 범위 제외: D05 D06 D10 D12 D13 D16 D18 D19 D22 D23 D24 (기존 설계 불일치 미확정 또는 별도 품질 개선).
- 집계 2+1+2+8+11=24. 이전 후보 판정은 이 재분류로 대체. 제품 코드 변경 및 병합 없음. Discord 전달은 R01 사용자 담당.
