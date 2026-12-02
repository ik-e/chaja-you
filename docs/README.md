# 프로젝트 문서

**사람이 읽을 문서는 [사람 작업 공간](human/README.md)에서 목적에 맞게 하나를 선택한다.** 현재 적용 범위·우선순위·작업 및 고정 기준은 [CURRENT](../CURRENT.md#현행-작업-참조)에서 확인한다. 아래는 추가 자료가 필요한 경우에만 사용하는 경로다.

**작업자는** [현행 작업 정보 선택 원장](design/lesson-registration/WORK-CONTEXT.json)의 공통·해당 TASK 필수 참조만 기본으로 사용한다. `python tools/work_context.py --task TASK-XXX`로 정확한 원본과 선택 근거를 구분한다. 아래 목차와 과거 원문은 선택 탐색용이다.

## 운영과 참고 자료

| 필요한 작업 | 관련 경로 |
| --- | --- |
| 의도·실행 경계·결정 | [현재 단계 의도](human/phase-intents/README.md) · [ADR](adr/README.md) |
| 담당자·AI 작업 | [TASK](../TASK.md) · [AI 산출물](artifacts/README.md) · [팀원별 일일 상태](members/README.md) |
| 상세 설계·개발 | [설계](design/README.md) · [개발 협업](development/README.md) · [제품 작업 공간](../product/lesson-registration/README.md) (기존 구현 및 전환 참조) |
| 공식 제출 관리 | [제출물 인덱스](submissions/README.md) · [교육 과정 가이드](guidelines/README.md) |
| 회의·조사·운영 근거 | [회의 기록](meetings/README.md) · [조사 자료](research/README.md) · [팀 헌장](charter/팀_헌장.md) |
| 권한·자료 접근 | [공개 저장소 운영](public/공개_저장소_운영_안내.md) · [Discord 도구](discord/README.md) |

<details>
<summary>이전 설계·제출 후보·보관 자료 (선택 열람)</summary>

- [산출물 정보 모델 제안](deliverables/README.md) · [11/26 제출 연결 기록](design/lesson-registration/CURRENT-DOCUMENTS.md).
- 기존 제출 후보: [Step 1](step1/README.md) · [Step 2](step2/README.md) · [Step 3](step3/README.md) · [Step 4](step4/README.md). 현재 제출 상태는 제출물 인덱스를 우선한다.
- [과거 제품과 실험](archive/README.md) · [이전 PROJECT](https://github.com/ik-e/chaja-you/blob/61c99e845dde2aaa299dbdbe5577b478bc75c3e0/PROJECT.md).

</details>

AI는 TASK에 필요한 기준과 원본만 읽고 구조화 산출물을 갱신한다. 원본·프로젝션 관계와 갱신은 [문서 관리 규칙](문서_관리_규칙.md)을 따른다. R01과 해당 작업 담당자가 연결 경로를 관리한다.
