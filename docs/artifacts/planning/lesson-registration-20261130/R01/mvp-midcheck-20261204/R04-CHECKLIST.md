# 크몽 MVP 단위 기능 중간점검 — R04 우선 / 팀 공통 v0.1

R01 · 2026-12-04 · TASK-058/060/061/062/063 연계. **독립 정적 점검표이며 새 완료 기준/승인 게이트가 아니다.** [구조화 원장](verification.json).

## 바로 진행할 방법

1. 현재 R04 `web/`과 R03 제품 후보를 분리된 작업 트리에 결합한다. SHA/실행 환경/fixture를 기록. 기본 모드·실제 내부 모듈·합성 크몽 사용. `?dev=1` 및 `?demo=1`/독립 시연본은 보조 시험만. 실제 플랫폼 접속/인증/자동화/제출 금지.
2. 아래 P0 `CORE` 행 중 R04 소유·영향 범위 먼저 확인. 이미 정확히 실행한 행은 기존 시험 ID/근거를 연결하고 변경 영향·누락 assertion만 다시 시험. 서버 미제공·미합의 구간은 BLOCKED/GAP으로 기록, R03/R02와 직접 협의하고 나머지 계속.
3. 코드만 있음, 시연본 PASS, R03 보고, 독립 R01 실행을 구별. 모든 행의 최신 조합 verdict는 아직 NOT_RUN. 과거 PASS로 최신 전체 PASS를 선언하지 않는다.
4. 결과를 기존 TASK-062/진행 기록에 `MC-ID | R04 SHA + R03 SHA | 환경/fixture/명령 | 기대·관측·후상태 | verdict | 증거 | 후속 owner`로 남긴다. 별도 보고서나 새 TASK 불필요. 다른 담당자는 동일 ID에서 자신의 범위를 기록.

## 기준선 및 실행

- main/R04: [`9885e586`](https://github.com/ik-e/chaja-you/commit/9885e58633fde623e7a3bd71bbfde38675b2c475) / R03 참조: [`87c52653`](https://github.com/ik-e/chaja-you/commit/87c526537f286eb91785bba7c7c05fe447e8c82b). 서로 다른 스냅샷, 조립 완료 후보 아님.
- 기준: [G-KM-01·CD/KM-T](https://github.com/ik-e/chaja-you/blob/9885e58633fde623e7a3bd71bbfde38675b2c475/docs/human/responses/HRESP-20261203-03_kmong-first-registration-work-order.md) · [로컬/검증](https://github.com/ik-e/chaja-you/blob/9885e58633fde623e7a3bd71bbfde38675b2c475/docs/human/responses/HRESP-20261204-04_local-completion-and-verification.md) · [승인값 정합성](https://github.com/ik-e/chaja-you/blob/9885e58633fde623e7a3bd71bbfde38675b2c475/docs/human/responses/HRESP-20261204-03_kmong-independent-verification-and-review-values.md) · [48 스토리 및 추적](https://github.com/ik-e/chaja-you/blob/9885e58633fde623e7a3bd71bbfde38675b2c475/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/trace-v03.json) · [RB-03 계약](https://github.com/ik-e/chaja-you/blob/9885e58633fde623e7a3bd71bbfde38675b2c475/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/contract-v03.json) · [기존 28 장면](https://github.com/ik-e/chaja-you/blob/9885e58633fde623e7a3bd71bbfde38675b2c475/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/R04-INTERACTION-CHECKLIST.md).
- 정상: 기존 합성 fixture의 일대일 제목·STANDARD 월4회·60분·총20만·합성 이미지. **현행 profile은 STANDARD·DELUXE·PREMIUM 세 등급이 필요하므로 나머지 등급도 기존 유효값 그대로 유지한다.** 단일/이중 tier는 별도 검증 profile 필요. 온라인/오프라인 사례는 기존 fixture 활용. T02b는 두 제목 각각 1회 제출+독립 확인. 실제 판매 데이터 사용 금지.
- 기존 실행 명령: `uv run --locked --python 3.12 python dev.py test r04-web`; `ego-browser nodejs < web/dev/e2e-walkthrough.mjs`(시연 분기 표시); R03 체크아웃에 R04 web 적용 후 `uv run --locked --python 3.12 --group app --group remote --group verification --with jsonschema python web/dev/run_r03_harness_macos.py first|scenarios|f3`(기존 R04 macOS 래퍼의 선택 인자, 한 번에 하나). [R04 README](https://github.com/ik-e/chaja-you/blob/9885e58633fde623e7a3bd71bbfde38675b2c475/product/lesson-registration/web/README.md)와 [R03 시험 기록](https://github.com/ik-e/chaja-you/blob/87c526537f286eb91785bba7c7c05fe447e8c82b/product/lesson-registration/tests/modules/app/KM-T-EVIDENCE.md) 우선. 특정 환경에 맞춘 명령·옵션은 기존 하네스 확인.

## R04 실행 체크리스트 (현재 최초 등록)

`[ ]`는 최신 정확 조합 또는 유효 근거 연결을 아직 점검하지 않았음을 뜻한다. 완료 체크 자체가 PASS는 아니다. P0은 진행 우선순위이지 새로운 완료 gate 아님.

### MC-01 기본 모드 및 단계 접근 · P1/L2 · R04·R03
- [ ] **입력/행동:** 합성 소유자, 신규 레슨 → 기본 주소 진입; 시작 전 뒤 단계 직접 접근; 시작하기
  - **합격:** 시연 패널 없음, 선행 조건 없는 로그인/승인/결과 차단; 정상 작성 가능
  - **현재:** 확인된 코드 / 이전 E2E 보고. [E01](https://github.com/ik-e/chaja-you/actions/runs/47264050383) [E02](https://github.com/ik-e/chaja-you/pull/94) [E04](https://github.com/ik-e/chaja-you/blob/9885e58633fde623e7a3bd71bbfde38675b2c475/product/lesson-registration/web/dev/e2e-walkthrough.mjs) [E11](https://github.com/ik-e/chaja-you/blob/87c526537f286eb91785bba7c7c05fe447e8c82b/product/lesson-registration/tests/modules/app/e2e_kmong_first_registration.py)
  - **추적:** US06·US15·US16 / CD-01·CD-06 / KM-T01. 최신 판정 NOT_RUN.

### MC-02 필수 입력·수정·입력 보존 · P1/L2 · R04·R02
- [ ] **입력/행동:** 신규 작성 → 제목·설명·분류·자료 등 필수 항목 하나씩 비우고 수정; 선택값 변경
  - **합격:** 누락 정확한 필드와 수정 경로; 값 임의 생성·유실 없음; 채우면 다음 단계
  - **현재:** 부분 확인 / 필수값 잠금·50분 시험 보고; 전체 항목 경계 별도. [E02](https://github.com/ik-e/chaja-you/pull/94) [E04](https://github.com/ik-e/chaja-you/blob/9885e58633fde623e7a3bd71bbfde38675b2c475/product/lesson-registration/web/dev/e2e-walkthrough.mjs) [E12](https://github.com/ik-e/chaja-you/blob/9885e58633fde623e7a3bd71bbfde38675b2c475/product/lesson-registration/web/js/write.js)
  - **추적:** US06·US08·US19 / CD-02·CD-06 / KM-T02. 최신 판정 NOT_RUN.

### MC-03 가격·단위·조건부 필드 · P0/L2 · R04·R02
- [ ] **입력/행동:** 현행 세 요금제 fixture; STANDARD 월 4회/60분/총20만원, 나머지 기존 값 유지 → 50분→60분; 온라인↔오프라인; 필수 지역 누락; 요금제 가격·회차 변경
  - **합격:** 50분 값 유지·필드 오류·로그인 잠김; 60분 통과; 오프라인만 지역 필요; 총액/VAT/회당 환산 혼동·월 추정 없음
  - **현재:** 부분 확인 / 50/60 PASS 보고; 기간·지역 검토 표시 별도. [E02](https://github.com/ik-e/chaja-you/pull/94) [E03](https://github.com/ik-e/chaja-you/blob/87c526537f286eb91785bba7c7c05fe447e8c82b/product/lesson-registration/tests/modules/app/KM-T-EVIDENCE.md) [E04](https://github.com/ik-e/chaja-you/blob/9885e58633fde623e7a3bd71bbfde38675b2c475/product/lesson-registration/web/dev/e2e-walkthrough.mjs) [E05](https://github.com/ik-e/chaja-you/pull/92) [E07](https://github.com/ik-e/chaja-you/blob/87c526537f286eb91785bba7c7c05fe447e8c82b/product/lesson-registration/tests/modules/app/e2e_kmong_scenarios.py)
  - **추적:** US08·US17·US19·US28 / CD-02·CD-06 / KM-T02·KM-T05 / UI-07. 최신 판정 NOT_RUN.

### MC-04 모의 제목 규칙 · P1/L2 · R04·R02·R03
- [ ] **입력/행동:** 같은 온라인 60분 fixture, 서로 별도 업무 → 일대일·1:1 각각; 허용되지 않는 ! 별도
  - **합격:** 두 정상 제목 준비→인증→승인→모의 제출 1회→독립 접수 확인; 제목 세 단계 일치; ! 거절 유지; 실제 콜론 수락 추정 금지
  - **현재:** R03 수정 보고 / T02b 강화 PASS·T02a/T06 PASS(별도 main 화면 조합). [E03](https://github.com/ik-e/chaja-you/blob/87c526537f286eb91785bba7c7c05fe447e8c82b/product/lesson-registration/tests/modules/app/KM-T-EVIDENCE.md) [E05](https://github.com/ik-e/chaja-you/pull/92) [E07](https://github.com/ik-e/chaja-you/blob/87c526537f286eb91785bba7c7c05fe447e8c82b/product/lesson-registration/tests/modules/app/e2e_kmong_scenarios.py)
  - **추적:** US08·US17·US19·US31 / CD-02·CD-06 / KM-T02. 최신 판정 NOT_RUN.

### MC-05 합성 자료와 권리 · P0/L2 · R04·R02·R03
- [ ] **입력/행동:** 같은 합성 이미지, 권리 true/false/미제공 → 0장·권리 미확인/권리 확인값 변경; 유효 fixture로 수정
  - **합격:** 권리 미확인 /main_images 오류를 해당 칸에 표시, 승인/실행 0건, 새 준비/검토 후 진행; 실제 업로드 요구하지 않음
  - **현재:** 서버 구현, UI 연결 미확인 / R03 PG 21/21 및 전체 364 보고; 브라우저 재시험 남음. [E03](https://github.com/ik-e/chaja-you/blob/87c526537f286eb91785bba7c7c05fe447e8c82b/product/lesson-registration/tests/modules/app/KM-T-EVIDENCE.md) [E05](https://github.com/ik-e/chaja-you/pull/92) [E12](https://github.com/ik-e/chaja-you/blob/9885e58633fde623e7a3bd71bbfde38675b2c475/product/lesson-registration/web/js/write.js)
  - **추적:** US09·US19·US28 / CD-02·CD-05·CD-06 / KM-T02·KM-T05. 최신 판정 NOT_RUN.

### MC-06 신규 임시저장 및 복원 · P1/L2 · R04·R03
- [ ] **입력/행동:** 신규 레슨 미확정 → 일부 작성 후 실제 서버 임시저장; 새로고침/새 탭에서 복원
  - **합격:** 동일 lesson_id·edit_id와 실제 서버 내용 복원, 최신본 아직 없음; 로컬 미저장분과 서버 저장본 구별
  - **현재:** 코드 확인 / 이전 보고·시연 restore; 실제 새 탭 근거 별도. [E01](https://github.com/ik-e/chaja-you/actions/runs/47264050383) [E02](https://github.com/ik-e/chaja-you/pull/94) [E04](https://github.com/ik-e/chaja-you/blob/9885e58633fde623e7a3bd71bbfde38675b2c475/product/lesson-registration/web/dev/e2e-walkthrough.mjs) [E12](https://github.com/ik-e/chaja-you/blob/9885e58633fde623e7a3bd71bbfde38675b2c475/product/lesson-registration/web/js/write.js)
  - **추적:** US06·US10·US11 / CD-02·CD-05·CD-06 / KM-T03 / UI-06. 최신 판정 NOT_RUN.

### MC-07 명시 확정과 3본 분리 · P0/L2 · R04·R03·R02
- [ ] **입력/행동:** 동일 레슨 편집22만/최신20만/반영24만 fixture → 편집 저장, 확정, 현재 상태 조회
  - **합격:** 세 저장값·시점 구별; 최신 변경이 기존 반영/승인 원본을 덮지 않음; 실제 조회 불가를 0/없음으로 단정 금지
  - **현재:** 부분 확인 / PG/정상 흐름 보고, 세 값을 동시에 보여 주는 UI 근거 미확인. [E01](https://github.com/ik-e/chaja-you/actions/runs/47264050383) [E03](https://github.com/ik-e/chaja-you/blob/87c526537f286eb91785bba7c7c05fe447e8c82b/product/lesson-registration/tests/modules/app/KM-T-EVIDENCE.md) [E12](https://github.com/ik-e/chaja-you/blob/9885e58633fde623e7a3bd71bbfde38675b2c475/product/lesson-registration/web/js/write.js) [E14](https://github.com/ik-e/chaja-you/blob/87c526537f286eb91785bba7c7c05fe447e8c82b/product/lesson-registration/tests/modules/app/API-MAP-R04.md)
  - **추적:** US07·US08·US12·US39 / CD-02·CD-05·CD-06 / KM-T03·KM-T05 / UI-01. 최신 판정 NOT_RUN.

### MC-08 경합 및 선택 직전 재경합 · P0/L2 · R04·R03
- [ ] **입력/행동:** 두 탭에서 동일 edit_id·기준 → A 20만 먼저 저장, B 22만 저장; B 선택 직전 A 재저장
  - **합격:** 409 기준 충돌, 양쪽 값 유지·명시 선택 전 쓰기 없음; 재경합 재검사; 자동 병합 금지
  - **현재:** 코드 존재, 결과 미확인 / 기존 28장면·PG 시험; 브라우저 정확 사례 미확인. [E03](https://github.com/ik-e/chaja-you/blob/87c526537f286eb91785bba7c7c05fe447e8c82b/product/lesson-registration/tests/modules/app/KM-T-EVIDENCE.md) [E09](https://github.com/ik-e/chaja-you/blob/9885e58633fde623e7a3bd71bbfde38675b2c475/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/R04-INTERACTION-CHECKLIST.md) [E12](https://github.com/ik-e/chaja-you/blob/9885e58633fde623e7a3bd71bbfde38675b2c475/product/lesson-registration/web/js/write.js)
  - **추적:** US10·US12·US14 / CD-02·CD-05·CD-06 / KM-T03 / UI-02·UI-03. 최신 판정 NOT_RUN.

### MC-09 저장 응답 유실·재조회 실패 · P0/L2 · R04·R03
- [ ] **입력/행동:** 저장 20만 응답 유실 후 타 탭 22만 저장 → 동일 원래 토큰 재시도/명령 조회; 재조회 실패; 다른 내용 같은 키
  - **합격:** 당시 영수증과 현재값 분리; 현재값 같음만으로 과거 명령 성공 주장 금지; 로컬 입력 유지, 키 충돌, 자동 덮어쓰기 없음
  - **현재:** 부분 확인 / R01/R03 PG 근거, 화면 정확 시나리오 미확인. [E01](https://github.com/ik-e/chaja-you/actions/runs/47264050383) [E03](https://github.com/ik-e/chaja-you/blob/87c526537f286eb91785bba7c7c05fe447e8c82b/product/lesson-registration/tests/modules/app/KM-T-EVIDENCE.md) [E09](https://github.com/ik-e/chaja-you/blob/9885e58633fde623e7a3bd71bbfde38675b2c475/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/R04-INTERACTION-CHECKLIST.md) [E14](https://github.com/ik-e/chaja-you/blob/87c526537f286eb91785bba7c7c05fe447e8c82b/product/lesson-registration/tests/modules/app/API-MAP-R04.md)
  - **추적:** US10·US14 / CD-02·CD-05·CD-06 / KM-T03·KM-T08 / UI-04·UI-05. 최신 판정 NOT_RUN.

### MC-11 지원 범위 및 정확 업무 대상 · P1/L2 · R04·R02·R03
- [ ] **입력/행동:** PL01 최초 REGISTER; 기타 목표 HOLD → 지원 조회 및 선택; 미지원/미확인 목표 선택 시도
  - **합격:** 정확 목표·rule·현재 LATEST 연결; 실제 지원/허용 주장 금지; 다른 플랫폼/갱신/삭제 실행 없음
  - **현재:** 부분 확인 / 정상 최초 등록 및 화면 숨고 준비 중 보고. [E01](https://github.com/ik-e/chaja-you/actions/runs/47264050383) [E02](https://github.com/ik-e/chaja-you/pull/94) [E06](https://github.com/ik-e/chaja-you/pull/91) [E14](https://github.com/ik-e/chaja-you/blob/87c526537f286eb91785bba7c7c05fe447e8c82b/product/lesson-registration/tests/modules/app/API-MAP-R04.md)
  - **추적:** US15·US16·US17·US31·US44 / CD-01·CD-02·CD-06 / KM-T01·KM-T02. 최신 판정 NOT_RUN.

### MC-12 정보 준비 필드 변환·출처 · P0/L2 · R02·R03·R04
- [ ] **입력/행동:** 같은 공통 레슨+명시 보완; 온라인/오프라인 → 준비 및 필수 필드 누락, 보완 후 재준비; 준비값/출처 대조
  - **합격:** 정확 원본·조건·scope·값·타입·경로; 명시 CLEAR/미입력/0/false 구별; 미확인 값 발명 금지; 유효 재준비 새 basis
  - **현재:** 부분 확인 / 6개 그룹 매핑 합의; 추가 표시 계약 미합의. [E03](https://github.com/ik-e/chaja-you/blob/87c526537f286eb91785bba7c7c05fe447e8c82b/product/lesson-registration/tests/modules/app/KM-T-EVIDENCE.md) [E05](https://github.com/ik-e/chaja-you/pull/92) [E14](https://github.com/ik-e/chaja-you/blob/87c526537f286eb91785bba7c7c05fe447e8c82b/product/lesson-registration/tests/modules/app/API-MAP-R04.md)
  - **추적:** US17·US19·US20·US21 / CD-02·CD-05 / KM-T02·KM-T05. 최신 판정 NOT_RUN.

### MC-13 필드별 차단 사유 매핑 · P0/L2 · R02·R04·R03
- [ ] **입력/행동:** 실제 준비 응답의 blocking issue → 50분·지역·대표 이미지 권리·필수값 오류 각각 반환
  - **합격:** 정확 field_path에 해당 코드 의미 안내, 입력 보존 및 로그인/승인 차단; 미등록 경로 안전한 요약; 해결 후 새 검토
  - **현재:** 부분 확인 / 시간 오류 PASS; 권리·나머지 브라우저 미확인. [E02](https://github.com/ik-e/chaja-you/pull/94) [E03](https://github.com/ik-e/chaja-you/blob/87c526537f286eb91785bba7c7c05fe447e8c82b/product/lesson-registration/tests/modules/app/KM-T-EVIDENCE.md) [E04](https://github.com/ik-e/chaja-you/blob/9885e58633fde623e7a3bd71bbfde38675b2c475/product/lesson-registration/web/dev/e2e-walkthrough.mjs) [E05](https://github.com/ik-e/chaja-you/pull/92)
  - **추적:** US19·US21·US41 / CD-02·CD-06 / KM-T02. 최신 판정 NOT_RUN.

### MC-14 외부 로그인과 승인 분리 · P1/L2 · R04·R03
- [ ] **입력/행동:** 준비 완료, 인증 없음 → 외부 Viewer 열기, 로그인 미완료 FINISH, 합성 로그인 후 FINISH
  - **합격:** 공식 모의 화면 인증, 앱 자격증명 미수집; 미완료는 검토 잠김/접수 0; 완료만으로 승인/제출 없음
  - **현재:** 구현 확인 / 정상/T04a PASS 보고. [E01](https://github.com/ik-e/chaja-you/actions/runs/47264050383) [E03](https://github.com/ik-e/chaja-you/blob/87c526537f286eb91785bba7c7c05fe447e8c82b/product/lesson-registration/tests/modules/app/KM-T-EVIDENCE.md) [E07](https://github.com/ik-e/chaja-you/blob/87c526537f286eb91785bba7c7c05fe447e8c82b/product/lesson-registration/tests/modules/app/e2e_kmong_scenarios.py) [E11](https://github.com/ik-e/chaja-you/blob/87c526537f286eb91785bba7c7c05fe447e8c82b/product/lesson-registration/tests/modules/app/e2e_kmong_first_registration.py)
  - **추적:** US22·US29·US31 / CD-02·CD-05·CD-06 / KM-T04 / UI-09. 최신 판정 NOT_RUN.

### MC-15 Viewer 만료·재연결·닫기 · P0/L2 · R04·R03
- [ ] **입력/행동:** OPEN grant, 세션 만료 또는 연결 단절 → 만료 후 REFRESH, CLOSE, 이전 grant 재사용, 실제 접근 폐기 실패 fixture
  - **합격:** 정확 세대·owner·만료·권한 구별, 이전 grant 불가, 취소/닫기 후 임의 실행 없음; 폐기 실패를 완료 표시 금지
  - **현재:** 부분 확인 / 정상 Viewer·T04·R04 소비자 확인; 최신 IF-06 직접 확인 미완. [E01](https://github.com/ik-e/chaja-you/actions/runs/47264050383) [E02](https://github.com/ik-e/chaja-you/pull/94) [E03](https://github.com/ik-e/chaja-you/blob/87c526537f286eb91785bba7c7c05fe447e8c82b/product/lesson-registration/tests/modules/app/KM-T-EVIDENCE.md) [E04](https://github.com/ik-e/chaja-you/blob/9885e58633fde623e7a3bd71bbfde38675b2c475/product/lesson-registration/web/dev/e2e-walkthrough.mjs)
  - **추적:** US22·US48 / CD-04·CD-05·CD-06 / KM-T04·KM-T10 / UI-11·UI-20. 최신 판정 NOT_RUN.

### MC-16 잘못된 대상/계정·권한 상실 · P0/L2 · R04·R03
- [ ] **입력/행동:** 인증 성공 후 승인 전; 다른 소유자 → 잘못된 계정/대상·권한 철회 후 승인, 다른 owner 업무·이미지 GET
  - **합격:** 정확 대상 검증 실패/철회 시 승인 또는 실행 차단, 제출0, 타인 조회404 등 계약 상태; 존재/비밀 노출 없음
  - **현재:** 부분 확인 / T04b PASS 보고; 이미지 승인 전 조회 아직 없음. [E03](https://github.com/ik-e/chaja-you/blob/87c526537f286eb91785bba7c7c05fe447e8c82b/product/lesson-registration/tests/modules/app/KM-T-EVIDENCE.md) [E07](https://github.com/ik-e/chaja-you/blob/87c526537f286eb91785bba7c7c05fe447e8c82b/product/lesson-registration/tests/modules/app/e2e_kmong_scenarios.py)
  - **추적:** US22·US29·US48 / CD-05·CD-06 / KM-T04·KM-T10 / UI-10·UI-20. 최신 판정 NOT_RUN.

### MC-17 서버 준비값 전체 확인 · P0/L2 · R04·R02·R03
- [ ] **입력/행동:** 온라인 및 오프라인 실제 준비값 → 제목·설명 전체(상세 경로 허용)·카테고리·진행/모집·절차·준비사항 각 값 확인
  - **합격:** 동일 목표의 실제 서버 준비값 의미·출처와 UI 일치; 입력 요약/추정으로 대체하지 않음; EXPECTED와 실제 외부 미리보기 구별
  - **현재:** 부분 구현 / 서버 검토 7행 비교 보고; 설명 전체 확인/모든 값 여부 미완. [E03](https://github.com/ik-e/chaja-you/blob/87c526537f286eb91785bba7c7c05fe447e8c82b/product/lesson-registration/tests/modules/app/KM-T-EVIDENCE.md) [E05](https://github.com/ik-e/chaja-you/pull/92) [E10](https://github.com/ik-e/chaja-you/blob/9885e58633fde623e7a3bd71bbfde38675b2c475/product/lesson-registration/web/js/review.js)
  - **추적:** US28·US29 / CD-02·CD-05·CD-06 / KM-T05. 최신 판정 NOT_RUN.

### MC-18 요금제 전체 상세·기간·순서 · P0/L2 · R04·R02·R03
- [ ] **입력/행동:** 3개 등급 서로 다른 설명·가격·기간·회차·시간·작업일·수정 횟수 → 서버 응답·준비 원본·화면 상세 대조; 한 등급 period 누락/순서 변경
  - **합격:** 등급별 제목·설명·총액/VAT·시간·횟수·작업일·수정횟수·기간·기타 적용값과 순서 보존, 누락 시 추정/승인 금지
  - **현재:** 확인된 GAP / R03 화면에 설명·작업일·수정·period 없음; schema 추가 형식 미채택. [E03](https://github.com/ik-e/chaja-you/blob/87c526537f286eb91785bba7c7c05fe447e8c82b/product/lesson-registration/tests/modules/app/KM-T-EVIDENCE.md) [E05](https://github.com/ik-e/chaja-you/pull/92) [E07](https://github.com/ik-e/chaja-you/blob/87c526537f286eb91785bba7c7c05fe447e8c82b/product/lesson-registration/tests/modules/app/e2e_kmong_scenarios.py) [E08](https://github.com/ik-e/chaja-you/blob/9885e58633fde623e7a3bd71bbfde38675b2c475/product/lesson-registration/web/dev/e2e_review_values_r03.py) [E10](https://github.com/ik-e/chaja-you/blob/9885e58633fde623e7a3bd71bbfde38675b2c475/product/lesson-registration/web/js/review.js)
  - **추적:** US28·US29 / CD-02·CD-05·CD-06 / KM-T05. 최신 판정 NOT_RUN.

### MC-19 오프라인 지역·공개 범위 · P0/L2 · R04·R02·R03
- [ ] **입력/행동:** 온라인/오프라인 fixture, 공개 범위 확인 true/false → 준비 원본 지역·구역·상세주소/확인값과 화면 대조; 변경·누락
  - **합격:** 온라인 지역 없음; 오프라인 실제 준비값 확인; public_scope_confirmed를 실제 공개 항목으로 오해하지 않음; 미확인 시 승인 차단
  - **현재:** 확인된 GAP / 입력값만 표시; 정확 projection 제안 상태. [E03](https://github.com/ik-e/chaja-you/blob/87c526537f286eb91785bba7c7c05fe447e8c82b/product/lesson-registration/tests/modules/app/KM-T-EVIDENCE.md) [E05](https://github.com/ik-e/chaja-you/pull/92) [E10](https://github.com/ik-e/chaja-you/blob/9885e58633fde623e7a3bd71bbfde38675b2c475/product/lesson-registration/web/js/review.js)
  - **추적:** US28·US29 / CD-02·CD-05·CD-06 / KM-T05. 최신 판정 NOT_RUN.

### MC-20 승인할 대표 이미지 확인 · P0/L2 · R04·R02·R03
- [ ] **입력/행동:** 승인용 합성 이미지 A와 편집 이미지 B, 순서·역할·권리 → 동일 basis의 이미지 미리보기/상세 확인, 다른 owner·만료·잘못된 참조
  - **합격:** 실제 승인할 A/B·역할/순서 식별; 사용자 확인 불가/권리 미확인 시 승인 차단; hash/token/공개 URL 불필요 노출 금지
  - **현재:** 확인된 GAP / UI 대표 이미지 placeholder; 서버 준비/실행 digest 비교만 있음. [E03](https://github.com/ik-e/chaja-you/blob/87c526537f286eb91785bba7c7c05fe447e8c82b/product/lesson-registration/tests/modules/app/KM-T-EVIDENCE.md) [E05](https://github.com/ik-e/chaja-you/pull/92) [E07](https://github.com/ik-e/chaja-you/blob/87c526537f286eb91785bba7c7c05fe447e8c82b/product/lesson-registration/tests/modules/app/e2e_kmong_scenarios.py) [E10](https://github.com/ik-e/chaja-you/blob/9885e58633fde623e7a3bd71bbfde38675b2c475/product/lesson-registration/web/js/review.js)
  - **추적:** US09·US28·US29 / CD-02·CD-05·CD-06 / KM-T05·KM-T10. 최신 판정 NOT_RUN.

### MC-21 필수/적용값 미표시·불일치 차단 · P0/L2 · R04·R03·R02
- [ ] **입력/행동:** 준비 ready이지만 기간·지역·이미지 등 확인 불가 응답 → 동의 체크 및 직접 API 승인 시도; 화면 갱신·값 보완
  - **합격:** 미확인 필수/실제 적용값의 승인 수락·실행·접수 0건; 정확 안내 후 최신 검토·명시 승인; 경고만으로 PASS 불가
  - **현재:** 확인된 GAP / review.js can은 ready·agree 중심; gapCount 안내 뒤 승인 가능, 서버 강제 조건 잔여. [E03](https://github.com/ik-e/chaja-you/blob/87c526537f286eb91785bba7c7c05fe447e8c82b/product/lesson-registration/tests/modules/app/KM-T-EVIDENCE.md) [E05](https://github.com/ik-e/chaja-you/pull/92) [E10](https://github.com/ik-e/chaja-you/blob/9885e58633fde623e7a3bd71bbfde38675b2c475/product/lesson-registration/web/js/review.js)
  - **추적:** US28·US29·US30 / CD-02·CD-05·CD-06 / KM-T05. 최신 판정 NOT_RUN.

### MC-22 동의·기준값·수락 고정 · P0/L2 · R04·R03
- [ ] **입력/행동:** 최신 적격 검토, 모든 적용값 표시 후 → 동의 전후; 목표/정보 digest·scope digest·prep_token 비교; 수락 후 수정
  - **합격:** 동의 전 차단; 표시와 동일 basis 수락; 고정값/원본·실행값 일치; 수락 이후 편집/재수락 차단
  - **현재:** 부분 확인 / F3/T05 basis·승인 원본과 접수 대조; 전체 UI 확인 잔여. [E02](https://github.com/ik-e/chaja-you/pull/94) [E03](https://github.com/ik-e/chaja-you/blob/87c526537f286eb91785bba7c7c05fe447e8c82b/product/lesson-registration/tests/modules/app/KM-T-EVIDENCE.md) [E07](https://github.com/ik-e/chaja-you/blob/87c526537f286eb91785bba7c7c05fe447e8c82b/product/lesson-registration/tests/modules/app/e2e_kmong_scenarios.py) [E08](https://github.com/ik-e/chaja-you/blob/9885e58633fde623e7a3bd71bbfde38675b2c475/product/lesson-registration/web/dev/e2e_review_values_r03.py)
  - **추적:** US29·US30·US31 / CD-05·CD-06 / KM-T05. 최신 판정 NOT_RUN.

### MC-23 검토 변경·재동의 · P0/L2 · R04·R03
- [ ] **입력/행동:** 검토 후 다른 탭 수정 → 가격20→22만, 기간/주소/이미지 각각 변경; 이전 선택 번호 또는 최신 번호+이전 basis로 승인
  - **합격:** STALE_REVISION/REVIEW_CHANGED 구별; 동의 해제·최신값 표시, 이전 수락/제출 0; 다시 확인 후 1회
  - **현재:** 부분 확인 / 가격 변경 두 경로 PASS 보고; 다른 필드 UI 시험 미확인. [E02](https://github.com/ik-e/chaja-you/pull/94) [E03](https://github.com/ik-e/chaja-you/blob/87c526537f286eb91785bba7c7c05fe447e8c82b/product/lesson-registration/tests/modules/app/KM-T-EVIDENCE.md) [E08](https://github.com/ik-e/chaja-you/blob/9885e58633fde623e7a3bd71bbfde38675b2c475/product/lesson-registration/web/dev/e2e_review_values_r03.py)
  - **추적:** US14·US28·US29·US30 / CD-05·CD-06 / KM-T05. 최신 판정 NOT_RUN.

### MC-24 수락 0·실행 전 상태 · P1/L2 · R04·R03
- [ ] **입력/행동:** 미수락/수락 직후, 응답 지연 → 미수락 또는 정상 수락 직후 결과 화면
  - **합격:** 수락 0건은 완료 아님; 수락 직후 실행 전, 실제 시도/확인 구분; 미수락 결과 발명 금지
  - **현재:** 부분 확인 / 정상 수락 및 상태 줄 보고; 수락0 화면 정확 시험 미확인. [E02](https://github.com/ik-e/chaja-you/pull/94) [E03](https://github.com/ik-e/chaja-you/blob/87c526537f286eb91785bba7c7c05fe447e8c82b/product/lesson-registration/tests/modules/app/KM-T-EVIDENCE.md) [E11](https://github.com/ik-e/chaja-you/blob/87c526537f286eb91785bba7c7c05fe447e8c82b/product/lesson-registration/tests/modules/app/e2e_kmong_first_registration.py)
  - **추적:** US30·US31·US37 / CD-05·CD-06 / KM-T01·KM-T06 / UI-08. 최신 판정 NOT_RUN.

### MC-25 등록 실행·독립 접수 · P0/L3 · R03·R04
- [ ] **입력/행동:** 실제 내부 모듈+합성 크몽; 정상 일대일 → 승인 후 1회 등록; 정확 상품 ID/접수값/독립 조회 대조
  - **합격:** 접수 1건, 승인 원본=실행/관측값, ENDED+CONFIRMED; 접수만 확인, 승인·공개 아님; 반영본 정확 대상/필드·시점
  - **현재:** 구현 보고 / 기존 E2E 및 온라인/오프라인 T05 보고; 동일 최종 조합 재검증. [E01](https://github.com/ik-e/chaja-you/actions/runs/47264050383) [E03](https://github.com/ik-e/chaja-you/blob/87c526537f286eb91785bba7c7c05fe447e8c82b/product/lesson-registration/tests/modules/app/KM-T-EVIDENCE.md) [E07](https://github.com/ik-e/chaja-you/blob/87c526537f286eb91785bba7c7c05fe447e8c82b/product/lesson-registration/tests/modules/app/e2e_kmong_scenarios.py) [E11](https://github.com/ik-e/chaja-you/blob/87c526537f286eb91785bba7c7c05fe447e8c82b/product/lesson-registration/tests/modules/app/e2e_kmong_first_registration.py)
  - **추적:** US30·US31·US37·US38·US39 / CD-03·CD-05·CD-06 / KM-T01·KM-T05 / UI-13. 최신 판정 NOT_RUN.

### MC-26 거부와 미도달 · P0/L2 · R04·R03
- [ ] **입력/행동:** 명시 거절 또는 승인 전 포기/직접 제출 안내 → 합성 ! 거부; 직접 제출 선택; 사용자 포기/권한 미확인
  - **합격:** FAILED/VALIDATION_FAILED, NOT_REACHED·정확 사유 구분; 접수 0, 반영 성공 아님; 직접 안내는 접수 증거 아님
  - **현재:** 부분 확인 / T06 exact reason PASS; 종료 코드 서버 시험, R04 전용 문구 검토 필요. [E02](https://github.com/ik-e/chaja-you/pull/94) [E03](https://github.com/ik-e/chaja-you/blob/87c526537f286eb91785bba7c7c05fe447e8c82b/product/lesson-registration/tests/modules/app/KM-T-EVIDENCE.md) [E07](https://github.com/ik-e/chaja-you/blob/87c526537f286eb91785bba7c7c05fe447e8c82b/product/lesson-registration/tests/modules/app/e2e_kmong_scenarios.py) [E13](https://github.com/ik-e/chaja-you/blob/9885e58633fde623e7a3bd71bbfde38675b2c475/product/lesson-registration/web/js/result.js)
  - **추적:** US36·US38·US41·US44 / CD-05·CD-06 / KM-T06 / UI-12·UI-16. 최신 판정 NOT_RUN.

### MC-27 응답 유실과 불명 · P0/L2 · R04·R03
- [ ] **입력/행동:** 접수 후 응답 유실/독립 조회 성공 또는 실패 → 접수 후 응답 끊김, readback 실패, 확인 버튼 반복
  - **합격:** 정확 독립 관측이면 CONFIRMED, 부족하면 UNKNOWN; 동일 상품 추가 제출0; 내부 수락 응답 유실과 외부 불명 구분; 명확한 확인 경로
  - **현재:** 부분 확인 / T07/T07b PASS 보고; 화면 세부 분기 확인 필요. [E01](https://github.com/ik-e/chaja-you/actions/runs/47264050383) [E03](https://github.com/ik-e/chaja-you/blob/87c526537f286eb91785bba7c7c05fe447e8c82b/product/lesson-registration/tests/modules/app/KM-T-EVIDENCE.md) [E04](https://github.com/ik-e/chaja-you/blob/9885e58633fde623e7a3bd71bbfde38675b2c475/product/lesson-registration/web/dev/e2e-walkthrough.mjs) [E07](https://github.com/ik-e/chaja-you/blob/87c526537f286eb91785bba7c7c05fe447e8c82b/product/lesson-registration/tests/modules/app/e2e_kmong_scenarios.py) [E13](https://github.com/ik-e/chaja-you/blob/9885e58633fde623e7a3bd71bbfde38675b2c475/product/lesson-registration/web/js/result.js)
  - **추적:** US38·US41·US42 / CD-05·CD-06 / KM-T07 / UI-15·UI-16. 최신 판정 NOT_RUN.

### MC-28 독립 관측 전 실패·다른 값 · P0/L2 · R03·R04
- [ ] **입력/행동:** readback 불가 또는 다른 상품/값 → 제출 전 관측 장애; 접수 후 다른 제목/금액 반환
  - **합격:** 제출 전 중복 위험이면 보내지 않음, 관측 불일치 CONFIRMED 금지, UI 불명/미도달 정확; 기존 반영 보호
  - **현재:** 부분 확인 / T07c/d 시험 코드 및 이전 결과; 화면 정확 분기 미확인. [E01](https://github.com/ik-e/chaja-you/actions/runs/47264050383) [E03](https://github.com/ik-e/chaja-you/blob/87c526537f286eb91785bba7c7c05fe447e8c82b/product/lesson-registration/tests/modules/app/KM-T-EVIDENCE.md) [E07](https://github.com/ik-e/chaja-you/blob/87c526537f286eb91785bba7c7c05fe447e8c82b/product/lesson-registration/tests/modules/app/e2e_kmong_scenarios.py)
  - **추적:** US38·US41·US42 / CD-05·CD-06 / KM-T07 / UI-16. 최신 판정 NOT_RUN.

### MC-29 명령 멱등·중복 효과 · P0/L2 · R04·R03
- [ ] **입력/행동:** 수락 응답 유실 및 이전 key → 빠른 중복 클릭, 동일 key 동일 내용 재시도, 내용 변경 같은 key
  - **합격:** 같은 영수증/실행 1건, 내용 다르면 409, 중복 외부 효과 없음; 재조회는 GET만
  - **현재:** 부분 확인 / T08/AH-01·정상 재조회 보고; 최신 동일 조합 확인. [E01](https://github.com/ik-e/chaja-you/actions/runs/47264050383) [E02](https://github.com/ik-e/chaja-you/pull/94) [E03](https://github.com/ik-e/chaja-you/blob/87c526537f286eb91785bba7c7c05fe447e8c82b/product/lesson-registration/tests/modules/app/KM-T-EVIDENCE.md) [E04](https://github.com/ik-e/chaja-you/blob/9885e58633fde623e7a3bd71bbfde38675b2c475/product/lesson-registration/web/dev/e2e-walkthrough.mjs) [E07](https://github.com/ik-e/chaja-you/blob/87c526537f286eb91785bba7c7c05fe447e8c82b/product/lesson-registration/tests/modules/app/e2e_kmong_scenarios.py)
  - **추적:** US14·US30·US37·US41 / CD-05·CD-06 / KM-T08. 최신 판정 NOT_RUN.

### MC-30 서버 재시작·기존 업무 조회 · P0/L2 · R03·R04
- [ ] **입력/행동:** 수락 후/접수 후 각각 종료 → 서버 재시작 후 업무/기록 다시 조회
  - **합격:** 고정 승인·결과·근거 보존; 세션 상실이면 NOT_REACHED/정확 안내; 접수 1건 유지, 불명 재실행 금지
  - **현재:** 부분 확인 / T09 PASS 보고(메모리 세션 상실 허용); UI 정확 재개 미확인. [E03](https://github.com/ik-e/chaja-you/blob/87c526537f286eb91785bba7c7c05fe447e8c82b/product/lesson-registration/tests/modules/app/KM-T-EVIDENCE.md) [E07](https://github.com/ik-e/chaja-you/blob/87c526537f286eb91785bba7c7c05fe447e8c82b/product/lesson-registration/tests/modules/app/e2e_kmong_scenarios.py)
  - **추적:** US30·US37·US38·US40 / CD-05·CD-06 / KM-T09 / UI-11. 최신 판정 NOT_RUN.

### MC-31 접수·심사·공개 및 반영 구분 · P0/L2 · R04·R03
- [ ] **입력/행동:** 결과 4종 및 진행 중 합성 응답 → CONFIRMED, FAILED, UNKNOWN, NOT_REACHED, UNDETERMINED 각각 렌더; 실제 접수 후 재조회
  - **합격:** 목표 정확 상태/사유/시점, 확인된 효과만 표시; 접수≠심사 승인≠공개; 미확인 값/다른 목표 사유 섞지 않음
  - **현재:** 부분 확인 / R04 F1 및 정상 화면 PASS; 전체 상태 분기·부분 효과 범위 미확인. [E02](https://github.com/ik-e/chaja-you/pull/94) [E03](https://github.com/ik-e/chaja-you/blob/87c526537f286eb91785bba7c7c05fe447e8c82b/product/lesson-registration/tests/modules/app/KM-T-EVIDENCE.md) [E13](https://github.com/ik-e/chaja-you/blob/9885e58633fde623e7a3bd71bbfde38675b2c475/product/lesson-registration/web/js/result.js)
  - **추적:** US37·US38·US39·US40 / CD-05·CD-06 / KM-T01·KM-T06·KM-T07 / UI-13·UI-16·UI-24. 최신 판정 NOT_RUN.

### MC-32 이력 사유·읽기 실패 · P1/L2 · R04·R03
- [ ] **입력/행동:** 동일/다른 목표 이력, reason_code 없음/미등록, 조회 장애 → 이력 응답 및 재조회 실패
  - **합격:** 정확 목표 최상위 reason_code, 모르는 코드는 안전한 일반 안내+코드; 근거 부재와 실패/불명 구별, 진단 비밀 미노출
  - **현재:** 부분 확인 / R04 15종·F1 및 R03 신규 사유 서버 시험 보고; 나머지 9종 등 확인. [E02](https://github.com/ik-e/chaja-you/pull/94) [E03](https://github.com/ik-e/chaja-you/blob/87c526537f286eb91785bba7c7c05fe447e8c82b/product/lesson-registration/tests/modules/app/KM-T-EVIDENCE.md) [E13](https://github.com/ik-e/chaja-you/blob/9885e58633fde623e7a3bd71bbfde38675b2c475/product/lesson-registration/web/js/result.js)
  - **추적:** US38·US40·US41 / CD-02·CD-06 / KM-T06·KM-T07·KM-T10. 최신 판정 NOT_RUN.

### MC-33 권한·origin·인증 자료·로그 · P0/L2 · R03·R04
- [ ] **입력/행동:** 합성 owner A/B, 잘못된 origin, 합성 secret → 타인 업무/자료 조회, grant 사용, 브라우저 저장소·로그/응답 검사
  - **합격:** 계약 403/404, 정확 소유자/세대 제한; grant/비밀 저장·노출 없음, auth 정리; 운영 인증 검증으로 확대하지 않음
  - **현재:** 부분 확인 / T10/정상 Viewer PASS 보고; 추가 이미지 참조는 미구현. [E01](https://github.com/ik-e/chaja-you/actions/runs/47264050383) [E03](https://github.com/ik-e/chaja-you/blob/87c526537f286eb91785bba7c7c05fe447e8c82b/product/lesson-registration/tests/modules/app/KM-T-EVIDENCE.md) [E07](https://github.com/ik-e/chaja-you/blob/87c526537f286eb91785bba7c7c05fe447e8c82b/product/lesson-registration/tests/modules/app/e2e_kmong_scenarios.py) [E11](https://github.com/ik-e/chaja-you/blob/87c526537f286eb91785bba7c7c05fe447e8c82b/product/lesson-registration/tests/modules/app/e2e_kmong_first_registration.py)
  - **추적:** US22·US29·US38·US48 / CD-05·CD-06 / KM-T04·KM-T10 / UI-20. 최신 판정 NOT_RUN.

### MC-34 계약 및 영향 IF 직접 확인 · P0/L2 · R01·R02·R03·R04·R05
- [ ] **입력/행동:** 동일 revision·정확 코드 조합 → 관련 IF 제공/소비자 I/O·상태·오류 양방향 확인
  - **합격:** 동일 revision의 실제 검증·직접 ACK, 미합의만 HOLD; R03 위임 확인은 R05 본인 ACK 아님
  - **현재:** 부분 확인 / 이전 ACK/소비자 확인, R05 제공자 및 최신 조합 직접 확인 잔여. [E02](https://github.com/ik-e/chaja-you/pull/94) [E03](https://github.com/ik-e/chaja-you/blob/87c526537f286eb91785bba7c7c05fe447e8c82b/product/lesson-registration/tests/modules/app/KM-T-EVIDENCE.md) [E05](https://github.com/ik-e/chaja-you/pull/92) [E06](https://github.com/ik-e/chaja-you/pull/91) [E14](https://github.com/ik-e/chaja-you/blob/87c526537f286eb91785bba7c7c05fe447e8c82b/product/lesson-registration/tests/modules/app/API-MAP-R04.md)
  - **추적:** US17·US22·US28·US29·US30·US38 / CD-02·CD-04·CD-07 / KM-T10. 최신 판정 NOT_RUN.

### MC-35 동일 최종 후보 수용 · P0/L3 · R01·R02·R03·R04
- [ ] **입력/행동:** 최신 main 반영된 하나의 고정 조합 → 실제 내부 모듈+MOCK 정상·필수 오류 전체 실행 및 근거 수집
  - **합격:** 필수 시험 모두 PASS, 영향 IF 직접 ACK, 차단 결함 없음, R01 독립 검증; 실서비스 성과·시연본 PASS로 대체 금지
  - **현재:** 미완 / main 미병합/최종 후보 없음; 이전 독립 CI만. [E01](https://github.com/ik-e/chaja-you/actions/runs/47264050383) [E02](https://github.com/ik-e/chaja-you/pull/94) [E03](https://github.com/ik-e/chaja-you/blob/87c526537f286eb91785bba7c7c05fe447e8c82b/product/lesson-registration/tests/modules/app/KM-T-EVIDENCE.md)
  - **추적:** US06·US10·US12·US17·US22·US28·US29·US30·US31·US38 / CD-01·CD-02·CD-03·CD-04·CD-05·CD-06·CD-07·CD-08 / KM-T01·KM-T02·KM-T03·KM-T04·KM-T05·KM-T06·KM-T07·KM-T08·KM-T09·KM-T10. 최신 판정 NOT_RUN.

## 팀 공통·범위 확인 (R04 이외 담당자 또는 현재 범위 검토)

| ID | 책임 | 기능 | 범위 | 기대/판정 조건 | 현재 근거 |
|---|---|---|---|---|---|
| MC-10 | R04·R03 | 닫힌 초안·legacy NULL | APPLICABILITY | 닫힌 초안 has_open_draft=false/edit_id=null; 없는 서버 초안 복원 안내 금지; NULL 열린 초안 구별; 첫 유효 token 확립·세대 1회, 이후 no-change | 설계 28장면, 정확 화면 시험 미확인 |
| MC-36 | R03·R04·R02 | 레슨 관리 종료 및 보호 | APPLICABILITY | 신규 사용 차단, 기존 수락·결과/정확 근거 유지, 외부 삭제/물리 파기 아님; 실제 범위 포함 여부 별도 확인 | 12/2 설계 시험만, G-KM-01 별도 삭제 기능 확대 아님 |
| MC-37 | R03·R04·R02 | 동일 레슨 외부 상품 A/B·부분 효과 | LATER | 정확 대상·부분 효과/기존값 보호; 전체 성공 오표시 금지 | 기존 UI-22/24 등 설계; 범위 확대/실행 승인 아님 |
| MC-38 | R05·R02·R03 | 크몽 실제 규격과 MOCK 분리 | CORE | 관찰·실제 저장/제출 수락·MOCK·허용 분리; 근거·버전·남은 제약과 책임 인계; 실제 쓰기/자동화 별도 HOLD | R05 최신 115근거/28 부분확인, 자동화 HOLD; 실제 콜론 수락 미확인 |
| MC-39 | R05·R02 | 후속 플랫폼 및 실제 권한 | LATER | 부분/미확인·권한 HOLD 명시, 구현 위임 유지; 현재 최초 등록 선행 gate 아님 | PR91 28부분확인/115 근거 |
| MC-40 | R01·R03·R04 | 자체 계정·설정·생산 인증 | LATER | 현재 합성 owner를 운영 인증으로 주장 금지; 설계 보존, 활성 범위 아닌 작업은 NOT_RUN | 로컬 MOCK owner와 origin 검사만 |
| MC-41 | R02·R03·R04·R05 | 외부 기존 대상·연결·가져오기·후속 업무 | LATER | 미확인 기능 HOLD; 현 최초 등록의 내부 독립 readback과 별도 신규 READ 구분; 외부 실제 실행 승인 아님 | 기존 설계·조사만, 실제 활성화 없음 |
| MC-42 | R02·R03·R04 | 자유형식 추출·자료 관리 범위 | APPLICABILITY | 현재 정형·합성 자료 시험과 실제 업로드/자유형식 모델 추출 구분, 승인된 범위만; 기존 F1 의도 미충족 부분 보고 | 합성 대표 이미지 사용; 자기 성찰 A/B 및 실제 자료 별도 |

## 중간점검 우선 결함·누락

- MC-18~21: 요금제 전체 상세·기간, 지역, 이미지, 확인 불가 값의 승인 차단. 기존 T05는 승인 원본/receipt 및 일부 preview 기준 비교; 전체 사용자 표시 검증을 대신하지 않는다. [R03 근거](https://github.com/ik-e/chaja-you/blob/87c526537f286eb91785bba7c7c05fe447e8c82b/product/lesson-registration/tests/modules/app/KM-T-EVIDENCE.md) · [현재 review.js](https://github.com/ik-e/chaja-you/blob/9885e58633fde623e7a3bd71bbfde38675b2c475/product/lesson-registration/web/js/review.js).
- MC-05/13: 권리 미확인 서버 차단 구현 보고, UI 필드 오류와 복구 브라우저 연결 확인.
- MC-23: 가격 재검토는 기존 시험 보고 있음. 기간·지역·이미지 변경의 새 basis/동의 해제는 추가 확인.
- MC-08~10: 저장 충돌·응답 유실·실제 복원 등 기존 28장면과 현재 UI 근거 대조; 시연 조건만으로 통과 처리 금지.
- MC-34~35: 영향 IF 직접 ACK와 정확 최종 후보 CD-08은 별도. 실제 등록 실험과 제품 MOCK L3 구분.

## 범위 및 원장 대조 결과

| 구분 | 수량 | 의미 |
|---|---:|---|
| 현행 점검 행 | 42 | 기존 기준의 기능/시나리오 묶음 |
| R04 현재 최초등록 체크 | 34 | 현재 범위에서 R04가 참여할 행 |
| CORE | 35 | 현재 흐름의 적용 절 |
| 적용 범위 확인 | 3 | 누락인지 후속인지 확인, 자동 gate 추가 아님 |
| 후속/HOLD | 4 | 현재 구현 강제 없음 |
| 스토리 | 48 | 전체 분류 및 관련 행 연결 |
| 기존 UI 장면 | 28 | 기존 ID와 연결·범위 보존 |
| action 후보 연결 | 349 | story 기반 후보 자동 연결; 각 원자 action 의미 전수 검증은 후속 |

범위 확인: CORE는 현재 G-KM-01에 필요한 절만 의미한다. 설계 전체 48스토리의 구현 완료 또는 새 의무를 뜻하지 않는다. UI-14(타 플랫폼 부분효과), UI-17~19·25~28(관리 종료), UI-22(복수 외부 상품) 등은 적용 범위를 분리했다. 기존 28장면을 삭제/대체하지 않는다.

### 기존 체크 ID 연결

| 기존 ID | 이번 체크 | 범위 |
|---|---|---|
| UI-01 | MC-07 | CURRENT_SLICE |
| UI-02 | MC-08 | CURRENT_SLICE |
| UI-03 | MC-08 | CURRENT_SLICE |
| UI-04 | MC-09 | CURRENT_SLICE |
| UI-05 | MC-09 | CURRENT_SLICE |
| UI-06 | MC-06 | CURRENT_SLICE |
| UI-07 | MC-03 | CURRENT_SLICE |
| UI-08 | MC-24, MC-37 | CURRENT_SLICE |
| UI-09 | MC-14 | CURRENT_SLICE |
| UI-10 | MC-16 | CURRENT_SLICE |
| UI-11 | MC-15, MC-30 | CURRENT_SLICE |
| UI-12 | MC-26 | CURRENT_SLICE |
| UI-13 | MC-25, MC-31 | CURRENT_SLICE |
| UI-14 | MC-37 | LATER_OR_HOLD |
| UI-15 | MC-27 | CURRENT_SLICE |
| UI-16 | MC-26, MC-27, MC-28, MC-31 | CURRENT_SLICE |
| UI-17 | MC-36 | APPLICABILITY_REVIEW |
| UI-18 | MC-36 | APPLICABILITY_REVIEW |
| UI-19 | MC-36 | APPLICABILITY_REVIEW |
| UI-20 | MC-15, MC-16, MC-33 | CURRENT_SLICE |
| UI-21 | MC-10 | APPLICABILITY_REVIEW |
| UI-22 | MC-37 | LATER_OR_HOLD |
| UI-23 | MC-10 | APPLICABILITY_REVIEW |
| UI-24 | MC-31, MC-37 | CURRENT_SLICE |
| UI-25 | MC-36 | APPLICABILITY_REVIEW |
| UI-26 | MC-36 | APPLICABILITY_REVIEW |
| UI-27 | MC-36 | APPLICABILITY_REVIEW |
| UI-28 | MC-36 | APPLICABILITY_REVIEW |

## 근거 목록

- [E01 R01 기존 독립 CI, 후보 3a305ad7 (PG 361/361, kmong 63/63, remote 37/37, 정상 17단계, 추가 12 PASS·1 GAP)](https://github.com/ik-e/chaja-you/actions/runs/47264050383) — 최신 후보 결과 아님; T02b 이전
- [E02 R04 PR #94 및 v0.4 보고 (b8374d40+b55bb49e; 71 node, 브라우저 35/38, F3/F1)](https://github.com/ik-e/chaja-you/pull/94) — 35/38의 시연 분기와 실제 내부 연결 구분; 최신 후보 아님
- [E03 R03 최신 통합 브랜치 시험 기록](https://github.com/ik-e/chaja-you/blob/87c526537f286eb91785bba7c7c05fe447e8c82b/product/lesson-registration/tests/modules/app/KM-T-EVIDENCE.md) — R03 보고/교차 검증; 최신 조합 전수·독립 재실행 아님
- [E04 R04 브라우저 점검 코드](https://github.com/ik-e/chaja-you/blob/9885e58633fde623e7a3bd71bbfde38675b2c475/product/lesson-registration/web/dev/e2e-walkthrough.mjs) — 시연 모드 fixture 조건 포함; 코드 존재만으로 실제 시험 PASS 아님
- [E05 R02 표시·권리·콜론 협의](https://github.com/ik-e/chaja-you/pull/92) — 매핑 합의와 미채택 표시 제안 구분
- [E06 R05 플랫폼 연구](https://github.com/ik-e/chaja-you/pull/91) — 실제 자동화 HOLD, 7 플랫폼 전수 미완
- [E07 R03 시나리오 코드](https://github.com/ik-e/chaja-you/blob/87c526537f286eb91785bba7c7c05fe447e8c82b/product/lesson-registration/tests/modules/app/e2e_kmong_scenarios.py) — T05 서버/접수 비교는 전체 표시 확인을 대신하지 않음
- [E08 R04 F3/F1 연결 시험 코드](https://github.com/ik-e/chaja-you/blob/9885e58633fde623e7a3bd71bbfde38675b2c475/product/lesson-registration/web/dev/e2e_review_values_r03.py) — 금액과 서버 기준 비교 중심
- [E09 R04 12/2 기존 28장면](https://github.com/ik-e/chaja-you/blob/9885e58633fde623e7a3bd71bbfde38675b2c475/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/R04-INTERACTION-CHECKLIST.md) — 전체 상세 설계 범위; 당시 실제 브라우저 미실행
- [E10 R04 화면 실제 코드](https://github.com/ik-e/chaja-you/blob/9885e58633fde623e7a3bd71bbfde38675b2c475/product/lesson-registration/web/js/review.js) — previewOf·gapCount·승인 can; 대표 이미지 placeholder, 확인 누락에도 승인 가능
- [E11 R03 정상 E2E 코드](https://github.com/ik-e/chaja-you/blob/87c526537f286eb91785bba7c7c05fe447e8c82b/product/lesson-registration/tests/modules/app/e2e_kmong_first_registration.py) — 합성 플랫폼/실제 내부 모듈
- [E12 R04 저장 화면 코드](https://github.com/ik-e/chaja-you/blob/9885e58633fde623e7a3bd71bbfde38675b2c475/product/lesson-registration/web/js/write.js) — 합성 대표 이미지 선택; 실제 업로드 밖
- [E13 R04 결과 화면 코드](https://github.com/ik-e/chaja-you/blob/9885e58633fde623e7a3bd71bbfde38675b2c475/product/lesson-registration/web/js/result.js) — 상태 및 reason_code, 결과 재조회
- [E14 R03 API 연결표](https://github.com/ik-e/chaja-you/blob/87c526537f286eb91785bba7c7c05fe447e8c82b/product/lesson-registration/tests/modules/app/API-MAP-R04.md) — 관측 기반 제안; 최신 IF 직접 ACK 별도

## 한계

- 최신 후보의 실제 시험을 이번 문서 작성에서 수행하지 않았다. 모든 최신 verdict는 NOT_RUN. R01 최종 CD-08 판정 별도.
- 349개 action 중 story 기반 후보 연결 323개, story 없는 HOLD 24개·조건부 로컬 복구 1개·제외 1개를 별도 분류했다. 개별 action의 세부 절 전수 판정 및 나머지 팀의 모듈별 시험 코드·결과 전수 대조는 남아 있다. 원장에 후보 참조와 미검증 상태를 보존했다. 팀원 작업을 차단하지 않는다.
- 실제 크몽 등록 실험은 별도 승인 조건/기록. 공통 API·DB·상품 정책과 팀원 소유 코드 변경 없음.

## 다른 담당자의 세부 검증

[팀원별 세부 점검표](TEAM-CHECKLIST.md)에서 R02·R03·R05·R01 확인 항목과 최신 근거를 선택 조회한다. 기존 MC ID 및 범위/완료 기준은 그대로 유지한다.
