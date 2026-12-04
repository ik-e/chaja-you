# HRESP-20261204-01 · R05 부재 중 R03 임시 크몽 통합 책임

- target: TASK-058, TASK-060~063, G-KM-01, IF-04/05/06/08
- action: modify
- authority: R01
- date: 2026-12-04
- drafted_by: AI (R01 지시 정리)

## 사람 지시 원문

> 사실 나는 우선 기능적으로 동작하는데 집중하고 싶고 UI/UX는 크게 평가하고 싶지 않아
> 7개 플랫폼을 지원하는데 결국 디자인이나 UI/UX는 자연스럽게 변화할 수 밖에 없고
> 우선 중요한 건 동작이 잘 되는 지 확인이 먼저니까

> 그러면 목표는 실제로 크몽에 대해서 동작하는 걸 목표로 하는데 가능하면 크몽에 직접 올리는 것까지 확인 가능하면 좋겠어

> 그러면 r05의 작업을 임시로 r03이 맡아서 통합작업하도록 해야 할 것 같아 이렇게 진행될 수 있도록 정리해줘

> 그럼 진행될 수 있도록 마무리 작업 진행해 디스코드로 전달은 했어

## 적용

- 12/4 한시 위임: R03(TASK-061)이 R05 부재 중 크몽 최초 등록 MOCK 통합에 필요한 Runtime/Viewer/Adapter/독립 관측의 임시 제공자·구현·수정·시험 책임을 맡는다. R02/R04 등 영향 담당자는 직접 ACK·검증, R03 겸임 구간은 역할별 계약·양방향 시험 및 R01 독립 검증. R05 본인 ACK로 기록하지 않는다. 원래 TASK-063·패키지 소유권·원본 브랜치·직접 보고 유지; 복귀 시 인계/권한 종료. 이 구간만 기존 부재 HOLD 예외, 미합의 연결만 HOLD.
- 기존 [공동 작업 지시](HRESP-20261203-03_kmong-first-registration-work-order.md), RB-03 및 CD-01~08/KM-T01~10 유지. 기존 R05 부재 HOLD를 명시된 크몽 구간에서만 대체. 공유 의미/불변조건/권한/범위 변경 및 미해결 충돌만 R01에 반환. R05 원래 TASK-063 및 TASK-053/054는 보존/재사용 참조, 전체 재활성화 또는 신규 TASK 아님.
- 원본 기준: [remote aab02d42](https://github.com/ik-e/chaja-you/commit/aab02d42ba6a7d1baa70dac95043b022e8c140d6), [kmong d6c4bb0c](https://github.com/ik-e/chaja-you/commit/d6c4bb0c23b790e2de153dcea8869cbd2898ec42). R01은 기존 통합 브랜치에 정확한 원본 경로만 조립하여 인계; R03은 자신의 작업을 보존하고 새 작업 후보/본인 브랜치에서 통합. 원본 R05 브랜치와 main 제품 코드에 직접 쓰지 않는다. 임시 수정 허용 경로(제품 루트 상대): `src/lesson_registration/remote/`, `tests/modules/remote/`, `src/lesson_registration/platforms/kmong/`, `fixtures/platforms/kmong/`, `tests/modules/kmong/` 및 R03의 기존 app/test 경로. R02/R04/공통 경로는 관련 owner 협의·관리자가 반영. 기존 WORKSPACE 소유권 및 단일 패키지 검사 유지; 복수 패키지 후보는 exact base 대비 변경 허용 경로 집합을 검사한다. 동일 파일 동시 수정 금지.
- R03: 기존 독립 시험과 R04 viewer-harness의 3건 selector 오류 재검증 → 기존 pg_serve 및 `LR_R05_PORTS=lesson_registration.platforms.kmong.host_ports:build` 조립점 확인·활용 → R02/R04와 준비·승인·실행값·Viewer·인증 정리·독립 readback 검증 → 정상 KM-T01 및 KM-T02~10. R01은 동일 조합 독립 검증·CD-08 판정. R02/R04 기존 책임·경로 그대로, UI/UX 개편은 기능 동작에 필요한 부분만.
- 실제 크몽 접수 확인(L4)은 조건부 도전 목표. 실제 계정 로그인/입력/제출/외부 효과는 별도 R01 실행 승인 전 HOLD. 운영사 허용·자동화 범위, 적격 전문가 계정/실제 판매 가능한 레슨·계정 소유자 동의, 정확 승인값·운영 인증/세션 격리/비밀 미보존·외부 효과 보호를 먼저 확인. 허용되지 않거나 불명인 자동 제출은 수행하지 않고 허용되는 지원/사용자 직접 제출을 구분. 접수와 심사 승인/공개 별도. 준비는 MOCK과 병행 가능. 다른 플랫폼/P2/운영 배포 범위 확대 없음.
- R03은 TASK-061 본인 progress 및 기존 시험 근거에 인수 SHA/변경 diff/시험 명령·결과/직접 IF/미충족을 기록. R05 복귀 시 변경/근거 인계 및 R01 임시 위임 종료·원래 책임 복원. 별도 중복 관리 문서 요구 없음.

R01이 Discord로 전달했다고 보고했다. 담당자 수신·인수·착수·직접 ACK 및 실제 외부 실행은 확인되지 않았다. [실행 계획](../../../product/lesson-registration/evidence/PLAN.md#124-r05-부재-임시-통합-책임).
