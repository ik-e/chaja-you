# 상세 설계 실행 계획 — API 중심

기준: [설계 기준](00-design-baseline.md), [논리 아키텍처](H-architecture.md), [상태 및 흐름](H-state-and-flows.md).

| 단계 | 산출물 | 상태 |
|---|---|---|
| 논리 구조 | H-architecture.md | 채택 |
| 모듈 계약 | H-api-centered-module-interfaces-v01.md + V02 | 작성, 의미 검증 필요 |
| 내부 기능 | H-api-centered-module-functions-v01.md | 작성 |
| 내부 흐름 | H-api-centered-internal-flows-v01.json | 추적 완료 |
| **선행: 전체 흐름 연결 검증** | **D-overall-flow-verification-v01.md** | **8개 큰 흐름·10개 연결 관문 검증. 충돌 1건, 조건부 보완 남음** |
| **통합 상세 설계** | **D-api-centered-integrated-detail-v01.md** | **W01~W04/I01 내부 입출력 및 Operations 시도별 TASK/END, 레슨 원자 반영, 조건부 2회 시도 DB/코드 충돌까지 검증. 대행 업무 공통 논리 상세 설계 완료 후보(§5D), 레슨 정·역변환 공통 인터페이스 및 6개 seed INPUT 135개 대조 완료(§5E: 48개 위치 연결·87개 미연결, 탈잉 미고정); R02 7개 플랫폼 실제 공고 기반 정방향·역변환 대조 완료(§5G), 프람피 selector/변환 규칙 동기화 및 연결 회귀 시험 추가(미실행). 7개 플랫폼 전체 필드·실행·142분기·DDL 시험은 남음** |
| 최종 검증 | H-api-centered-verification-v01.json 및 후속 검증 | 구조 검증 완료, 의미/타입/원자성 미완료 |
| 물리 설계 | 파일·함수·시험 계약 | 미착수 |
| 구현 대조 | 기존 코드 차이 및 시험 | 대행 업무 reader/writer/recovery 코드 차이 식별, 변경 및 테스트 미착수 |

우선 전체 사용자·시스템 흐름과 교차 연결을 확인한 뒤 정확한 필드·오류·AI·변환·레퍼런스 로직으로 진행한다. API/DB/사용자 흐름/상태 및 보안 계약을 기준으로 검증한다. 기존 4분류와 10책임, 22개 하위 구성, 131개 연산 수는 강제하지 않는다. 기록·정리는 호출자/자원 소유 모듈 내부 책임. 외부 I/O와 DB 트랜잭션 분리. 기존 API/DB/코드 변경은 별도 승인 필요.

## R01 직접 수행: 실측→레퍼런스·변환·대행 업무 완성→나머지 상세 설계 종료 순서 (2026-12-24)

**책임:** R01이 실행·승인·최종 판정. 기존 R02·R03·R05 조사는 증거와 테스트 입력만 재사용. 공개 API 17경로/20연산·7모듈·4테이블 구조를 먼저 변경하지 않는다. 외부 등록/수정/삭제는 소유 시험 계정·승인된 내용에 한정. 현장 시험 과정에서 자동 게시·약관 동의·타인 글 변경 또는 인증정보 장기 보관 금지.

| 순서 | 선행조건·실행 작업 | 해당 단계 완료 증거 |
|---|---|---|
| 00 기준선 | 브랜치/DB V12/OpenAPI V17.5/레퍼런스 버전/seed/테스트 계정·소유 대상·로그·안전한 삭제 가능 시험 레슨 고정. R02 ZIP의 기존·수정·제안과 최신 팀원 조사 근거 분리 | 정확 소스 SHA, 실행 환경, 소유 계정·시험 대상과 예상 효과/철회 가능성·중단 기준을 기록 |
| 01 공통 실행기 점검 | 기존 테스트 실행. 변환 rule↔seed locator 회귀, 파일 pin, 계정 격리·Google SSO/Viewer, W01→W03→W04→W02→I01 모의 경로, Operations 단일 claim/END, 재시도 1회 추가를 위한 DDL/reader/writer/S04 안전성 구현·시험 | unit/integration 및 PostgreSQL 동시성/장애 시험의 실제 결과, 실패 목록. 미확정 DB/브라우저 상태에서는 실사이트 쓰기 불가 |
| 02 크몽 수직 흐름 | 기존 R05 실측/초안부터: READ/로그인/초안 상태 관측→레슨 3개 패키지와 파일 변환→완전한 W01 검토→명시 승인→초안 생성/수정/조회/안전 삭제→후속 관측→I01 역변환. '초안 404=삭제' 오판·전체 덮어쓰기·독립 결과 확인 우선 | 요청/goal/시도별 기록과 실제 관측, 이전·이후 정확 URL/ID, Content 변환 차이, 판정 confirmed/failed/not_reached/unknown, 실패·복구 경로 |
| 03 나머지 6개 수직 시험 | 힙합플레이야→힙합LE→프람피→뮬→숨고→탈잉 순으로 매 사이트 **READ·목적별 화면/필드 분류→규칙 작성→W01 변환→승인→안전한 실제 CRUD→W04/후속 READ→I01 역변환→레퍼런스 새 세대·회귀** 반복. 탈잉은 seed/실행권한/클래스 잠금 조건부터 구축 | 사이트별 CREATE/UPDATE/DELETE/READ 각각 verified·blocked·unavailable 분리. 실패한 동작은 성공 처리·추정치 보완 금지 |
| 04 레퍼런스 변경 대응 | 각 사이트에서 수집한 selector/필수성/상태/결과 차이를 S01/S02 사건·같은 scope/digest·후보 생성/검증·기존 승인 STALE·새 세대 적용 및 필요한 복구에 연결 | 후보→검증→채택/거절·진행 중 업무 차단/재승인 전이, S04/S05와 일관 |
| 05 공통 오류·AI | 142개 기존 조건 분기를 모듈/입력/오류 코드/코드복구·AI후보·USER확인·자동 중단/알림·최종 증거별 1:1로 대조. S03–S07과 재시도/효과 불명 연결 | 매 분기 책임·상태 전이·실패 관측 시험 링크, 미검증/불가능 분기 명시 |
| 06 전체 설계·코드 대응 | 7모듈 I/O·원자 트랜잭션·모든 사용자/API 및 시스템 이벤트·상태전이·AuthGrant·파일 pin·세션 격리·정확 외부 목표·물리 함수/파일·DB 제약 대조 | 누락 연결 0 또는 명확한 차단 이슈, 변경 파일과 시험 증거, 최종 상세 설계 완료 판정 |
| 07 최종 배포 회귀 | 실제 배포 이미지·브라우저 실행/네트워크·SSO/Viewer/보안·쿠키 프로필 격리·파일·중단/재접속·성공/불명·외부 READ를 확인하고 발표 경로 재현 | 현 배포환경 통합 시험의 실제 로그·PASS/FAIL·차단 항목. 테스트용 외부 게시물 종료·정리 확인 |

### 사이트별 단일 테스트 사이클: 반드시 이 순서
1. **기록 확보:** 현 상태 독립 READ, 계정/게시물 ID·URL·원본값·reference version/digest 고정. 해당 화면 경로/제약·목록·삭제 상태 관측 확보.
2. **레퍼런스 확인:** 사이트 해당 목적에 도달하는 모든 필수/조건부 INPUT·READ·CLICK/effect·결과 관측 분류. 조사 후보와 live 증거가 일치하면 seed/generation 업데이트, 불일치하면 후보 보류.
3. **정방향 변환:** R02 공통 60/90/120분 가격 3안·자료 fixture를 내부 Lesson 최신본/자료 pin에 투영. 정확 field_id/page/locator/값/제약·USER 선택 확인. 레슨 데이터 값을 플랫폼 고정 reference 값으로 저장하지 않는다.
4. **승인 전 검사:** W01 완전 검토와 부족 필드·효과(저장/제출/자동 수수료/전체 덮어쓰기)를 확인. 미해결은 NOT_READY. 소유자 명시 승인 없는 외부 효과 금지.
5. **실행과 증명:** W03 승인→Operations claim→Playwright 승인된 효과→W04 결과 + 별도 외부 READ로 확정. 브라우저 반환·alert·HTTP 404 단독 성공/삭제 근거 금지. 재시도는 첫 효과 미발생을 입증한 경우 총 2회 이내.
6. **역변환:** I01의 verified detail/provenance와 내부 최신본·외부 applied 비교. 현 title+description 제한을 실제로 파악하고 가격·회차·분류·자료는 explicit reverse mapping 및 증거가 확보될 때만 확장.
7. **회귀/상태:** 새 세대 reference와 기존 레슨·다른 계정 불변 검증, 노출/비노출/재수락·복구/unknown 시험, 테스트 외부 글 안전 정리 후 결과표 작성. 이 사이트의 불가능한 CRUD는 'blocked' 근거를 남기고 다음 플랫폼에서 공통 모듈 시험 진행 가능.

### 종료 판정 (구분)
- **논리 상세 설계 완료:** 공개 20연산/시스템 이벤트/7모듈·필드 I/O/모든 전이·원자성·상태·오류·AI·reference 변경 사례에 설명/시험 기준 존재하고 모순 없음.
- **플랫폼 레퍼런스 검증 완료:** 해당 사이트의 확인 가능한 입력·조건·동작·결과 판별이 채택 reference generation과 실제 관측에 연결됨. 미실행/불가능은 **미완료로 남김**.
- **구현 시험 완료:** test 실행·실제 브라우저 경로·DB/PostgreSQL 17·외부 쓰기 효과 확인과 S04 복구 증거의 PASS. CI 문서 통과만으로 기능 완료 아님.
- **외부 환경상 차단:** 인증·약관·일일 작성 제한·운영 정책·Headless 403 등으로 불가하면 우회 자동화를 하지 않고 blocked/unknown으로 분리해 원인과 테스트 지연을 표시.

**원칙:** 변경은 발견된 근거 범위로만. 구현 중 공통 문제는 그 위치에서 코드/레퍼런스/문서 함께 수정하고 회귀시킨다. 타 플랫폼까지 매번 전부 재시험하지 않되 새 공통 규칙/DB 변경 시 전체 회귀한다.


## R01 00~01차 실증 기록 — 2026-12-24

- **기준선:** \`codex/r01-backend-integration-closeout-20261222\`의 \`6ed2e423c77b3da4ca0953e302c8d58fa1db565c\`; CI \`lesson-product-next-check\` [run 51606769270](https://github.com/ik-e/chaja-you/actions/runs/51606769270) **success**. OpenAPI V17.5 / corrected DB V12 / 6 seed(탈잉 제외), 프람피 seed v2.
- **검증 성공:** 백엔드 pytest **1,112 passed / 136 skipped**, R05 PostgreSQL 어댑터 **203 passed / 85 skipped**, PostgreSQL DDL 제약 **24 tests OK**, Static frontend / CDK / DDL=Compose 일치 / 컨테이너+헬스체크 / 자원 정리 **모두 통과**.
- **근거 기반 수정:** 프람피 \`css=select.service-select\`의 실화면 불일치 반영(참고 후보 \`css=select[id^="category_"]\`), 변환 규칙과 locator 정합, \`evidence.json\`의 R02 라이브 관측 이력, 역사적 50개 v10 매핑을 덮어쓰지 않는 테스트 보정, 임시 브라우저 worker token, CI의 시작 직후 HTTP reset 제한 재시도. 프람피 reference version 1→2 변화에 맞춰 DB 잠금 경합 시험이 항상 새 세대를 만들도록 고침.
- **판정 주의:** 프람피 selector 후보의 실사이트 유일성·CREATE/UPDATE/DELETE 효과는 **실행 검증 전**. \`pytest\` 통과는 실제 사이트 CRUD나 역변환의 무손실 성공을 뜻하지 않음.
- **01단계 미종결 사항:** 목표별 \`attempt=2\` DB/Operations writer+reader+S04 구현 및 PostgreSQL 동시성·중단 시험 미완료. 실제 외부 목표의 사전 비교/효과 후 독립 READ·I01 구조 역변환도 미완료. 공통 CI 통과를 **01 전체 완료 또는 02 실사이트 쓰기 승인**으로 해석하지 않는다.
- **다음 실행 관문:** (A) 기존 모의 W01→W03→W04→W02→I01의 목표·claim·END/복구 실행 증거를 집중 시험, (B) 한 목표 최초+추가 1회 정책의 최소 DDL/기록 코드 변경과 병렬·commit unknown·worker crash 시험, (C) 크몽 소유 계정/자료/정확 대상·승인 범위와 관측·정리 계획 확정 후 02의 read-only부터 진행.


### 01단계 모의 사용자 종단 흐름 증거 — 2026-12-24
- \`product/lesson-registration-next/backend/tests/test_backend_user_flow.py\`에 \`test_write_read_import_chain_uses_separate_durable_work_ids_and_verified_detail\` 추가: 한 Google SSO 모의 사용자 세션에서 **레슨 latest 생성→W01 준비/변환→W03 외부 모의 confirmed→W04 applied 확인→W02 목록 관측→I01 검증된 title/description 별도 외부 대상 불러오기→W04 저장 및 출처 확인** 연결. W03/W02/I01의 작업 ID는 서로 다르며 mock 외부 변경 명령은 한 번만 실행됨. I01은 기존 W03 등록물과 **다른 미연결 소유 목록 대상**으로 시험했으며, 자기 링크 재불러오기 오판을 피함.
- **CI 증거:** \`lesson-product-next-check\` [run 51608452704](https://github.com/ik-e/chaja-you/actions/runs/51608452704), 코드 커밋 \`336fb7da1f2122f33db29f3e72fc405ac91b56b5\`, **success**. Backend **1,113 passed/136 skipped**, PostgreSQL 제약 **24 OK**, R05 PostgreSQL 어댑터 **203 passed/85 skipped**, 프론트·CDK·Compose·컨테이너 기동/스키마·정리 성공.
- **범위:** 이 시험은 in-memory mock, 의도적으로 승인 가능한 FixtureConverter, 독립 검증된 Detail fixture 및 \`ImportProjection\` 테스트 대역을 사용한다. **현재 7개 플랫폼 실제 변환 완성, 실제 Playwright 외부 등록, production I01 가격·자료 역변환을 입증하지 않음.**
- **01단계 다음 필수:** \`uq_external_claim_goal\`과 현 단일 claim \`change_work.py\`, \`work_status.py\`, \`work_recovery.py\`, Operations registry/writer를 **하나의 안전한 변경 단위**로 보완하여 \`attempt=1/2\` 시도별 불변 END, 첫 효과 미발생 근거·독립 관측·최종 목표 END, 동시 실행·crash·commit unknown 재전송 방지 DB/모의 회귀까지 완료한다. **작업 상태: 모의 종단 흐름 검증 완료, 조건부 1회 재시도 미구현; 01단계 전체 완료 아님.**
