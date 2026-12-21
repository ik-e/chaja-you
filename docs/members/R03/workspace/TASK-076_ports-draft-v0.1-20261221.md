# TASK-076 ports 초안 v0.1 (R03 → R05 검토용)

- 작성: 2026-12-21, R03
- 코드: `product/lesson-registration-next/backend/app/ports/`
- 테스트: `backend/tests/r03/test_ports_contract.py`
- 상태: 초안. R05 검토 후 v0.2에서 확정. 구현·실행 근거 아님.

## 공통 규칙
- ports는 표준 라이브러리 + `app.ports`만 import (테스트로 강제). FastAPI·psycopg·boto3·Playwright는 어댑터에만.
- 모든 Protocol은 `runtime_checkable`. R05 fake/실 어댑터는 이 Protocol을 구현.
- **저장 결과 3값** `WriteResult` / `CommitOutcome`: `committed` / `not_committed`(효과 없음이 입증된 경우만) / `unknown`. 값(value)은 committed일 때만.
- 포트를 넘는 데이터에 자격증명·쿠키·presigned URL 저장·원시 브라우저 데이터 없음.
- UoW를 외부 I/O(브라우저·S3·모델·Google) 동안 열어두지 않음.

## 포트 목록
| 파일 | Protocol | 용도 | 비고 |
|---|---|---|---|
| `outcome.py` | `CommitOutcome`, `WriteResult` | 3값 결과 | R05 합의 |
| `types.py` | `Target` = `PlatformList` \| `LinkedDetail` \| `ExternalDetail` \| `CreateTarget`, `Purpose`, `AccountRow`/`LessonRow`/`PlatformRow`/`OperationRow`, `NewOperation` | 공유 값 | 행은 V12 DDL과 1:1, jsonb는 dict |
| `uow.py` | `UnitOfWork`, `UnitOfWorkFactory` | 트랜잭션 + 잠금 | `commit() -> CommitOutcome`; `lock_account`, `lock_owner_file`, `lock_scope` (트랜잭션 범위) |
| `repositories.py` | `AccountRepository`, `LessonRepository`, `PlatformRepository`, `OperationRepository` | V12 4개 테이블 | 낙관적 `expected_version`, 버전 불일치·유니크 충돌은 None/False(예외 아님), 인프라 장애는 `RepositoryUnavailable` |
| `google_proof.py` | `GoogleProofVerifier` | A01 증명 검증 | `valid(sub)` / `invalid` / `unavailable` |
| `storage.py` | `ObjectStorage` | FILE-01 S3 | grant, staging stat/read(고정 version), `promote_final`(불변·덮어쓰기 금지, 재시도 멱등), read URL, S3 정리 목록·삭제 |
| `model_provider.py` | `ModelProvider` | AI 모델 호출 | 제안만; 가드레일·할당량은 R03 `app.ai` |
| `external.py` | `ExternalAccessProbe` | D8 관측 | `AccessObservation`(login_required/login_reachable/account_matches/permission = yes/no/unknown) → 판정은 R03 |
| | `ExternalCommands` | D1 관측 / D4·D5·D6 실행 | `observe()` 읽기 전용, `execute(WriteCommand)` → `AttemptEvidence(effect=confirmed/failed/not_reached/unknown)`; claim 미확인 시 효과 전 중단, 불명 효과 재시도 금지 |
| | `RemoteViewer` | 개입 대기 뷰어 | owner 바인딩·단기 만료, `revoke`(로그아웃/탈퇴 시 전체) |
| | `ProfileStore` | 보존 프로필 | account + platform anchor, `purge`는 지정 생성 세대만(N07) |

## R05 검토 요청 포인트
1. `repositories`: 메서드 목록·반환 규칙(None/False vs 예외)이 구현하기 적절한지. 필요한 조회 추가 요청 환영.
2. `UnitOfWork.commit()`이 COMMIT 중 연결 유실 시 `UNKNOWN`을 돌려주는 방식 가능 여부.
3. 잠금 3종을 `pg_advisory_xact_lock` 등 트랜잭션 범위로 구현 가능 여부, 키 설계.
4. `ObjectStorage.promote_final` 멱등성(기존 동일 final → COMMITTED + facts) 구현 가능 여부.
5. `external.py`의 `ObservationEvidence.status`·`ObservedField.state`를 문자열 대신 Enum으로 고정할지.
6. 스키마명은 `DB_SCHEMA` 설정으로 주입(어댑터 생성자 인자).

## 미정 (v0.2 이후)
- W04 live controller 소유권 조회 포트(새 테이블 없이) — R03 내부 설계 후 필요 시 추가.
- 원격 브라우저 dispatch/작업자 소유권(heartbeat·fencing) 포트.
- 텔레메트리(관측성) 포트 — R01 계측 형식 회신 후.
