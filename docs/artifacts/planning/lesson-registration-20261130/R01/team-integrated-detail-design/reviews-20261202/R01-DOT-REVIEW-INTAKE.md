# Dot 의견 대조 — R01 / RB-20261202-01

기준 `8d9c667bc293058574bb0aa99f102aa0408d56e4`, 검토 운영 head `5562aca65fb70cbdc2d43cb1d85049659ac003ce`. 사용자 전달 Dot 의견(2026-12-02)과 고정 GitHub 원문 대조. **REVIEW_ONLY / NOT_APPLIED**. 실제 HTTP/PG 실행 없음. 팀 합의 전 기준선 변경 금지.

## RB-R01-008 — DESIGN_FIX — 명령 키 제약 불일치
- 관련: A11/A15/A10, AC02/AC07, TX01B, AT08, IF-01/02/08. R02-001/OG-D1의 과거 영수증 재조회와 관련 있으나 동일 결함은 아님.
- 근거: [DraftSave](https://github.com/ik-e/chaja-you/blob/8d9c667bc293058574bb0aa99f102aa0408d56e4/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/exchange-v03.json#L12747), [A15Path](https://github.com/ik-e/chaja-you/blob/8d9c667bc293058574bb0aa99f102aa0408d56e4/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/exchange-v03.json#L16265), [DDL](https://github.com/ik-e/chaja-you/blob/8d9c667bc293058574bb0aa99f102aa0408d56e4/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/native-schema-v03.sql#L156), dictionary-v03 command_records.request_key 및 lessons.last_save_token.
- A11 save_token 및 A15Path request_key 자체는 1..64(해당 kind) 길이만 검사. A15 설명 및 사전은 공백뿐인 키/잘못된 transport 거절, 정규화 금지. DDL command_records btrim(request_key) <> ''는 기본 일반 space 제거 기준이며 탭/다른 Unicode 공백 전체의 검증을 보장하지 않는다. last_save_token DDL 및 Draft/DraftRead non-null token도 길이만 명시.
- 권장: 기존 opaque key 정책을 변경하지 않고 공통 nonblank 키 조건을 요청/조회/저장 projection에 동일 적용, DRAFT_SAVE 1..64 및 기타 키 1..256 유지. 명령 예약 이전 gateway에서 유효 Unicode scalar/DB text 및 A15 URI path의 가역적 transport를 검사; U+0000/잘못된 surrogate 등 저장/전송 불가 입력 거절. 허용된 원본은 trim/case/Unicode normalization 없이 digest/저장/조회에 그대로 사용. 비밀키 금지 유지. 기존 nullable legacy token 계약은 NULL만 예외, 잘못된 과거 값의 임의 정상화·가짜 영수증 금지. 다른 명령의 request_key도 동일 공통 규칙 대상(중첩 variant 포함). 새 컬럼/API/정책 불필요.
- 후보 공백 집합은 명시 Unicode White_Space (언어별 regex \s 차이 방지), DB/HTTP 라이브러리 및 경로 인코딩과 합의 필요. 이 선택은 제안으로 기록하며 기존 유효키의 일방 폐기나 변경 승인 아님. SQL btrim 단독이 전체 제약을 강제한다는 주장 금지.
- 집중 합성 검사(필드 길이 규칙과 btrim 일반 space 모델, 후보 검증 비교): 12개 값. 실제 PostgreSQL/전체 validator/HTTP 미실행. 유효 transport(특히 인코딩 예약문자, 경계, Unicode 공백 등) 및 저장-조회 roundtrip, 공백 거절 시 예약/쓰기 0, 기존 키의 정확 재생/다른 digest 충돌, legacy NULL 복원 검증은 수용 시험.
```json
[
  {
    "input": "",
    "codepoints": 0,
    "A11_string_schema": false,
    "A15_DRAFT_SAVE_string_and_length": false,
    "db_btrim_ascii_space_nonempty_model": false,
    "candidate_shared_rule": false
  },
  {
    "input": "   ",
    "codepoints": 3,
    "A11_string_schema": true,
    "A15_DRAFT_SAVE_string_and_length": true,
    "db_btrim_ascii_space_nonempty_model": false,
    "candidate_shared_rule": false
  },
  {
    "input": "\t\n",
    "codepoints": 2,
    "A11_string_schema": true,
    "A15_DRAFT_SAVE_string_and_length": true,
    "db_btrim_ascii_space_nonempty_model": true,
    "candidate_shared_rule": false
  },
  {
    "input": " ",
    "codepoints": 1,
    "A11_string_schema": true,
    "A15_DRAFT_SAVE_string_and_length": true,
    "db_btrim_ascii_space_nonempty_model": true,
    "candidate_shared_rule": false
  },
  {
    "input": "a",
    "codepoints": 1,
    "A11_string_schema": true,
    "A15_DRAFT_SAVE_string_and_length": true,
    "db_btrim_ascii_space_nonempty_model": true,
    "candidate_shared_rule": true
  },
  {
    "input": " a ",
    "codepoints": 3,
    "A11_string_schema": true,
    "A15_DRAFT_SAVE_string_and_length": true,
    "db_btrim_ascii_space_nonempty_model": true,
    "candidate_shared_rule": true
  },
  {
    "input": "A",
    "codepoints": 1,
    "A11_string_schema": true,
    "A15_DRAFT_SAVE_string_and_length": true,
    "db_btrim_ascii_space_nonempty_model": true,
    "candidate_shared_rule": true
  },
  {
    "input": "한",
    "codepoints": 1,
    "A11_string_schema": true,
    "A15_DRAFT_SAVE_string_and_length": true,
    "db_btrim_ascii_space_nonempty_model": true,
    "candidate_shared_rule": true
  },
  {
    "input": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
    "codepoints": 64,
    "A11_string_schema": true,
    "A15_DRAFT_SAVE_string_and_length": true,
    "db_btrim_ascii_space_nonempty_model": true,
    "candidate_shared_rule": true
  },
  {
    "input": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
    "codepoints": 65,
    "A11_string_schema": false,
    "A15_DRAFT_SAVE_string_and_length": false,
    "db_btrim_ascii_space_nonempty_model": true,
    "candidate_shared_rule": false
  },
  {
    "input": "\u0000",
    "codepoints": 1,
    "A11_string_schema": true,
    "A15_DRAFT_SAVE_string_and_length": true,
    "db_btrim_ascii_space_nonempty_model": true,
    "candidate_shared_rule": false
  },
  {
    "input": "😀",
    "codepoints": 1,
    "A11_string_schema": true,
    "A15_DRAFT_SAVE_string_and_length": true,
    "db_btrim_ascii_space_nonempty_model": true,
    "candidate_shared_rule": true
  }
]
```

## RB-R01-009 — CONTRACT — A17 환경별 집계 범위
- A17 path A17Path: lesson_id; query PageQuery: limit/cursor; GoalSummary.scope_ref opaque, GoalItem에는 work_id/goal_id/phase/accepted/result만. works.environment은 MOCK/ACTUAL, W01 생성 시 환경 지정, W05/W06 업무별 environment 노출. A17 guard는 정확 owner+lesson+work/goal 완전 모집단을 요구하나 환경 선택/분리·응답/커서 바인딩을 명시하지 않는다. 실제 외부 목표/가치 검증을 모의 확인으로 대체할 수 없는 기존 정책과 연결.
- SC-02 잘못된 완료 플래그 등 A17 표현 가능 조건은 고정본에서 보완되어 있음. W06 GoalCounts의 동일 조건 누락은 이미 RB-R01-005로 기록. 본 항목은 숫자 형식이 아니라 모집단 의미의 계약 누락으로 별도.
- 합성 모델: 동일 owner+lesson에 ACTUAL 1건 FAILED, MOCK 1건 CONFIRMED. 섞으면 confirmed=1/failed=1/accepted=2, 실제 결과만 보면 confirmed=0/failed=1/accepted=1. 두 집계 모두 산술상 유효하나 실제 업무 성과로 섞어 표시하면 오해. 이 모델은 실제 제품이 혼합 조회한다는 실행 증거 아님.
```json
{
  "cohort": [
    {
      "work_id": "ACTUAL-A",
      "goal_id": "G1",
      "environment": "ACTUAL",
      "accepted": true,
      "phase": "ENDED",
      "result": "FAILED"
    },
    {
      "work_id": "MOCK-B",
      "goal_id": "G1",
      "environment": "MOCK",
      "accepted": true,
      "phase": "ENDED",
      "result": "CONFIRMED"
    }
  ],
  "mixed": {
    "accepted_count": 2,
    "running_count": 0,
    "terminal_count": 2,
    "not_accepted_count": 0,
    "all_accepted_terminal": true,
    "verdict_counts": {
      "confirmed": 1,
      "failed": 1,
      "unknown": 0,
      "not_reached": 0
    }
  },
  "actual": {
    "accepted_count": 1,
    "running_count": 0,
    "terminal_count": 1,
    "not_accepted_count": 0,
    "all_accepted_terminal": true,
    "verdict_counts": {
      "confirmed": 0,
      "failed": 1,
      "unknown": 0,
      "not_reached": 0
    }
  },
  "mock": {
    "accepted_count": 1,
    "running_count": 0,
    "terminal_count": 1,
    "not_accepted_count": 0,
    "all_accepted_terminal": true,
    "verdict_counts": {
      "confirmed": 1,
      "failed": 0,
      "unknown": 0,
      "not_reached": 0
    }
  }
}
```
- 권장: A17의 정확 모집단을 owner+lesson+environment로 명시하고 요청 또는 검증된 화면 문맥에서 단일 환경 결정, 응답에서 확인 가능한 environment 표시 및 scope_ref/cursor에 동일 범위 바인딩. 일반 사용자 실제 관리 화면은 ACTUAL, 모의 검증은 명시 MOCK 분리 권장. W06은 업무별 환경과 UI 필터/집계 소비 조건 확인; 전체 업무 목록 허용 여부와 실제 결과 숫자 혼합 금지 구별. 양쪽 집계 구조/정책을 새로 저장하지 않고 기존 works.environment 사용. A17 전용 query/response 최소 보완 여부와 기본값/필수 선택은 R03/R04 및 R02가 확인. 환경 변경 또는 다른 환경 cursor 재사용 거절, 범위 불완전은 기존 typed Problem, 종료 레슨에서도 동일 환경·권한/보존 조건 유지. 실제 성과/운영 평가에 MOCK 사용 금지.
- 관련: IF-01/02/08, R02/R03/R04, 필요 시 R05 근거 확인. 환경별 혼합 fixture, 0건, 종료 레슨, 권한/누락, 페이지/커서 검증 대기. 기존 005와 중복 수리하지 않음.

## 운영
두 항목을 R01 후보 결함 목록에 등록. 실제 설계 패치 및 제품/DB 변경은 팀 회신 통합과 영향 계약 재검토 이후. R02 공식 validator PASS는 고정본의 기존 39 fixture 결과이며 이 발견을 배제하지 않음. 새 후보 공식 검증 및 실제 PG/HTTP/UI 수용 별도.
