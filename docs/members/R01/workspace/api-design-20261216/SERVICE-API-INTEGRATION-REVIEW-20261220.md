# 전체 API 통합 검토 — 사용자 검토 전
16개 API 유지 후보, 최종 승인 보류. 원본 stories blob d4e41db3112a3f2e8cd453b7a0684be60e3c8713, DDL blob 644b6676b8fd8c0959771df5975d4643fd6c8c83. 아래는 스토리 목적 수준 정적 분류이며 acceptance 전체 통과 아님.
| US | 분류 |
|---|---|
| US01 | covered |
| US02 | covered |
| US03 | gap |
| US04 | policy |
| US05 | covered |
| US06 | covered |
| US07 | covered |
| US08 | partial |
| US09 | covered |
| US10 | covered |
| US11 | covered |
| US12 | covered |
| US13 | covered |
| US14 | partial |
| US15 | covered |
| US16 | partial |
| US17 | covered |
| US18 | partial |
| US19 | covered |
| US20 | covered |
| US21 | covered |
| US22 | covered |
| US23 | policy |
| US24 | gap |
| US25 | gap |
| US26 | gap |
| US27 | policy |
| US28 | covered |
| US29 | covered |
| US30 | partial |
| US31 | covered |
| US32 | partial |
| US33 | covered |
| US34 | covered |
| US35 | gap |
| US36 | partial |
| US37 | covered |
| US38 | partial |
| US39 | partial |
| US40 | gap |
| US41 | partial |
| US42 | policy |
| US43 | covered |
| US44 | partial |
| US45 | covered |
| US46 | gap |
| US47 | covered |
| US48 | covered |
covered 26, partial 11, policy 4, gap 7. policy는 최신 정책에 따른 축소/위임 후보, gap은 사용자 범위 결정 필요. US03 계정 정보 편집, US24~26 탐색/연결/가져오기, US35 추가 외부 업무, US40 과거 업무 목록, US46 연결 해제/재연결. US42 별도 재확인 제거로 축소. US32 REFRESH 쓰기와 READ 구분 필요. US36 직접 조작은 로그인 외 미정. US18 자유형식 추출 입출력 미정.
## DB 및 연결 결함
- END 첫 참조는 TASK 필수, RESPONSE 첫 참조는 REQUEST 필수. W04 work_ref REQUEST에서 대표 업무 TASK 및 END 추적 규칙 필요. REQUEST 직결 END 불가. 수락 REQUEST/RESPONSE 및 대표 TASK 후보, 하위 TASK 종료와 전체 종료 구분. END append-only, 실패 errors 필수, result는 data.result에 배치. 실제 writer 미검증.
- P01 활성 물리 ID와 applied 역사 ID 불일치: 같은 homepage_url 그룹 확인 후 명시 세대 검증 필요, 자동 대체 금지. W01/W02 필터/대상 ID 의미 사용자 검토 필요.
- W01 target_required 보완 시 target 변경 허용 조건, 준비 후보 supersession 및 승인 원자성 미정.
- W04 work_ref 유실/새 로그인 후 과거 업무 목록 회수 불가(US40), 사용자 범위 결정.
- W02 집계 중복 문구 제거, 목록 상태 동기화 필요.
- L06/L07 applied material pointer 재배치, 외부 삭제 시 배열 index 변경 검증 필요.
- W03 SUCCESS 외부 효과와 DB 반영 구분, END 이후 복구 기록 투영 필요.
## 판정
필요성 16개 후보 유지, 충분성 미확정. 사용자 검토 전 결함 공개. 신규 API/DB/내부 모듈/OpenAPI 변경 없음. 실제 실행 검증 없음.

## 2026-12-20 사용자 결정
I01: platform_id는 플랫폼 자체의 고정 식별자. 레퍼런스 변경으로 API ID 변경 없음. API 결함에서 제외. V11의 세대별 물리 행/불변 제약과 충돌은 DB 통합 검토로 이관, DB 변경 없음. P01/W01/W02/L03/W03 모두 동일 고정 ID 의미 적용. 기존 세대별 ID 선택 문구는 이 결정으로 대체.
