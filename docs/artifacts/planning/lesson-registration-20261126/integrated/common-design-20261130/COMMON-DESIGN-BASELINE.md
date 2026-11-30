# 공통 설계 착수 기준선 v1.0 — 2026-11-30

**상태:** R01 지시·회의 결정 반영 / 공동 확인 대기 / TASK-058 상세 설계 착수 후보 / 실제 외부 실행 mock-only. 기존 main·코드·TASK 변경 없음.

## 팀원 공통 읽기 순서

**이 문서 → [TERM-DELTA.md](TERM-DELTA.md) → [TEAM-HANDOFF.md](TEAM-HANDOFF.md)의 본인 항목 → 해당 IF 계약·고정 출처.** machine 정본 후보는 [common-design-baseline.json](common-design-baseline.json), 개별 ID 검토 분배는 [term-review-assignments.json](term-review-assignments.json). 예전 여러 버전에서 스스로 정책을 골라내지 않는다.

D01~D06의 사용자 전달 결정과 직접 충돌하는 과거 범위·보존·삭제·확장만 대체한다. 기타 기존 승인 기준 유지. D09 및 I/새 용어·경계는 팀 확인 전 합의 후보. 상세 물리 설계/실제 외부 실행/코드 수정 권한을 부여하지 않는다.

## 결정
| ID | 상태 | 항목 | 기준 | 기존 영향 |
| --- | --- | --- | --- | --- |
| D01 | 회의 결정 | 1차 범위 | 개인 음악 레슨 강사 식별, 내부 레슨 임시저장·확정 저장·등록 정보 조회/수정/삭제, 외부 최초/추가 등록·수정·갱신·삭제·심사/상태 조회 및 후속 대응. 플랫폼별 지원과 실제 허용은 별도. | SC-01~03,05~08; SF-01~07 |
| D02 | R01 지시 | 전체 버전 보존 | 확정 저장된 레슨 전체 버전을 보존한다. 과도한 관리 부담이 입증되면 최신본+이전 최대 5개 대안 검토; 자동 축소 금지, R01 결정 필요. 권리 삭제·법적 보존 제한 우선. | SC-04; R13-07; DB V5.1 최신본만; B.SAVE_NEW/B.SAVE_EXISTING |
| D03 | 회의 결정 | 내부 임시저장 | 확정 저장 버전과 편집 중 임시저장본을 구별한다. 임시저장은 외부 임시저장/등록/확정 저장이 아니다. | SC-04; OBJ.NEW_EDIT/OBJ.EXISTING_EDIT; SW-04~08,35 |
| D04 | 회의 결정 | 외부 삭제 | 1차 제품 목표 추가. 정확 기존 대상·소유/권한·삭제 승인·허용 경로·독립 효과 확인 필요. 내부 삭제/연결 해제/비공개/모집 중단/원복은 서로 다른 효과. | SC-02,07,08; UA-230 |
| D05 | 회의 결정 및 R01 지시 | 2차 조건부 | 관리 공고 상태 자동 조회와 관리 대상에 연결된 수강생 신청 조회를 조건부 2차 목표로 고려. 신청·상담 관리 전체는 별도 검토. 학생 직접 이용·신청 처리·응답·수정·결제/정산은 1차 제외 및 별도 승인 전 미채택. | SC-08; R13-11; UA-234~255 |
| D06 | 회의 결정 | 오류 상세 | 사용자 스토리 구체화 후 예상 오류·Auto-healing 상세화. 지금은 불변 안전 조건만 합의. | SC-07; ERROR |
| D07 | 기존 유지 | 설계/구현/실제 허용 분리 | 7개 플랫폼 설계 및 12/8 크몽 최초 등록 MVP 기존 목표 유지. 실제 외부 접근/쓰기/자격증명 취급은 mock-only. 회의는 실제 계정 접근 또는 실행 승인 아님. | SC-03,05,06; TASK-048~054 |
| D08 | 기존 유지 | 주체 | S.HUMAN, SYS.CHAJAYOU, SYS.EXTERNAL_PLATFORM만 실제 주체 종류. 강사/운영자/대리인은 역할 관계, 계정은 객체, 인증·권한은 문맥/판정. 에이전트는 내부 구성 요소. | R13-01 |
| D09 | 공동 확인 후보 | 이력 열람 UX | 버전 목록/특정 저장본 열람을 설계 후보로 제안. 보존 결정과 별개로 R01/R04 확인. 전체 이력 다운로드·이전본 복원은 별도 승인 전 미채택. | UA-223, UA-267; R13-10 |
| D10 | 기존 유지 | 관리 연결 | 동일 레슨과 정확 외부 관리 대상 1:N 유지. 동일 외부 계정의 활성 연결 한 명 제한은 기존 권장 후보, 확정 아님. 공유 프로필의 다른 레슨 영향 검사. | DB V5.1 source_object_decision; R13-06 |

7개 플랫폼 기존 44행 유지 + 외부 삭제 7행 + 조건부 공고/신청 자동 읽기 14행 = 65 설계 행, 실제 실행 허용 0. 모든 플랫폼 삭제/수정/갱신 지원을 주장하지 않는다. 12/8 MVP 범위 자동 확대 없음.

## 공통 불변 조건 (공동 확인 대상)
| ID | 영역 | 공통 조건 | 협의 |
| --- | --- | --- | --- |
| I01 | 범위 | 1차/2차/지원보류/미채택, 구현 순서, 실제 실행 허용을 독립 표시. 근거 불명 실제 외부 차단. | R01/R05 |
| I02 | 용어 | 주체·객체·값·관계·문맥·동작·상태·판정 분리. 정확 개념 ID와 인스턴스 식별. 역할/권한과 주체 ID 혼합 금지. | 전원 |
| I03 | 대상 | owner·외부 계정·대상 subtype/id/parent/scope 확인. 신규 생성 슬롯과 기존 대상 구별. 반복 항목 위치와 ID 구별. | R02/R03/R05 |
| I04 | 버전 | lesson_id 안정; 확정 버전 불변; 최신 참조 원자 갱신; 임시저장 편집과 확정 버전 및 승인 고정값 분리. | R02/R03/R04 |
| I05 | 보존 | 전체 확정 버전 기본. 이전5 fallback 미활성. 승인값/근거·권리 삭제/보존 제한 별도; 자료 중복 저장 방식 위임. | R02/R03 |
| I06 | 내외부 분리 | 내부 저장/삭제/연결 해제와 외부 변경/삭제 독립. 외부 삭제도 내부 원본 삭제 아님. | 전원 |
| I07 | 승인 | 정보 승인과 실행 승인 구별. 수락된 정확 목표·대상·입력 버전·범위·규칙 고정. 범위 변경은 새 준비/승인. | R02/R03/R04/R05 |
| I08 | 명령 | 동일 owner+kind+target+key+payload 의미 동일은 결과 확인, 다르면 충돌. 지연 반영 가능하면 미반영 확정 금지. | R02/R03 |
| I09 | 외부 효과 | 효과 범위별 예약/격리. 성공·불명 동일 효과 재쓰기 금지. 미발생 및 지연 반영 불가 근거 뒤에만 허용 새 준비/승인/재진행. | R03/R05 |
| I10 | 결과 | 실행 종료≠성공, 조회 종료≠새 관측 성공, 접수≠공개/승인. 관측·효과 판정·최신 표시 분리. 빈 결과/부재/권한 거절/실패 구별. | R03/R04/R05 |
| I11 | 부분 성공 | 목표별 효과 기록; 성공 보존; 문제 영향 범위만 보류; 독립 목표 계속 가능; 전체 종료는 수락 목표 종료 조건으로 판단. | R03/R04/R05 |
| I12 | 인증 | 공식 경로·필요 사용자 직접 인증/동의/선행 절차. 외부 비밀번호/OTP 원문 차자유 저장·로그·URL 금지. owner/generation/expiry/single-use grant, 세션 격리; 차단과 폐기 구별. | R03/R04/R05 |
| I13 | 세션 유지 | 1차 업무 세션 임시 사용 후 폐기. 2차 지속 인증은 공식 허용, 최소 권한, 동의/철회, 보존, 격리, 폐기 검증 전 비활성. 기술 가능성만으로 허용 아님. | R01/R03/R05 |
| I14 | 복구 | 승인 범위 내 안전 복구만. 인증/정책 우회, 승인값 임의 변경, 불명 효과 재쓰기 금지. 오류 코드/재시도 방식은 상세 위임. | R03/R05 |
| I15 | 개인정보/운영 | 2차 신청 조회는 정확 관리 대상 및 최소 필요 데이터. 신청 처리/응답 금지. 내부 운영 기준 미달 알림 별도; 관리자 강제 대기 없음. | R01/R02/R03/R05 |
| I16 | 변경 | 공유 경계는 제공자·모든 소비자 합의 기록. 범위/공통 의미/불변 조건 변경만 R01 검토. 담당 내부 변경 자율. 기존 증거/ID 보존. | 전원 |

## 대표 논리 흐름

기존 36 시스템 업무와 신규 결정 연결. 아래는 참조 흐름, 실행/전수 의미 검증 완료 아님. 세부 원자 동작·화면·오류 분기는 담당자 설계.
### FLO-01 임시저장·확정 저장 (P1)
신규/기존 편집 요청→편집 생성→자료 수신/추출/편집→필요시 ACT.CD_REQUEST_INTERNAL_DRAFT_SAVE / ACT.CD_PERSIST_INTERNAL_DRAFT→재접속 본인 확인/초안 조회→B.SAVE_NEW_REQUEST/B.SAVE_EXISTING_REQUEST→수신→B.SAVE_NEW/B.SAVE_EXISTING→동일 요청 결과 확인

- 완료: 최초/새 확정 버전과 최신 참조; 임시저장은 확정본 미변경
- 필수 분기: 누락→보완, 버전 충돌→재조회/재편집, 결과 불명→같은 요청 확인
- 기존 업무: SW-01, SW-02, SW-04, SW-05, SW-06, SW-07, SW-35

### FLO-02 레슨 조회·수정·이력·내부 삭제 (P1)
B.READ_LESSON→필요시 FLO-01; D09 후보 버전 목록→특정 버전 조회; 삭제 요청→영향 확인→명시 승인→B.DELETE_LESSON

- 완료: 정확 최신본/보존 이력, 관리 종료만
- 필수 분기: 보존/권리/진행 업무 경합, 외부 자동 삭제 금지, 일반 이력 다운로드·복원 미채택
- 기존 업무: SW-03, SW-06, SW-07, SW-08, SW-35, SW-36

### FLO-03 외부 최초/추가 등록·수정·갱신 (P1_BLOCKED_EXTERNAL)
B.PREPARE_REQUEST→정확 goal/입력안 생성·검증/보완→필요 외부 직접 인증·대상/지원 확인→정보/실행 승인→B.ACCEPT_EXECUTION→효과 예약·mock 실행→독립 읽기/관측→B.JUDGE_EFFECT→결과→세션 정리

- 완료: 정확 승인된 목표별 효과; 접수와 공개/승인 분리
- 필수 분기: 누락/권한/대상 불명 보완·보류, 부분 성공 유지, 효과 불명 조회만, 실제 차단
- 기존 업무: SW-09, SW-10, SW-11, SW-12, SW-13, SW-14, SW-15, SW-16, SW-17, SW-18, SW-19, SW-20, SW-21, SW-22, SW-23, SW-24, SW-25, SW-26, SW-27, SW-28, SW-29, SW-34

### FLO-04 외부 공고 삭제 (P1_BLOCKED_EXTERNAL)
ACT.CD_REQUEST_EXTERNAL_DELETE→B.CREATE_GOAL→ACT.CD_ASSESS_DELETE_SCOPE→정확 대상/공유 영향/권한/삭제 승인→수락·효과 예약→ACT.CD_DISPATCH_APPROVED_DELETE→외부 mock 처리→독立 관측→ACT.CD_ASSESS_DELETE_EFFECT→결과/정리

- 완료: 정확 삭제 확인 또는 미발생/불명; 내부 원본 독립
- 필수 분기: 404 단독 성공 금지, 비공개/모집 중단 대체 금지, 불명 재삭제 금지
- 기존 업무: SW-09, SW-10, SW-17, SW-21, SW-22, SW-23, SW-24, SW-28, SW-29, SW-34

### FLO-05 수동 조회·결과·후속 (P1_BLOCKED_EXTERNAL)
B.REQUEST_STATUS_READ→정확 계정/대상·허용 확인→읽기→독립 관측 기록→효과/품질 판정→결과 제공→불명 B.REQUEST_EFFECT_READ 또는 잔여 업무 새 준비/승인

- 완료: 최신 관측/마지막 관측 시점/실패 구별
- 필수 분기: 조회 실패가 과거 결과를 덮지 않음; 성공·불명 재쓰기 금지
- 기존 업무: SW-03, SW-17, SW-28, SW-29, SW-30, SW-31, SW-32, SW-34, SW-35

### FLO-06 조건부 자동 조회/신청 조회 (P2_CONDITIONAL)
설정 의도→ACT.CD_SAVE_MONITOR_CONFIG→별도 동의/권한/공식 허용·보안 검증→ACT.CD_ACTIVATE_MONITOR→ACT.CD_START_MONITOR_RUN→공고/신청 읽기·관측→변화 판정→종료/철회→ACT.CD_STOP_MONITOR_ACCESS→폐기 확인

- 완료: 읽기 관측만, 신청 처리/응답/쓰기 없음
- 필수 분기: P2 비활성; 유지/허용 불명 차단; 개인정보 최소
- 기존 업무: SW-10, SW-15, SW-17, SW-28, SW-30, SW-34

### FLO-07 인증·접근 종료·권리·운영 (P1)
본인/권한 검사→필요 외부 공식 직접 인증→viewer grant 발급/사용→승인 제한/종료/만료 시 접근 차단·폐기 확인; 별도 권리 요청 및 내부 운영 기준 미달 전달

- 완료: 권한 및 정리 근거; 내부 운영 별개
- 필수 분기: 인증/폐기 불명 차단, 우회 금지
- 기존 업무: SW-01, SW-02, SW-14, SW-15, SW-16, SW-33, SW-34, SW-35, SW-36

## 착수·완료 기준

착수: 회의 범위·해당 I/TERM-DELTA 의미 확인, 담당 TASK/경로 합의, IF 제공자/소비자 명확, HOLD 경계 확인. 직접 연결되는 상세 계약만 양자/다자 합의. 나머지 미결정이 독립 영역을 차단하지 않음.

완료: 기획/범위→사용자 행동→시스템 동작→객체/값/상태→DB/API/UI/실행/시험 양방향 추적, 정상/오류/반복/불명/예외 검증, 18 규칙 semantic PASS 근거, 소비자 ACK, 미지원·미결정 표시. 제품 설계 완료와 실제 실행 허용 별도.

## 고정 출처
| ID | 기준 |
| --- | --- |
| SCOPE | [SCOPE](https://github.com/ik-e/chaja-you/blob/4e9e00720a09627fce206432e012a3c96802fedd/docs/artifacts/planning/lesson-registration-20261126/integrated/service-scope-v1.0.json) |
| STORY | [STORY](https://github.com/ik-e/chaja-you/blob/4e9e00720a09627fce206432e012a3c96802fedd/docs/artifacts/planning/lesson-registration-20261126/integrated/v3.1/user-stories.json) |
| WORK | [WORK](https://github.com/ik-e/chaja-you/blob/4e9e00720a09627fce206432e012a3c96802fedd/docs/artifacts/planning/lesson-registration-20261126/integrated/system-work-v1.0.json) |
| STATE | [STATE](https://github.com/ik-e/chaja-you/blob/4e9e00720a09627fce206432e012a3c96802fedd/docs/artifacts/planning/lesson-registration-20261126/integrated/logical-state-v1.0.json) |
| ERROR | [ERROR](https://github.com/ik-e/chaja-you/blob/4e9e00720a09627fce206432e012a3c96802fedd/docs/artifacts/planning/lesson-registration-20261126/integrated/error-response-v1.0.json) |
| PLATFORM | [PLATFORM](https://github.com/ik-e/chaja-you/blob/4e9e00720a09627fce206432e012a3c96802fedd/docs/artifacts/planning/lesson-registration-20261126/integrated/platform-work-v1.0.json) |
| DB | [DB](https://github.com/ik-e/chaja-you/blob/4e9e00720a09627fce206432e012a3c96802fedd/docs/artifacts/planning/lesson-registration-20261126/integrated/db-minimal-v5.json) |
| PHYSICAL | [PHYSICAL](https://github.com/ik-e/chaja-you/blob/4e9e00720a09627fce206432e012a3c96802fedd/docs/artifacts/planning/lesson-registration-20261126/integrated/db-physical-v5.3.json) |
| DEF | [DEF](https://github.com/ik-e/chaja-you/blob/4e9e00720a09627fce206432e012a3c96802fedd/docs/artifacts/planning/lesson-registration-20261126/integrated/subject-normalization-v0.8/term-definition-contracts-v1.2.json) |
| ACT | [ACT](https://github.com/ik-e/chaja-you/blob/4e9e00720a09627fce206432e012a3c96802fedd/docs/artifacts/planning/lesson-registration-20261126/integrated/subject-normalization-v0.8/term-action-contracts-v1.2.json) |
| AXIS | [AXIS](https://github.com/ik-e/chaja-you/blob/4e9e00720a09627fce206432e012a3c96802fedd/docs/artifacts/planning/lesson-registration-20261126/integrated/subject-normalization-v0.8/term-contract-verification-v1.2.json) |
| TRACE | [TRACE](https://github.com/ik-e/chaja-you/blob/4e9e00720a09627fce206432e012a3c96802fedd/docs/artifacts/planning/lesson-registration-20261126/integrated/subject-normalization-v0.8/term-source-trace-v1.2.json) |
| REVIEW | [REVIEW](https://github.com/ik-e/chaja-you/blob/4e9e00720a09627fce206432e012a3c96802fedd/docs/artifacts/planning/lesson-registration-20261126/integrated/subject-normalization-v0.8/term-review-overlay-v1.3.json) |
| RULE | [RULE](https://github.com/ik-e/chaja-you/blob/4e9e00720a09627fce206432e012a3c96802fedd/docs/artifacts/planning/lesson-registration-20261126/integrated/subject-normalization-v0.8/TERM-NORMALIZATION-VALIDATION-V1.1.md) |
| INDEX | [INDEX](https://github.com/ik-e/chaja-you/blob/4e9e00720a09627fce206432e012a3c96802fedd/docs/artifacts/planning/lesson-registration-20261126/integrated/subject-normalization-v0.8/TERM-REVIEW-INDEX-V1.3.md) |
| UA | [UA](https://github.com/ik-e/chaja-you/blob/4e9e00720a09627fce206432e012a3c96802fedd/docs/artifacts/planning/lesson-registration-20261126/integrated/action-candidates-v0.1/action-candidates.json) |
| PORT | [PORT](https://github.com/ik-e/chaja-you/blob/4e9e00720a09627fce206432e012a3c96802fedd/docs/artifacts/design/lesson-registration-20261124/interface-contract-v3.json) |
| DATA | [DATA](https://github.com/ik-e/chaja-you/blob/4e9e00720a09627fce206432e012a3c96802fedd/docs/artifacts/design/lesson-registration-20261124/data-contract-v4.json) |
| IMPL | [IMPL](https://github.com/ik-e/chaja-you/blob/4e9e00720a09627fce206432e012a3c96802fedd/docs/artifacts/design/lesson-registration-20261124/contract-v0.5.json) |
| PLAN | [PLAN](https://github.com/ik-e/chaja-you/blob/4e9e00720a09627fce206432e012a3c96802fedd/docs/artifacts/planning/lesson-registration-20261123/proposal-v1.2.json) |
| R02 | [R02](https://github.com/ik-e/chaja-you/blob/4e9e00720a09627fce206432e012a3c96802fedd/docs/artifacts/planning/lesson-registration-20261126/R02/user-stories-20261127.json) |
| R03 | [R03](https://github.com/ik-e/chaja-you/blob/4e9e00720a09627fce206432e012a3c96802fedd/docs/artifacts/planning/lesson-registration-20261126/R03/user-stories.json) |


[검증 및 미결정](VERIFICATION-AND-OPEN.md). 1123 동작 및 155 정의 원본 전체 데이터 조회·인덱스 생성 완료; 개별 의미 승인 및 실제 흐름 실행 0. 팀 ACK 0.
