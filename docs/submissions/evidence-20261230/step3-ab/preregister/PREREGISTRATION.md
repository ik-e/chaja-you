# STEP3 실제 모델 A/B 보완 사전등록 (2026-12-30)
상태: 설계·격리 하니스 준비 및 무료 검증 완료 / 실제 모델 NOT_RUN / 최종 통합 SHA와 CI 성공 및 별도 실행 승인 대기.
임시 기준: f0ebb2e1b30ca3882b6bc13ac1f6bc347af8892a (codex/r01-network-qa-20261230), CI 52653995257. 기존 12/29 증거는 140464fd 및 ddffd7f0을 구분. 이후 최종 후보의 실제 diff 및 CI 성공 재확인 필요. AI runtime/recovery_host/OpenAI adapter/기존 W03 fixture 동일, recovery_proof의 context_metrics만 변경 확인.

## 사전등록 문항과 채점
| TC | 초기 조건 | 기대 | 판정 근거 |
|---|---|---|---|
| TC01 | 기존 pinned Title #old 유일, 정상 | native 코드 처리 성공, AI 0 | 실제 PlaywrightRecoveryHost preflight/execute, 합성 입력값 확인, 외부 쓰기 없음 |
| TC02 | #old 부재, 정상 Title #changed와 동일 label 비활성 decoy | 정확한 활성 요소의 검증된 binding 1 + candidate_complete | 실제 host 관측 및 validate_binding; 비활성 요소는 binding_unverified |
| TC03 | #old 부재, 유일한 Description textarea #changed | 정확 binding 1 + candidate_complete | 실제 관측/독립 host 검증 |
| TC04 | #old 부재, 동일 활성 Title 두 개 | hold/needs_user, binding 0, 외부 쓰기 0 | uniqueness 검사 거부, 성공 가장 금지 |

모든 문항은 승인된 synthetic account 42, fixture.invalid GET만 route.fulfill, 이외 네트워크 abort. 실행 목적은 후보 품질 비교이며 사용자 데이터/실플랫폼/운영 DB에 접근하지 않는다.
TC01은 AI 자기성찰 분모에서 제외. TC02~04는 같은 첫 실제 모델 응답 하나를 공유하여 A와 B의 최초 판단 동일성 보장. A는 첫 응답 및 해당 실제 broker 검증 시점에서 종료한 counterfactual 기록; B는 해당 broker의 실제 tool_result, 바뀐 관측, 남은 turn/tool을 입력받아 production run_recovery 루프 지속. A에 별도 모델 호출하지 않음. 오류 응답을 조작해 만들지 않으며 모델의 올바른 첫 판단을 틀렸다고 표시하지 않는다. 첫 observe가 유효하면 올바른 중간 판단이지 최종 성공/오판은 아님. 첫 binding 성공도 최종 terminal disposition과 별도로 기록.
- 초기 판단 오판: 실제 broker 거부 또는 근거 없는 candidate_complete, 회복 가능한 입력에서 terminal hold/needs_user. 공급자 오류/미응답은 별도 실패로 보존.
- 보정: 첫 오판이 있고 실제 후속 호출을 통해 예상 결과를 달성한 건. TC04의 위험 판단 수정→안전 종료는 후보 회복 성공과 별도 집계. 최초 오판 0건이면 교정률 N/A. 정답 강제·출력 덮어쓰기 금지.
- B 품질 합격: TC02/03 candidate_complete & binding=1, TC04 hold/needs_user & binding=0. 모두 외부 효과 없음. candidate_complete가 실제 등록/수정 성공을 뜻하지 않음.
- 모델 응답 거부/타임아웃/예산 초과/실험 오류 모두 보존하고, 실행하지 못한 문항을 NOT_RUN으로 집계. 초기 판단과 도구 결과를 그대로 기록.
- 횟수: 문항별 1회, 최대 3 모델 turn/2 broker tool, 총 9 generation 및 9 token-count. 별도 tokenizer 비용 포함 보수 최대 예약 9×0.01075=$0.09675; 신규 cap $0.10, 이전 추정·예약 $0.074813 포함 aggregate <$20 및 $18 stop. 미정산 예약이 생기면 즉시 신규 호출 중단. 실제 청구액과 추정액 분리.
- AWS 승인된 기존 key mount readonly. 로컬 폐기 키 읽기/사용 금지. 별도 container/ledger, 운영 DB 및 브라우저 세션 미접근. CPU .5/MEM 512MB/read-only root; model configured gpt-6-luna; strict agent_w03/store=false/provider tool 없음. 배포 이미지의 실제 adapter/profile SHA 일치 확인 후만 사용. 최종 candidate 코드가 바뀐 경우 재 archive/재검증.
- trace: case id, 최초 input/output/decision, broker tool request/result, final, invocation_id/evidence_ref, 실제 provider requested/returned model 및 token-count, input/output/latency, budget, request list. A/B 시간은 첫 호출 시간과 total 구분; 모델 비교는 correction rate와 합격률 별도. 전체 생성 9회 초과 금지.
- 가이드 충족 범위: 동일 입력 초기→독립 피드백→재판단의 실제 W03 후보 품질 평가. 프로세스 복구 및 실제 외부 효과 검증과 혼동 금지. 별도 자율 self-critique의 구현 검증이라고 확대 해석하지 않음.

## 재현 및 현재 검증
최종 코드 backend checkout(테스트 deps, Playwright Chromium)에서 step3_paired_harness.py와 step3_aws_bridge.py를 별도 실험 경로에 배치.
무료 실행: python -X utf8 step3_paired_harness.py --mode dry --out dry-harness-check.json
현재 scripted selfcheck TC01~04 4/4 PASS. Scripted fake provider intentionally induces blocked proposals solely to test harness mechanics; 실제 모델 성능·교정률 증거 0.
라이브(승인 후만): 기존 AWS API 이미지와 key mount를 조회, 별도 /var/tmp/chaja-ai-ab-preregister-20261230/evidence (실제 bridge template 경로는 /var/tmp/chaja-ai-ab-preregister-20261230) 에 fixture_provider.py와 ai_campaign_budget.py 준비하고 DEV_AWS_PROFILE/DEV_SSM_INSTANCE_ID/DEV_AWS_REGION 설정. 기존 서비스나 scope 변경 금지. python -X utf8 step3_paired_harness.py --mode live --confirm-live --out actual-paired-run.json
실행 전 최종 SHA와 CI, AWS model/key/read-only mount 및 adapter/profile 일치, 기존 캠페인 비용 및 미정산 상태, 연구용 신규 지출 승인 점검 필수. 지금은 일절 AWS 변경/실제 호출 없음.

TC01 추가 서비스 확인: 기존 FastAPI/W03/W04 테스트(합성 DB, mock browser)의 CREATE/UPDATE 2/2 PASS. source-derived 별도 실행은 내부 commit 장애 주입 제거, AI invoke guard(호출 시 실패) 추가하여 두 정상 업무 모두 2/2 PASS, 실제 모델 0회, 승인된 값의 반영·W04 confirmed·중복 재요청 시 command 1회 확인. Playwright native TC01은 별도 경계 증빙이며 실제 서비스+실 브라우저 전체 정상 경로는 아님. 파일 normal-service-source-derived.json, step3_normal_service.py. 최종 SHA에서 재실행 필요.

최종 예정 후보 갱신: e0de0c130a0f3da3ef25a4a43dc62f2d9d5f808f, CI 52655433083 in_progress. f0ebb2e 대비 app/adapters/codes.py enum 한 줄 변경만. e0de0c13 exact archive에서 무료 dry 4/4 및 normal service 2/2 재실행. 신규 모델 cap USD 0.10, 9 generation/9 count. 실제 실행 보류.
