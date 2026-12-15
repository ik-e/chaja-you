# 플랫폼 레퍼런스 V05.1 독립 재검증 — 검토 후보

2026-12-15 / 탈잉 제외 6개 플랫폼. **DB 및 main 반영 전 검토 후보이며 실행 승인 아님.**

## 결과
- 기존 커밋 fc94d6372ddc47777c9af5778b2c02a76b49427e의 V05 스키마와 6개 후보 JSON을 로컬에서 Git blob SHA까지 일치시켰다.
- 표준 JSON Schema 검증기와 독립적인 의미·모의 관측 판정 코드로 최종 144/144 검사 통과. 기존 스키마 단독의 반례 허용 17건을 재현하고 잘못된 구조 20건의 거부를 확인했다. 시험 수는 실제 외부 실행 사례 수가 아니다.
- 155개 필드/243개 전이/22개 복합 규칙/41개 결과 규칙은 원본 대응 및 설계 검토 범위이다. 실제 후보 33개 item(입력 28개), 127개 입력 보류. 힙합LE 실행 후보 0개. DOM·서버·PostgreSQL은 미검증.
- 기존 4개 테이블과 reference[] → page_url(string) → items[] → locator/input/read/flow[action]/outcomes[] 구조를 유지한다.

## 검토할 세부 변경
| 변경 | 실제 필요성 |
|---|---|
| choices.values[]의 각 항목을 {label?, value?}로 표현, value_kind 제거 | 표시명과 코드가 함께 관측되는 크몽, 표시명만 있는 뮬/힙합플레이야. 실제 값이 없는 경우 임의 추정 금지. |
| checks.phase=requery일 때 기존 page_url 참조 및 필요한 params | 숨고 관리·공개 재조회, 프람피 가격 행, 크몽 목록 필터. 실제 도착 URL·대상·계정/조회 범위를 비교. screen bind 부활 아님. |
| ref.params? | 서로 다른 지역/가격 행/등급의 변수를 명시할 때만. 동일 스코프는 재사용. |
| some/every.as | 관측 목록의 지역 변수로 활성 등급/반복 행 참조. |
| 의미 검사 | 중복 URL/locator/read, 역전 제약, 미정의 참조, 잘못된 native dialog action, 상수로 결과 확인 우회 및 미래 상태 선행 조건 금지. 데이터 키 추가 없이 검증. |

실제 후보 보완: HIPHOPPLAYA-P05.1-F08 설문 활성 requires 추가, KM-T061은 원본 audit에 보존하되 미확인 보완 입력의 결과로 승격하지 않음, 3개 선택지 필드의 표시명만 {label}로 이동. 33개 item 수 유지.

## 판정 원칙
when은 행동 이전, checks는 행동 이후, requires는 사용 요건. requery는 자동 화면 전이가 아니라 별도 정상 조회이다. 미확인·다른 계정·다른 필터·다른 ID·범위 누락은 성공이 아니다. params는 실제 참조의 변수이며 관측 확인을 대체하지 않는다. choices.complete는 관측 목록 범위이지 서버 수락 보장이 아니다. writes=null은 미확인, []는 관측 범위에서 변경 없음 확인, 알려진 효과 목록만으로 다른 효과의 부재를 단정하지 않는다. evidence와 certainty를 원본 범위에 한정한다. 현재 후보의 생략된 항목/빈 목록을 운영상 비적용/없음으로 읽지 않는다.

## 미해결
K-C09 동적 금지어의 문자열/단어 제약과 갱신/허용 읽기 계약. 실제 22개 복합/41개 결과를 모두 실행 가능한 참조로 연결하지 못했다. PostgreSQL 실행 파일과 설치 캐시 부재. DB DDL/기존 CHECK/main을 수정하지 않았다.

검토 파일: reference.v05.1.schema.json, *.candidate.json, validation-summary.json, coverage-review.md. 전체 시험 코드와 시험별 기대/실제 결과, 원본/수정본은 대화에 전달한 ZIP에 포함했다. 기존 V05 산출물은 보존한다.
