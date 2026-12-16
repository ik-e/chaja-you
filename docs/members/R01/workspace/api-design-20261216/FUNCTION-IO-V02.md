# 기능별 논리 I/O 계약 V02 — TASK-071

2026-12-16 · R01 · 설계 후보. V01 및 IO-VERIFICATION-V01의 IV01~16 보완본. [책임 구조](LOGICAL-MODULES.md), [요청 의존 관계](REQUEST-WORK-IO.md), [근거](README.md). 기존 28개 기능과 운영 알림 N1을 상세화한다. 관리자 UI/페이지 제외. 아래는 논리 계약이며 wire/HTTP/DB 변경 확정 아님.

## 공통 데이터 의미 및 타입
| 타입 | 논리 규격 |
|---|---|
| AccountId, PlatformId, RecordId | 양의 정수, DB V10 안전 정수 범위 |
| LessonId | UUID |
| Content, Materials | DB V10 Lesson V09 JSON Schema 참조; 자료 URL 및 대상 포인터 정합 |
| SnapshotKind | draft/latest/applied; 사용자 직접 저장은 draft/latest만 |
| LessonView | 권한 있는 LessonId 및 선택된 저장본/자료/시각 및 대상별 ChangeBasis; SQL NULL과 JSON null 구별 |
| AccountView | 권한 있는 계정 식별/상태/시각; Google 증명 제외 |
| PlatformView | 플랫폼 ID/이름/지원 여부/홈페이지 |
| ReferenceSnapshot | PlatformId, V06.3 규격, 정확한 내용 식별 기준 및 변경 비교 기준; DB version과 구별 |
| TrustedPrincipal, Grant | 서버 검증 사용자 또는 제한된 시스템 주체, 대상/행위/유효 범위; 사용자 임의 주장 불가 |
| GoogleProof, OwnSession | 인증 증명 및 자체 세션의 불투명 참조; 비밀 로그 금지 |
| WorkRef, SessionRef | 작업 및 작업 범위 접속의 불투명 참조; 소유/만료/범위 검사; 영속 인증정보 아님 |
| Target | 플랫폼 및 목적별 URL/식별 대상; 허용된 origin/경로/정확 대상 확인 |
| ChangeBasis | 변경 전 상태를 비교할 논리 기준; 토큰/잠금 방식 미확정, DB version 사용 금지 |
| PreparedInput | 목적/대상, 정확 입력 후보, 규격 기준, 검증 결과, 영향; R04 상세 연계 |
| ApprovalScope | 정확 주체/목적/대상/입력/영향 및 유효 조건; 표현/보존 방식 미확정 |
| AttemptEvidence | 실제 시도 여부, 승인 범위, 관측된 대상 식별정보(확보 시), 관측 사실 및 안전한 근거; 성공 판정 아님 |
| VerifiedEffect | 확인된 효과/범위/내용/외부 참조 및 근거, 또는 미확인/상충/미발생; R05 상세 연계 |
| Evidence | 관측 시각, 대상, 안전한 사실/근거 참조; 인증 비밀/원문 민감정보 제외 |

필수 입력은 기능 목적상 필요한 항목이며 선택은 명시한다. 목적별 조건부 입력(등록 대상 신규, 삭제 입력 없음 등)은 상세 스키마 후속. 결과는 성공 데이터와 실패 분기를 구별하고, 실패 시 안전한 원인/영향/후속 가능 조치를 제공한다. 미시도, 시도 오류, 효과 불명, 저장 불명은 서로 다른 의미다.

## 기능 계약
| ID | 입력 | 정상 출력 | 예외 분기 | 보안/수행 조건 | 상태 영향 |
|---|---|---|---|---|---|
| A1 | GoogleProof | AccountView, OwnSession | 인증 거절/검증 실패/계정 저장 불명 | 증명 비기록; 발급자·대상·만료 검증 | 계정/세션 |
| A2 | TrustedPrincipal, Resource, Action | Grant | 거절/검증 불가 | 서버 검증 주체; 최소 권한 | 없음 |
| A3 | Grant | AccountView | 없음/조회 실패 | 본인 정보만 | 없음 |
| A4 | OwnSession | 차단 결과, 정리 결과 | 이미 종료/차단 불명/정리 실패 | 세션 소유 확인 | 세션 |
| A5 | Grant, 명시 폐기 의사 | 폐기 결과, 정리 결과 | 충돌/실패/불명 | 신원·영향 확인; 외부 삭제 금지 | 계정 |
| L1 | Grant, Content, Materials, draft 또는 latest | LessonView | 입력 오류/실패/커밋 불명 | 소유 및 자료 URL 검증; 최초 본과 원자 생성 | 레슨 |
| L2 | Grant, LessonId 또는 목록 조건, SnapshotKind 선택 | LessonView 또는 목록 | 없음/조회 실패 | 소유 범위 필터 | 없음 |
| L3 | Grant, LessonId, Content, Materials, ChangeBasis | LessonView | 충돌/입력 오류/실패/불명 | 참조 소유·형식 검증 | draft |
| L4 | Grant, LessonId, Content, ChangeBasis | LessonView | 충돌/입력 오류/실패/불명 | 명시 저장; 자료 참조 정합 | latest |
| L5 | Grant, LessonId, SnapshotKind 또는 전체, ChangeBasis | 삭제 결과 | 차단/충돌/실패/불명 | 소유·참조 확인; 전체 삭제 명시, 마지막 본 논리삭제 | 레슨 |
| L6 | 내부 Grant, LessonId, 확인된 효과, ChangeBasis | 반영 결과 | 근거 부족/충돌/실패/불명 | 외부 관측 근거 검증; 미확인 효과 제외 | applied |
| L7 | Grant, LessonId, 자료 URL/대상 참조, 행위, ChangeBasis | 자료 참조 결과 | 제약 위반/충돌/실패/불명 | 허용 URL·소유·파일 제한 | materials |
| P1 | 조회 조건, 필요 시 Grant | PlatformView 목록 | 조회 실패 | 공개 허용 정보만 | 없음 |
| P2 | PlatformId, 목적, 대상 | ReferenceSnapshot | 미지원/규격 없음/불명/실패 | 규격 무결성 및 허용 범위 | 없음 |
| P3 | 시스템 Grant, ReferenceSnapshot, 관측 범위 | 변경 후보/동일, Evidence | 관측 실패/불명 | 외부 HTML 비신뢰; 읽기 권한 | 후보만 |
| P4 | 내부 Grant, PlatformId, 검증 후보, ChangeBasis | ReferenceSnapshot | 거절/충돌/실패/불명 | 적용 권한 미확정; 자동 적용 금지 | reference |
| D1 | Grant, PlatformId, Target, SessionRef, ReferenceSnapshot | 관측 대상/상태, Evidence | 없음/거절/조회 실패/불명 | URL 허용 범위·세션 격리 | 외부 읽기 |
| D2 | Grant, Content, Materials, ReferenceSnapshot, 목적, Target | PreparedInput | 보완 필요/변환 실패/불명 | AI 최소 정보; 외부 명령 무시; 규격 검증 | 없음 |
| D3 | Grant, PreparedInput 또는 삭제 범위, Target, 명시 승인 | ApprovalScope | 거절/재확인 필요 | 정확 대상·입력·영향 고정 | 승인 근거 |
| D4 | 내부 실행 Grant, 수락된 WorkRef, ApprovalScope, PreparedInput, SessionRef | AttemptEvidence | 미시도/시도 오류/효과 불명 | 실행 직전 권한·규격·승인 재검증 | 외부 생성 가능 |
| D5 | 내부 실행 Grant, 수락된 WorkRef, ApprovalScope, PreparedInput, Target, SessionRef | AttemptEvidence | 미시도/시도 오류/효과 불명 | 정확 대상 및 동일 효과 충돌 확인 | 외부 수정 가능 |
| D6 | 내부 실행 Grant, 수락된 WorkRef, ApprovalScope, Target, SessionRef | AttemptEvidence | 미시도/시도 오류/효과 불명 | 삭제 영향 및 정확 대상 확인 | 외부 삭제 가능 |
| D7 | 내부 Grant, Target 또는 확인 가능한 승인 범위, AttemptEvidence(확보 시), 관측 조건, SessionRef | VerifiedEffect | 미발생/부분 확인/미확인/상충/조회 실패 | 허용 조회만; 불명 재쓰기 금지 | 외부 읽기 |
| S1 | Grant, PlatformId, WorkRef, 인증 범위 | SessionRef 또는 인증 상호작용 참조 | 취소/실패/만료 | 격리·직접 인증; 비밀 영속 저장 금지 | 외부 세션 |
| S2 | Grant, SessionRef, WorkRef, 행위 | 유효 SessionRef 및 접속 허용 범위 | 인증 미완료/취소/만료/거절/불명 | 소유·범위·수명 검사 | 필요시 차단 |
| S3 | 제한된 시스템 정리 Grant, SessionRef, 종료 사유 | 차단 및 폐기 결과 | 폐기 실패/불명 | 즉시 사용 차단; 비밀 폐기 | 외부 세션 |
| O1 | 내부 Grant, 사건 유형, 안전한 사실, 연결 참조 | RecordId | 저장 실패/커밋 불명 | 비밀/원문 증명 제외; 자기 기록 재귀 금지 | operations |
| O2 | Grant, 조회 범위, RecordId 선택 | 안전한 기록 목록 | 없음/조회 실패 | 소유 범위 및 민감정보 제거 | 없음 |
| N1 | 제한된 시스템 알림 Grant, 사건 분류, 시각, 영향, 안전한 근거, WorkRef/RecordId 선택 | 전달 확인/실패/불명 | 수신 권한 불가/채널 실패 | 민감정보 제외; 재귀 알림 금지 | 알림 전달만 |

## 요청 제어 계약 (모듈 추가 아님)
- 진입: 요청 목적/대상/입력 및 인증 증명 → 검증된 주체와 정규화된 요청 또는 거절. 로그인 외 보호 요청은 자체 세션 검증으로 TrustedPrincipal 생성; 시스템 요청은 제한된 시스템 신원 사용. 입력 크기/형식/허용값, 인증/인가, 자원 한도 검사.
- 수락: 검증된 요청, 목표별 조건, 필요한 용량 → 수락 범위 및 WorkRef/미수락 사유. 실행 Grant는 수락 목표에 한정. 사용자 승인과 독립. 용량 부족 거절 기본 후보, 큐 미확정.
- 종료/응답: 목표별 결과, 확인 근거, 정리 결과 → 권한 있는 사용자 결과. 수락과 완료 구별; 기록 부재를 미실행으로 단정 금지.
- 인증 상호작용은 활성 작업 범위로 제한. 일반 보완/승인 대기 시 종료 및 별도 요청. 종료 후 외부 인증 재사용 금지.

## 공통 보안 및 운영 대응
| 경계 | 제약 | 위반/실패 대응 |
|---|---|---|
| 사용자→요청 | 인증/인가, 형식·크기·허용값, 요청 제한 | 거절; 중대한/반복적 사건 N1 후보 |
| 모듈→데이터 | 소유/목적별 접근, 민감도별 보호, 필요한 주체만 복호화 | 차단; 보호 실패 N1 후보 |
| AI→도구/외부 데이터 | 비신뢰 입력과 명령 분리, 최소 정보, 도구 범위 및 결과 검증 | 위험 동작 차단; 필요 시 N1 |
| 외부 접속 | 격리, 제한된 제어권, 인증 비저장, 종료 폐기 | 차단; 폐기 실패 N1 |
| 모듈→기록/응답 | 민감정보 제외, 권한별 출력, 기록 사실과 판정 구별 | 기록 실패 별도 처리 및 N1 |
| 시스템→운영자 | 안전한 사건 요약, 수신 권한, 중복 억제 | 전달 실패 별도; 재귀 알림/업무 재실행 금지 |

N1 후보 사건: 핵심 시스템 장애, 확인된 규격 변경, 세션 폐기 실패, 중대한 보안 사건, 기록 실패, 지속 자원 부족. 일반 입력/인증 오류는 사용자 대응. 알림 조건/심각도/채널/중복 억제 구현은 오류 계약에서 확정. 기록 ID가 없어도 알림 가능. 별도 관리자 UI/DB 테이블 없음. 암복호화 기술/키 관리 구현 미확정; 외부 인증정보 영속 저장 금지.

## 정적 검증 및 미결
- 28개 기존 ID + N1 1개, 각 입력/출력/예외/보안/상태 영향 명시. 요청 제어는 별도 공통 계약.
- D2→D3→D4~6→D7→L6 의미 연결, S1/S2→실행 및 S3 종료, O1 실패→N1 (RecordId 선택) 연결. P3→P4 자동 연결 금지.
- G03/G04 자유형식 구조화/외부 가져오기 범위, G07 applied 삭제/부분 효과 표현, G09 규격 반영 권한 미확정. L6 부분 반영은 V09 표현 가능성 확인 전 확정하지 않는다.
- 세부 필드 필수/조건부 스키마, R03~05 실제 계약 대조, 승인/작업 참조 내구성, 오류 코드/프로토콜, 전체 분기 및 부하 검증 후속. 기획/DB/main 변경 없음.

## V02 연결 및 실패 후속 계약
| 검토 | 생산자 → 소비자 | 연결 조건 및 실패 대응 |
|---|---|---|
| IV01 | 요청 경계 → A2 | OwnSession 검증으로 TrustedPrincipal 생성; 실패 시 보호 기능 차단; A1 사전 세션 불필요 |
| IV02 | L2 → L3/4/5/6/7 | 대상별 ChangeBasis 반환; 원자 비교 실패 시 충돌, 신규 생성은 별도 조건 |
| IV03 | P2 → P4 | 규격 내용 비교 기준 반환; DB version 금지; 실제 비교 방식 미확정 |
| IV04 | D2 → 사용자 → D3 | 준비 결과와 정확 입력/규격/영향을 재제공하거나 안전한 참조로 확보; 서버 재검증 실패 시 재준비/재승인; 보존 방식 미확정 |
| IV05 | 요청 수락 → D4/5/6 | WorkRef 및 제한된 실행 Grant, 승인 범위 모두 일치; 미수락 시 실행 금지 |
| IV06 | S1 인증 상호작용 → S2 | 활성 작업 내 인증 완료 확인 후 유효 SessionRef 반환; 취소/만료 시 종료 및 정리 |
| IV07 | D4/5/6 → D7 | 관측된 대상 식별정보 및 승인 범위 연결; 신규 대상 식별 불가 시 불명 |
| IV08 | D7 → L6 | 확인된 효과만 소비; V09 표현 불가한 부분/삭제는 기존 본 유지 후보 및 사실 기록; 정책 미확정 |
| IV09 | 요청 제어 → O1 → O2 | WorkRef 생성, 기록 ID와 구별; 기록 연결 및 조회 권한; 내구성 후속 |
| IV10 | 시스템 사건 → N1 | 제한된 시스템 알림 권한; 사용자 세션/DB 기록 ID 불필요; 전달 실패 별도 |
| IV11 | A4/A5/종료 → S3 | 사용자 권한 상실 후에도 제한된 정리 권한; 외부 쓰기 권한 없음 |
| IV12 | L1/L5 → DB | draft/latest 최초 본 원자 생성; 전체 삭제 명시 및 마지막 본 논리삭제; 외부 삭제 독립 |
| IV13 | O2 → D7 | 과거 근거 일부 유실 시 확인 가능한 범위에서 허용 조회; 연결 불가 시 불명, 재쓰기 금지 |
| IV14 | 요청 제어/O2 → Q14 | 활성 상태 제공 가능 시 별도 표시; 기록만으로 실행 중/미실행 단정 금지 |
| IV15 | P2 → P3 | 공개/허용 관측만; 인증 필요 시 별도 허용 범위 확인; 사용자 세션 임의 사용 금지 |
| IV16 | 신뢰 경계 → 각 기능 | 허용 origin 및 리다이렉트 재검증, 내부 주소 접근 제한, 입력 크기 제한, AI 명령/데이터 분리, 최소 출력; 위반 차단 및 중대 사건 N1 |

## 재검증 범위
IV01~16에 대응하는 연결 규칙을 명시했다. 논리 규칙 존재 및 기능 ID 유지 검증이며 구현 가능성/전체 분기 완전성 통과를 의미하지 않는다. IV03/04/08/09/14의 구체 방식 및 정책, G03/G04/G07/G09, R03~05 실제 계약, 전체 동작 원장 및 부하 검증은 미결. 외부 쓰기/DB/main 변경 없음. 다음은 요청 수락·자원 점유·동시성 설계와 미결 계약 대조.
