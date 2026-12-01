# 공통 설계 기준선 — 2026-12-01

**R01 / TASK-058 · 채택(설계 브랜치 한정) · 상세 통합 검증 진행 대상**

기준선 재검토 BR03에 대한 사용자 지시: '상세 설계에서 로컬 저장이 가능하다면 기능적으로 지원해도 문제는 없는데 대신 사용자 편의성이 감소하면 안돼. 나머지는 권장대로 진행하면 될 것 같은데'

R01가 재검토 BR03의 조건부 로컬 복구 및 나머지 권장안을 승인함에 따라 공통 설계 기준선 채택. 현재 R01 설계 브랜치 한정. 기존 main 정본/공동 R1 pin 보존, 상세 IF/팀원 직접 판정 및 실제 실행·구현 재개 별도.

## 최종 사용자 검토 안내

**검토 대상: 2026-12-01 공통 설계 기준선 (R01 설계 브랜치에서 승인 방향 적용).** 실제 정형 기준선은 `common-design-baseline.json`이며 기존 검토 후보 및 공동 R1 pin은 불변이다. 아래 표는 이미 승인된 판단 기준의 최종 확인용 요약이며 새 결정이나 상세 기능 활성화가 아니다. 이 문서를 검토한 뒤 필요한 의미 충돌 또는 수정만 지적하면 된다.

| 선행 결정/공통 기준 | 검토 대상 | 최종 판단 |
| --- | --- | --- |
| D01 / C01 | 서비스 목적·범위 | 개별 음악 레슨 강사의 반복 업무 부담 감소. 등록·갱신·삭제·조회 및 관련 선행 지원·가이드. 외부 실제 지원과 MVP는 별도. |
| D02 / C02 | 주체·권한 | 사용자/자체 시스템/외부 시스템 구별, 계정·권한·인증·세션·업무 승인 독립, 직접 인증; SNS 공유는 정확 명시 동의 및 실제 허용·보안 확인 전 HOLD. |
| D03 / C03 | 3종 저장본 | 동일 lesson_id의 편집본·최신본·반영본 독립. 자동저장 편집본만, 명시 확정 최신본, 실제 확인 반영본. 전체 과거 본문 누적·네 번째 본 없음; 업무 고정 근거는 별개. |
| D04 / C01·02 | 외부 대상·지원 | 외부 계정·관리 대상·상위/공유 관계와 권한을 확인; 사용자 요청과 실제 지원·허용·효과를 구별. |
| D05 / C03·04 | 정보 준비 | 업무 지정값>플랫폼별 적용값>공통값. 의미 보존·필수 검증, 불확실하면 확인. 정보 사용/내부 저장/외부 반영 독립; 미리보기 생략은 승인·검증 면제 아님. |
| D06 / C04·07 | 승인·실행·오류 | 정확 효과·대상·적용값·영향의 필요한 승인 후 수락 입력/범위 고정. 일반 취소/변경/재개/rollback 없음. 동일 키·내용 기존 결과, 다른 내용 충돌, 불명 효과 재쓰기 차단, 안전한 독립 목표만 조건부 계속. |
| D07 / C05·08 | 결과·완료 | 수락·시도·효과·관측·목표 결과·반영값 구별. 접수/승인/공개 별개, 종료 수락 목표만 집계, 불명은 충분한 증거로만 보완. 34개 외부 목표 모두 실행 HOLD. |
| D08 / C06 | 삭제·보존 | 내부 삭제/외부 삭제/계정·등록물 관계 해제/인증 폐기 독립. 수락 전 정확 경합 제한과 참조 보호, 실제 권한 상실 즉시 차단. 계정/레슨·관계·저장본 상태 구별, 논리 삭제와 실제 파기 독립. |
| SC01 / OV07 | 조건부 로컬 복구 | 상세 실현·안전·사용자 편의성 비저하 확인 시만 같은 기기 작성분 복구 지원. 정상 경로 선택 강제 없음. 실제 상충 시만 선택, 정확 사본만 정리, 새 작성분 보호. 기존 서버 흐름 유지, 활성 HOLD. |
| SV / C07·08 | 서비스 가치·설계 경계 | 7개 서비스 기준 및 정량·정성·필수 조건 참조; 공통 의미·책임·영향을 고정하고 상세 테이블/필드/UI 등 위임. 실제 평가·구현·실행 별도 승인. |

**검토 기준:** 의미·대상·상태·동작의 구별, 판단의 정합성, 책임 및 영향 범위의 명확성. 상세 구현·화면·물리 모델·수치 자체는 필요한 계약을 통해 담당자에게 위임한다.

## 최종 검증 및 남은 경계

이전 저장 중단 이후 최종 정형 기준선 및 기존 사람 검토용 문서가 저장되어 있음을 확인했다. 35개 고정 참조는 이전 직접 대조 27개 중 정확 tuple 불변 23개 재사용, 변경/추가 12개 직접 재조회로 모두 일치. 최종 정합성 검사 8/8 및 로컬 복구 대표 판단 모형 15/15 통과.

| 검사 | 판정 | 범위 |
| --- | --- | --- |
| FR01 기준선 참조와 승인 권위 | PASS | 35개 정본·8개 C 및 승인 근거 연결 |
| FR02 공통 판단·오류·로컬 적용 | PASS | 10개 독립 CP, 12 EP, SC01 및 OV07 동일; 상세 활성 보류 |
| FR03 기존 동작·흐름·스토리 유지 | PASS | 314 기본/349 검토행·176 기본 흐름·48 목적, 기존 B-104/B21/HOLD01 |
| FR04 생애주기 정확 구별 | PASS | 16개 축/50개 값 및 삭제·관계·저장본 독립 |
| FR05 실제 플랫폼 지원·목표 경계 | PASS | 28개 업무 중 직접 기능 근거 23개, 34개 목표 외부 실행 HOLD |
| FR06 팀원 상세 및 서비스 기준 경계 | PASS | 기존 TASK/IF·HOLD 및 7개 SV 설계 기준, 대리 ACK/실제 평가 없음 |
| FR07 사용자 편의성·권리 경계 | PASS | 조건부 지원, 편의성 비저하, 정확 소유·충돌·보호 |
| FR08 로컬 정책 대표 판단 대조 | PASS | 15개 축약 참조 판단 모형, 제품 실행/실측 아님 |

| 로컬 복구 대표 모형 | 기대 및 실제 | 결과 |
| --- | --- | --- |
| L01 정상 저장, 추가 선택 없음 | confirmed_server_no_extra_choice | PASS |
| L02 기능 미지원 | server_path_only | PASS |
| L03 편의성 저하 | server_path_only | PASS |
| L04 상세 활성 미승인 | server_path_only | PASS |
| L05 동일 기기 로컬만 변경 | restore_edit_context_only | PASS |
| L06 서버만 변경 | server_path_only | PASS |
| L07 동일 기기 양쪽 상충 | choice_only_conflict | PASS |
| L08 양쪽 변경했지만 내용 동일 | confirmed_server_no_extra_choice | PASS |
| L09 다른 기기 | server_path_only | PASS |
| L10 서버 저장 결과 불명 | confirm_existing_save_preserve_local | PASS |
| L11 권한 상실 | protected_access_block | PASS |
| L12 저장 결과 정확 확인 | clear_exact_copy | PASS |
| L13 늦은 저장 성공·더 새로운 입력 | preserve_local_or_block_access | PASS |
| L14 저장 결과 미확인 | preserve_local_or_block_access | PASS |
| L15 다른 소유/작성 문맥 | preserve_local_or_block_access | PASS |

- FR01~08은 구조·참조·조건 경계 및 축약 참조 모형 검사. L01~15는 대표 판단 모형 재실행이며 실제 제품·브라우저·동시성·법적 조건·사용 편의성 실측 아님.

- 27개 기존 참조 직접 대조 결과 재사용, 23개 동일 path/ref/blob 및 12개 변경·추가 직접 조회 대조. 기존 검증 기록은 해당 시점의 근거로 유지.

- A01은 선행 결정의 고정 입력이며 아래 갱신하는 작업 진행 원장이 A01의 의미를 변경하지 않는다. 전체 자연어 조합 도달성·R02~05 상세 및 직접 최신 합의 미확인.

- 기존 TASK/PR69/main/고정 R1 유지, 실제 외부 목표 34개 및 로컬 기능 미활성; 별도 구현 재개 및 SV-W09 평가 승인 아님.

**사용자 확인 후:** 공통 기준선을 재작성하지 않고 R02~05 상세 설계 통합 검증으로 진행. H01~07 및 HOLD01의 미검증/미합의 범위만 HOLD. 구현 재개/실제 플랫폼 실행과 서비스 실제 평가는 별도 승인.

## 1. 공통 기준

| ID | 기준 | 준수 사항 |
| --- | --- | --- |
| C01 | 서비스 범위 | 등록·갱신(수정 포함)·삭제·조회. 초기 프로필 등 관련 선행 업무 및 기존 외부 미제출 초안 제출의 목적을 구별. 실제 지원·허용 없는 실행 금지. 직접 가이드와 외부 업무 완료 독립. 대상은 개별 음악 레슨 강사, 목적은 반복 등록·갱신·삭제·조회 부담 감소. 외부 초안 저장/조회·심사 철회·최초 프로필·대표/공개/활성은 관련성 및 실제 지원 조건 충족 범위. 상담·일정·출결·결제·수업 운영·매출 보장 및 장기 자동 모니터링 기본 제외. 7개 플랫폼 조사/설계는 MVP 지원 확정 아님. |
| C02 | 주체·권한·인증 | 사용자/자체 시스템/외부 시스템. 계정·소유·연결·인증·권한·업무 승인 독립. 사용자 직접 인증. SNS 재사용은 정확 범위 명시 동의+플랫폼 허용·보안·격리·권한·지원·IF 확인 전 HOLD. 뷰어/Grant와 업무 세션 독립, 권한 상실 즉시 영향 접근·추가 효과 차단, 필요 비밀 실제 폐기. H6 same-origin, grant 메모리 전달 및 URL/로그 금지, H8 유지. 외부 계정/정확 대상/상위·공유 범위 구별. 한 레슨의 여러 외부 대상 표현 가능, 동일 대상의 무제한 다중 레슨 연결 허용 아님. SNS 공유는 동일 사용자·명시 목적/계정/플랫폼/업무·승인 기간 내 조건부, 무단 승계·업무 종료 후 장기 이용 금지. |
| C03 | 세 저장본·정보 정확성 | ADR-004: 동일 lesson_id, 편집본·최신본·반영본 각 최대 한 논리 집합, 독립 변경. 자동저장 편집본만, 최신본 명시 확정, 외부 정보 변경은 최신본 기준. 업무별 보완/승인 입력 별개. 전체 과거 본문 누적 금지, 수락 업무 최소 근거 보존. 정확 확인 범위만 반영, 마지막 확인값 유지. 출처·단위·권리·공유 영향 검증, 근거 없는 값 생성 금지. 독립 관리 레슨은 별도 ID 가능. 업무 지정값 > 플랫폼별 적용값 > 공통값; 미입력·명시 제거·0/false·미확인 구별. 외부 조회/가져오기와 명시 저장 독립. 마지막 저장본 부재만으로 레슨 자동 삭제 금지. SC01/OV07: 같은 기기 미저장 작성분 보호/복구는 상세 실현 가능·안전·편의성 비저하 확인 시 조건부 허용, 정상 경로 추가 확인/선택 강제 없음; 별도 저장본 없음, 미검증 활성 금지. |
| C04 | 요청·승인·수락 | 개별/명시 선택 일괄의 정확 적용값·대상·효과·영향 검증, 외부 변경 명시 승인. 순수 조회·내부 저장·준비와 외부 변경 승인 독립. 실질 변경 재검증 및 필요한 재승인. 수락 고정 입력·범위 변경 금지, 미수락 외부 변경 금지, 수락 후 일반 취소/변경/재개/rollback 없음. 별도 승인 대기 필요 확인 시만 수락 전 철회 검토. 미리보기 기본 표시, 사용자 설정으로 별도 화면/중복 확인 생략 가능하나 정확 적용값·범위 확인과 필수 검증/승인은 생략하지 않음. 조회/삭제/내용 없는 갱신에 등록 양식 강제 금지. |
| C05 | 결과·관측·후속 | 수락/시도/목표 결과/조회/외부 상태/마지막 확인 독립. 정확 목표·대상·범위·시점 충분한 독립 근거만 확정. 접수/승인/공개/삭제 구별, 상품 존재나 승인 전 표시만으로 이번 제출 확정 금지. 미수락 후보 목표 결과 없음; 종료 수락 목표만 집계, 부분 효과와 불명 구별. ENDED 후 새 허용 조회로 UNKNOWN 보완; 자동 재실행 없음. 상태 충족형 무변경 허용·증거·안전 확인 전 비활성, 기존 34 목표 P02 유지. |
| C06 | 삭제·연결·보존 | 내부 계정/레슨/저장본 삭제, 관리 연결 해제, 외부 삭제, 인증 정리 독립. 명시 확인 후 충돌 신규 수락 제한, K-025 사전 영향 검증·기존 업무 안전 종료·참조 보호 후 삭제 수락. 실제 권한 상실 즉시 차단. 수락 후 필수 정리 미확인은 DELETING, 논리 삭제와 실제 파기 독립. 운영 최소 근거와 활성 데이터/법적 필요 보존 구별, 목적 종료 후 파기; 인증 비밀 실제 폐기. 기간/백업/법적 근거 상세 미결. DELETING/DELETED는 계정·레슨(ST11/12), 관계 ST14 LINKED/UNLINKED, 저장본 ST13 PRESENT/ABSENT 별도. 계정 연결 해제 자체로 등록물 관리 관계/마지막 확인값 자동 삭제 금지. 논리 참조 제거와 물리 파기 독립, 미수락 요청 거부/종료 시 정확 신규 수락 제한 재평가. |
| C07 | 오류·중복·운영 | 검증된 동일 명령·동일 내용 기존 결과, 같은 키 다른 내용 충돌. 불명 동일 쓰기 차단, 미발생/지연 불가 근거 및 새 준비·승인·수락 후 새 쓰기; 안전 읽기 독립. 정확 오류 영향 차단, 확인된 성공 보호, 독립 안전과 계속 정책 확인된 수락 목표만 계속; 전체 안전 상실 전체 차단. 자동 재시도 0, 자동 알림 비활성. SV/EP12 비민감 최소 근거. 로컬 사본은 서버 저장 결과 증거 아님. 동일 대응 세대/내용 확인 후 정확 사본만 정리, 더 새로운 작성분 보호. 실제 충돌에서만 선택. |
| C08 | 실제 지원·계약·단계 | 기능 존재/지원/대행 허용/실행/완료 증거 각각 검증. 7개 플랫폼×4개 업무 28행 중 23행 직접 기능 근거·5행 기능 자체 미확인, 34개 세부 논리 목표 정의. 뮬 최신글 올리기 등 정확 효과 미검증 별도. 어느 숫자도 실제 지원/실행 승인 아님. 34 목표 외부 실행 HOLD. R1 기존 합의와 최신 변경 영향 구별; 제공자·영향 소비자 직접 합의, 미합의 구간만 HOLD. 실제 실행/자동 모니터링/P2/SV-W09 비활성, 별도 승인 전 제품 변경 금지. |

## 2. 로컬 저장 및 복구

상세 설계에서 안전하고 실현 가능한 로컬 저장/복구가 확인되고 사용자 편의성이 감소하지 않는 경우에만 편집본 자동저장·충돌·복귀의 조건부 지원을 허용한다. 정상 편집/저장/복귀에 추가 확인·선택·단계를 강제하지 않는다. 같은 기기의 정확 사용자·편집 문맥(lesson_id가 생긴 뒤에는 해당 레슨) 작성분만 대상으로 서버의 실제 확인 저장본/세대 및 기존 명령 결과를 비교한다. 서버만 변경되었거나 다른 기기는 서버 확인본, 로컬만 유효하게 변경된 경우는 권한·정확 기준 확인 후 편리한 복귀, 양쪽이 다르게 변경되어 실제 선택이 필요한 경우만 이해 가능한 선택; 자동 병합·서버 확정값 덮어쓰기·최신본/반영본 자동 변경 금지. 저장 성공/명령 결과 불명 및 지연 쓰기 가능성은 기존 CP-02/EP04/08에 따른 정확 재조회와 안전 처리, 복구 선택은 새 서버 쓰기 수락이나 외부 변경 승인이 아님. 동일 내용/세대 저장 확인 후 정확 대응 사본만 정리하고 더 새로운 작성분 보호. 명시 확정/폐기/로그아웃·소유/권한 상실 등의 정확 문맥에서 유효 접근·필요 정리 조건을 검증, 불필요 민감정보/인증 비밀 저장 금지. 기간·매체·용량·정리·충돌 제어·UI·실측·보안 상세는 R02/R03/R04 협의; 지원 불가 또는 편의성 저하/안전 미확인 시 기존 서버 편집본 경로 유지하고 로컬 기능 미활성. 교차 기기의 미저장 복구·독립 일반 이력·별도 논리 저장본을 추가하지 않는다.

B-104/B21/HOLD01: 조건부 설계 허용, 상세 활성 보류. R02/R03/R04 및 IF-01/02/07/08. 기존 서버 흐름 유지.

## 3. 고정 정본 및 적용 순서

**1.** main ADR-004 및 명시 승인, 12/1 D01~08·SC·CP 10개 유지 정책 우선. 통합·참조 CP는 가리키는 정본. 11/30 D/I 및 W04 구별 경계 D와 12/1 D namespace 구별. PLAN은 설계 입력이며 제품 범위 미채택. ADR-JSON이 생성 MD의 원본. 기존 A1~A4 유지 범위와 현재 단계 제한 보존.

[ADR-004 레슨 3종 관리](https://github.com/ik-e/chaja-you/blob/c1b5b4ef940bef551d3e42e534d60498b45ba014/docs/adr/ADR-004_%EB%A0%88%EC%8A%A8_3%EC%A2%85_%EA%B4%80%EB%A6%AC.md) · [A01 선행 결정 D01~D08](https://github.com/ik-e/chaja-you/blob/117772ba38db43d2253b05841c106e73caa57956/docs/artifacts/planning/lesson-registration-20261126/integrated/planning-first-20261130/predecision-register.json) · [SC 서비스 범위](https://github.com/ik-e/chaja-you/blob/86dcbd6f0ae0f8a1380a6c22cd1fe1e60022a73e/docs/artifacts/planning/lesson-registration-20261126/integrated/planning-first-20261130/w03-remediated-action-scope.json) · [CP 공통 정책 원장](https://github.com/ik-e/chaja-you/blob/86dcbd6f0ae0f8a1380a6c22cd1fe1e60022a73e/docs/artifacts/planning/lesson-registration-20261126/integrated/planning-first-20261130/common-policy-ledger.json) · [ADR-JSON ADR-004 정형 원본](https://github.com/ik-e/chaja-you/blob/c1b5b4ef940bef551d3e42e534d60498b45ba014/docs/adr/ADR-004_%EB%A0%88%EC%8A%A8_3%EC%A2%85_%EA%B4%80%EB%A6%AC.json) · [PLAN 기획 V1.2 (설계 입력, 제품 범위 미채택)](https://github.com/ik-e/chaja-you/blob/aeb420aa7c4a505d5cb549d01805e8e0d321e1f2/docs/artifacts/planning/lesson-registration-20261123/proposal-v1.2.json) · [A-LEGACY 기존 상위 승인 A1~A4](https://github.com/ik-e/chaja-you/blob/aeb420aa7c4a505d5cb549d01805e8e0d321e1f2/docs/artifacts/design/lesson-registration-20261124/top-design-amendment-v1.json)

**2.** 현행 개념 w04-semantic-concepts, 동작·흐름·상태·스토리 원장 및 W04 F01~04. 기존 R1 J01 파일과 현행 개념을 구별. 원본과 ID 보존.

[J01 현행 공통 개념·관계·상태](https://github.com/ik-e/chaja-you/blob/cb4760becfba52909744de4bce2a217c1c80dbe7/docs/artifacts/planning/lesson-registration-20261126/integrated/planning-first-20261130/w04-semantic-concepts.json) · [J02 원자 동작](https://github.com/ik-e/chaja-you/blob/cb4760becfba52909744de4bce2a217c1c80dbe7/docs/artifacts/planning/lesson-registration-20261126/integrated/planning-first-20261130/w04-q06-consolidated.json) · [J03 동작 원장](https://github.com/ik-e/chaja-you/blob/cb4760becfba52909744de4bce2a217c1c80dbe7/docs/artifacts/planning/lesson-registration-20261126/integrated/planning-first-20261130/w05-service-action-ledger.json) · [J04 흐름 원장](https://github.com/ik-e/chaja-you/blob/cb4760becfba52909744de4bce2a217c1c80dbe7/docs/artifacts/planning/lesson-registration-20261126/integrated/planning-first-20261130/w05-flow-dependencies.json) · [J05 상태 전이](https://github.com/ik-e/chaja-you/blob/cb4760becfba52909744de4bce2a217c1c80dbe7/docs/artifacts/planning/lesson-registration-20261126/integrated/planning-first-20261130/w05-state-transition-ledger.json) · [J06 사용자 스토리](https://github.com/ik-e/chaja-you/blob/cb4760becfba52909744de4bce2a217c1c80dbe7/docs/artifacts/planning/lesson-registration-20261126/integrated/planning-first-20261130/w05-user-stories.json) · [W04 구별 기준과 F01~04](https://github.com/ik-e/chaja-you/blob/117772ba38db43d2253b05841c106e73caa57956/docs/artifacts/planning/lesson-registration-20261126/integrated/planning-first-20261130/w04-distinguishability-closeout.json)

**3.** AM01~08·INT01~05 및 최신 OV01~07·EP01~12 정확 보완 범위를 적용. 최신 CP 판단이 적용 기준; 관련 원본의 충돌 문구/조건만 보완. 조건부 기능 활성 아님. OV07은 SC01 승인 조건과 삭제/인증 정확 문맥을 적용.

[J07 AM01~08 의미 보완](https://github.com/ik-e/chaja-you/blob/cb4760becfba52909744de4bce2a217c1c80dbe7/docs/artifacts/planning/lesson-registration-20261126/integrated/planning-first-20261130/w05-semantic-amendments.json) · [J08 INT01~05 통합 보완](https://github.com/ik-e/chaja-you/blob/cb4760becfba52909744de4bce2a217c1c80dbe7/docs/artifacts/planning/lesson-registration-20261126/integrated/planning-first-20261130/w05-integration-refinements.json) · [J09 OV01~06 현행 적용 뷰](https://github.com/ik-e/chaja-you/blob/86dcbd6f0ae0f8a1380a6c22cd1fe1e60022a73e/docs/artifacts/planning/lesson-registration-20261126/integrated/planning-first-20261130/w05-w06-policy-overlay.json) · [J11 EP01~12 오류 정책](https://github.com/ik-e/chaja-you/blob/86dcbd6f0ae0f8a1380a6c22cd1fe1e60022a73e/docs/artifacts/planning/lesson-registration-20261126/integrated/planning-first-20261130/w06-error-response-policy.json) · [CP 공통 정책 원장](https://github.com/ik-e/chaja-you/blob/86dcbd6f0ae0f8a1380a6c22cd1fe1e60022a73e/docs/artifacts/planning/lesson-registration-20261126/integrated/planning-first-20261130/common-policy-ledger.json)

**4.** 조사·검증·IF·SV·배정은 각 권위별 참조. 실제 지원/허용·법적 근거·팀원 ACK·실행 권한 별개. R1 고정은 검토 재현용; 최신 ACK로 승계 금지. WIRE/IB는 기존 채택 계약·대조 및 유지된 불변조건의 권위이며 새 상세 일괄 채택 아님. SV 상위 기준은 SV-M/SV-V 상세 증거 규칙과 함께 사용.

[J10 플랫폼 업무 근거](https://github.com/ik-e/chaja-you/blob/cb4760becfba52909744de4bce2a217c1c80dbe7/docs/artifacts/planning/lesson-registration-20261126/integrated/planning-first-20261130/w06-platform-work-evidence.json) · [J12 오류 사례 분류](https://github.com/ik-e/chaja-you/blob/cb4760becfba52909744de4bce2a217c1c80dbe7/docs/artifacts/planning/lesson-registration-20261126/integrated/planning-first-20261130/w06-r02-error-case-mapping.json) · [J15 공통 상태/판정](https://github.com/ik-e/chaja-you/blob/d218884134d937098aca07cf7160090b44b0297d/docs/artifacts/planning/lesson-registration-20261126/integrated/planning-first-20261130/d07-state-baseline-proposal.json) · [J16 플랫폼별 완료 목표](https://github.com/ik-e/chaja-you/blob/d218884134d937098aca07cf7160090b44b0297d/docs/artifacts/planning/lesson-registration-20261126/integrated/planning-first-20261130/d07-platform-completion-proposal.json) · [IV 통합 검증 정형 원장](https://github.com/ik-e/chaja-you/blob/117772ba38db43d2253b05841c106e73caa57956/docs/artifacts/planning/lesson-registration-20261126/integrated/planning-first-20261130/common-design-internal-integration-review.json) · [IV-H 통합 검증 보고서](https://github.com/ik-e/chaja-you/blob/117772ba38db43d2253b05841c106e73caa57956/docs/artifacts/planning/lesson-registration-20261126/integrated/planning-first-20261130/COMMON-DESIGN-INTERNAL-INTEGRATION-REVIEW.md) · [IF 의존 관계/IF 원장](https://github.com/ik-e/chaja-you/blob/117772ba38db43d2253b05841c106e73caa57956/docs/artifacts/planning/lesson-registration-20261126/integrated/planning-first-20261130/common-design-dependency-review.json) · [SV 서비스 기준 정본 (version 0.3, V0.3.1 검증 보완 기준)](https://github.com/ik-e/chaja-you/blob/42c56c7d5496827255a506c631eb690194c8a4b9/docs/artifacts/planning/lesson-registration-20261130/R01/service-evaluation/service-criteria-v0.3.json) · [ASSIGN 전원 통합 검토 배정](https://github.com/ik-e/chaja-you/blob/97df57ab15777272eb66e1f37dbbb3257bda3d4b/docs/human/responses/HRESP-20261201-01_integrated-design-review-assignment.md) · [R1 공동 검토 R1 인덱스](https://github.com/ik-e/chaja-you/blob/117772ba38db43d2253b05841c106e73caa57956/docs/artifacts/planning/lesson-registration-20261126/integrated/planning-first-20261130/common-design-review-baseline.json) · [WIRE 기존 채택 공통 계약 H6/H8](https://github.com/ik-e/chaja-you/blob/c1b5b4ef940bef551d3e42e534d60498b45ba014/docs/artifacts/design/lesson-registration-20261124/common-integration-v1.json) · [IB 기존 구현 방향 IB](https://github.com/ik-e/chaja-you/blob/c1b5b4ef940bef551d3e42e534d60498b45ba014/product/lesson-registration/contracts/IMPLEMENTATION-BINDING.json) · [CURRENT 현행 제품 설계 내비게이션](https://github.com/ik-e/chaja-you/blob/c1b5b4ef940bef551d3e42e534d60498b45ba014/docs/design/lesson-registration/CURRENT-DESIGN.json) · [SV-M SV V0.2.1 측정·증거 기준](https://github.com/ik-e/chaja-you/blob/42c56c7d5496827255a506c631eb690194c8a4b9/docs/artifacts/planning/lesson-registration-20261130/R01/service-evaluation/measurement-v0.2.json) · [SV-V SV V0.3.1 검증 보완](https://github.com/ik-e/chaja-you/blob/42c56c7d5496827255a506c631eb690194c8a4b9/docs/artifacts/planning/lesson-registration-20261130/R01/service-evaluation/19-SV-VERIFICATION-FOLLOWUP.md)

## 4. 상세 검토

| 담당 | 기존 TASK | 검토 |
| --- | --- | --- |
| R01 | TASK-058 | 공통 판단·서비스 가치·기준선 채택/변경 및 영향 통합. 본인 공통 내부 검증 완료; 최종 채택/팀원 직접 검토 별도. |
| R02 | TASK-060 | R1 표본 C03/C05/C06 ACK, C04/C07/C08 HOLD 및 과거 전체 보존 참조 CHANGE_REQUEST. 최신 main은 ADR-004에 맞는 최신본 한 건 및 업무 근거 분리·기존 외부 초안 제출 사례 반영. DB/FK/정리/보존·H4/H5·자동저장/복원·실제 관측/IF 검증 남음. 과거 전체 보존 문제 재등록하지 않음. SC01/OV07 조건부 로컬 저장/복구: 실제 실현·안전·편의성 비저하와 동일 문맥/세대·정리 검증. 기존 TASK에서 협의. |
| R03 | TASK-061 | 시스템 상태/API/수락·고정 입력·명령/시도/결과·관측·불명, 삭제 사전 게이트·권한 상실, 계속/재시도/후속 읽기·viewer, 기존 enum/필드 표현 가능성. 기존 부분 합의·mock 근거 재사용, 최신 4개 범위 공식 직접 판정 미확인. SC01/OV07 조건부 로컬 저장/복구: 실제 실현·안전·편의성 비저하와 동일 문맥/세대·정리 검증. 기존 TASK에서 협의. |
| R04 | TASK-062 | SVO/정상·오류·복귀, 세 저장본, 필요한 승인, SNS 공유 동의·권한·업무 승인 분리, 기존 초안 제출, 삭제 경합·직접 안내·결과. 5개 화면 mock 제안 확인. SNS 1회/총 4회 가정은 실제 허용 및 명시 승인 전 보장 금지; 자동저장 수치는 후보. 최신 직접 판정 미확인. SC01/OV07 조건부 로컬 저장/복구: 실제 실현·안전·편의성 비저하와 동일 문맥/세대·정리 검증. 기존 TASK에서 협의. |
| R05 | TASK-063 | 정확 플랫폼 대상·효과·지원/허용·권한/증거·세션 격리/폐기, SNS 재사용 및 기존 초안의 이번 접수, 불명 쓰기 차단. R01 전달 R1 의견에서 공통 구조 차단 미발견; R05 자체 최신 ACK/원본 미확인, 외부 IF HOLD, 기존 부재/복귀 협의 유지. |

| IF | 검토 영향 | 상태 |
| --- | --- | --- |
| IF-01 | IV01 삭제 경합, IV03 정보 보완·승인 및 결과 UI/API; OV07 같은 기기 작성분/서버 확인본·명령 결과·충돌·복귀·정리 및 정상 경로 편의성 비저하 검증 | DIRECT_SEGMENT_REVIEW_PENDING |
| IF-02 | IV01 삭제 사전 경합·명령·참조/보존, ADR-004 DB/FK와 승인 입력; OV07 같은 기기 작성분/서버 확인본·명령 결과·충돌·복귀·정리 및 정상 경로 편의성 비저하 검증 | DIRECT_SEGMENT_REVIEW_PENDING |
| IF-03 | IV03 적용값/최신본·필요 승인·H4/H5 | DIRECT_SEGMENT_REVIEW_PENDING |
| IF-04 | IV02 SNS 공유 허용, IV07 기존 외부 초안 대상/공유 영향/플랫폼 규격 | HOLD_EXTERNAL_SEGMENT |
| IF-05 | IV01 삭제·실행 경합, IV02 권한/세션, IV04 계속, IV06/07 목표 효과·증거 | HOLD_EXTERNAL_SEGMENT |
| IF-06 | IV02 직접 인증·공유 동의·viewer/세션·폐기 | HOLD_EXTERNAL_SEGMENT |
| IF-07 | IV03 보완 정보·필수/권리 및 승인 구별; OV07 같은 기기 작성분/서버 확인본·명령 결과·충돌·복귀·정리 및 정상 경로 편의성 비저하 검증 | DIRECT_SEGMENT_REVIEW_PENDING |
| IF-08 | IV01/02/04/06/07 오류/불명/후속·보호, 외부 구간; OV07 같은 기기 작성분/서버 확인본·명령 결과·충돌·복귀·정리 및 정상 경로 편의성 비저하 검증 | DIRECT_SEGMENT_REVIEW_PENDING |

| 보류 | 조건 |
| --- | --- |
| H01 | 기본 자동 재시도 0회 유지. 안전 내부 허용목록/횟수/시간/시험 합의 전 활성 금지. |
| H02 | SNS 인증 공유 명시 승인+플랫폼별 허용/보안/지원, 직접 인증 원칙. E07/E08 및 수락 후 계속/정확 적용 IF 미결. |
| H03 | 별도 승인 대기 단계의 존재/필요 확인 시만 수락 전 철회 검토. 수락 후 일반 취소 없음. |
| H04 | 경합·신규 제한·안전 종료·수락/정리·권한 상실·보존 목적 분리. R02/R03의 참조/정리/기간·백업·법적 근거 검토; 관련 미확인 파기/삭제 완료 판정 차단. |
| H05 | SV-W07/EP12와 SV-W08 검토; 수신자·권한·임계치·채널·보존 미결. |
| H06 | 상태 충족형과 행위 발생형 구별; 무변경 허용 목표/충족 증거 개별 검증 전 자동 CONFIRMED 금지. 실제 지원/허용/독립 readback 미확인. |
| H07 | 직접 합의 및 영향 검증; 외부 IF-04/05/06·08 외부 구간 HOLD. 신규 정책 아님. |

## 5. 검증

| 검사 | 결과 |
| --- | --- |
| 고정 참조 35개 | PASS |
| 기존 8개 C 및 참조 | PASS |
| 승인된 SC01/OV07 적용 | PASS |
| 기존 설계 규모 유지 | PASS |
| 기존 CP/EP 및 생애주기 구별 | PASS |
| 플랫폼 근거와 실행 경계 | PASS |
| 편의성·저장 경계 | PASS |
| 기존 담당·IF·보류 보존 | PASS |
| 평가 정본/권위 | PASS |
| 승인/실행 구별 | PASS |

- 기준선 구성·기존 승인 및 참조 검사; 전체 자연어 의미/실제 제품·플랫폼·법적 검증 아님.

- 기존 내부 검증 14/14·11/11·45/45는 역사적 해당 범위 근거. 로컬 상세 실제 편의성·안전·실현 및 팀원 직접 합의 미검증.

- main/기존 팀원 문서/PR·TASK 변경 및 구현 재개·SV-W09 실제 평가 승인 아님.

[정형 기준선](common-design-baseline.json)
