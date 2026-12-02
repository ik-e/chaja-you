# 12/2 이전 설계 보관

현재 구현 기준은 [현행 설계](../../design/README.md)와 [main 작업 원장](../../design/lesson-registration/WORKING-BASELINE-20261202.json)을 따른다. 이 디렉터리는 독립 설계 및 이전 자료를 재현하기 위한 보관 공간이다. 설계 승인이나 실행 권한을 확대하지 않는다.

- [독립 상세 설계 V0.11 전체 보관본](independent-detail-design/) — 139개 원본 blob 보존, [원본 고정 revision](https://github.com/ik-e/chaja-you/tree/a478488e00cef99276b5478e05154b44ab4c2549/docs/artifacts/planning/lesson-registration-20261130/R01/independent-detail-design/); 12개 명시 재사용 자료만 현행 원래 경로에도 유지한다. 나머지 127개는 현행 원본 경로에 추가하지 않는다.
- [이전 공통 설계 후보](relocated/common-design/) · [이전 상세 검증 스크립트](relocated/team-integrated-detail-design/) — 상세 참조 검사 후 원본 경로에서 분리한 4개. 원래 상대경로·검증 환경 재현에는 source ref를 사용한다.
- [파일별 보관 원장](manifest.json) — 원본 경로·ref·blob, 이전 설계 및 44개 기존 논리 보관 후보의 경로 보호, 통합 묶음 내부 역사 자료의 구분.
- 원래 11/24–26 설계·과거 기획·제출 원본은 기존 도구·계약·owner 및 역사 참조를 위해 경로를 유지한다. 원본이 참조하는 상대 경로를 재현하려면 고정 source ref를 사용한다. 실제 이동은 전체 의존성과 책임 확인 후 별도 진행한다.

**보관본은 기본 작업 입력이 아니다.** 현재 공통 설계 또는 RB-03이 명시 참조한 부분만 해당 역할로 재사용한다.

## 12/2 참조 검토 후속

[참조 검증 CI](https://github.com/ik-e/chaja-you/actions/runs/46876365938)에서 70개 후보를 조사했다. 4개를 정확한 원본 blob으로 이동했고 66개(현행 묶음 내부 이전 자료 22개, 기존 보관 후보 44개)는 원래 경로를 보호한다. 이는 삭제나 재채택 판단이 아니다. 자세한 경로별 관측값·원본 revision·이동 경로는 manifest의 relocation_review에 보존한다.

## 12/3 논리 보관 우선 확정

[R01 지시](../../human/responses/HRESP-20261203-01_document-context-and-owner-progress.md)에 따라 잔여 66개 자료의 추가 물리 이동을 문서 정리 완료 조건에서 제외한다. 기존 경로를 유지하되 현행 작업의 기본 입력에서 제외한다. [작업별 정보 선택 원장](../../design/lesson-registration/WORK-CONTEXT.json)의 활성 TASK 5개 필수·선택 참조와 보관 경로의 교집합은 각각 0개(12/3 검토)이다. 실제 정보 혼입이나 안전한 정리 필요가 확인된 경우만 의존성·owner 확인 후 이동한다. 원본·고정 참조·기존 승인 상태는 변경하지 않는다.
