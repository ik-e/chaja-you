# TASK-076 트랜잭션 정책 v0.1 (R03)

- 작성: 2026-12-21, R03 — 묶는 범위는 R03 결정, 원자적 저장·잠금 구현은 R05 (ports v0.2 합의)
- 코드: `backend/app/services/transaction.py` (`run_transaction`, `Lock`), 테스트 `backend/tests/r03/test_transaction.py`
- 근거: SERVICE-API-DETAILED, AUTH-DETAILED, EXTERNAL-WORK-COMMON, INTERNAL-CONTRACT-RESOLUTION §6–7, SEQUENCE-CONTRACT-CLOSURE, OPERATIONS-SEQUENCE-CONTRACT-V03, SESSION-LIFECYCLE, FILE-01
- 상태: 정책 초안. 물리 DB 동시성 검증은 R05/R01 릴리스 게이트.

## 공통 규칙
1. 트랜잭션 안에서 외부 I/O(브라우저·S3·모델·Google) 금지. 외부 I/O 전후로 트랜잭션을 나눈다.
2. 잠금은 작업 전에 `account → file(file_id 오름차순) → scope` 순서로 한 번씩.
3. commit 결과: COMMITTED → 성공 / NOT_COMMITTED → 503 `UNAVAILABLE` / UNKNOWN → **같은 잠금으로** 읽기 전용 재조회.
   - 재조회로 반영 확인 → 성공 / 잠금 하의 부재 확인 → 503 `UNAVAILABLE` / 그 외 → 503 `MUTATION_UNKNOWN`.
   - 원 작업은 절대 반복하지 않는다. 외부 쓰기는 자동 재시도하지 않는다.
4. 커밋 전 문장 실패: `RepositoryUnavailable` → 503 `UNAVAILABLE`, `RepositoryRejected` → 500 `INTERNAL_ERROR`(R03 검증 누락 = 버그).
5. 성공 응답(2xx)은 commit 확인 후에만.

## 작업별 트랜잭션 범위
| 작업 | 한 트랜잭션에 묶는 변경 | 잠금 | UNKNOWN 재조회 기준 |
|---|---|---|---|
| A01 로그인 | 계정 조회/최초 생성 + REQUEST/RESPONSE | (google_sub 유니크) | `google_sub` → 활성 계정 확인 후에만 세션 발급 |
| A03 탈퇴 | 계정 retired + 소유 활성 레슨 논리 폐기 + REQUEST/RESPONSE + 정리 의무 기록 | account | 계정 `retired_at` |
| A04 로그아웃 | REQUEST/RESPONSE(인증된 경우만). DB 상태 변경 없음 | — | `request_id` |
| A05 설정 | `accounts.settings` + RECORD_CONSENT TASK/END + (철회 시) 정리 의무 + REQUEST/RESPONSE | account | 계정 settings + `request_id` |
| L01 생성 | 레슨 insert(서버 UUID) + 자료 확정 참조 + REQUEST/RESPONSE | account (+file) | 레슨 UUID |
| L04/L05 저장 | 해당 저장본 + 자료 포인터 교체 + REQUEST/RESPONSE | account (+file) | 레슨 version/digest |
| L06 삭제 / L07 초안 삭제 | 레슨 retired 또는 draft 제거 + REQUEST/RESPONSE | account | 레슨 상태 |
| W01 준비 | REQUEST + RESPONSE(준비 basis). 변환·AI 호출은 트랜잭션 **밖**에서 먼저 | account | `request_id` |
| W02/W03/I01 수락 | REQUEST + RESPONSE + 대표 TASK (202 전 원자) | account (+W03: 준비 참조 단위) | `request_id`, 동일 선택 기존 수락 조회 |
| goal 실행 claim | claim TASK (첫 효과 전 commit 필수) | scope | `uq_external_claim_goal` |
| W03 goal 종료 | goal END(record_id 할당) + applied/materials 갱신 | account + scope | END 첫 참조 유니크 |
| I01 goal 종료 (L6) | goal END + 신규 applied-only 레슨 또는 기존 레슨 applied 추가 | account | END 첫 참조 유니크 |
| 대표 END | 모든 goal/claim END 확인 후 대표 END | account | END 첫 참조 유니크 |
| S03 정리 | CLEANUP_RESOURCES TASK / END (외부 정리 I/O는 사이에, 트랜잭션 밖) | account (+file) | 첫 참조 + action |

## R05 확인 요청
- 위 범위에서 한 트랜잭션으로 처리하기 어려운 조합이 있는지(특히 W03 goal END + applied 갱신, A03 계정·레슨 일괄 폐기).
- 같은 잠금으로 재조회할 때, 끊긴 COMMIT을 처리 중인 서버 세션이 advisory lock을 쥐고 있어서 재조회가 그 세션이 끝날 때까지 기다리는지 실측 확인. 확인되면 "잠금 하의 부재 = 저장 안 됨" 규칙을 확정한다.

## 미정
- 레코드 버전 값(현재 3) — R01 확인.
- W04 live controller, dispatch·worker 소유권 fencing — 해당 단계에서 추가.
