# 개정 검토 기록

## 12/30 강사 피드백 8건 대조

| 항목 | 반영 및 확인 | 남은 경계 |
|---|---|---|
| 3-1 시험·구현 버전 | 04: ddffd7f0 기존 시험, e0de0c13 최종 후보/CI 및 AWS 4개 source SHA 일치, 문서/증거 SHA 분리 | 전체 운영 이미지 동등성 주장 없음 |
| 3-2 서비스 흐름 | 01: W01 규칙 변환과 W03 예외 복구 분리, 상세 그래프 17노드/23간선 유지 | AI가 레슨 변환하지 않음 |
| 3-3 DB 입력·부분 실패 | 04: pins.lesson_version/materials_digest, legacy lesson_updated_at 미사용; USER 보완, 대상별 실패 및 원본 DB 보존 경계, 무료 5/5 | 운영 DB 직접 시험 아님 |
| 3-4 대표 사례 | 02: TC01 정상 AI0, TC02/03 후보, TC04 안전 종료, TC05 stale-feedback | 실제 효과 성공과 분리 |
| 3-5 실제 A/B | 최초 판단 공유 4쌍, 최초 적절4/4, 오판0 교정률 N/A, 후보3/3, 안전종료1/1, 재탐색1/1 | 별도 critique/revise 미구현 |
| 3-6 재판단의 근거 | TC05 실제 독립 binding_unverified 후 observe→새 binding→candidate_complete | 최초 판단 오판 아님 |
| 3-7 호출 한도 | 3/2 matrix·TC02~04, TC05 4/3, 운영9/8·90초 구분 | 사용자 전체 지연 아님 |
| 3-8 증빙/재현 | 08 실제 trace ID·원본 고정 링크·명령·실행일; SEC05 안전차단/예상 코드 불일치 유지 | BFCL 및 운영 실제 외부 쓰기 미검증 |

## 상태

사용자 최종 검토 대기. 기준 문서 브랜치는 `r01/step3-doc-sync-20261229`, 이번 이어쓰기 기준은 `56751008357a8f219038795af2954038c01a9ede`이다. 이 패키지는 제출용 두 문서와 검증 보조 자료이며 공식 제출본 교체가 아니다.

## 개정 사항

- W03 관측 및 독립 검증 피드백 기반 후속 판단을 구현 범위로 한정하고, critique/revise형 자기 성찰과 구분했다.
- 서비스 업무 결과·AI disposition·외부 효과 상태 및 unknown 안전 종료를 분리했다.
- 테스트 분모(12 matrix, actual model 9, blocked 3, service 2, paired 3, regression 198, security 10)를 나눠 집계했다.
- matrix 실제 모델 9건 평균을 CSV에서 다시 계산했다. 생성 호출 19/9=2.111, 평균 토큰/시간은 2037.000/213.778/3.121이다.
- 네 장애 계열의 추가 주입 4/4와 최초 계측 실행 3/4를 함께 드러냈다.
- 요청된 5종 검토 파일을 구성하고 기존 draft 2종의 주장 범위를 정리했다.
- first attempt → proof → second durable claim → Worker session promote → W03 turns/tools → native or independent readback → verified AttemptEvidence/END 흐름을 코드 함수와 연결했다.
- 흐름을 API의 `verify_effect`, per-goal END/projection, work aggregate terminal END와 API 결과까지 확장했다. `WORK_RECORD_UNCONFIRMED`는 저장/재조정 불확실성으로 표시해 외부 효과 UNKNOWN과 분리했다.
- 설계서 본문에서 문서 작성용 N/E/T 노드·전이 번호를 제거하고, 사용자 관점의 한국어 단계와 조건으로 그래프/전이표를 다시 구성했다. 구현 필드명만 계약 표에서 유지했다.
- 실제 service default(Worker native broker 8 calls/9 turns), matrix campaign(3 turns/2 tools), 90초 staged candidate, 10분 work deadline+2분 settle grace를 구분했다.
- 강사 설계 가이드 재대조 뒤 도구별 상황/입력/제한/실패 처리, 정확한 입력·출력 schema 필드와 타입·범위, 모델 State와 Worker 내부 State 소유·갱신 관계, 무checkpoint 정책 및 종료 분류를 설계서 본문에 보강했다.
- 실제 W03 system instruction 원문, 합성 ref를 쓴 전체 요청 JSON, `tool_call`/`final_disposition` 실제 wrapper 형태와 candidate completion 예시를 별도 한 turn 계약으로 추가했다.
- 설계서 본문에서 시험 ID, 결과/증거 문서 링크, 코드 함수 경로, 검토 상태 표현을 덜어내고 구현 추적 및 가이드 판정은 보조 문서에 남겼다. 그래프·모델 계약·도구·State·수명·종료 조건은 설계 본문에 유지했다.
- 그림 노드명과 전이표 양쪽 이름을 맞추고 23개 graph edge와 23개 표 행을 다시 세어 확인했다. 최종 결과서의 17 TC ID 집합은 시나리오/증빙/실행기록/추적샘플 4곳에서 동일하다.
- “핵심 기능 구현 여부”를 구분했다: 조사한 코드 경로에 핵심 복구 단계가 빠진 것으로 확인되지는 않았다. 대신 런타임 profile, consent, worker isolation, reviewed scope, external write gates에 따라 실제 활성 여부가 달라진다. 고정 evidence는 AWS recovery scopes 미설정, 외부 write와 운영 DB write 0을 기록한다.

## 검증 및 제한

- remote branch를 fetch해 지정 커밋을 확인했다. 기존 사용자 작업이 있던 다른 checkout을 보존하고 별도 worktree를 사용했다.
- 가이드 HTML, 기존 초안, 고정 증거 JSON/CSV, 시험 commit의 코드 변경 목록을 정적으로 대조했다. 신규 모델/외부 실행 및 테스트는 하지 않았다.
- W03 핵심 path는 ChangeWork API, retry/proof gate, worker promotion/session, runtime, broker, native candidate, effect verification, durable END와 S04 closeout까지 정적으로 추적했다. 상세 전이 23개를 각 구현 근거와 시험 ID에 매핑하고 직접 확인/부분 확인/경로 포함/미검증을 구분했다. 단, 모든 platform adapter 하위 함수와 모든 예외 조합을 실제 실행으로 재현하지 않았다. AI turn State는 code schema/Worker transient state로 정리했고 DB Operations가 별도 durable contract임을 구분했다. 환경별 배포 secrets/실제 W03 profile cap/reviewed scopes 구성 상태는 증거에 없다.
- Mermaid 개념도와 상세도를 CLI로 렌더링했다. 상세도는 17개 노드·23개 간선이며 전이표의 노드명을 일치시켰다. 설계서 JSON 예시 4개를 고정 W03 코드 schema로 검증해 4/4 통과했다.
- 구현 자료에서 확인할 수 없는 배포 profile 활성/자원 설정과 Operations 보존기간은 임의로 채우지 않고 설계서·대응표에서 미확정으로 표시했다. `needs_user` 결과가 별도 사용자 알림으로 전달되는 실행 증거도 없어 알림 성공을 주장하지 않는다.
- 12/30 동일 최초 판단 A/B 네 쌍 실행 완료; 최초 모델 오판 0으로 교정률 N/A. 전용 답안 비평/보정 전후 동일 채점 및 BFCL 공식 30·팀 자체 30은 미검증/미실행이다. W03 12/12는 기대 동작 통과이지 답변 품질 개선 점수가 아니다.
- 실제 AWS/플랫폼 쓰기·운영 DB 쓰기는 0으로 증거에 기록되어 있다. 비용은 추정과 미정산 예약이며 청구액이 아니다.
- evidence commit `88fef588...`은 문서 브랜치의 조상이 아니다. 고정 증거를 별도 checkout에서 참조했다. 이를 문서 브랜치에 merge하지 않았다. 예시 schema 검증은 evidence checkout의 pinned code를 import해 수행했으며 문서 브랜치 제품 코드는 변경하지 않았다.
- 기능 코드가 존재하는 것과 runtime에서 켜진 것을 구분한다. AWS에 scope가 없어도 synthetic API/model/fixture 평가가 실제 외부 플랫폼 복구 실행을 증명하지 않는다.

## 사용자 결정 및 다음 단계

1. W03 기능 설명과 실제 deployment enablement가 입증되지 않은 한계를 검토.
2. 실제 W03 A/B 및 재탐색 증거를 검토하되, 전용 자기성찰 품질 개선율 N/A 및 BFCL 미실행 범위를 유지.
3. 승인 이후 PDF 생성, 기존 제출본 교체 또는 main 통합을 별도 수행.
