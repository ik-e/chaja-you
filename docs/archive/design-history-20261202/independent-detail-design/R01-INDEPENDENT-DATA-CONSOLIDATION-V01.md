# 독립 설계 통합 보완 v0.9 — RQ04~06 (2026-12-02)

기준 `a7399360000594c6c6105e67edda3144e081c111`. 기획 및 공통 기준선, 사용자 승인 D01~D12와 기존 H1~H9 호환성 유지. **독립 설계 후보**. [정형 변경 계약](r01-independent-data-consolidation-v01.json) · [교환/저장 delta 스키마](r01-independent-data-consolidation-schema-v01.json) · [합성 검증](r01-independent-data-consolidation-results-v01.json). 기존 v0.8 FC01~03을 대체하지 않고 아래 명시 위치만 변경한다. 기존 기록·기준선과 실제 제품은 수정하지 않는다.

| 결함 | 보완 | 하지 않는 것 |
|---|---|---|
| RQ04 / FC04 | 공통 가격에 대해 금액 등 독립 항목의 명시 부분 차이만 저장. 정확 단위 guard 및 합성 후 검증. | 무조건 재귀 병합, 단위 자동 환산, 가격 그룹 전부 중복 입력 |
| RQ05 / FC05 | D09 레슨별 마지막 확인값 유지. 권한 있는 동일 공유 대상의 정확 범위·신규 확인 근거를 이용해 필요한 경우 재확인 안내만 파생. | 공유 정본으로 변경, 다른 레슨 APPLIED 자동 덮어쓰기, 자동 외부 조회 |
| RQ06 / FC06 | 목표별 선택 동결, 준비값의 원자적 이동, 승인 이력의 불변 참조, 기존 command/history 이용. | 동일 수락 선택·준비 본문 중복 보존, 추가 레슨 버전/테이블, READ/DELETE 등록 양식 강제 |

## FC04: 정보 재사용과 정확한 의미

`lesson_content.schema_version=v2` 확장 후보에서만 `lesson.price` 플랫폼/정확 대상 override의 PATCH를 허용한다. 공통값은 기존 VALUE/CLEAR; 다른 필드는 whole-field 규칙 유지. 예: 공통 6회×120분, 150,000원 PACKAGE. 크몽 금액 180,000원만 지정하면 공통 통화·단위·회차·시간 유지. 공통 단위가 PER_HOUR로 바뀌면 기존 금액 patch 적용 차단(구분된 오류, 해당 목표만 보완). 통화/단위 변경은 명시 VALUE 전체 및 규칙 검증. CLEAR는 해당 값 제거, 0/false 및 unset과 구별. 다른 플랫폼 영향 없음. UI04/A11/A12 → TX01B → I2/AC05 TX02A → UI05 FC03 → TX02B → I4: 전송/승인은 합성된 최종 값만 사용; APPLIED 독립.

## FC05: 공유 대상의 확인 의미

한 레슨의 APPLIED는 그 레슨의 정확 연결에서 마지막 확인한 값. D09 승인 및 D12 단일 행 구조 유지. 다른 레슨에서 같은 공유 프로필이 변경되었다는 정확 권한·확인·순서 근거가 있으면 기존 사실은 그대로 두고 A18 응답에 경로별 재확인 안내만 추가. 비교 기준을 확실히 못 맞추면 UNKNOWN 표시; 새 값을 다른 레슨에서 복제하거나 최신 확인이라고 표시하지 않는다. UI03/UI07 기존 화면과 FC02 명시 STATUS/EFFECT 조회 활용. 공유 대상 해제 및 삭제는 기존 정책 유지. 다른 레슨 ID/값/기록 노출 금지.

## FC06: 준비와 수락의 생애주기

수락 전 목표별 선택/준비만 수정 가능. 수락 시 동일 transaction에서 해당 selection을 동결하고 필요한 준비 데이터는 accepted_inputs로 이동, 해당 prep 및 현재 승인 포인터 제거, history/receipt 원자 기록. approved_scope_ref는 해당 목표가 포함된 불변 승인 기록을 참조. 동일 명령 재확인은 동일 receipt; 다른 digest 충돌. 다른 미수락 목표와 이후 LATEST 수정은 이미 수락한 데이터에 영향 없음. FC02 READ는 exact QuerySpec 한 곳 유지, 승인 범위가 필요한 DELETE는 정확 효과만 승인하며 가짜 정보 준비/원본을 만들지 않는다. I4와 결과·평가 뷰는 accepted basis를 참조. Legacy H1~H9 default wire/기존 데이터는 무손실 호환 시험 전 변경 금지.

## 부분 설계의 연결 및 검증 범위

| 부분 | 활성 참조 | 검증해야 할 연결 |
|---|---|---|
| DB | v0.7 + FC04~06 명시 delta | 가격 합성/자료 참조, 공유 근거, 목표별 atomic move/locks/history |
| API | v0.2 + FC01~06 | 기존 H1~H9 유지; 확장 A11/A12, A18, H4/H5/H7/H8 버전 협의 |
| UI | v0.1 + FC01~06 | 상속/명시 차이 표시, 기존 비교/승인/결과 화면 활용 |
| 서비스/아키텍처 | AC03/05/07, I2/I4/I5 | 단일 정본, 외부 입출력 최종 합성값 및 정확 고정 목표 |
| 외부 연동 | EX06/EX07, FC02 | 기존 승인·지원·허용·독립 readback HOLD |
| 운영/평가 | 기존 history/SV | 정확 수락 목표 및 사용자 순부담, 실측 전 성공 주장 금지 |

새 relation/route/screen/service 없음. 10관계·43기존 API+A35는 여전히 후보. 실제 PG/HTTP/browser/실제 플랫폼/IF/사용자 가치 및 전체 Draft 2020-12 validation 미실행. RQ07 최소성/ RQ08 실제 검증 남음. 설계 보완을 제품 완료 또는 팀 채택으로 해석 금지.
