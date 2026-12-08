# 찾아you · 중간 발표 자료 — 최신 사실·평가 기준 반영안

> DLV-13 · 2026-12-08 기준 / 12-09 제출 준비 · **팀장 검토용 개정 후보. 승인·공식 제출·배포 아님.**
> 설계 방향 1db8af53 / 구현 후보 153db7c1 / 기존 제출 기준 RB-03. 서로 다른 기준의 검증 결과를 합산하지 않는다.

12/10 중간 발표. 기존 12/8 일정을 대체한다. 20분 발표 기준 준비(변경된 발표 시간/순서 별도 확인). 현재 작업 중인 실제 PT 파일을 대체하지 않는 장표 내용 및 근거 검토용. 기존 멘토 피드백 반영 흐름 우선.

| 순서 | 핵심 장표 메시지 | 보여줄 요소 | 시간 제안(분) |
| --- | --- | --- | --- |
| 0 | 찾아you | 서비스명·팀 소개 | 0.5 |
| 1 | 강사는 같은 레슨을 왜 다시 등록할까? | 한 레슨에서 여러 플랫폼 반복 입력 | 1.5 |
| 2 | 반복 업무의 세 부담 | 준비·실행·확인, 실제 탐색 근거의 한계 | 1.5 |
| 3 | 문안 생성만으로 해결되지 않는다 | 직접 업무 vs 범용 AI vs 전용 지원 | 1.5 |
| 4 | 한 번 준비하고 필요한 업무를 실행한다 | 사용자 흐름과 F1~F3 | 1.5 |
| 5 | 서비스의 입력과 출력 | 레슨·대상·승인 → 입력안·관측 결과 | 1 |
| 6 | 시스템 구조 | UI/API/DB/AI/격리 실행환경; 실제·후보 구분 | 2 |
| 7 | 상태를 줄이고 정확한 기록을 남긴다 | 독립 요청·3본·REQUEST/START/END, 4/28 후보 | 1.5 |
| 8 | 일정과 개발 현황 | 간트 먼저, 실제 도달 수준 후; 휴강·12/10 변경 | 1.5 |
| 9 | 발생한 문제와 개선 | 설계 복잡성, 승인값/규칙 검증, 협의·독립 검증 | 2 |
| 10 | 대표 시연 | 고정된 크몽 MOCK 정상 경로, 접수 별도 확인 | 3.5 |
| 11 | 다음 목표 | 서버 인증 보존 우선·재검증·확장 | 1.5 |

합계 19.5분 + 전환 버퍼 0.5분 제안. 발표 당일 환경에서 재현하지 못한 경우 기존 증빙/녹화로 대체하고 실제 등록이 아니라고 밝힌다. 현재 실증: 실제 내부 모듈 및 합성 크몽 사이트에서 정상 접수 1건과 독립 확인. 독립 검증 전체 FAIL: 승인값 설명·요금제 세부(F01), 지역·이미지(F02), 합성 제목 제약(F03). 후속 후보에서 F01 부분 보완, F03 수정 후보, F02 미해결. 후보 재실행 NOT_RUN. 실제 외부 플랫폼 제출·운영 배포·시간절감 실측은 미확인.

평가 대응: 문제·현실적 범위·요구 분석 → 1~5, 구현/코드 협업/시연 → 8~10, 기술 구성/난이도/확장 → 6~9·11, 발표·질의응답 → 전체 시간 및 검증 근거. [기존 공식 안내 보존본](https://github.com/ik-e/chaja-you/blob/0e3439b453241360a8516194bb6888f1f00f8054/docs/guidelines/midterm-presentation-2026-12-02.md)의 평가 기준을 유지하되 날짜는 최신 사용자 전달을 우선한다. 발표자료 실제 디자인·PT 파일 및 리허설 미확인, 별도 검토 필요.

## 기준 및 증거
- [통합 설계와 적용 경계](https://github.com/ik-e/chaja-you/blob/1db8af5362d93ffe1ae5bd1828c4f4c40b90dc5e/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/README.md) · [정책 v04](https://github.com/ik-e/chaja-you/blob/1db8af5362d93ffe1ae5bd1828c4f4c40b90dc5e/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/effective-policy-v04.json) · [구현 순서](https://github.com/ik-e/chaja-you/blob/1db8af5362d93ffe1ae5bd1828c4f4c40b90dc5e/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/implementation-order-v01.json)
- [독립 구현 검증](https://github.com/ik-e/chaja-you/blob/57fc468aeeca2384f1357a79a3887d4f6fff22c8/docs/artifacts/evaluations/independent/IV-IMPLEMENTATION-20261207-CODEX-20261208-09DC8D6.json) (대상 09dc8d65), [보완 후보/미실행 기록](https://github.com/ik-e/chaja-you/blob/153db7c1e26e49228531491ad189c858dfbb1eb8/product/lesson-registration/evidence/R01-INTEGRATION-FIX-20261208-01.json) (153db7c1)
