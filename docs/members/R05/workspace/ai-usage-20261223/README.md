# AI 사용량 정산: 계약 변경안과 R05 구현 후보 (2026-12-23)

- 근거: R01 12/23 승인. 10분 뒤 예약 최대치로 추정 정산 + 운영자 알림, 실제와 추정 구분, 중복 방지, 나중에 정정, 전달되지 않은 호출은 즉시 해제
- 역할: 정산과 알림은 R03, OpenAI 연결부는 R05
- 상태: 정산 방향과 시험 6가지는 R03 동의(12/23). R03 의견 3가지를 이 문서와 코드에 반영함. R01의 계약 문구 승인 전. R05 부분은 구현과 시험 완료
- 운영 한도 자료는 [AI-LIMITS.md](AI-LIMITS.md)

## 1. 계약 변경안
대상: `AI-RUNTIME-GUARDRAILS-V01.json` 네 곳

### G08 (76번째 줄)
현재
> release admission on actual termination; settle measured usage or retain conservative reservation for unknown usage until reconciliation

변경안
> release admission on actual termination. Measured usage settles at once. A call that certainly never left the service settles at zero at once. Unknown usage keeps its reservation for 10 minutes, then settles once at the reserved maximum as ESTIMATED with an operational incident. A later measured value corrects the estimate once. Estimated and measured usage are never reported as the same kind.

### 함께 고칠 문구
| 위치 | 현재 | 변경안 |
|---|---|---|
| `observability.telemetry` (90번째 줄) | invocation id, agent, safe status, duration, known token/cost usage; no content | invocation id, agent, safe status, duration, known token/cost usage; estimated usage only when marked ESTIMATED; no content |
| `observability.unknown` (91번째 줄) | unknown usage is not zero; reconcile or retain reservation | unknown usage is not zero; retain reservation for 10 minutes, then settle as ESTIMATED (G08) |
| `tests`의 "unknown usage" (135~136번째 줄) | reservation retained until reconciliation | reservation retained for 10 minutes, then settled once as ESTIMATED; a later measured value corrects it once |

### 상태

| 상태 | 언제 | 예약 | 기록 |
|---|---|---|---|
| 실제 | 응답에 사용량이 있음 | 즉시 해제 | 실제 토큰 |
| 미전송 | 요청이 서비스 밖으로 나가지 않은 것이 확실함 | 즉시 해제 | 0 |
| 대기 | 사용량을 모름 | 유지 | 없음 |
| 추정 | 대기 상태로 10분이 지남 | 해제 | 예약 최대치, "추정" 표시 |
| 정정 | 추정한 뒤 실제 값을 알게 됨 | 바뀌지 않음 | 실제 토큰, 추정값과의 차이 |

규칙
- 정산은 다음 AI 호출이 들어올 때 한도 확인 전에 실행합니다. 새 스케줄러, API, DB는 없습니다.
- 호출 번호 하나는 추정 정산도, 정정도 각각 한 번만 합니다. 두 번째부터는 아무 일도 하지 않습니다.
- 알림은 정리 한 번에 하나로 묶고 "AI 사용량 추정 정산"이라는 종류만 보냅니다. 건수와 추정 토큰 합계는 서버 로그에 남깁니다. 알림 구조(`incident.py`의 항목)는 바꾸지 않습니다.
- 알림이 실패해도 정산과 AI 호출은 계속합니다.
- 놓친 호출 1건의 실제 사용량을 조회할 방법이 아직 없어, 정정 기능은 만들어도 당장 부르는 곳이 없습니다.
- 기록이 메모리에만 있어 서버를 다시 켜면 대기와 추정 기록은 사라집니다.

## 2. "전달되지 않음이 확실한 경우"의 기준

| 경우 | 판단 | 이유 |
|---|---|---|
| 남은 시간 없음, 잘못된 호출 이름 | 미전송 | 연결 전에 끝남 |
| 주소를 찾지 못함, 연결 거부, 인증서 확인 실패 | 미전송 | 요청 내용을 보내기 전에 끝남 |
| 400, 401, 429, 500 응답 | 대기 → 추정 | OpenAI에 도착함. 과금 여부를 문서에서 확인하지 못함 |
| 시간 초과, 중간에 끊김 | 대기 → 추정 | 처리됐을 수 있음 |
| 다른 주소로 이동하라는 응답(301, 302, 303, 307, 308) | 대기 → 추정 | 첫 서버에 도착함. 이동한 주소로는 다시 보내지 않음 |

## 3. R05 구현 후보

| 파일 | 내용 |
|---|---|
| `backend/app/adapters/openai_model.py` | 미전송이 확실하면 사용량을 0, 0으로 알림. 나머지는 지금처럼 불명. 주소 이동을 따라가지 않음 |
| `backend/tests/r05/test_openai_usage.py` | 시험 12개. 로컬 서버로 실제 연결을 만들어 확인 |

경로는 `product/lesson-registration-next/` 아래입니다. `ai/runtime.py`는 고치지 않았습니다. 사용량 0을 이미 "아는 값"으로 처리하므로 그대로 즉시 해제됩니다.

## 4. 시험 결과
- 연결 거부 40회: 예약이 쌓이지 않고 계속 호출 가능
- 429 응답 28회: 지금처럼 27회까지 쌓이고 28번째 거절. R03의 정산이 들어가야 풀림
- 미전송 처리를 빼면 관련 시험 2개가, 주소 이동 차단을 빼면 관련 시험 3개가 실패
- 주소 이동(R03이 발견): 고치기 전에는 이미 전달된 호출이 사용량 0으로 처리됐고, 이동한 주소로 API 키도 함께 전송됨. 고친 뒤에는 이동한 주소로 요청이 가지 않고 사용량은 불명
- 백엔드 전체: 1,231개 모두 통과(실패 0)
- 인증서 확인 실패는 코드 기준으로만 분류했고 시험하지 않음. 실제 OpenAI 호출은 하지 않음

## 5. R03 구현에서 확인할 시험
1. 9분 59초에는 유지, 10분에는 정산
2. 같은 호출 번호의 정산과 정정이 각각 한 번만 반영됨
3. 추정 뒤 실제 값이 오면 차이만 정정하고 예약은 다시 줄지 않음
4. 여러 건을 한꺼번에 정산해도 알림은 한 번
5. 알림이 실패해도 AI 호출은 계속됨
6. 동시에 두 호출이 들어와도 중복 정산 없음
