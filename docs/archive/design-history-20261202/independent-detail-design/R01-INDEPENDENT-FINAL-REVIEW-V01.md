# 독립 상세 설계 종합 검증 v0.1 — R01 (2026-12-01)

기준 `ddcbebea7e7eb8101da024d9d37fcc38ce968453`. **팀 전체 상세 설계 비교용 독립 검토 후보**. 공통 기준선/제품/팀원 브랜치 및 TASK/PR 변경 없음, 구현 재개 승인 아님. [활성 인덱스](r01-independent-final-review-index-v01.json), [국소 보완 오버레이](r01-independent-final-review-overlay-v01.json), [활성 참조 뷰](r01-independent-final-review-trace-v01.json), [검사 코드](r01-independent-final-review-check.cjs), [결과](r01-independent-final-review-results-v01.json).

## 정합성 대조
| 범위 | 결과 | 의미 |
|---|---:|---|
| pins | 6/6 | 고정 정본/구조 대조 |
| stories | 48/48 | 고정 정본/구조 대조 |
| actions | 349/349 | 고정 정본/구조 대조 |
| flows | 176/176 | 고정 정본/구조 대조 |
| transitions | 62/62 | 고정 정본/구조 대조 |
| routes | 43/43 | 고정 정본/구조 대조 |
| goals | 34/34 | 고정 정본/구조 대조 |
| supplemental | 8/8 | 고정 정본/구조 대조 |
| metrics | 71/71 | 고정 정본/구조 대조 |
| criteria | 7/7 | 고정 정본/구조 대조 |
| targets | 6/6 | 고정 정본/구조 대조 |
| operations | 4/4 | 고정 정본/구조 대조 |
| product_gate | 22/22 | 원본 gate와 not_run 대조, 제품 시험 아님 |
| boundaries | 9/9 | 고정 정본/구조 대조 |
| invariants | 5/5 | 고정 정본/구조 대조 |
| defect_reproduction | 5/5 | 기존 결함 확인, 해결 증명 아님 |
| selected | 30/30 | 선택 합성 판단 모형 |

총 885/885 검사. 48 스토리/349 행동 SVO·actor·story, 176 흐름 stage action, 62 상태 전이, 43 경로/책임·활성 story backlink, 34 목표 mandatory semantic actions/verification/additional, 8 supplemental HOLD, 71 측정 및 7 기준·30 필수·6 미설정·4 대응, 22 기존 게이트 not_run. 15 no-story 흐름은 조건부/보류 문맥 유지. 의미 전수 조합 도달성/실제품 acceptance 주장 아님. 첫 검사 C07은 문구 일치 검사 오류(881/882); 실제 계획의 consumed once and unknown-first 및 미확정 만료 금지를 확인해 수정. 추가 3개 정확 scope 부정 사례 포함.

## 추가 발견 및 최소 보완
| ID | 결함 | 독립 후보 보완 |
|---|---|---|
| FV01 | 미수락 PREPARING/ENDED 구별 및 per-goal append 수락 | preaccept_phase 조건부, accepted 상태/결과 분리, 기존 키 불변 |
| FV02 | 기존 JobState 및 AcceptedScope 표현 미완 | exact legacy job_state + immutable accepted scope/ref; 기존 store 유지 |
| FV03 | UUID-only 영향 참조와 opaque typed wire 충돌 | opaque impact token, kind+ref locator |
| FV04 | A17/A18/A32 후보 응답 연결, PRESENT 예시 오류 | 정확 descriptor 연결 및 일관된 합성 sample; 전체 응답 IF HOLD |
| FV05 | title 0/false/empty 및 proof fixture 취약 | field catalog/type 및 exact scope/독립 등록 proof fixture 검사 강화; 실제 신뢰 검증 별도 |
| FV06 | 활성 trace overlay 미명시 | CV01/02 양방향 story/route 및 화면/panel/context 뷰 |

이 오버레이는 원본을 보전하고 필요한 변경 방향만 지정한다. 전체 JSON Schema/DDL/HTTP에 적용·검증된 최종 채택본 아님. 직접 object.sample 필수 키 점검 누락 0건; 중첩/column sample, native field·실제 provider/증거 전수 검증 아님.

## SQLite 정확 재실행
기존 Python script blob 57208b1847574db07a61dd32820af9ac4402e86b와 일치 확인 후 SQLite 3.46.1 in-memory 실행 14/14. SQ14 직접 DML dangling array ref 1개 재현: 우회 위험을 확인한 것이지 무결성 보장 아님. psql/postgres/initdb 미설치, 실제 PG DDL/lock/load/privilege 및 이관 NOT_RUN.

## 미해결 경계
- **OB01 기존 저장소·물리 후보** (R02/R03/R04): 기존 store 보존; 10 관계는 우선 통합 후보, 11 관계 대안. 배열 FK, 전역 legacy ID uniqueness, 실제 이관/bytes/권리/커서/참조 미검증.
- **OB02 API·UI 상세 계약** (R02/R03/R04/R05): auth-only, group/preaccept, exact expanded request/response/error, H6/H8 adapter, save/receipt/typed examples 직접 IF.
- **OB03 효과·관측·실행 보호** (R02/R03/R05): actual PG transaction/JSONB/locks/claim/permit, browser/IPC/egress and real proof; 34+8 actual HOLD.
- **OB04 삭제·정리·보존** (R01/R02/R03/R05): 권한 차단과 실제 정리/법적 보존·기간·backup·참조 분리; 계정 삭제 후 일반 영수증 조회 보장 금지.
- **OB05 서비스 평가·운영** (R01/R03): 7/71/30/6/4 유지; 독립 기회/manifest/실제 계측/권한·보존·consent 미검증; 자동 알림/실제 평가 미활성; 22 gate not_run.
- **OB06 조건부 기능** (R01/R02/R03/R04): 자동 retry, 수락 전 별도 승인 대기 철회, local recovery 활성 금지. 기존 서버 경로 유지, 편의성·안전 조건 충족 후만 검토.

7 H + HOLD01/8 IF 유지. 공통 정책 변경 요구는 없음. 팀 직접 합의와 검증 전 10/11 관계 확정, 실제 외부 효과, 조건부 기능, SV/자동 알림/제품 활성 금지. 22 gate는 원본 not_run 대조만 했음. 실제 구현 전 해결 필요 사항은 해당 범위에만 적용, 다른 안전한 설계 비교를 일괄 차단하지 않음.

## 다음 비교 순서
1. R02 data and R03 API/storage ID/txn contract (IF-02/03)
2. R03/R04 UI contract (IF-01/07), exact H6/H8 behavior
3. R05 external effects/execution/viewer (IF-04/05/06)
4. joint error/lifecycle/evidence (IF-08), R01 value and holds
5. direct provider/consumer agreement and product/implementation approval separate
팀 설계 최신 원본과 직접 합의는 다음 단계. 기존 정책·기존 브랜치·TASK/PR 변경 없음.
