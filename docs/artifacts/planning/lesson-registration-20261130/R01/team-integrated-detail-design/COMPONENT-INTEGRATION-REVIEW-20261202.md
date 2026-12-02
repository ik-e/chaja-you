# CI-01 컴포넌트 책임·의존 관계 통합 검증 — R01
2026-12-02 / 검토 기준 d1665a1 / 보완 180b830750f4cc768438aa3d36de116ec20ddb97.

## 결함 및 보완
API providers의 ID 참조는 유효했으나 일부 업무의 기존 책임 연결이 누락되었다. contract-v03.json의 routes.providers 및 provider_scope를 보완, component_integration(CI-01)에 기존 11개 AC의 책임/금지, 5개 I의 요청자/제공자 및 논리 연결을 명시. 제공자는 해당되는 논리 참여자이지 모든 호출의 강제 순서나 권한이 아니다.
| API | 누락된 기존 책임 | 보완 |
|---|---|---|
| W01/W02 | AC06 근거 평가 | 적용되는 출처·권리·비교·이전 효과 근거 검증 |
| W03 | AC06 근거 평가 | 인증·계정·권한·폐기 관측 검증, STATUS 저장값만 조회 |
| W04 | AC05 준비값 검증 | 정보가 필요한 경우 현재 검토값/정확 digest 재검증; 수락 자체가 dispatch 아님 |
| A11/A12 | AC05 정보 검증 | 공통 typed 값·scope 검증, 별도 모델 호출/준비 저장 강제 없음 |
| A20/A23 | AC04 규칙 | 정확 외부 식별 namespace·부모/관리 범위 규칙, 실제 권한은 별도 근거 |
| A21/A29 | AC08 런타임 | 해당 접근/permit fence만 필요한 경우, 삭제/외부 logout/파기 증명 아님 |
AC03 결정, AC07 유일 durable writer, AC06 판단 후보, AC08/09 범위 내 실제 실행/관측, AC01 화면/임시 입력. AC11은 기존 권한을 통해 안전 처리만 요청. 동기/비동기 및 패키지 구성의 상세 구현은 별도; 추가 네트워크 서비스, 정책, 테이블, API, 포트 없음. 실제 egress에서 fence 확인 필수.

## 재조회 검사
보완 커밋 이후 브랜치 contract/trace를 읽어 15개 정적 검사 통과: provider refs, 중복 참여자, API-UI 양방향, 18 read routes의 runtime 부재, 쓰기 STORE, 11 authority, 5 port coverage, port roles, boundary refs, trace ports/components, 10 보완 provider, W03 STATUS stored-only, W04 dispatch 금지, 11 AC/5 I/40 API/7 TX 유지. UI 초기 구조 검사: 48 story의 screen/route refs, 349 action의 API-to-screen 연결에서 누락 0. 실제 UI 흐름/상태 및 브라우저 검증 완료 아님.
## 남은 검증
IF-01~08 직접 ACK 모두 확인 필요(integration-v01 원장 DIRECT_ACK_PENDING). AT06 action별 실제 read/write/lock 세트·장애·동시성, AT08 receipt mapping, DR/RC 실제 이관/경합/영속 업무 연결, R04 UI-17/18/23 등 모의 화면/HTTP, H04/H06 유지. 다음 R01 단계는 story/action/flow/상태 전이/화면의 의미 연결과 외부 실행·관측 계약 정합성. 실제 PG/HTTP/browser/provider 또는 패키지 의존성 시험 미실행. main 및 제품 코드 미변경.
