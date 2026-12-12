# accounts.settings — 인증 보존·계정 생명주기 상세 검토

상태: **R01 후속 검토 / 기존 구조 유지 / 실제 인증·저장소·업무 계약 미결**. 기준 `e07e346edb1d5dbf081565d54c08312ab5e23c79`. [검증 결과](accounts-settings-validation-20261212.json) · [재현 코드](accounts-settings-audit.mjs). DBR-01/08/09/10 및 V16을 우선 해석하며 과거 connections map 및 DBR-09 신규 계정 강제 정책은 현행이 아님.

## 1. 저장값 및 유효 조건

기본값 `{"auth_storage":"SERVER","auth_discard_at":null,"auth_storage_ref":null}`. 계정 7개 컬럼 및 StoredSettings 3키 유지.

| auth_storage | auth_discard_at | auth_storage_ref | 의미 |
|---|---|---|---|
| LOCAL | null | null | 서버 기간 보존 없음; 로컬에서 실제 권한/수명 별도 확인 |
| SERVER | null | null | 작업 중 임시 이용; 장기 보존·복원 권한 아님 |
| SERVER | 절대 시각 | null | 보존 설정만 존재 또는 현재 게시된 참조 없음 |
| SERVER | 절대 시각 | 안전한 실제 참조 | 계정 단위 보안 저장소 참조; 실제 접근 유효성을 보장하지 않음 |

다른 조합, 임의 설정 키 금지. 사용자 입력은 실제 API가 허용한 auth_storage/auth_discard_at만; auth_storage_ref는 시스템 소유. Q06 full replacement vs patch는 API 미결이므로 DB에서 새 API 형식 확정 금지. 실제 적용될 완전한 설정을 현재 schema·의미 조건으로 검증한다.

폐기 예정 시각은 timezone 있는 실제 절대 시각. format assertion/서버 파서 및 실제 calendar/time/offset 검증 필요. SQL regex가 2027-02-30, 25:99 등 비정상 시각을 허용하는 반례 재현. 만료된 기존 설정은 정상적으로 시간이 지난 상태이므로 저장 가능하지만 사용 불가; 새로운 기간 보존에는 현재 유효한 미래 시각/실제 허가가 필요하고 즉시 종료 의사와 과거 시각 입력 처리의 API 정책은 별도. 동일 절대 시각 표현 변경을 실제 기간 변경으로 간주하지 않는다. 정밀도/시간 규격의 실제 파서 검증 미결.

참조는 실제 신뢰 저장소가 발급한 비밀 아닌 계정 단위 lookup이며 권한 자체 아님. 길이/문자열 검사만으로 소유/안전성 증명 불가. 서버가 내부 자원과 exact owner/entry/incarnation을 확인; 토큰·쿠키·비밀번호·signed URL·credential 자체 금지. public settings와 일반 기록에는 내부 참조를 노출하지 않음. Google SSO는 별개이며 verified sub만 계정에 저장.

## 2. 실제 인증 사용 및 설정 변경

- 실제 사용은 현재 활성 계정/생명주기, 검증된 외부 platform_id/environment/external_account_id, 목적, 현재 access 승인, 정확 자원/격리 runtime, 유효기간·revocation 및 실제 인증 유효성으로 확인. 보존 권한(RETENTION)과 접근/외부 쓰기 권한은 각각 별개. 서버 장기 자원은 설정 기한과 실제 grant 기한 중 먼저 도달한 시점 및 실제 공급자 권한에서 제한. 시각 도달 즉시 신규 사용 차단; 실제 폐기 완료를 의미하지 않음. 작업 중 임시 정보는 실제 작업 범위에서만, 종료/만료 후 사용 불가. 로컬도 실제 사용자/로컬 실행환경 증거 및 해당 권한 필요; 서버 설정만으로 로컬 실물 폐기 보장 금지.
- SERVER→LOCAL 또는 기간→임시(null): 정확 이전 자원 사용 차단, 현행 server ref 제거 및 후속 폐기 근거 보호. LOCAL→SERVER: 필요한 신규 별도 인증·보존 동의; 자동 이전 없음. 기간 연장: 설정의 상한 변경이지 기존 grant/실물/승인의 연장 아님. 기간 단축: 새 기한과 기존 grant/실제 자원 수명 중 빠른 제한 적용, 이미 도달했으면 즉시 차단. 같은 의미 설정이면 새 cleanup/updated_at 없음. 이미 필요한 차단을 확인할 수 없으면 성공으로 표현 금지.
- 계정/권한·리소스 gate 아래 실제 영향 집합과 새 설정·보존·종료를 검증. 안전 차단 전에 성공 응답 금지. DB 저장 실패에도 실제 차단 효과가 발생했다면 V16 access_effects 보존. commit 불명은 정확 작업/END 재조회. 새 설정과 END 원자 커밋, 독립 자원 효과는 실제 기록으로 보존. 보존 쓰기 전 exact resource reservation/identity 및 현재 권한 필요. 설정 문자열 변경만으로 실제 storage 성공이나 disposal 성공을 만들지 않음.

## 3. 계정 삭제·복원

DBR-10이 DBR-09의 신규 계정 강제/부분 유일 인덱스 후보를 철회. 기존 google_sub 전체 UNIQUE 유지. Google 주체 신규 검증과 실제 가입/약관 동의가 있는 행 부재일 때만 신규 생성. 이미 활성 계정은 기존 로그인, 논리 삭제 행은 명시 복원 경로. 실제 물리 파기는 H04 별도 정책.

| 실제 업무 | 계정과 인증 처리 |
|---|---|
| 신규 가입 | 기본 settings 및 신규 account_id; 실제 생성 근거 원자 기록 |
| 설정 변경 | 실제 요청값과 필요한 사용 차단 확인, 이전 자원 정리 근거 보존 |
| 계정 논리 삭제 | retired_at 설정 + 신규 보호 접근·업무 수락/효과 claim 차단, auth_storage_ref=null 및 정확 old resource 정리 근거; 외부 등록물 자동 삭제 없음 |
| 명시 복원 | 검증된 동일 sub, 신규 인증 근거/의사, 복원 가능성 및 이전 자원 격리 확인. 동일 account_id/created_at, retired_at=null, 실제 새로운 activation END. settings 기존 사용자 값 보존하되 현재 만료/권한 재검증, auth_storage_ref=null |
| 이전 인증/승인/작업 | 자동 복원 금지. 기존 미해결 외부 효과/중복 차단은 유지 |
| 행 완전 파기 후 재가입 | 기존 계정 행 없음이 확인된 신규 가입 경로. H04 파기 범위/시점 미정 |

현재 retired_at=null만 보고 이전 요청/토큰/승인 사용을 허용하지 않는다. 정확한 actual activation END(CREATE/changed RESTORE) 및 검증된 현재 권한을 immutable provenance에서 확인. 실제 전송된 외부 효과를 되돌릴 수 있다고 가정하지 않음. 실제 Google 직접 인증의 fresh proof, 재인증/로그아웃/토큰 재사용·동시성 조건은 실제 구현에서 확인 필요; ID token 만료 전 재사용을 단순 sub 일치나 timestamp만으로 안전하다고 단정하지 않는다. 필요한 경우 실제 반례를 근거로 최소 인증 상태 재검토. 독립 삭제 레슨/파기 자료/감사 전용 자료를 자동 복원하지 않음.

## 4. 차단과 실제 인증 자원 폐기

TERMINATE_AUTHORITY는 정확 scope의 추가 사용 차단, DISPOSE_AUTH는 실제 old resource 파기. 둘은 독립. V16 성공의 access_blocked는 실제 전체 차단 확인이 있는 경우만 도출; 실패/불명에는 실제 자원별 효과 보존. 계정 단위 collection에 복수 entry가 존재할 수 있으므로 old cleanup이 현재/new incarnation을 제거하지 않도록 exact scope, fence, 실제 observation으로 확인. 현재 ref와 exact old incarnation 일치하고 다른 유효 entry가 없는 경우에만 실제 폐기 확인과 함께 현 ref 제거. 이미 ref 제거된 경우에도 cleanup obligation을 잃지 않음. H04 일반 계정·자료·기록 파기 보류와 실제 인증 자원의 허용된 보안 폐기 의무를 혼동하지 않음.

## 5. 재현된 작업기록 공백

V05 PRESERVE_AUTH LOCAL success는 collection_ref=null, V13은 LOCAL nullable를 명시. V09 성공은 collection_ref 문자열 필수, known STORED 조건도 ref/observation 요구. V16은 해당 정의를 대체하지 않는다. 따라서 LOCAL에 서버 collection locator가 없는 정상 저장 성공·부분 저장은 현 후보로 항상 표현할 수 없다. 가짜 참조 생성 금지. 다음 operations 통합에서 exact TASK/retention location으로 조건 분기(서버 actual collection_ref, 로컬 서버 collection_ref 없음; 필요한 실제 nonsecret resource/evidence는 기존 참조 활용)를 최소 보완 후보로 검토. 실제 로컬 저장/증거 인터페이스가 없으므로 이 검토에서는 V16이나 API를 바꾸지 않는다. Q06/Q40 actual binding 및 affected_ref_indices/access_effects 정확 역할도 후속 검증.

## 6. 검증

104/104 기대 일치(원천 30, 합성 74). `node accounts-settings-audit.mjs` 재현. 반례 통과는 결함을 재현했다는 의미이지 runtime 수정을 증명하지 않는다. 실제 PostgreSQL/Google/보안 저장소/동시성·전체 JSON Schema 검증 없음. SQL L13 및 B06, Q06/Q40, LOCAL result projection, actual lifecycle/cleanup 미결. 물리/JSON Schema/V16/API/제품/main 변경 없음. 다음 operations.data 통합.
