# lessons.materials — 저장·참조 및 보호 계약 검토

상태: R01 후속 검토 / 구조 유지 / 실제 저장소·API binding·writer·H04 미결. 기준 `eb48a874a1223bebb65945ce537c2d01355b735b`. [검증 결과](materials-validation-20261212.json) · [재현 코드](materials-audit.mjs).

## 1. 저장값과 검증

- lessons.materials: 기존 NOT NULL JSONB 기본 []인 중복 없는 안정 HTTPS URL 배열. 저장소 발급 정확한 불변 자료 위치이며 bearer/signed URL이 아님. 파일명·크기·형식·실물은 실제 격리 저장소에서 확인. URL 형식만으로 소유/존재/불변성을 보장하지 않음. 실제 storage identity, owner/lesson, 접근 권한과 bytes 확인. 임의 외부 URL·redirect·유사 URL·다른 소유/레슨·비밀 포함 URL 거절. 저장소가 이를 제공 못하면 근거에 따라 최소 추가 규격 재검토.
- Content V02 MaterialRef(url,role): 레슨 소속 배열에 존재하는 정확 URL과 해당 사용 목적. role 값 목록은 확정하지 않음. profile, credential, lesson, 공통·옵션 curriculum 중첩 참조 검사. 동일 URL 여러 역할 사용 가능, 소속 URL은 한 번. 신규 레슨 최초 저장에서는 검증된 STAGED의 정확 원자 부착 허용. 일반 Link와 분리; HTML/Link 등 실제 입력에서 저장 자료를 사용하는 경우 해당 사용도 정확하게 해석. 문자열 검색만으로 소유/참조 부재 판단 금지. 플랫폼 파일 제약은 실제 reference와 storage 정책으로 검증.

## 2. 업무별 처리

| 실제 업무 | 처리 |
|---|---|
| 업로드 | 실제 요청/소유 확인. durable TASK reserved_url 또는 이미 정확한 영속 예약 근거 확보 전 파일 쓰기 금지 |
| 기존 활성 레슨 저장 성공 | 불변 bytes 저장 확인 후 URL 부착, END·updated_at 원자 커밋. 실제 목록 변경 없으면 timestamp 변경 없음 |
| 신규 UUID 업로드 | lessons 행을 먼저 만들지 않음. SAVE_MATERIAL END STAGED, 실제 TASK URL, 요청 owner/lesson으로 보호 |
| 첫 draft/latest 저장 | exact STAGED END를 REQUEST/TASK에서 확인. attached_urls·END와 원자 소비/부착. 포기/소비된 stage 재사용 금지 |
| 파일 교체 | 새 URL 저장 후 별도 명시 콘텐츠 변경; 기존 URL 덮어쓰기 금지. 다른 본 자동 변경 금지 |
| 저장 성공/부착 DB 실패 | storage_state=STORED 및 정확 예약 URL 보존. 실제 placement 불명/미부착이면 꾸며내지 않음. 정리 근거 보호 |
| commit 불명 | 원래 거래 및 END 재조회, executor fence. 추측 END·새 URL/중복 쓰기 금지 |
| REMOVE_MATERIAL | 정확 현재 소속 제거 또는 exact live stage 포기. 참조 중 거절/불명 보류. V16 SUCCESS removal_kind로 changed 도출; 실패/불명 기존 독립값 보존 |
| DISPOSE_MATERIAL | 목록 제거와 별개. H04 보류; 미래에도 exact cleanup basis·배타 gate·실제 보호 없음·fence·정책·폐기 관측 확인 |

## 3. 보호 범위

- draft/latest/applied.content의 구조화된 자료 참조와 실제 HTML/Link/typed input에 들어간 정확 저장 자료 의존성. 실제 대상별 applied 근거가 공통 content에서 누락될 수 있으므로 applied_refs의 현재 relation head/anchor에서 필요한 자료를 확인. 외부 독립 복사라고 확인된 자료를 영구 내부 의존으로 가정하지 않음; 실제 보호/보존 정책 확인. 불완전한 관측은 clear로 판정 금지.
- 유효한 리뷰/승인, 수락됐으나 미시작, 진행 중/미해결 effect와 실제 storage/use claim, live STAGED를 독립 보호. V16 E05의 exact immutable source/ref 및 bytes 확인. digest만으로 원본 대체 금지. 과거 종료 기록만으로 무조건 영구 보호하지 않으며 보존 정책은 H04에서 별도.
- 제거 전 정확 owner/lesson/resource 및 현재 참조 전체를 gate 안에서 확인. 참조 중 암묵 콘텐츠/승인 수정 금지. 물리 폐기는 추가로 현재 materials 소속 여부 및 live stage/미해결 저장 확인. H04 해제 전 실행하지 않음.

## 4. 실제 계약 공백

V05 Q42는 stage 포기 시 exact STAGED END가 필요. V16 REMOVE_MATERIAL TASK에 독립 stage 역할 없음; Q42 API binding은 OPEN. 실제 요청 또는 정확 영속 역할로 복원할 수 있으면 중복 필드 불필요. 그렇지 않으면 operations 단계에서 참조 binding만 보완. SAVE_DRAFT/CONFIRM_LESSON의 staged_material 및 attached_urls는 유지하되 실제 원자 소비와 경합 검증 필요. V16 성공 removal_kind만으로 changed 도출하는 결정 유지.

## 5. 검증 한계

73/73 기대 일치 (원천 19, 합성 54). 처음 72/73의 탐색 순서 오판을 수정해 순서 독립 중복 포함 비교로 재검증. `node materials-audit.mjs` 재현. 실제 DB/저장소/권한·동시성·완전 JSON Schema 검증 없음. B04/B06/L08/L13 및 H04 보류. 4/33 구조·JSON Schema·API·V16·제품 변경 및 main merge 없음. 다음 platforms.reference 버전/변경 규격.
