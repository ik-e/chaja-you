# 물리 접근 V0.3 — 미결 분기 집중 의미 검토

2026-12-03 · R01 · TASK-058 · **선택 원본 대조 및 합성 분기 검증 통과 / 채택 전**. RB-03 `d81081486b7f14b277c367d5b1fdac882022b247`, V0.2 `a2aeea48b1e5bcac30235e605e52bb5493af6af6` 고정. [보완 원장](physical-branch-access-v03.json) · [시험 입력](physical-branch-fixtures-v03.json) · [검증 기록](physical-branch-validation-v03.json) · [재현 검사기](verify-physical-branch-v03.cjs).

## 의미 차이와 조치

| ID | 확인 내용 | 후보 처리 |
| --- | --- | --- |
| PX01 | A10 닫힌 초안은 generation 유지/현재 basis/null edit; U03-03 새 open edit 발급; A11 UPDATE null edit 허용, CREATE는 기존 행 금지. | 기존 ACTIVE 행에서 새 편집 분기 분리. 새 edit ID/실제 token/gen+1, DRAFT만 기록; 이전 non-null edit는 stale. UI 명시 intent 및 PG 검증 필요. |
| PX02 | A06 patch는 preview/local_restore 두 키만. preview 기본 true, local_restore true HOLD. false/부재의 의미가 완전하게 결정되지는 않음. | 허용된 명시 경로만 patch. 부재를 false로 추정하지 않음; disable 정책 확인. |
| PX03 | WORK_EDIT 영수증은 work_id/selection_change_no, 현재 WorkView 독립. 동일 답안이라도 규칙/권리/검토 basis가 변할 수 있음. | 모든 guard 후 실제 유효 상태 동일한 경우에만 no-change; 새 영수증 기록, gen/시간 유지. |
| PX04 | 수락 시 초기 RESERVED claim, dispatch 예약 시 정확 claim 보호 및 필수 evidence_id. V02 reserve history=null만으로 근거 적격 보장 안 됨. | 정확 RESERVED 근거 확인 또는 기존 typed ATTEMPT RESERVED 기록 후보, 실제 attempt verdict 없음. 교차 work claim/alias/quota 잠금은 미결. |
| PX05 | consume/STARTED는 실제 egress가 아님. N12는 정확 독립 증거로만 attempt 변경. | UNKNOWN→ATTEMPTED 또는 입증된 nonreach/no delayed effect의 NOT_ATTEMPTED; claim 해제/재시도/결과 확정 금지. 단일 authoritative handoff 확인 필요. |
| PX06 | 수락 READ와 mutation의 verification READ는 서로 다른 상태 축. V02 04-ATTEMPT는 effect 경로만 표현. | 수락 READ attempt/QUERY와 mutation 확인 읽기의 history 경로 분리; dispatch 종료 및 정확 correlation 검증 보류. |
| PX07 | UNKNOWN effect는 UNRESOLVED claim 필요. V02 04-END 자체에는 dispatch 종료 delta 없음. | 전체 poststate와 dispatch closure/claim 전이 정확 검증 필요. 조건 없이 필드 확대하지 않음. |

## 실행한 확인

- 고정 원본의 분기, 스키마, 계약 및 참조 검사 17/17; 합성 분기 결정 fixture 61/61 (정상, 거부, owner-review 포함). 이 검사 결과는 candidate oracle이 명시된 규칙을 만족하는지 확인하며 실제 제품 구현이 아님.
- 81개 기존 V0.2 분기와 9개 명령 단계는 보존. 본 단계는 해당 분기에 대한 overlay로, 새 테이블/필드/API/서비스 없음. `node verify-physical-branch-v03.cjs` 재현용; 실제 PostgreSQL, SQL 실행계획, 전체 표준 스키마, runtime, provider 시험 미실행.

## 남은 물리 검증

PG01~05: 제한 gateway 권한/정확 key·absence, TX01/02/05의 공유 row·retirement·참조 잠금, TX02/03/04/05의 canonical claim·alias·quota 교차 행 직렬화, fresh consume/runtime fence/N12와 dispatch closure 및 전 349 행동의 정확 분기/필드/잠금/부하. 단일 JSON path가 개별 row lock은 아니다. 동일 row의 정확 patch와 현재값 재확인이 필요하며 provider I/O는 DB lock 밖. 정책/실제 데이터/담당자 합의 없이 SQL 최소성이나 전체 통합 완료로 판단하지 않는다.

**다음:** 349 행동→분기→필드/권한/상태·효과/트랜잭션 연결을 실제 원본 근거와 대조하여 빠진/중복된 분기를 정산. 선택 candidate와 현재 정본을 혼동하지 않는다. README 최신 참조만 추가하며 최종 통합 원장의 V0.2→V0.4 정산 및 main 동기화는 후속. H02/H04/H06/P2 및 팀원 승인 범위 불변.
