# 사람 작업 공간

이 디렉터리는 사람이 프로젝트의 방향을 정하고 AI 결과에 의도·판단·피드백을 남기는 권위 입력 공간입니다.

## 사람이 읽는 화면 — 목적에 맞는 문서 하나부터

| 확인하거나 판단할 목적 | 먼저 읽을 대표 문서 |
|---|---|
| 프로젝트의 목표·범위 | [프로젝트 기준](../../PROJECT.md) |
| 현재 진행 상황·우선순위·실행 경계·공통 결정 요청 | [현재 상태](../../CURRENT.md) |
| 팀의 작업 결과·실패·검증·작업별 판단 요청 | [프로젝트 검토 화면](../review/README.md) |
| 이번 멘토·팀 설계 검토 | [목적별 멘토링 자료](https://github.com/ik-e/chaja-you/blob/e59198d980195e12c8a0f92e7cb8666a72ee28bc/docs/artifacts/planning/lesson-registration-20261130/R01/submission-and-mentoring/README.md) — 기획·플랫폼 분석·사용자 스토리·DB 검토 중 필요한 항목 선택 |
| 공식 과제 준비·제출 확인 | [제출물 상태](../submissions/README.md) |
| 중간 발표 준비 | [중간 발표 준비안](https://github.com/ik-e/chaja-you/blob/fb4068205369052c9bbf1c1c8860543475ccb761/docs/artifacts/planning/lesson-registration-20261130/R01/submission-and-mentoring/MIDTERM-PREPARATION-20261202.md) |
| 제품 가치·평가 기준 | [서비스 평가 기준](../../EVAL.md) |

모든 문서를 순차적으로 읽는 목록이 아니다. 해당 목적에 맞는 대표 문서부터 읽고, 정밀 검토가 필요할 때만 본문에 연결된 원본·상세 사전·전체 흐름·검증 기록을 확인한다. [현행 설계와 개발 참조](../../CURRENT.md#현행-작업-참조)는 구현 담당자용 기준이며 사람 검토본과 역할이 다르다. 과거 기준 및 기존 제출 이력은 당시 의미를 유지한다.

## 사람이 쓰는 입력

- [INTENT](INTENT.md): 장기간 유지할 목표·운영 원칙·제약을 사람이 직접 관리합니다.
- [phase-intents](phase-intents/README.md): **지금 적용되는 팀 실행 전략, 보류 범위, 결정 시점**을 CURRENT와 연결합니다.
- [task-intents](task-intents/README.md): 배정된 TASK를 수행할 때 R01이 중요하게 보는 목적·경계·결정 반환 지점을 기록합니다.
- [responses](responses/README.md): 특정 OPEN/TASK/ADR에 승인·수정·보류·거절·추가 지시를 남깁니다.

생성된 `review/`, `submissions/`, `PROJECT.md`, `CURRENT.md`, `EVAL.md`는 직접 수정하지 않습니다. 사람이 방향을 바꾸려면 `INTENT.md`, `phase-intents/`, `task-intents/` 또는 `responses/`에 남기고, AI가 그 입력을 ADR·state·spec·task 원본에 반영한 뒤 프로젝션을 재생성합니다.

```text
AI canonical artifacts
        ↓
generated review / submission
        ↓
human intent / response
        ↓
ADR / state / spec / task update
        ↓
next AI work
```

AI는 사람이 명시적으로 요청하지 않는 한 이 디렉터리의 사람 입력 파일을 대신 수정하지 않습니다.
