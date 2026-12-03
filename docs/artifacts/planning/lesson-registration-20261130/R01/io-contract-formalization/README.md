# 입출력 형식화 — 정산 및 선택 검토

2026-12-03 · R01 · TASK-058 · **검토 참고자료 / 공통 계약 미채택**.

이 디렉터리는 입출력 형식화를 통해 발견한 누락과 반례를 보존한다. 현행 팀 계약은 [RB-03 고정 정본](https://github.com/ik-e/chaja-you/blob/d81081486b7f14b277c367d5b1fdac882022b247/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/README.md) 및 [현행 작업 정보 선택 원장](https://github.com/ik-e/chaja-you/blob/d386c584956d92fc3f28709753a1e50b7efc83af/docs/design/lesson-registration/WORK-CONTEXT.json)이다. 이 자료 전체를 읽거나 구현할 의무가 없다. [정산 원장](io-supplement-index-v03.json)은 선택 검토용으로만 사용한다.

## 최소 논리 모델

기존 입력 + 현재 정본 상태 + 필요한 외부 근거 → 전제조건/권한 검사 → 출력 + 허용 상태 변화/부수 효과. 실패·불명은 기존 계약을 따르고 무관한 상태는 보존한다.

| 경계 | 입력 → 출력 및 변화 |
| --- | --- |
| 저장/복원 | 현재 편집·최신본 기준 → 편집본 또는 명시 최신본, 영수증; 반영본 불변 |
| 준비/검토 | 필요한 확정 입력·규칙·권리 → 적용값·누락·검토안; 외부 쓰기 없음 |
| 승인/수락 | 정확 선택·승인·유효 범위 → 고정 수락 입력; 아직 외부 효과 없음 |
| 실행/인증 | 수락 계획·실제 현재 권한 → 허용 실행 또는 차단; 시도와 근거 별도 |
| 판정/반영 | 원래 목표·실행·독립 근거 → 적격 판정 제안 및 승인된 정확 변경 |
| 사용자 결과 | 권한 있는 현재 상태·기존 영수증·역사 근거 → 결과/오류/다음 행동; 묵시 실행 없음 |

타입·필드·상태·라우트는 기존 RB-03에서 참조한다. 논리 경계가 별도 함수/DTO/테이블/서비스를 뜻하지 않는다.

## 남길 의미만 추출

| ID | 처리 | 기존 정본 위치 |
| --- | --- | --- |
| MIN-01 | 조회 상태와 목표 완료 등 각 변경 축의 독립 근거; 최종 기록 귀속 명확화 | U12 result / TX04A |
| MIN-02 | 실제 변경 대상·dispatch 종료 근거 명확화; 종료와 효과·claim 독립 | U11-05 |
| MIN-03 | 닫힌 초안 새 편집과 stale autosave 구분; 담당자 확인 | U03-03/04 |
| MIN-04 | W02 무변경의 현재 기준·검증과 영수증; 담당자 확인 | U08-03 / U09-05 |
| MIN-05~08 | local_restore HOLD, 실제 권한·binding/자료·삭제/참조 증명 등 기존 담당 상세/범위 보류 | U02/U06/U07/U12/U13/U14 |

정확한 삽입 문구 후보, 원본 위치, 책임 및 정상/반례 검증은 [정산 원장](io-supplement-index-v03.json)의 minimal_review에만 둔다. 새로운 API·DB·공통 정책이나 물리 구조를 요구하지 않는다. 현재 RB-03에 이미 성립하는 규칙은 그대로 사용한다.

## 검증의 중심 전환

기존 [12/3 크몽 작업 지시 및 KM-T01~10](https://github.com/ik-e/chaja-you/blob/d386c584956d92fc3f28709753a1e50b7efc83af/docs/human/responses/HRESP-20261203-03_kmong-first-registration-work-order.md)에 직접 연결한다. 실제 모듈에서 정상/반례의 출력·변경 후 상태·불변조건을 확인한다. KM-T07은 크몽 등록 응답 유실 후 이번 제출의 독립 접수 확인 및 재제출 금지다. 별도 수락 READ의 조회 유지/목표 판정 반례는 해당 기능 구현 시 시험하며 오늘 완료의 추가 차단 조건이 아니다. 이미 발견한 합성 반례는 보존하되 합성 PASS를 실제 제품 PASS 또는 전수 증명으로 취급하지 않는다.

- [V0.7 시험 기록](state-axis-judgment-validation-v07.json): 선택 합성 103/103. [재현기](verify-state-axis-judgment-v07.cjs). V0.6 68/68, V0.5 35/35의 기록과 의존 파일 유지.
- [행동 추적](action-branch-review-v02.json), [물리 구조/필드 조사](structure-necessity-review-v01.json), [lineage](data-lineage-v01.json): 필요한 ID만 누락 검토에 활용.
- 전체 파일 78개 역할 분류와 이전 원장 고정 참조는 정산 원장에 있다. 이전 V0.1~0.7은 검토·재현 이력이며 순서대로 읽거나 새 제품 계약으로 자동 적용하지 않는다.

이번 정산은 새 합성 모델 추가가 아니라 후보의 축소·역할 정리다. 실제 resolver/PG/runtime/provider/UI 시험 및 직접 IF ACK는 미완료. R01은 참고 보존 및 기존 공통 검증 기준 명확화를 승인했다. 공유 의미 개정 채택은 영향 IF 직접 확인 후 별도; main·팀 업무·H02/H04/H06/P2 및 실제 실행 권한은 불변.
