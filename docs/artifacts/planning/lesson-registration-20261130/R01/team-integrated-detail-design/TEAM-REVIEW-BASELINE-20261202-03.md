# 팀 통합 상세 설계 검토 기준선 RB-20261202-03

2026-12-02 / R01. REVIEW_BASELINE_FIXED / FINAL_DESIGN_NOT_APPROVED / DIRECT_ACK_PENDING.  
고정 설계 SHA: `d81081486b7f14b277c367d5b1fdac882022b247` ([고정 트리](https://github.com/ik-e/chaja-you/tree/d81081486b7f14b277c367d5b1fdac882022b247/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design)). 운영 브랜치 `r01/team-integrated-detail-design-20261202`. 이 문서는 고정 설계 이후 별도 공지 커밋으로 기록되며 활성 계약 파일을 변경하지 않는다.

| 기준선 | SHA | 의미 |
|---|---|---|
| RB-20261202-01 | `8d9c667bc293058574bb0aa99f102aa0408d56e4` | 최초 검토 지침 및 역사 회신 |
| RB-20261202-02 | `c17e86a284bee63359a9d93ca31f20847675749c` | 공지 지정 SHA, R03/R05 동일 검토. 기존 문서 표기 RB-01은 역사 기록 |
| RB-20261202-03 | `d81081486b7f14b277c367d5b1fdac882022b247` | A15 최소 수정 및 영향 검증 후 신규 검토 기준선 |

## 변경 범위
RB-R03-001 (RB-R01-008 후속): A15 GET /v1/commands/{kind}?request_key=... . path/query 통합 검증(64/256), exact decoding/no normalization, 기존 owner/digest/receipt/권한/오류 정책 유지. [수신·결함·검증·IF 상세 기록](reviews-20261202/R01-R03-R05-REVIEW-INTAKE-RB02.md). API 40, DB 9관계/97컬럼, 7 TX, 21명령 유지. 이전 검토 지침의 기획/공통 정책·분류·역할 원칙 유지. 신규 SHA 전수 검토 반복 불필요: 변경 영향과 미합의 계약에 집중.

## 검증 및 승인 게이트
| 항목 | 현행 상태 |
|---|---|
| RB-02 공식 Python | R03 보고 PASS 158/158, exit 0; 이전 SHA만 |
| RB-03 독립 스키마 부분집합/구조 | 191/191 PASS, 314 정의/869 refs/40 route, 저장 예시 15+2 |
| A15 모의 HTTP/receipt | R01 113/113 assertion PASS, 재구성 선택 스키마 및 메모리 모형; 제품 시험 아님 |
| RB-03 공식 Python | NOT_RUN, R03 실행 및 결과 기록 필요 |
| 필수 직접 합의 IF-01~08 | 영향 IF-01/02/08 재확인; 기존 의견 보존, 미합의 IF 별도 직접 확인 |
| 실제 HTTP/PG/UI/외부 | 구현·수용 단계, R05 IF-08 시험 조건의 충족 근거 별도 확인 |
| 최종 상세 승인 / D05 변경 / 실제 외부 | 대기 / 별도 승인 / HOLD 유지 |

## 담당자 요청
- R03: 고정 SHA 공식 `python validate-v03.py` 실행; 예상 191 fixtures, 버전·출력·exit code; A15 exact key 및 동일 요청 재실행 차단 시험 근거를 R02/R04/R05와 공유하고 IF-01/02/08 회신.
- R02: IF-02/08 변경 영향, 기존 IF-03/04/07 등 미합의 확인. exact owner/kind/key 및 기존 영수증, 원자성/이관 조건 유지.
- R04: IF-01/08 query encoding 및 기존 영수증/current 분리, 미합의 IF-06/07 확인.
- R05: IF-08 원본 조회와 duplicate execution blocking 증거 조건 재확인, IF-04/05/06 직접 합의 기록; 외부 접수 독립 확인 유지.
- 제공자 및 모든 소비자는 같은 고정 SHA/IF별 ACK | CONFLICT | NOT_REVIEWED 및 근거를 회신한다. 변경되지 않은 의견은 보존하고 직접 확인 없이 새 SHA ACK를 추정하지 않는다. 실제 구현 시험 조건은 당사자들이 협의하되 충족되지 않으면 CONFLICT 유지. 미합의 의존 작업의 확정은 게이트; 독립 구현 계획·환경 준비 병행. R01은 해결되지 않은 계약 충돌만 조정.

OG-D1~4/M05 및 실제 PG/HTTP/UI/provider·보존/폐기·H04/H05/H06·34+8 실제 외부 HOLD 유지. main/제품 코드 변경 또는 실행 승인 없음.
