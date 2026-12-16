# Reference V06.3 — 조건·결과·반복 구조 최소성 검토

기존 V06.2 (84df98ee4b56eb820875683454fc7897c83565b5)와 크몽/프람피/숨고 원천 조사 기록을 대조. 신규 조사·외부 실행 없음. 모든 데이터 REVIEW_ONLY.

## 최소 보완

- expectation/change에 **선택 op 하나**. 생략은 정확한 값의 동치 비교. 조건 requires/when은 count에만 lt(미만), gte(이상) 허용. changes는 count에만 delta(행동 전후 차이) 허용. delta 기대값은 부호 있는 0 아닌 정수, 동일 위치·동일 범위의 확인된 두 관측 필요. 이동/새 탭과 함께 사용하지 않음. 기존 equality는 그대로. checked/visible/enabled/exists는 boolean, count는 0 이상의 정수, text는 string, attribute는 string 또는 확인된 null. UNKNOWN은 기대값 null/false/0이 아니다.
- 조건 배열 AND. 같은 행동의 분기들은 실제로 상호 배타적인 requires를 사용하며 한 번만 실행 대상으로 선택. 미확인/겹침/실행 의도 또는 결과 범위 불명확 시 HOLD. 조건에서 다른 page_url을 참조한다고 자동으로 이동하거나 외부 요청하지 않는다. 변화는 행동 직후 현재 활성 페이지 기준; 다른 위치를 명시할 경우 정확 관측 context 필요. delta는 동일 범위만.
- 프람피 P18 가격 행 1→2 및 1~8에서 증가, 9→10 경고창, 이후 추가 차단은 근거 기록. 범위 및 delta 표현은 합성 projection으로 검증. 실제 select.price-time-input의 활성 row scope, 숨겨진 템플릿 제외와 동일 행 identity 미확인. **합성 조건/행동을 후보 데이터에 승격하지 않음.** native alert는 DOM modal과 구별하며 browser event 관측/안전한 닫힘 확인은 실행 모듈에서 별도. 자동 확인 또는 약관/삭제 확인 클릭 금지.
- locator.pattern 유지, 동일 row/동일 변수의 실제 ancestor scope 확인 없이는 입력 위치를 합성하지 않는다. 별도 그룹/행 ID 필드 추가 안 함. action.effect는 예상 외부 변경 종류와 대상, 실제 결과 아님. 실행 때 정확 외부 대상·권한·승인·결과 확인. 변경 효과 미확인은 무효과 아님. access 문자열은 관측 계정/준비 범위 표시이며 실제 조건 충족 증명 아님; 쓰기 전용 준비 규칙은 원천과 scoped 조건 또는 서비스 gate에서 확인.
- 기존 크몽 KM-T080 로고 CLICK은 변경 없는 TEMP 사례만 확인. 무조건 동작을 제거하고 locator 및 이전 행동/관측 조건을 semantic-validation.json에 보존.
- 51 페이지/57 요소/51 INPUT 유지, actions 56→55, 199개 변환 의미 및 51 INPUT 연결 유지. 37 빈 페이지는 원천 URL 인벤토리; 3 access-only, 34 현재 연결/접근 규격 없음. 완전한 CRUD 조사 전 삭제하지 않으며 실행 대상으로 취급하지 않는다.

## 검증

semantic-validation.json: 원천별 판단, 보류 근거, 33개 정적 검사 및 44개 합성 사례. verify-reference.mjs 재현. 표준 JSON Schema 엔진/PG/CI/제품 실행·독립 검증은 미수행. 레슨 구조와 물리 DDL, operations 변경 없음.
