# AI 작업 계약

AI는 [장기 의도](docs/human/INTENT.md)와 [현재 단계 의도](docs/human/phase-intents/README.md)를 확인하고 [CURRENT](CURRENT.md)의 적용 범위·보류 상태를 읽는다. [PROJECT](PROJECT.md)와 [EVAL](EVAL.md)는 단계에 따라 과거 기획·제출용 잠정안일 수 있으므로 실제 구현 지시로 자동 적용하지 않는다. 해당 TASK의 검증 기준만 선택적으로 연결한다. 담당자는 [JSON 템플릿](docs/artifacts/tasks/template.json)을 복사해 [작업 공간](docs/artifacts/tasks/README.md)에 저장한다. `kind`를 `task`로 바꾸고 고유 ID, 담당·기한과 아래 항목을 채운다. 담당·기한이 정해지지 않았으면 `null`로 둔다.

현재 활성 TASK의 기본 열람 범위는 [작업 정보 선택 원장](docs/design/lesson-registration/WORK-CONTEXT.json)으로 선별한다. `python tools/work_context.py --task TASK-XXX`를 실행하거나 해당 원장의 공통/담당 항목만 읽는다. 기존 inputs/references는 출처 보존이며 자동 전수 열람하지 않는다. 새 활성 TASK 또는 기준 변경 시 owner/R01이 필수·선택 참조를 함께 확인한다. 권위 충돌은 기록·협의하고 실행 허용/목적/책임/완료 조건은 별도 변경하지 않는다.

부분 재사용 자료는 `--extract SOURCE`로 지정된 항목만 추출한다. `required_when`으로 표시된 참조는 해당 판단에 필요한 조건부 필수 입력이며, 나머지는 선택 근거다. 현행 변경분과 명시 재사용 원래 항목을 구분하고 과거 문서 전체·이전 저장/wire·당시 상태·승인을 자동 적용하지 않는다. 현재 실행 권한이나 TASK 의무를 바꾸지 않는다.

| 필드 | 작업에 담을 내용 |
|---|---|
| question · goal | 답할 질문과 이 답으로 내릴 결정 |
| inputs · references | 작업 기준·선행 결과·출처 경로. 기본 필수 입력과 선택 추적은 작업 정보 선택 원장에서 구분 |
| scope | 이번 작업의 범위와 제약 |
| outputs | 구조화 산출물 형식과 저장 경로 |
| acceptance · verification | 완료 조건과 실제 확인 방법 |
| phase_intent_ref | CURRENT의 active_phase_intent_ref와 연결하는 현 단계 실행 목적·보류 경계. 모든 활성 TASK에서 일치 여부 확인 |
| traceability | 관련 `intent_refs`·`design_refs`·`requirement_refs`·`evaluation_refs`. 존재하는 ID만 연결하고 불필요한 문서 생성을 위한 참조는 만들지 않음 |
| validation_plan | 구현과 함께 설계할 검증 질문·baseline·관측값·성공/미확인 조건. 단순 작업에는 `null` 가능 |
| depends_on | 완료 전에 반영할 선행 TASK ID. 초안 작성은 기존 자료로 병행 가능 |
| suggested_owner · due | 담당 제안과 내부 목표일. owner가 null이면 실제 배정은 미확정 |
| submission_ids · required_for_submission | 연결할 제출물 ID와 제출 준비에 필요한 작업인지 여부 |
| result | summary, claims, evidence, verification, uncertainties, decision_requests |

[담당자별 최신 진행 보고](docs/members/README.md)는 owner가 진행 중인 작업·다음 작업·막힘을 직접 표시하는 별도 입력이다. 공식 TASK 상태나 권한을 바꾸지 않으며, owner는 자기 보고 파일만 갱신한다. 실제 결과·완료 조건은 기존 TASK 원본에 기록한다.

canonical TASK 원본은 한 시점에 한 명의 책임자만 직접 수정한다. 기본 책임자는 `owner`이며, 다른 팀원은 근거·차이·수정 제안을 자신의 작업 기록에 남기고 owner가 정본에 반영한다. 다른 TASK가 전제로 사용할 의미·인터페이스·상태·완료 조건만 담당자 간 합의 대상으로 두고, 제품 범위·필수 요구사항·완료 기준을 바꾸는 충돌은 R01 결정으로 올린다. 세부 기준은 [문서와 산출물 관리 규칙](docs/문서_관리_규칙.md#협의정본-수정커밋-규칙)을 따른다.

새 TASK는 가능한 범위에서 `traceability`로 상위 Intent·Design Hypothesis·Requirement·Evaluation을 연결한다. 모든 참조를 반드시 채우는 것이 목적이 아니라, **왜 이 작업이 존재하고 어떤 가설·요구사항을 검증하는지 실제로 추적할 가치가 있는 관계만 기록**한다. 기존 TASK 전체를 소급 마이그레이션하지 않는다.

`validation_plan`은 구현 범위를 정할 때 같이 작성한다. 최소 항목은 검증 질문, 기대 관측값, 성공/실패/미확인 경계이며 비교가 필요한 경우 baseline과 동일 조건을 추가한다. 실제 실행 근거가 없으면 정량 합격선을 임의로 확정하지 않는다. 단순 문서 정리·기계적 변환처럼 별도 실험이 불필요한 작업은 `null`로 둘 수 있다.

상태는 `할 일`, `진행 중`, `검토 중`, `완료`, `막힘`을 사용한다. `result`는 실행 전 `null`이고, 완료 시 실제 검증과 근거를 포함한다. 제안과 관찰 결과를 구분하고, 출처나 실행 기록으로 뒷받침하지 못한 항목은 불확실성으로 남긴다.

결과 형식은 [기계용 결과 템플릿](docs/artifacts/tasks/result_template.json)을 따른다. 각 주장은 `id`, `text`, `status`, `evidence_ids`를 갖는다. 근거는 고유 `id`와 저장소 기준 `path` 또는 공개 `url`을 갖고, 검증은 `criterion`, `verdict`, `evidence_ids`를 갖는다. 실행 전 예시값은 실제 결과로 사용하지 않는다.

상세 실행 기록과 평가 결과도 JSON으로 저장한다. 실행은 `id`, `kind: run`, `status`, `case_id`, `input`, `plan`, `steps`, `claims`, `evidence`를 갖고, 각 작업의 역할·선행 관계·실행 순서와 실제 상태를 남긴다. 평가 결과는 `kind: evaluation`, `task_ref`, `case_id`, `run_path`, `checks`, `verdict`를 갖고, 필요한 경우 TASK와 동일한 `traceability` 참조를 이어받는다. 각 검사에는 `criterion`, `verdict`, `evidence`를 기록한다. 판정은 `pass`, `fail`, `inconclusive` 중 하나다.

사람은 [검토 화면](docs/review/README.md)에서 결론·검증·남은 불확실성·결정 요청을 확인하고, 중요한 결정은 [ADR](docs/adr/README.md)의 원본에 기록한다.

원본 변경 후 영향받는 조회 문서를 검토·갱신한다. 기존 생성형 문서는 `uv run --no-project python tools/project_docs.py`를 사용할 수 있고 직접 작성 문서는 원본과 대조해 수정한다. 내용 검토 후 [문서 의존성 원장](docs/design/implementation-guide/document-links.json)의 관련 blob과 참조를 갱신한다. `python tools/project_docs.py --validate-only` 및 `python tools/check_document_links.py`로 검사한다. `--check`는 기존 생성형 문서의 선택적 일치 검사다.

## R01 자기 주도형 TASK 등록

R01은 자신에게 별도 배정 문서를 작성하거나 승인 요청할 필요 없이 기존 방식으로 AI와 작업한다. AI는 실제 수행 지시와 산출물을 기준으로 목적 단위의 정본 TASK를 등록·갱신한다. `owner: R01`, `assignment_mode: self_directed`를 사용하고, 결정 근거와 작업 공간/커밋을 연결한다. 사후 등록이면 이를 명시하며 시작·완료 시각을 소급 생성하지 않는다.

- 새 목적의 실질 작업은 기존 TASK 재사용 여부를 먼저 확인하고 필요할 때 새 ID를 만든다. 세부 문서 수정·반복 검증·연속 작업은 기존 TASK에 추가한다. 단순 질의·아이디어 논의는 TASK를 만들지 않는다.
- 신규 TASK ID 배정·예약·등록 전 main의 정본과 미병합 PR·활성 브랜치의 배정/예약 기록, 종료·보류·미채택 이력에서 중복을 확인한다. 미병합이라도 배정·예약된 ID는 사용 중이다. ID·owner·목적·참조의 정합성을 검증하고 최신 배정을 확인할 수 없으면 해당 신규 등록만 보류한다. 배정은 산출물의 채택·병합·완료와 구분해 적시에 공유 상태에 연결한다. 별도 승인·PR을 강제하지 않는다.
- 식별자 충돌 시 배정 시점·owner·목적·참조를 대조하고 기존에 전달된 유효한 배정과 담당자의 작업 연속성을 우선 보호한다. main 선반영만으로 기존 배정을 변경하지 않는다. 오류를 발생시킨 작업의 식별자 및 현행 참조만 R01 결정에 따라 정정하고 과거 커밋·근거·결과를 보존한다. 정정 후 파일명/ID/owner/목적/참조 일치, 중복 및 필요한 문서 검사를 확인한다. 미확인 검사는 완료로 표시하지 않는다.
- 작업 후 실제 결과·검증·남은 불확실성과 상태를 정본에 반영한다. 기한은 근거 있는 일정이 없으면 null로 둔다. 상태 문서 및 프로젝션을 같이 갱신한다. AI가 기록을 관리해도 제품/팀원 배정/중요 범위·완료 기준 변경은 R01 결정이 필요하다.
- 전달 의도와 실제 수행이 다르면 R01 결정 하에 같은 목적·담당의 기존 TASK를 개정할 수 있다. 이전 정본 커밋·배정·범위·사유·미충족 범위를 보존하고 실제 작업 공간과 고정 근거를 연결한다. 근거 없는 완료나 새 배정은 하지 않는다. 담당자의 결과 소유권은 유지하며 R01 승인에 따른 정산 개정은 예외로 기록한다.

[승인 기록](docs/human/responses/HRESP-20261124-03_task-reconciliation.md)

## 현재 레슨 등록 PoC의 요구사항과 실행 기록

이전 `focus_apps.json`의 요구사항/사례 ID와 레슨 등록 기획 V1.1의 FR ID는 같은 의미가 아니다. TASK-043~045는 `traceability.product_spec_ref`와 `product_requirement_refs`로 레슨 요구사항을 별도 연결한다. 기존 검증기의 `requirement_refs`는 기존 focus_apps 기준이므로 혼용하지 않는다. PoC 실행 증거는 우선 담당 작업 디렉터리에 두고 TASK result의 근거로 연결한다. 새로운 제품 평가 사례가 정본에 채택되기 전에는 이전 focus_apps의 case ID로 새 run/evaluation을 등록하지 않는다.

## 종료·미채택 TASK 조회

- [TASK-001~021 기존 정산 원장](docs/artifacts/state/legacy_task_closeout_20261118.json)
- [TASK-022~042 정산 및 사유](docs/artifacts/state/TASK-CLOSEOUT-20261124.md) · [구조화 정산 원본](docs/artifacts/state/task_closeout_20261124.json)

원본 상태와 운영상 비활성·보류·대체·미채택을 구분하며, 미채택 번호를 다시 사용하지 않는다. 재개는 현재 단계와 R01 결정에 따른 별도 TASK로 기록한다.

TASK 종료 또는 대체 시 [브랜치 수명 주기와 종료](docs/development/GitHub_코드_관리_협업_규칙.md#브랜치-수명-주기와-종료)에 따라 검증·정본 반영/정산·근거 보존을 확인하고 불필요한 작업 브랜치를 정리한다. TASK의 원본 상태·결과 및 미해결 의무는 브랜치 삭제와 별개로 유지한다.
