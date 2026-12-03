# 349개 행동의 처리 분기·효과 의미 검토 V0.2

2026-12-03 · R01 · TASK-058 · **전수 행동 의미 분류 및 원본 참조 검사 통과 / 물리 증명·채택 미완료**. 기준 RB-03 `d81081486b7f14b277c367d5b1fdac882022b247`, 이전 후보 `ab299470acf6ceb4305fa9c9fb31ac088f6c88ce`. [행동별 원장](action-branch-review-v02.json) · [검토 규칙](action-branch-review-rules-v02.json) · [검증](action-branch-validation-v02.json) · [재현](verify-action-branch-v02.cjs).

## 검토 범위

349개 행동(99 사용자/229 자체 시스템/21 외부), 48개 스토리/30개 처리 의미 유형. 349행의 원본 SVO/주체/범위/스토리/기획, guard, 논리 read/change와 52 effective rule, 62 전이(21 scoped override 포함), 624 binding 참조, 156 route/schema 참조 및 352 선택 분기 참조를 실제 고정 원본과 대조. 총 2642개 선택 assertion 통과, 12개 금지/구분 관계 확인. 229 내부 행동은 명시 검토 그룹 또는 기존 HOLD로 분류; 사용자 의도/외부 사실은 직접 DB 변경 아님. 각 행에 정확 원본 포인터/guard/상태/계약/참조 역할/보류/검토 결과를 기록. 단순 related route 또는 TX table 합집합을 해당 행동의 SQL 권한으로 사용하지 않는다. 원래 기획/스토리의 의미나 범위를 수정하지 않는다.

## 발견 및 후보 조치

| ID | 영역 | 발견·조치 |
| --- | --- | --- |
| AB01 | A-011, A-012, A-013 | U02-01 conditional US03 profile edit HOLD; A06 SettingsPatch whitelist only. HELD_PROFILE_POLICY; no profile mutation from A06. |
| AB02 | B-004, B-005, B-030, B-103, D-022 | B-004 validation, B-005 human confirmation; B-103/D-022 source empty own changes by explicit reuse. No direct material rights commit from user confirmation; reuse exact B-021/B-023 and A14 authorized operations, not separate writes. |
| AB03 | A-102, E-002, E-101, C-013, N04 | V02 direct refs include SET, OPEN, EDIT; original actions provide result/request or judge availability. Context/explicit command only, do not infer fresh setting/auth/prep write or permission. |
| AB04 | F-009, F-011, I-020 | U07/U12.applied; discovery candidate no target/link; I-020 requires explicit link approval and verified new identity. I-020 exact identity + relation delta candidate; TX03A/04A owner handoff open; no automatic A23 command or W02. |
| AB05 | G-004, G-012, G-018, W05-Q01 | U10-01/02/03, U11-04: official preview nonmutation, approval freeze proposal; zero accepted not every rejection. Preview exact read path open; admit only G-021; separate preaccept evaluated partition, command rejection/pending and postaccept safety. |
| AB06 | H-002, N12, H-028, H-029, H-027 | Source H-002 requires actual attempt boundary; N12 exact proof, H-028 immediate affected stop; H-029 phase transition. V02 reserve/consume direct refs insufficient. Consume prior guard only; N12 cannot authorize consume; separate response-only typed history and exact fence; TX03A/TX04A/runtime proof OPEN. |
| AB07 | I-019, I-024, I-103, J-004 | I-019 termination candidate, I-024 comparison; V02 direct refs 04-EFFECT / 04-APPLIED. Pure proposals only; I-103/J-004/I-021 actual authorized delta separate. |
| AB08 | J-018 | Source J-018 BLOCK duplicate when unknown; V02 04-CLAIM direct association is release guard; U12.claim_release requires positive independent proof. Guard preserving unresolved claim only. Exclude 04-CLAIM from selected branch refs; release is distinct relation, not this action. |
| AB09 | K-014 | A31 is external target DELETE impact; A34 is lesson-target disconnection impact. K-014 exact A34, A31 not interchangeable; no external deletion authority. |
| AB10 | K-007, K-101, K-102, K-026 | LC-02/03, state overlays row47/51; parent inactive not ABSENT/UNLINKED, only exact necessary authorized protected child changes. Conditional reuse of exact link/slot/reference delta, not blanket deletion. V02 explicit child copy/ref delta incomplete; no new API/child receipt or purge inferred. |
| AB11 | K-037, K-044, K-038, K-040 | U13.retention H04; V02 05-MATERIAL-CLEANUP held references include active ref verification/record. Existing guard and typed actual lifecycle proof only, general purge/retention remains HOLD; exact read set open. |
| AB12 | J-003, W05-Q05, W05-Q07 | U14.history and U03/U05 command mapping: minimum typed immutable fact, outcome independent of delivery. Reuse common receipt stages and authoritative history writer; no invented durable UNKNOWN or duplicate logger; exact event/dedupe/atomicity open. |

기존 V0.2 direct association 중 23개 행동의 24개 연결은 선택 물리 분기와 일치하지 않는다. **모두 결함이라는 뜻은 아니다**: 사용자 요청→서버 처리, 검증→조건부 commit, read projection→receipt처럼 정상적인 문맥 연결도 있다. 반대 전이(J-018 vs 04-CLAIM), 다른 목적 조회(K-014 vs A31), 후보 판단→확정 쓰기(I-019/I-024), 보류→활성화 등은 직접 권한으로 해석할 수 없다. 기존 V02 원장과 본 후보의 역할 차이 보존. 81 기존 분기와 V03 overlay 전체 수정/채택 아님.

## 남은 작업

- AB04/05/06/10/11/12의 구체적 미연결: 신규 확인 대상 명시 연결의 atomic handoff, 공식 preview read, 실제 시도/응답 및 안전 fence/dispatch closure, 필요한 정확 하위 slot/ref 정리, 보호 참조 조회, receipt/history 책임. 각 경우 기존 계약 재사용 우선. 별도 API/DB 구조 추가 제안 없음.
- 전체 행동의 분기별 실제 read/write/lock·권한·완전 후행 상태 증명, PG/runtime/HTTP/UI 실제 검증과 owner 직접 IF ACK, 부하/필드 최소성 검증은 별도. 이 원장은 의미 분류 및 위험 연결 교정 후보이며 실제 실행 허가/제품 수용/공통 기준 승인 아님.
- 다음: 미연결 의미를 기존 책임·TX/필드에 정확 매핑하고 구조 필요성·최소성 검토. 기존 정본, H02/H04/H06/P2 및 팀 구현 범위 불변.
