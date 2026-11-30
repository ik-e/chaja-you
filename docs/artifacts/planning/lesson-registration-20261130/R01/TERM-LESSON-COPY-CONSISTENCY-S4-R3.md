# 레슨 3종 관리 정합성 검증 · S4-R3

[ADR-004 확정 기준](https://github.com/ik-e/chaja-you/blob/aeb420aa7c4a505d5cb549d01805e8e0d321e1f2/docs/adr/ADR-004_레슨_3종_관리.md) · 기준 커밋 `30b2dee442e7896c92e7ad16242add2daf1de5f6` · [구조화 검증 원장](term-lesson-copy-consistency-s4-r3.json)

## 기존 상태

기존 동작 1,123개 대상·주소 검토, 47개 검사 PASS, 820개 HOLD 행. 71개 객체 생애주기 검토, 34개 검사 PASS; 7개 생성 후보, 37개 생성 연결 검토, 58개 추가 동작 검토 남음. 전체 의미 PASS 0. 이번 국소 검증으로 HOLD 수 감소를 주장하지 않는다.

## 발견 및 보완 기준

- D02/I05 전체 확정본 보존 규칙을 ADR-004로 대체
- D09 일반 과거 확정 본문 조회 후보 및 ACT.CD_REQUEST_REVISION_LIST, ACT.CD_LIST_REVISIONS, ACT.CD_REQUEST_REVISION_READ, ACT.CD_READ_REVISION은 미채택. 원 ID 보존
- 레슨 객체에 잘못 귀속된 편집 생애주기를 편집 발생에만 귀속
- 과거 revision 번호와 과거 일반 본문 존재를 분리; 승인/실행 증거는 독립
- 반영본과 최신본 비교 계약 및 정확 대상/필드 갱신 계약 분리

| 용어 | 식별자 | 정확한 의미/주소 | 상태 | 제약 |
|---|---|---|---|---|
| 레슨 | OBJ.LESSON | owner+lesson_id; 최초 확정 이후 독립 관리 단위 | ST.LESSON_MANAGEMENT | 편집 상태는 레슨 상태 아님 |
| 편집본 | VAL.LESSON_EDIT_CONTENT | 레슨 또는 신규 슬롯의 현재 임시 저장 내용/세대 0..1 | 독립 상태 없음 | 편집 발생 OBJ.LESSON_EDIT와 내용 구분 |
| 최신본 | OBJ.LESSON_REVISION / VAL.LESSON_CONTENT | owner+lesson_id+현재 revision; 확정 내용 0..1 | 내용 불변 | 원자 교체, 일반 과거 본문 누적 금지 |
| 반영본 | VAL.LESSON_REFLECTED_CONTENT (후보) | owner+lesson_id의 0..1 집합; 내부 플랫폼/계정/등록물/native 부모/필드 주소별 마지막 확인값 | 관측 결과·값 유무·효과 판정·비교 가능성 독립 | 실패/접수/불명은 기존값 보존; 현재 외부 상태 보장 아님 |
| 편집 발생 | OBJ.LESSON_EDIT | owner+edit_id+NEW/EXISTING | ST.EDIT_LIFECYCLE | OPEN/SAVED/DISCARDED; 현재 임시 저장 내용과 별개 |
| 승인·실행 고정 입력 | OBJ.SNAPSHOT | 업무 범위+기준 revision+digest+정확 승인값 | 내용 불변 | 과거 일반 본문 생존 참조 강제 금지 |

## 동작 계약 검토

| 기존 ID/후보 | 조건 | 효과 |
|---|---|---|
| ACT.CD_PERSIST_INTERNAL_DRAFT | 정확 편집 OPEN/세대/owner/명령 | 편집본과 명령 결과만 원자 갱신 |
| B.SAVE_NEW / B.SAVE_EXISTING | 정확 슬롯/레슨·기준 revision·편집 세대/owner/명령 | 최신본 교체, 편집 종료, 명령 결과 원자 확정; 반영본/승인 증거 유지 |
| ACT.CD_READ_INTERNAL_DRAFT / B.READ_LESSON | 정확 소유·대상·조회 범위 | 현재 본 조회, 부재/실패/불명 분리 |
| B.BUILD_LESSON_EDIT_DIFF | 현재 편집본과 최신본의 정확 필드 | 과거 본문 생존 전제 제거; 재기준화 정책 HOLD |
| B.SNAPSHOT | 정확 승인 범위 및 기준 revision | 고정 승인 입력 독립 유지 |
| B.JUDGE_EFFECT / ACT.RECORD_READ_OBSERVATION | 정확 외부 대상·단계·증거 | 효과 판정/관측 기록; 반영본 쓰기 묵시 확정 금지 |
| ACT 연결 HOLD (반영본 갱신) | 정확 대상/필드·독립 확인·순서 근거 | 확인 항목만 갱신, 기존 다른 항목 보존 |
| ACT 연결 HOLD (최신본-반영본 비교) | 동일 레슨 정확 대상/필드·플랫폼 투영 및 비교 가능성 | 같음/다름/비교 불가/확인값 없음; 쓰기 없음 |

## 검증 결과

독립 상태 모형 27 PASS / 0 FAIL. 실제 제품, DB, 플랫폼 실행, 전체 의미 검증 아님. 모델과 입력·관측 결과는 JSON에 기록. 세 저장 집합은 상태가 아니며 함께 존재 가능. 신규 정책 및 canonical ACT ID 확정 없음.

- 임시저장 독립: PASS
- 다른 소유자 거절: PASS
- 다른 레슨 거절: PASS
- 오래된 편집 세대 충돌: PASS
- 실패 전 상태 보존: PASS
- 기준 revision 충돌: PASS
- 확정 최신본 교체 및 증거 보존: PASS
- 동일 명령 재확인: PASS
- 동일 키 다른 입력: PASS
- 실패: PASS
- 불명: PASS
- 접수만: PASS
- 독립 근거 없음: PASS
- 순서 미확인: PASS
- 증거 누락: PASS
- 값 유무 불명: PASS
- 삭제 정책 미확정: PASS
- 대상/계정 불일치: PASS
- 정확 항목만 반영: PASS
- 명시 부재: PASS
- 비교 title: PASS
- 비교 price: PASS
- 비교 flag: PASS
- 비교 empty: PASS
- 미확인값: PASS
- 비교 불가: PASS
- 최초 확정 반영본 자동 생성 금지: PASS

## HOLD

- R03-03 최초 lesson_id 사전 예약/생성 시점, 동시 편집·초안 충돌 처리
- 반영본 후보 ID 및 두 동작의 기존 ACT 재사용/추가 필요성, R02~R05 IF 직접 합의
- 외부 삭제/연결 해제/재연결·늦은 관측/확정 순서 정책
- 기준 revision 과거 본문 부재 시 재기준화/복구; 근거 보존·폐기/권리 정책
- 기존 58 추가 동작·7 생성 후보·37 객체 생성 연결 검토 및 820 HOLD 행 재평가; 73 전이와 V01~V18 최종 의미 검증
