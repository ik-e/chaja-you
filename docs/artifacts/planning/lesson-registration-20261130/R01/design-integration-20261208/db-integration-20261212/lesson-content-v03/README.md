# 레슨 상세 V03 — 최초 정보 중심 최소 구조 후보

상태: R01 검토 후보. 이전 V02와 DB29 V04 보존. 정본 채택/DDL/API/제품/operations 변경 없음.

## 기준과 결정
- 12/06 사용자 최초 정보 분류: profile(제목, 전체 소개, 요약, 전문성/이력, 자료, 연락처), lesson(제목, 전체 소개, 요약, 키워드, 커리큘럼의 절차/교육내용/스케줄, 패키지별 상이 가능, 준비사항, 제약/수강대상/시간/장소/가격). 이 분류를 우선하고 플랫폼별 입력란은 reference에 남긴다. 최초 직접 발언은 대화에서 복원한 요지이며 과거 JSON schema 원문과 동일하다는 주장은 하지 않는다.
- profile.display_name은 숨고/프람피 활동명, title/summary는 프람피 프로필 제목/숨고 한 줄 소개에 대응하며 의미 구별. description은 전체 소개. contacts는 최초 요구 보존(현재 PHONE/FAX 후보); 외부 게시물 공개 승인/인증 번호 재사용 금지. 날짜는 YYYY-MM. 진행 중과 종료 미상을 구별.
- lesson.keywords로 subjects/tags 통합. 목적·수준·공지·FAQ·모집 형태는 명시된 소개/교육 내용/대상/조건에서 추출. 원본에 없는 사실 생성 금지, 실제 FAQ 질문/답변 쌍 유지. 일반 서술이 반복해서 수정되는 독립 정보라는 증거가 생길 때만 전용 필드 재검토.
- packages[]는 실제 판매 구성이 있을 때만. 선택지가 없는 레슨은 lesson.price에 직접 저장 가능. 모든 구성에 공통인 가격/조건/시간 등은 lesson에 한 번 저장하고, 차이나는 것은 해당 package에 귀속. 같은 속성의 common+package 중복 금지. 인원 min/max, 횟수/count_basis는 같은 범위의 그룹. 공통 description과 package.description은 의미가 달라 함께 가능. curriculum.procedure/stages/sessions는 각각 단일 소유 범위. 독립 교육 상품은 별도 레슨. 실제 조합·추가 구매 조건은 임의 생성 금지; 자유 조건에서 정확한 금액/단위/대상/활성화가 불명확하면 보완.
- schedule은 요일·시작·종료를 평탄한 배열로 저장. 같은 날 겹침/역순 거부, 자정 넘김은 별도 일자로 나누거나 추가 정책 필요. 가능 시간과 실제 수업 회차 구분. 시간대 및 요일 미입력의 의미는 실행 계약에서 확정.
- locations[]에 type/region/address/description/negotiable/public_scope 결합. 대면과 이동 방향, 온라인 구별. 공개 범위 미상은 공개 승인 아님. 공유 전문가 활동 범위와 개별 레슨 장소 구별. 탈잉 멤버십/VOD/전자책을 장소에서 추정 금지.
- min_participants/max_participants 평탄화. 누락은 미확인, max=null은 명시적 무제한. min<=max 검사. 기업강의는 인원만으로 판단하지 않음.
- price의 currency 제거는 KRW 단일 통화 전제의 후보. amount/basis/tax_included 유지. count_basis TOTAL/MONTH; PACKAGE 기존 값은 실제 해당 패키지 총횟수와 동일함 확인 시만 TOTAL로 옮길 수 있다. 자동 이관 없음. 계산값 저장하지 않음. 세금/월간·총 횟수/정수 환산 불명확 시 보완.
- material_links[]는 content에 하나만. url/role/target(동일 snapshot JSON Pointer)으로 소속 표현. target은 profile, credentials 행, lesson, common/package 단계·회차, package 행 중 실제 존재 대상만. 같은 URL의 복수 역할/대상 허용, 동일 triple 금지. 배열 삽입/삭제/재정렬은 참조 경로를 동일 편집 트랜잭션에서 정확히 재매핑하고 의미 동일성 검증; 인덱스 존재 검사만으로 부족하며 매핑 불명 시 중단. 안정 ID는 필요성 검증 전 추가하지 않음. 물리 lessons.materials는 독립 자료 수명/미사용 업로드/세 본과 보호 작업의 참조를 별도 검토할 때까지 유지. 실물/소유/보호/공개 검증 별도.
- draft/latest/applied.content 동일 규격 후보. partial 허용과 확정·등록 가능·반영 입증은 다름. 기존 applied_refs/세 본 정책, accounts/platforms/operations, DDL/API 계약 변경 없음.

## 트리
```text
content
├ profile
│ ├ display_name, title, description, summary
│ ├ credentials[] {type, description, start_month?, end_month?, ongoing?}
│ └ contacts[] {type, value, public?}
├ lesson
│ ├ title, description, summary, keywords[]
│ ├ curriculum {procedure?, stages[], sessions[]}
│ ├ schedule[] {day,start,end}
│ ├ preparations[], conditions[], audience[]
│ ├ min_participants, max_participants
│ ├ locations[] {type,region,address,description,negotiable,public_scope}
│ ├ minutes_per_session, session_count, count_basis
│ ├ price {amount,basis,tax_included}
│ └ packages[] {name,description, 실제 달라지는 공통 속성}
└ material_links[] {url,role,target}
```

## 검증
- [schema](json-values.schema.json), [examples](examples.json), [175개 대응표](field-crosswalk.json), [검증 결과](validation.json), [재현 스크립트](verify.mjs), [대응 근거 입력 스냅샷](reference-field-snapshot.json).
- 56/56 기대 결과 일치. 7개 V04 blob 동일, 175개 screen/field/type/requiredness 대조, 127개 공통 후보와 48개 비공통 분류 보존, 모든 새 경로 및 자료 대상 경로 존재. 직접/변환 분류는 원본 필드 통합에 맞게 조정. 4 HOLD(크몽 맞춤 옵션/요청사항 선택지, 숨고 서비스 상세 설명, 뮬 수강료) 그대로 미확정.
- 이 결과는 최소 구조 후보의 정적 대응 및 합성 반례 검증이며 실제 AI 변환기, 전체 JSON Schema 엔진, DB migration/PostgreSQL, 실제 등록, 사용자 평가, 독립 검증을 대체하지 않는다. V04 원본 및 기존 설계는 불변. 다른 속성을 단일 문장에 묶으면 서로 다른 package/조건의 사실을 결합할 위험이 있으므로 변환시 명시적인 대상/근거 확인 필수.
- 다음: 사용자 상세 검토 → 독립 검증/실제 fixture 기반 변환 → 참조 재매핑 계약 검증 → 통합 schema/DDL/API 연결. 기존 L13 DDL 및 B01~B06 등 미결 별도.
