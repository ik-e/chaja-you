# 독립 상세 설계 목적 우선 재보완 v0.11 (2026-12-02)

> 역사적 v0.11 중간 검토 기록. 최신 검토·수치·완료 상태는 [최종 검토본](R01-INDEPENDENT-FINAL-DESIGN-V11.md) 및 [활성 인덱스](r01-independent-active-design-index-v11.json) 우선.

기준 `398415431fc5430c2dea7ddc80cf100717a00264`. 기존 구현 호환을 독립 설계의 필수 조건으로 적용한 RQ07 기준 오류 수정. [독립 정본 계약](r01-independent-purpose-first-v11.json), [DDL](r02-independent-native-schema-v11.sql), [컬럼 사전](r02-independent-native-dictionary-v11.json), [구조 사전](r02-independent-native-structures-v11.json), [교환 스키마](r01-independent-native-schema-v11.json), [추적 뷰](r01-independent-native-trace-v11.json), [전환 경계](R01-INDEPENDENT-TRANSITION-BOUNDARY-V11.md), [선택 검증](r01-independent-purpose-first-results-v11.json).

## 설계 원칙

기획의 실제 기능, 정확 독립 식별/생애주기/권한/효과/근거로 데이터·API·처리 구조 필요성을 판정한다. 기존 API 응답 형식/기존 데이터 구조의 보존은 별도 이관·통합 문제이며 신규 설계의 필수 관계나 필드를 만들어내지 않는다. C01~08 및 D01~12, FC01~07의 사용자 의미와 안전 조건 유지. 기존 팀 공통 wire를 변경하거나 실제 데이터/구현을 삭제하지 않는다.

## 물리 구조

9개 관계(99개 컬럼 후보, U10 반영). legacy_sources와 materials.legacy_asset_id/legacy_rights_confirmed, works.legacy_contexts 삭제(독립 후보 DDL/사전에서만). 기존 TXL01 제거(독립 흐름에 없음); 신규 원본 객체·이력·참조용 별도 테이블 없음. 자료 원문 필요 시 private bytes/materials와 레슨 및 고정 적용값 참조, 권리·정리 독립. 승인/수락 및 현재 반영 근거는 history와 기존 works/lessons로 보전. 실제 보존/파기 H04 및 데이터 실사 미확정. 아홉 관계 필요성 후보는 RQ07 검토 유지, 실제 최소성/성능/PG/권한 시험 대기.

## API/교환 계약

- H1~H3는 독립 endpoint 제거: 자유형식 구조화 A35(선택), 자료 A14, 저장 A11/A12, 조회 A07/A09/A10. source_id 및 새 원본 관리 기능 불필요.
- A08 별도 초안 목록 제거: A07 ALL/LATEST/DRAFT, 정확 상세 A09/A10. 사용자 기능 유지.
- H4~H9에서 필요한 기능 자체는 독립 W01~W06으로 정의. 업무 전체를 등록으로 한정하지 않으며 READ/DELETE·인증만 필요한 경우 가짜 레슨/원본/업무 생성 금지. A22/A25 업무 경로 통일. A12 최신본 확정 경로 명시; 전체 revision 관리 아님.
- 기존 H4~H9 번호는 전환 대응표에만 유지. 공통 의미/보안/진행 규약 유지, 외부 계약 전환 별도 IF 합의. 현재 **40개 API 논리 후보**(44−3−1), 필수 전체 HTTP 개수 확정 아님. 세부 요청/응답 스키마는 이번 파일 참조, 기존 A-route 세부 의미 재사용하되 기존 wire 강제 아님.
- FC04 가격 부분 차이 및 FC05 공유 재확인 안내, FC06 수락 원자 이동/승인 근거, FC07 빈 활성 레슨 관리 모두 유지. native prior effect는 work/goal/effect 정확 ID만 사용.
- UI/서비스/아키텍처/운영/외부 연동의 사용자 업무와 논리 책임 유지. 단일 업무 pipeline, 자료/영향 평가/조회 내부 재사용. 8 논리 UI 문맥/4 공통 영역/11 책임, 새 서비스 없음.

U10: 기본 명시 승인과 수락은 동일 TX02B, 별도 승인 대기 H03 비활성. works.approval 제거, 수락 시각은 works.accepted_at 한 곳; 목표별 근거는 history 및 기존 accepted_inputs 참조. 0건/부분/전체 수락 판단 영수증과 외부 업무 결과 독립. 기존 작업 원장 U01~U10 및 후속 U11~U15 참고. 과거 RQ08/선택 검증 결과는 각 기준 커밋의 기록이며 현재 전체 재검증 아님.

실제 PG/HTTP/browser/전체 JSON schema/직접 IF/제품·서비스 가치 시험 미실행. 기존 팀 공통/기획/제품 불변. 최종 정본·사람 검토 문서 및 전체 재검증은 U15.
