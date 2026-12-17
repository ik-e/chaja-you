# V06.1 최소 actions 레퍼런스 — 검토 후보 (2026-12-16)

원본: f96e7946c6900d6337f4d6d74b422c76a22bd675, V05.11. 신규 브라우저 조사를 하지 않고 6개 후보를 재투영했다. URL 문자열/locator(fixed·pattern)/조건은 보존하고 입력·조회·동작을 actions에 통합한다. INPUT의 value_type/constraints는 원본 null(미확인)을 보존한다. 일반 입력 확인은 공통 실행 모듈, lesson mapping은 변환 규칙, 실행 이력은 operations, 원천 관측·누락은 기존 audit와 projection-audit.json의 책임이다. access와 READ는 실제 후보에 근거가 없어서 채우지 않았다. 미확인 접근은 공개 접근을 뜻하지 않는다.

- INPUT: value_type, constraints, 실제 고정값이 있는 경우 value. 동일 요소의 고정값 확인/일반 readback은 공통 처리.
- READ: 독립 조회가 필요할 때 property, attribute(해당 시). 일반 INPUT 검증용 READ를 생성하지 않는다.
- CLICK/HOVER/PRESS: 해당하는 경우 requires, to(다른 URL), tab(new만), changes(같은 화면에서의 관측 가능한 특수 변화), effect(외부 변경 규격, 미관측이므로 실제 데이터 없음), key(PRESS).
- changes는 행동의 의미 있는 화면 변화이지 실행 기록이 아니다. 페이지 URL이 같으면 to를 쓰지 않는다. 동일 탭은 기본값. requires는 요소 공통 또는 행동 고유 위치에만 두고 배열은 AND 조건이다.
- 기존 selector 패턴과 조건부 입력을 그대로 보존. 비어 있는 37 페이지와 locator만 있는 요소 3개는 주소/식별 근거를 잃지 않기 위해 유지한다. 실행 가능한 행동을 뜻하지 않는다. 필요성 및 원천 증거의 추가 대조 후 정리할 수 있다.
- 모든 후보는 REVIEW_ONLY, 실행 금지. effect가 없다고 읽기 전용이라고 추정하지 않는다. 프람피 category type/constraints 및 반복 구조, 결과 조회와 실제 쓰기·대상 식별은 원천 대조 필요. READ/effect/access/PRESS는 표현 후보이지 검증 완료 규격이 아니다. 탈잉 별도 보류.

검증: validation.json, projection-audit.json. 실제 PostgreSQL·브라우저·CI 및 독립 검증 미수행. 이 검사는 V05.11 투영의 보존 여부이며 전체 관측 자료의 완전성 검증은 아니다.
