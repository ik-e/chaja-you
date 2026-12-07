# chaja-you

음악 레슨 강사가 여러 플랫폼에서 같은 레슨 정보를 준비·등록·관리하는 반복 업무를 지원하는 서비스입니다.

| 목적 | 시작할 곳 |
| --- | --- |
| 프로젝트를 이해하거나 검토·피드백하기 | [사람 작업 공간](docs/human/README.md) — 목적별 대표 문서 |
| 현재 개발 기준·실행 범위 확인하기 | [CURRENT](CURRENT.md#현행-작업-참조) — 기획·설계·평가·개발·제출의 고정 참조 및 적용 상태 |
| 독립 검증 시작하기 | [독립 검증 운영 경로](docs/development/INDEPENDENT-VERIFICATION.md) — 대상·기준 중심, 별도 검증 환경 |
| AI·팀원 작업 시작하기 | [AGENTS](AGENTS.md) · [TASK](TASK.md) · [작업 정보 선택 원장](docs/design/lesson-registration/WORK-CONTEXT.json) — 활성 작업에 필요한 정보만 |

[전체 문서 안내](docs/README.md)는 운영·구현·상세 근거를 찾기 위한 목차입니다. 모든 문서를 순서대로 읽을 필요는 없습니다. 현행 설계 참조와 main의 마지막 운영 반영 상태, 실제 외부 실행 및 최종 승인은 구별합니다.

## 프로젝션 생성

AI 산출물 원본을 수정하고 아래 명령으로 생성 문서를 갱신합니다. 실제 제출과 제품 검증은 별도입니다.

```sh
uv run --no-project python tools/project_docs.py
uv run --no-project python tools/project_docs.py --check
```

이 저장소는 공개 팀 공동 작업 공간입니다. 비밀값·개인 연락처·비공개 URL은 기록하지 않으며, 외부 원본은 이용 권한과 공개 범위를 확인합니다. [공개 저장소 운영 안내](docs/public/공개_저장소_운영_안내.md).
