# 원격 로그인 창 화면 크기 변경: 전송 계약 변경안, 구현 후보, 시험 결과 (R05, 2026-12-23)

- 요청: R01 12/23 15:00 "화면 크기 변경 메시지 추가 방향에 동의. 계약 변경안과 구현 후보, 테스트 결과 정리"
- 상태: 변경안은 제안이며 R01 승인 전. 계약 원본은 고치지 않음
- 실제 플랫폼 로그인은 하지 않음. 시험은 모두 로컬에 띄운 가짜 로그인 사이트로 실행

## 왜 필요한가
원격 화면이 1280x800으로 고정이라 휴대폰에서는 약 4분의 1로 줄어 글씨를 읽고 누르기 어렵습니다. 휴대폰 크기를 알려 주면 플랫폼 페이지가 그 폭에 맞춰 다시 배치됩니다.

## 1. 전송 계약 변경안
대상: `REMOTE-BROWSER-TRANSPORT-V01.md`

현재 문장
> Server streams screen frames and accepts bounded mouse/keyboard events only; no arbitrary CDP, shell, navigation commands, clipboard or file transfer.

변경안
> Server streams screen frames and accepts bounded mouse/keyboard events and one bounded screen-size request only; no arbitrary CDP, shell, navigation commands, clipboard or file transfer. A screen-size request carries width and height only, applies to the current connection while user input is open, falls back to the default size when out of bounds, and is rate limited by the server.

메시지 형식: `{"t":"size","w":<숫자>,"h":<숫자>}`

| 항목 | 규칙 |
|---|---|
| 폭 | 320 ~ 1280 |
| 높이 | 240 ~ 800 |
| 범위를 벗어난 숫자 | 기본 크기 1280x800 |
| 숫자가 아닌 값 | 잘못된 메시지로 보고 연결만 끊음. 로그인 대기는 유지 |
| 실제 변경 간격 | 0.5초에 한 번 이하. 그 사이 요청은 마지막 하나만 적용 |

바뀌지 않는 것: W04 응답, 업무 API 수, DB, 접속 허가 방식, 로그 금지 규칙.

## 2. 확인 요청 4가지

| 확인 항목 | 동작 | 시험 |
|---|---|---|
| 화면 크기 제한 | 서버가 범위를 검사하고 벗어나면 기본 크기로 처리 | 경계값과 범위 밖 5가지 |
| 세션 권한 | 현재 연결이 보낸 요청만, 입력이 열려 있을 때만 적용. 대기 중에 연결이 바뀌거나 로그인이 확인되면 버림 | 교체된 연결, 닫힌 입력 |
| 마우스 좌표 정합성 | 새 크기의 화면이 도착하기 전 클릭은 화면에서 보내지 않고, 서버도 변경 대기 중이거나 현재 화면 밖인 좌표를 버림. 누르고 있던 버튼은 클릭이 되지 않게 놓음 | 세로 360x640, 가로 740x360, 컴퓨터 900x700에서 누른 위치와 도착 위치 차이 2px 이내. 옛 화면 기준 클릭 0건 |
| 과도한 변경 요청 | 0.5초에 한 번으로 합치고 같은 크기는 무시. 기존 대기열 256개와 메시지 1,024바이트 제한 유지 | 서로 다른 크기 200개를 한꺼번에 보내도 0.5초당 1회 이하, 마지막 크기로 끝남 |

이번 점검에서 고친 것: 이전 후보에는 변경 횟수 제한이 없었고, 좌표를 현재 크기가 아니라 최대 크기(1280x800)로만 검사했습니다. 로그인이 확인된 뒤 대기 중이던 크기 변경이 적용될 수 있는 틈도 막았습니다.

## 3. 구현 후보

| 파일 | 내용 |
|---|---|
| `backend/app/adapters/browser/viewer.py` | 크기 메시지, 제한, 좌표 검사 |
| `backend/app/adapters/browser/viewer_http.py` | 창 화면: 크기 전달, 터치, 스크롤, 지우기, 종료 문구 |
| `backend/tests/r05/test_remote_viewer_phone.py` | 시험 16개 |

경로는 `product/lesson-registration-next/` 아래입니다.

R01 브랜치에 반영할 때는 병합 대신 위 파일 3개를 그대로 가져오면 됩니다. 두 브랜치의 `viewer.py`, `viewer_http.py`는 main과 동작 코드가 같고 줄바꿈과 import 묶음만 다릅니다.

```
git checkout origin/r05/viewer-mobile-20261223 -- product/lesson-registration-next/backend/app/adapters/browser/viewer.py product/lesson-registration-next/backend/app/adapters/browser/viewer_http.py product/lesson-registration-next/backend/tests/r05/test_remote_viewer_phone.py
```

## 4. 시험 결과

| 기준 코드 | 범위 | 결과 |
|---|---|---|
| main `5dc86613` + 후보 | 백엔드 전체 | 1,075개 통과, 2개 실패 |
| `r01/implementation-20261221` `708660ce` + 파일 3개 | 원격 창 시험 | 70개 통과 |
| `codex/r01-backend-integration-closeout-20261222` `618e3071` + 파일 3개 | 원격 창 시험 | 70개 통과 |

- 실패 2개는 `tests/r03/test_work_expiry.py`이며 후보를 뺀 main에서도 똑같이 실패합니다.
- 간격 제한, 좌표 검사, 버튼 놓기, 연결 확인, 입력 닫힘 확인을 하나씩 빼면 해당 시험이 실패하는 것도 확인했습니다.

## 5. 확인하지 못한 것
- 실제 휴대폰과 휴대폰 키보드 앱. 크롬의 휴대폰 흉내 기능으로만 확인
- 실제 플랫폼 로그인 화면의 휴대폰 폭 배치
- 여러 명이 동시에 쓸 때의 서버 부하. 0.5초는 측정으로 정한 값이 아니라 제안값
- 끌어서 맞추는 퍼즐형 보안문자는 터치로 풀 수 없음(손가락 이동을 스크롤로 처리)
