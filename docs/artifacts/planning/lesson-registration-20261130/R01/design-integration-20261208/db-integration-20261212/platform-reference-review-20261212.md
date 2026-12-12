# platforms.reference — 버전·변경 관측·반영 계약 검토

상태: **R01 후속 검토 / 구조 유지 / 실제 release registry·관측·writer 미결**. 기준 `521d78790dce8e3fe0c34f506bc5cc2a3606ac1e`. [검증 결과](platform-reference-validation-20261212.json) · [재현 코드](platform-reference-audit.mjs). 기존 4테이블 33컬럼, 8개 platforms 컬럼, V04 reference 및 V16 업무 계약 유지. 실제 운영 버전 배정 없음.

## 1. 저장·버전의 의미

- platforms.id는 불변 내부 PK, reference는 현재 행에 적용된 V04 형태의 전체 규격 또는 SQL NULL. is_supported는 서비스 전체 지원 표시(기본 false), 개별 행동의 허용/준비/성공과 독립. homepage_url은 대표 주소이지 실제 등록 대상·권한 증거 아님.
- version은 테이블 공통의 정의 릴리스 할당 체계에서 해당 행의 실제 적용 정의를 식별하는 양의 INTEGER. V04/V16 문서 번호, 매 업데이트 횟수, 사용자 레슨 revision과 다름. 다른 테이블의 version은 독립.
- 기존 V09의 table-wide allocation 및 unaffected preservation을 함께 만족시키기 위해, 새 실제 reference 정의는 테이블 공통의 다음 유효 릴리스 번호를 할당하되 **변경한 플랫폼 행의 pin만 전진**. 다른 플랫폼은 기존 pin 유지. 실제 활성 스키마 자체 변경/마이그레이션은 별도 검증 및 재핀 결정; reference 무변경/metadata 쓰기만으로 reference change SUCCESS를 만들지 않음. 글로벌 latest와 개별 current pin 혼동 금지. 번호 예시는 아래와 같고 실제 운영 할당 아님.

| 상태 | 공유 할당 상한 | 크몽 현재 | 탈잉 현재 |
|---|---:|---:|---:|
| 초기 예시 | 4 | 4 | 4 |
| 크몽 규격 갱신 | 5 | 5 | 4 |
| 탈잉 규격 갱신 | 6 | 5 | 6 |

- (platform_id, version)으로 당시 정확한 reference, 해당 JSON schema/의미 해석기/변환 호환 규격과 출처를 불변 등록에서 복원. 기존 배포 package/repository 방식 유지하되 단순 최신 브랜치 URL/해시만으로는 부족. 동일 key에 다른 내용 금지. 모든 실제 필요한 이전 정의와 접근 가능한 artifact 보존. 새 정의/이전 정의 검증 및 실제 독자 가용성 확보 전 DB 전환 금지. 번호 할당은 테이블 전체에서 직렬화하고 INTEGER 범위 안에서만; 실패/불명 시 실제 할당 및 DB commit 재확인, 다른 내용으로 이전 할당 재사용 금지. 기술/물리 registry는 아직 선택하지 않음.

## 2. 변경 감지 — MONITOR_PLATFORM_REFERENCE

TASK의 platform_id, platforms_version은 정확 관측 시작 기준. 실제 허용된 읽기 범위에서 화면·필드·제약·조건·행동 및 결과 기준을 비교. DOM/HTML 변경·동적 ID·샘플 값만으로 규격 변경 단정 금지. 실제 관측 scope와 정규화 규격, 증거, 비교 시각은 기존 observation_ref로 복원; observed_digest는 해당 정확 불변 관측 무결성 검증. 대상 scope/조건/정규화 버전 불일치, 접근 차단 또는 비교 불능은 별도 판정. 전체 비교가 미완인데 전체 무변경으로 기록하지 않는다. declared scope가 부분인 경우 결과도 그 범위에서만 해석한다.

| 결과 | 기존 END 기록 의미 |
|---|---|
| SUCCESS + changed=false | 동일 비교 범위의 실제 확인된 무변경 |
| SUCCESS + changed=true | 정확 비교에서 변경 확인; observation_ref/observed_digest 필수, 필요할 때 changed_fields |
| UNKNOWN | 전체 목표 비교 미확정; 실제 확인된 독립 변경 사실은 보존 가능, 무변경 가정 금지 |
| FAILED | 실제 확인된 필수 조건 불충족(예: 확인된 접근 거절) |

JSON 객체 키 순서 등 단순 표현 차이는 정규화하되 배열은 행·순서·의미 동일성 입증 전 임의 정렬하지 않는다. required=null과 false, fields=null과 [], 생략된 constraint와 확인된 무제한, write/to 미관측과 무효과를 구별. 새 관측으로 기존 미확인값을 채우는 것은 근거 개선이지 과거에 실제 규격이 바뀌었다는 증명 아님. SQL NULL reference의 최초 설정도 변화 비교 아님. 확인된 실제 차이/정규화 수정/증거 보완/최초 구축의 basis는 review artifact에서 구별하고 실제 monitor 성공을 꾸며내지 않는다.

Rule.when/then이 일반 object이므로 형식만으로 실행 의미 검증되지 않는다. 관측된 operator, 그룹/필드 참조, 조건 값/분기, 결과 관측 기준을 실제 해석기 및 변환기에서 확인. 알 수 없는 operator나 미지원 분기 자동 실행 금지. V04 원본 변경 없음.

## 3. 검토·활성화 — UPDATE_PLATFORM_REFERENCE

1. 실제 권한 있는 검토자가 platform_id, 정확 baseline, 실제 monitor evidence(있는 경우) 또는 검증된 최초/정정 관측, 전체 정규화 후보와 무결성, 정의 및 허용 범위를 기존 review_ref에서 정확 복원하도록 검토. observation digest와 검토한 전체 후보 digest는 범위가 다를 수 있음; 동일이라고 가정 금지.
2. 전체 후보가 당시 schema·의미·관측 및 입력 대응과 맞고 확인된 변경 이외 기존 사실 보존하는지 확인. 미관측/부분 화면 누락으로 기존 사실 제거 금지. 이전 규격이 없으면 명시 초기 구축 근거, 정정은 실제 증거와 별도 검토. 해당 실제 bootstrap/reviewer protocol 미결.
3. 실제 적용 시 같은 platform의 현재 pin을 TASK baseline과 직렬화 범위에서 비교. 다르면 stale review(REFERENCE_CHANGED 등 실제 계약 오류)로 적용 중지; 최신 근거로 재검토. 다른 플랫폼 release 증가만으로 해당 pin을 stale로 간주하지 않음. 실제 gate/registry 프로토콜에서 동시 할당 충돌 방지.
4. 변경된 전체 불변 후보와 이전 정의가 실제 복원 가능하고 새 버전 key 등록된 뒤 해당 row reference/version/updated_at 및 END를 일관된 commit으로 전환. registry와 DB는 별도 자원이므로 안전한 publish-before-activation 또는 동등한 복구 보장 필요; 미커밋 후보를 활성으로 해석 금지. commit 불명 시 정확 시도/END 재조회. 실패·불명에서 확인한 독립 결과만 기존 V16 필드 유지.
5. SUCCESS 결과는 기존 V16 result.platforms_version만. 정확한 TASK baseline 대비 더 크면 실제 reference 변경, 같으면 실제 동일값 no-op; 더 작으면 거절. 실제 변경이 아닌 스키마 migration/metadata 쓰기를 이 결과로 위조 금지. 후보/현재 동일하고 baseline 맞으면 no-op, updated_at 유지. 버전만 크다고 실제 성공 증명하지 않음.

## 4. 기존 승인·실행 보호

- 변환·리뷰·승인은 당시 정확한 target platform/lesson 버전 및 실제 입력·목표·권한을 고정. 변경 이후 과거 입력을 새 버전으로 재해석/승인 자동 승격하지 않음.
- 수락 및 실제 외부 효과 claim 직전에 대상 플랫폼 현재 pin, 실제 규격·관측, support flag, permission, 현재 사용자 승인과 필요한 조건 재검사. 해당 플랫폼 pin 변경 또는 실제 중요 규격 변화/불명확 상태는 검증 없이 실행 금지. 변경 후보 미적용 중에도 알려진 위험한 drift를 무시하지 않는다. 현재 규격으로 재검증, 입력/범위/의미 변경 또는 호환성 증명 불가능하면 새 확인/승인. 호환성이 명확한 경우에만 기존 권한 정책에서 허용하는 재사용; 자동 재승인 규칙 새로 확정하지 않음.
- 다른 플랫폼의 릴리스 증가만으로 변경 없는 목표의 승인 일괄 무효화하지 않음. 작업의 정확한 target pin 기준. 이미 실제 외부 효과 가능 시점에 도달했다면 추가 위험한 동작 중지, 실제 효과 확인 및 정확 기록/복구. 읽기 검증에는 원 시도 pin과 현재 안전한 읽기 범위 적용; 새 쓰기 권한 아님.
- is_supported=true는 전체 지원 상태일 뿐 자동 실행 허용 아님. reference=NULL, 권한/목표 필수 조건/결과 기준 미확인, 지원하지 않는 행동은 안전한 실행 조건 충족 전 보류. 자동 관측 범위/주기(멘토 일일 제안 포함), 승인/권한 및 실제 적용은 별도 확정. 외부 등록물 자동 감시 작업으로 확대하지 않음.

## 5. 검증

80/80 기대 일치 (원천 25, 합성 55). V04 7 blob, 70 화면, 175 필드, 20 규칙, 10 그룹, 80 전이, 17 관측 쓰기, 23 결과 재대조. required 미확인 89, fields=null 14 화면, to 미정 3, 결과 기준 미정 9 업무 유지. `node platform-reference-audit.mjs` 재현 가능(현재 repo ref 파일에 대한 source probes; Git blob pin은 별도 기록). 합성 비교/registry/승인 gate는 실제 구현·PG·동시성·실제 플랫폼 관측이 아님. 실제 registry publication, reviewer authority/binding, scope coverage/normalizer, writer, L13/B02/B05/B06 및 독립 검증 미결. 물리/JSON schema/API/운영/V04/main 변경 없음. 다음 accounts.settings.
