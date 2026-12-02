# chaja-you

음악 레슨 강사가 여러 플랫폼에서 같은 레슨 정보를 준비·등록·관리하는 반복 업무를 지원하는 서비스입니다.

**현재 작업은 [CURRENT](CURRENT.md#현행-작업-참조)에서 시작합니다.** 기획·공통 설계·상세 검토 기준선·평가·개발환경·제출 준비의 정확한 원본과 적용 상태를 확인할 수 있습니다. 현행 참조와 main의 마지막 운영 반영 상태를 구별하며 최종 승인·실제 외부 실행은 별도입니다.

- [프로젝트 목적](PROJECT.md) · [평가 기준](EVAL.md) · [작업 계약](TASK.md) · [AI 작업 지침](AGENTS.md)
- [사람 작업 공간](docs/human/README.md) · [전체 문서 안내](docs/README.md) · [AI 정본](docs/artifacts/README.md) · [ADR](docs/adr/README.md)
- [제품 작업 공간](product/lesson-registration/README.md) (기존 구현 재현 및 후속 전환 참조) · [팀 헌장](docs/charter/팀_헌장.md)
- [제출 준비·실제 제출 상태](docs/submissions/README.md) · [Step 1](docs/step1/README.md) · [Step 2](docs/step2/README.md) · [Step 3](docs/step3/README.md) · [Step 4](docs/step4/README.md)
- [과거 제품과 실험](docs/archive/README.md) · [이전 PROJECT](https://github.com/ik-e/chaja-you/blob/61c99e845dde2aaa299dbdbe5577b478bc75c3e0/PROJECT.md) · [Discord 도구](docs/discord/Discord_읽기_검색_도구.md)

## 프로젝션 생성

AI 산출물 원본을 수정하고 아래 명령으로 생성 문서를 갱신합니다. 실제 제출과 제품 검증은 별도입니다.

```sh
uv run --no-project python tools/project_docs.py
uv run --no-project python tools/project_docs.py --check
```

이 저장소는 공개 팀 공동 작업 공간입니다. 비밀값·개인 연락처·비공개 URL은 기록하지 않으며, 외부 원본은 이용 권한과 공개 범위를 확인합니다. [공개 저장소 운영 안내](docs/public/공개_저장소_운영_안내.md).
