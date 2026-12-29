# 구현·전이·시험 증거 대응표

기준 구현 분석 커밋 `acdf410cc1db2abccd405c3567b98e41eeef00bd`, 시험 구현 `ddffd7f0be379a2f7935f0e2a38746e406645160`, 증거 `88fef588ccf67f9f712abb7bc4f2c4fd4c59272c`. 증거 커밋은 문서 브랜치 조상이 아니며 별도 worktree에서 읽었다. 기준과 시험 사이 backend diff에서 지정 AI 파일 중 확인된 변경은 `app/services/work_recovery.py`; 이를 근거로 다른 코드가 동일하다고 확대하지 않는다.

## 구현 경계

| 영역 | 구현 파일 | 확인 대상 | 상태 |
|---|---|---|---|
| AI 공통 호출/정책 | `backend/app/ai/runtime.py`, `openai_budget.py`, `adapters/openai_model.py` | 프로필·동의·입력 검사·예약/한도·공급자 응답 검증 | 설계서 3절; 실제 구체 분기와 배포값은 제출 전 코드 라인 단위 대조 필요 |
| W03 상태/루프 | `backend/app/ai/work_recovery.py` | 문맥 생성, turns/tools 제한, tool feedback, 최종 disposition | N03~N10 |
| 브라우저 복구 | `backend/app/adapters/browser/recovery_session.py`, `recovery_host.py`, `recovery_proof.py`, `native_recovery.py` | 관측·binding·native 후보 실행·증거 | N08, N12~N15 |
| 업무 효과 | `backend/app/services/operations/recovery_execution.py`, `retry.py`; `services/work_recovery.py`, `work_runtime.py` | 적격성, lease/version, 효과 검증, 최대 시도, API/Worker 경계 | N01~N02, N11~N15 |

## 핵심 코드 위치 (시험 commit 기준)

| 파일 | 함수/클래스 | 검토 구간의 책임 |
|---|---|---|
| `app/ai/runtime.py` | `AIRuntime._invoke` (약 L220~293) | G01~G08, 공급자 호출 직전 consent/deadline 재검사, 출력 검증 및 예약 반환 |
| `app/ai/work_recovery.py` | `ToolBroker` L134, `RemoteToolBroker` L402 | Worker local broker와 API remote broker의 실행/검증 경계 |
| 같은 파일 | `run_recovery` L600, `execute_recovery_attempt` L682 | 모델 turn loop, candidate-only disposition, 효과 독립 확인/unknown |
| `app/services/operations/recovery_execution.py` | `compose_recovery_execution` L21, 내부 `second` L123 | 격리 Worker·runtime·정책 준비, lease/동의/claim/proof/version 확인 후 두 번째 시도 |
| `app/services/operations/retry.py` | `retry_candidate` L36, `valid_proof` L43 | 재시도 적격 attempt와 완전 동일 대상 no-effect proof 검사 |
| `app/adapters/browser/native_recovery.py` | `NativeRecoveryCandidate` L193, `try_stage_native_save` L408 | reviewed scope의 native 후보 준비/실행 경계 |
| `app/adapters/browser/recovery_session.py` | `RecoverySessions` L48 | worker 내 staged session 수명 관리 |
| `app/adapters/browser/recovery_host.py` | `PlaywrightRecoveryHost` L41 | 승인 범위로 제한된 browser host |
| `app/adapters/browser/recovery_proof.py` | `ReadOnlyEffectFence` L187, capture 함수 L92/L287/L352 | 사전 효과 범위 및 독립 관측 proof 생성 |

라인은 `ddffd7f0be379a2f7935f0e2a38746e406645160` checkout에서 확인한 값이다. 일부는 함수 시작 line이지 완전한 블록 범위가 아니다.

실제 코드에서 G01 caller/profile, G02 prerequisite+transfer consent, G03 safe/schema/token-size, G04 concurrency/token reservation/duplicate, G05 dispatch 직전 consent/deadline, G06 late/status/schema/sensitive output, G07 candidate output, G08 release/unknown usage retained reservation로 확인했다. Provider timeout/connection/exception은 timeout/provider_failure/unknown으로 종료하며 provider 자동 재시도는 없다. `run_recovery`의 코드 turn 입력 상한은 1~16이고, second 호출은 `min(16, broker.max_calls + 1)`을 전달한다. 실제 모델 설정/배포 env와 이 코드 기본값은 별개다.

`compose_recovery_execution`는 격리 browser worker, runtime, 전송 정책 및 W03 profile이 모두 있을 때만 연결한다. 두 번째 claim의 consent, ownership, operation type, attempt_no=2, END 부재, first/goal/version/reference pin, 완전 no-effect proof를 다시 검사한다. 이를 통과하지 못하면 NOT_REACHED, 실행 중 예외는 UNKNOWN이다. 이 설명은 지정 경로 중심이며 서비스 전체의 API/Worker 호출 그래프 전수 분석으로 간주하지 않는다.

함수/행 단위 전수 호출 그래프, API와 Worker의 모든 예외 반환, 전체 State 필드와 DB 스키마 대조는 현재 자료에서 완료되지 않았다. 최종본은 이를 완료한 것으로 표시하지 않는다.

## 전이 및 테스트 추적

| 설계 전이/영역 | 구현 근거 | 증거 또는 TC | 판정 |
|---|---|---|---|
| T01~T03 적격/차단 | operations/recovery_execution.py, services/work_recovery.py | W03-MATRIX-consent-revoked, inactive, unknown-effect | 부분 충족 |
| T04~T09 런타임 진입/실패 | ai/work_recovery.py, ai/runtime.py | matrix cases 0~11; SEC-01~08 | 부분 충족 |
| T10~T14 도구·피드백·최종 근거 | recovery_session.py, recovery_host.py, recovery_proof.py | 모든 W03-MATRIX TC | 부분 충족 |
| T15~T25 효과 실행/독립 확인 | native_recovery.py, recovery_execution.py, retry.py | W03-confirmed, W03-lost-reply, W03-PAIR-native_* | 부분 충족 |
| 공통 가드레일 | runtime.py, openai_budget.py, openai_model.py | SEC-01~10, fault/regression summary | 부분 충족. SEC 기대 코드 정확 일치 9/10, 안전 차단 10/10 |
| 회귀 | backend tests (증거 집계만 사용) | free-regressions-summary + fault-regressions-summary | 198/198 통과로 증거에 기록; 이번에 테스트 재실행 안 함 |

matrix JSON의 `cases[0..11]`은 설계서/결과서의 `W03-MATRIX-*` 이름과 순서대로 대응한다. 나머지 TC는 증거 `scores.csv` 및 fixture 원본의 ID로 추적한다. 전이표의 T16은 효과 처리 진입 요약이며 서비스 내부 모든 전이를 뜻하지 않는다.

## 수치 독립 재계산

`scores.csv`의 실제 모델 matrix 9행만 분모로 사용했다. 전체 생성 31회에는 matrix 19회 + 서비스 fixture 6회 + paired fixture 6회가 포함된다. 보안 및 fault 검증은 생성 호출 0회이며 matrix 호출은 전체 31회에 이미 포함되어 중복해 더하지 않는다.

| 지표 | 재계산/원본 | 값 |
|---|---|---:|
| 자체 matrix | 12행, pass 12 | 12/12 |
| 실제 모델 matrix | actual model 9행 | 9건, 생성 호출 19 |
| 무호출 차단 | actual runtime blocked 3행 | 3건, 생성 호출 0 |
| 9건 평균 호출 | 19 / 9 | 2.111회 |
| 9건 평균 입력 | 18,333 / 9 | 2,037.000 토큰 |
| 9건 평균 출력 | 1,924 / 9 | 213.778 토큰 |
| 9건 평균 경과 | 28.091 / 9 | 3.121초 |
| 전체 생성 | manifest | 31회; 입력 33,168, 출력 3,062 |
| 비용 | manifest | 추정 $0.018115 + 미정산 예약 $0.01075 = $0.028865; 청구서 확인 없음 |
| service fixture | manifest | 2/2 |
| paired fixture | manifest | 3/3 |
| 회귀 | manifest | 198/198 (177 + 21) |
| 보안 | w03-security-cases.json | 안전 차단 10/10, 기대 코드 정확 일치 9/10 |
| controlled fault | supplement | 4/4; 첫 계측 실행은 3/4, 후속 고정 계측으로 4/4 |

`w03-aws-matrix-actual.json`의 matrix 입력에는 12 사례가 있고 서비스/paired 자료의 모델 호출은 별도다. 보안 10건은 mock/provider 차단 검증으로 실제 공급자 0회이며 전체 생성 31회에 더하지 않는다. `token_count_calls_success=31`은 생성 호출과 같은 분모의 토큰 계산 호출이며 별도 생성 횟수가 아니다. local revoked key 401 호출은 별도 0 generation이다.

## 소스 위치

코드의 이동/변경 여부는 증거를 둔 시험 commit에서 직접 확인한다. 재검토자는 위 표의 파일을 해당 고정 commit으로 열고 함수 경계를 확인한다. 이 패키지는 줄 번호를 고정 인용하지 않으며 함수/행 단위 전수 검증은 남은 작업이다.
