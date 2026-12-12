# operations.data — V17 통합 검토본

상태: REVIEW_INTEGRATED_NOT_DEPLOYED. [통합 규격](operations-data-v17.json) · [검증 결과](operations-data-v17-validation.json) · [재현 코드](operations-data-v17-audit.mjs).

4테이블 33컬럼, operations 8컬럼 유지. REQUEST/RESPONSE는 V12/V16 실제 API binding 33개 후보 그대로, TASK/END는 V09+V10 서비스 schema, V11 참조, V13/V15 해석 및 V16 네 성공 projection을 합성한 25+25 정의. 과거 규격 변경 없음. 실제 API variant 및 source binding 미결; 독립 API schema 복제 금지.

| 대상 | V17 최소 보완 |
|---|---|
| END_PRESERVE_AUTH | observation_ref 유지. 실제 SERVER 보존 성공/확인 저장에 collection_ref 필요; LOCAL은 서버 참조 없음. 실제 위치, 자원, 권한, 관측, commit 확인. LOCAL 활성화 HOLD 유지 |
| END_SYNC_APPLIED_LESSON | 실제 콘텐츠 반영 경로 있으면 기록. URL-only 변경은 changed=true 및 reflected_fields 생략 허용. no-op은 경로 없음, head 전진 금지. 정확 관계/head/anchor/관측 확인 |
| REMOVE_MATERIAL TASK refs | 정확 STAGED END를 causal REQUEST에서 복원할 수 없는 경우에만 staged_material 역할 참조. Q42 actual binding OPEN |

실제 시작 전 거절은 RESPONSE, 가짜 TASK/END 금지. 불명 commit 재확인, 외부 재실행 금지. 모든 실제 부분 효과와 오류 보존. 계정 activation, 자료 보호, 플랫폼 버전, 외부 관계 연결 규칙은 통합 JSON의 cross_table_guards 참조.

104/104 기대 일치(50 정상 fixture 포함, 원천 20, 형태 62, 반례 2, 맥락 모형 20). 136 관련 schema definitions. 실제 API/service writer, 전체 JSON Schema format, PostgreSQL, 동시성 및 외부 실행 검증 아님. LOCAL/H04/H06 및 B01~B06 미결. 다음 전체 DB 동작/참조 검증 및 L13 DDL 수리.
