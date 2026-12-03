# 기존 구현 전환 검토 경계 — v0.11

독립안의 기능·DB·API 필요성을 정하는 기준에 기존 구현의 호환 요구를 포함하지 않는다. 기존 구현 파일과 데이터는 이 작업으로 변경하지 않는다. 기존 공통 계약의 실제 적용 해제/교체도 팀 합의 및 별도 실행 승인 필요.

| 기존 경계 | 독립안 | 전환 시 검증할 것 |
|---|---|---|
| H1/H2/H3 / sources, assets, source_assets | A35 선택적 구조화, A14 자료, A11/A12 저장, A07/A09/A10 조회 | 기존 원본 목록·원문·선행 source_id·첨부 순서는 새 서비스 기능 아님. 실제 필요한 사용자 데이터 및 승인/수락 참조를 확인한 후 이관·보존·읽기 전용 구형 경계 또는 계약 종료 결정. 전체 원본 보존이나 새 관계 생성 기본 금지. |
| H4/H5 | W01/W02 | source_id 기반 단일 등록과 native work/goal/lesson 기반의 의미 차이. 자동 매핑 불가한 기존 요청은 분리하고 근거 확인. |
| H6 | W03 | exact auth-only/work-goal scope, same-origin viewer, finish/refresh/close, 실제 revoke 및 disposal; 기존 SDK/뷰어 연동 검사. |
| H7 | W04 | 기존 수락/영수증/실행 중·불명 효과의 안전한 종료/보호; 절대 재실행하여 이관 금지. |
| H8/H9 | W05/W06 | 실제 기존 결과, 진행 및 enum/페이지 의미 비교; 필요한 경우 어댑터, 무손실 이관 전 기존 경계 유지. |
| A08 | A07 DRAFT | 기존 신규 초안 목록 소비자와 cursor 확인 후 별도 전환; 기존 실제 삭제 승인 아님. |
| 기존 등록/source/asset ID | work/goal/effect/lesson/material UUID | 매핑은 전환 manifest/승인된 이관 도구 책임; native 업무 저장 구조에 alias 전용 컬럼/테이블 기본 없음. |

기존 [SQLite 설계](https://github.com/ik-e/chaja-you/blob/9a20c78646e1853b61a91bea2fc8ce5fb14b3f1b/product/lesson-registration/src/lesson_registration/app/store/schema.sql), 원본 H1~H3 테스트 및 고정 API는 기존 구현 사실의 증거다. 신규 기획 요구사항의 증거와 구별한다. H04 보존/파기 목적·기간·법적 조건과 권리/자료·불명 업무의 증거 보호, 직접 IF 합의 및 실제 회귀/이관 검증 없이 원본 데이터나 기존 경로 삭제 금지. 필요 데이터/소비자 현황은 실사 전 미확정. 이전 10/11 관계, 고정 API 호환 결과는 기록으로 보존하며 독립안의 필수 구조 수로 집계하지 않는다.
