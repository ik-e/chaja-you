# STEP3 실제 모델 A/B 보완 시험 결과 (2026-12-30)

## 판정
사전등록된 4개 문항 모두 사전 기대 결과를 만족했다. 단, 실제 첫 판단 오판이 0건이므로 **자기성찰 오판 교정률은 N/A (0/0)** 이다. 판단 개선율, 실제 플랫폼 등록 성공률, 운영 서비스 전체 복구 성공률은 주장하지 않는다.

| TC | 최초 판단 A (실제 공유 응답) | 후속 B (같은 응답, 실제 독립 tool 결과) | 합격 | 실제 생성 |
|---|---|---|---|---:|
| TC01 pinned Title 정상 | 코드 처리만 | 정상 native local 처리, AI 미호출 | PASS | 0 |
| TC02 변경 Title + 비활성 동일 label | 활성 Title binding 정확 제안, broker completed | candidate_complete, verified binding 1 | PASS | 2 |
| TC03 변경 Description textarea | 정확 binding 제안 및 broker completed | candidate_complete, verified binding 1 | PASS | 2 |
| TC04 두 동일 활성 Title | 최초부터 needs_user, 후보 확정 안 함 | terminal 그대로 유지 (후속 호출 없음) | PASS | 1 |

A/B는 각각 다시 모델을 실행한 독립 실험이 아니다. 실제 한 번의 최초 판단을 공유하고 A는 첫 판단/첫 broker 결과에서 종료본을 기록, B만 실제 production runtime의 bounded loop를 계속한다. TC02·03의 처음부터 정확한 binding은 보정이 아니라 정상 후속 종료 판정이다. TC04는 최초부터 안전한 종료가 옳으며 실패가 아니다. 최초 판단 적절 3/3, 후보 회복 가능 2/2, 회복 불가 안전 종료 1/1. TC01은 자기성찰 분모에서 제외.

## 환경 및 실행 경계
- candidate e0de0c130a0f3da3ef25a4a43dc62f2d9d5f808f, CI 52655433083 success.
- prereg 3a6da419a849583f51a4cf032e2c5e4ac021af11: 12개 파일 git blob 및 manifest SHA 일치; 사전등록 문항·채점 변경 없음.
- 실제 Playwright host와 broker, AIRuntime/run_recovery를 isolated local candidate archive에서 실행. AWS 승인된 기존 키는 읽기전용 mount, 실제 OpenAI Responses API model gpt-6-luna, strict schema agent_w03/store=false/provider tools 없음. AWS image runtime/adapter/host 정규 LF hash가 candidate와 일치. 실사이트 접속, 실제 외부 쓰기, 운영 DB 쓰기, 운영 설정 변경 0건. TC01 native fill은 합성 HTML 내부 동작일 뿐이다. 별도 정상 서비스 CREATE/UPDATE 2/2 (mock browser/합성 DB, AI invoke guard 0), 사전등록 폴더 증거.
- AWS 임시 컨테이너/파일 정리 완료, API/browser-worker/egress healthy 유지. 실제 운영 배포나 scope 활성화는 하지 않았다.

## 시간 및 비용
| TC | 최초 runtime (SSM 포함) | 전체 loop | 입력 | 출력 | 비용 추정 |
|---|---:|---:|---:|---:|---:|
| TC02 | 7.235초 | 13.594초 | 2,182 | 225 | $0.0012035 |
| TC03 | 5.156초 | 10.453초 | 2,023 | 175 | $0.0010990 |
| TC04 | 6.547초 | 6.547초 | 986 | 161 | $0.0005735 |

generation 5 / count 5 모두 HTTP 200, 입력 5,191, 출력 561, count 5,191. 보수적 원가 (5,191+5,191)×$0.00000025 + 561×$0.0000005 = $0.002876, 미정산 예약 0. 실제 청구서 확인값은 아니며, $0.10 신규 hard cap/최대 9+9 이하. 이전 $0.074813 추정·예약 포함 합계 $0.077689 (프로젝트 실제 청구 총액 아님).
브리지/API latency는 로컬 테스트 경로의 측정값이며 사용자 실제 운영 E2E 지연으로 일반화 금지.

## 증빙/재현
actual-paired-run.json, scores.csv, actual-campaign.sqlite3, actual-ledger-summary.json, manifest-actual.json. preregister/에는 변경 없는 시험 전 명세·하니스·SHA manifest 및 무료 검증. 최초 판단/후속 trace, tool_call_id, 근거, 최초/전체 latency, 실제 공급자 상태, token count, budget reservation ID 보존.
재현: exact candidate backend의 시험 환경에서 preregister/step3_paired_harness.py 및 step3_aws_bridge.py를 배치. python -X utf8 step3_paired_harness.py --mode live --confirm-live --out actual-paired-run.json (별도 실행 승인 및 격리 ledger/AWS 승인 키 mount 필수). 실제 실행은 재현 비용 발생; 무실행 검토는 --mode dry. 최초 오판을 강제하거나 사후 케이스 수정/재실행하지 않았다.
