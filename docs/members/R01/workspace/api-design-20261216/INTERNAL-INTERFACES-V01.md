# 내부 인터페이스 V01 — 후보

기능별 계약의 출처는 FUNCTION-IO-V03 및 REQUEST-DATA-FLOWS-V02. 아래는 요청별 호출 그룹이며 실제 모듈 경계는 LR 책임 기준. 조건별 계약이 일반 입력 후보보다 우선한다.

| 요청 | 호출 단계 및 기능 | 결과 |
|---|---|---|
| Q01 | proof:NF001 → account:NF007 → create:NF002 → restore:NF003 → session:NF004 | 자체 세션 또는 인증/계정 처리 결과 |
| Q02 | read:NF007 | 인가 계정 조회 결과 |
| Q03 | revoke:NF008 → cleanup:NF054 | 세션 무효화 및 정리 결과 |
| Q04 | edit:NF013 → create:NF010 → draft:NF014 → latest:NF015 → import:NF023 | 편집 내용 또는 저장 결과 및 확보된 식별 |
| Q05 | choose: → list:NF011 → snapshot:NF012 → last:NF072,NF073 | 목록/저장본/마지막 관측 중 선택 결과 |
| Q06 | choose: → add:NF019 → change:NF020 → remove:NF021 | 자료 참조 변경 결과 |
| Q07 | conflict:NF066 → snapshot:NF017 → lesson:NF018 | 본 삭제 또는 레슨 폐기 결과 |
| Q08 | evidence:NF072,NF012 → compare:NF022 | 저장 확인 또는 미확인 |
| Q09 | choose: → list:NF024 → support:NF025 → reference:NF026 | 지원 목록/조건/규격 중 선택 결과 |
| Q10 | goal:NF031 → support:NF025,NF032 → reference:NF026 → kind: → latest:NF012,NF033 → supplement:NF037 → convert:NF034 → validate:NF035 → target:NF047 → compare:NF046,NF038 → proposal:NF039 → deficiency:NF035,NF036,NF039,NF069,NF074 | 미리보기·준비 상태 또는 부족 대상별 조치 |
| Q11 | need:NF041 → local:NF042 → account:NF044 → permission:NF048 → ask:NF043 | 인증 필요/이용/권한 판정 및 조치 |
| Q12 | support:NF025,NF026 → choose: → list:NF045 → detail:NF046 → identify:NF047 → last:NF073 | 허용 관측 및 식별 결과 |
| Q13 | scope:NF040 → conditions:NF049,NF035,NF025,NF026 → existing:NF072 → accept:NF062,NF071 → recheck:NF049 → start:NF063 → create:NF050 → update:NF051 → delete:NF052 → refresh:NF053 → attempt:NF064,NF071 → observe:NF046,NF047 → judge:NF057,NF058,NF059,NF060,NF061 → apply:NF016 → unknown_effect:NF069 → no_attempt:NF064,NF069 → cleanup:NF054 → end:NF065,NF071 → result:NF067,NF068,NF070 → result_uncertain:NF067,NF068,NF070 → read_failed:NF069,NF060 → handoff:NF071 | 수락 및 조회 근거; 별도 개별/집계 결과 |
| Q14 | records:NF072,NF066 → result:NF067,NF068 | 진행 또는 종료 또는 불명 |
| Q15 | past:NF072 → support:NF025,NF026 → observe:NF046,NF047 → judge:NF057,NF058,NF059,NF060,NF061 → apply:NF016 → last:NF073 → cleanup:NF054 | 새 관측 및 동기화 결과, 과거 인과 독립 |
| Q16 | conflict:NF066 → retire:NF009,NF018,NF008 → cleanup:NF054 | 폐기 및 정리 결과 |
| S01 | reference:NF026 → observe:NF027 → compare:NF028 → candidate:NF029 → incident:NF074,NF075 | 규격 비교/후보 및 운영 알림 결과 |
| S02 | cleanup:NF054 | 자체 자원 정리 결과 |

## 조건별 계약

### D01 Q13.accept/handoff/attempt/end
- 기능: NF071
- 조건: 해당 사실 발생 후
- 입력: 기록 유형; 해당 시점 실제 사실; 관련 요청·목표 연결
- 출력: 기록 성공/실패/불명; 확보된 기록 참조
- 제한: 수락=수락 사실; handoff=실제 응답 전달 사실; attempt=시도 여부 및 근거; end=종료 및 독립 결과. 미래 사실 금지.

### D02 Q07/Q16.conflict
- 기능: NF066
- 조건: 삭제·폐기 전
- 입력: 인가된 계정/레슨/본 범위; 현재 수락 업무 및 효과 범위
- 출력: 충돌 범위 또는 불명
- 제한: 개별 work_lookup 불필요. 조회 결과만으로 배제 보장 금지; 변경 시 원자 보호.

### D03 Q10→Q13
- 기능: NF039/NF040/NF049
- 조건: 변경 준비 및 수락 전
- 입력: 확정 최신본·자료 기준; Reference 기준; 고정 후보 및 출처; 목표·대상·영향; 명시 승인
- 출력: 동일 범위 검증 결과
- 제한: 서버에서 승인 대상과 실제 후보의 동일성 확인; 연결 불가 또는 실질 변경 시 수락 금지/재승인. 보존·전달 방식 미결.

### D04 Q13.judge
- 기능: NF057/NF058/NF059/NF060/NF061
- 조건: 조회 목적
- 입력: 허용 조회 범위; 관측 사실; 목표
- 출력: 조회 목표 결과; 관측 불확실 범위
- 제한: 변경 승인 비교·쓰기 인과·반영본 변경은 해당 없음; NF016 금지.

### D05 Q13.no_attempt/end/result
- 기능: NF064/NF065/NF067
- 조건: 미시도 확인
- 입력: 수락 목표; 미시도 근거; 중단 이유; 정리 결과
- 출력: 미시도 결과; 종료 판정
- 제한: 실행 반환·외부 효과·저장 결과는 해당 없음; 미시도 불명은 미시도로 확정 금지.

### D06 Q13.unknown_effect/read_failed
- 기능: NF069/NF065
- 조건: 관측 불가 또는 결과 불충분
- 입력: 목표; 시도 여부 및 확보된 근거; 관측 실패 이유
- 출력: 효과 불명 또는 조회 실패 결과; 영향 범위
- 제한: NF069 분류 결과를 종료에 전달; 조회 실패를 쓰기 효과 불명으로 분류 금지.

### D07 Q15.judge/apply
- 기능: NF059/NF061/NF016
- 조건: 새 관측 요청
- 입력: 현재 정확 대상 관측; 기존 반영본 및 기준; 과거 시도 근거(있을 때)
- 출력: 현재 확인 범위; 과거 인과 판정(독립)
- 제한: 현재 확인 범위는 과거 인과 불명이어도 동기화 가능; 과거 종료 불변.

### D08 Q14.records/result
- 기능: NF066/NF067/NF068
- 조건: 인가된 업무 조회
- 입력: 조회 근거; 실제 활성 상태 또는 기존 기록
- 출력: 진행 상태 또는 종료 결과 또는 불명
- 제한: 진행 중에는 종료·효과·저장 결과 요구 금지; 확보된 사실만 제공.

### D09 Q04.create/Q08.evidence
- 기능: NF010/NF022
- 조건: 저장 응답 불명
- 입력: 기존 저장 시도 연결 근거(있을 때); 인가된 저장 대상 및 현재 상태
- 출력: 확인 또는 미확인
- 제한: 연결 불가 시 미확인; ID 생성 주체 미결; 값 일치만으로 특정 저장 성공 단정 금지.

### D10 Q10.deficiency
- 기능: NF033/NF035/NF036/NF069/NF074
- 조건: 부족 또는 결함
- 입력: 실제 부족 대상; 발생 단계; 해결 주체; 가능한 후보
- 출력: 구체 입력/선택/승인/권한 조치 또는 시스템 차단
- 제한: 시스템 매핑 결함은 사용자 입력 요구 금지; 가능한 미리보기 유지.

### D11 Q01.account
- 기능: NF007
- 조건: Google 증거 검증 성공
- 입력: 검증된 Google 신원
- 출력: 활성/폐기/부재/불명 계정
- 제한: 로그인 전 일반 자체 세션 인가 요구 금지; 신원 범위 제한 조회.

### D12 Q12.list/detail/identify
- 기능: NF045/NF046/NF047
- 조건: 허용 외부 관측
- 입력: 경로 허용; 조회 범위; 대상 후보 또는 정확 대상
- 출력: 관측값; 대상 식별 근거
- 제한: 상세 대상 필요 시 허용 발견 후 정확 식별 및 대상 권한 확인; 목록은 개별 대상 선택을 강제하지 않음.

### D13 Q13/Q15.apply
- 기능: NF016
- 조건: 확인 범위 존재
- 입력: 소유 레슨 식별; 정확 외부 대상; 확인 범위 및 근거; 현재 변경 기준
- 출력: 저장 성공/충돌/실패/불명
- 제한: 동일 대상 연결 및 V10 표현 가능 확인; 상충 범위 제외; 이전 확인값 보호.

### D14 Q11/access
- 기능: NF042/NF044/NF048
- 조건: 인증 필요 경로
- 입력: 인증 필요 조건; 비밀 제외 로컬 이용 근거
- 출력: 이용 가능 및 권한 판정
- 제한: 외부 인증 비밀 서버 전달·저장 금지; 실제 연결 미검증으로 인증 필요 실행 비활성.

### D15 Q13.handoff
- 기능: NF071
- 조건: 내구성 수락 이후
- 입력: 수락 사실; 조회 근거
- 출력: 응답 전달 결과(독립)
- 제한: 응답 전달은 호출자 경계의 행위; NF071은 발생 사실 기록만; 전달 실패로 수락 취소 또는 재실행 금지.

### D16 전체
- 기능: NF067/NF068/NF070
- 조건: 요청 종료 또는 상태 응답
- 입력: 해당 요청에서 확보된 사실
- 출력: 요청별 결과 투영
- 제한: 미생성 출력 요구 금지; 응답 전달·기록·실제 결과 독립.

보류 NF030/NF056 제외. 공통 하위 흐름 및 실제 호출 순서는 제어 그래프 정본 참조. 개별 모듈 타입 계약과 DB 스키마 연결은 후속.
