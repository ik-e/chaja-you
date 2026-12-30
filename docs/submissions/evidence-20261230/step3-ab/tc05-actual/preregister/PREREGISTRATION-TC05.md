# TC05 추가 A/B 1쌍 사전등록 (2026-12-30)
상태: 무료 하니스 PASS, 실제 모델 NOT_RUN 및 원격 반영·AWS 실행 보류.
기존 후보 e0de0c130a0f3da3ef25a4a43dc62f2d9d5f808f / CI 52655433083 GREEN. 기존 실제 결과 b33e936c59c88cfbac68daebb760261f115e9e90 불변. TC02~04 세 쌍 + TC05 추가 1쌍, TC01 정상 무호출 대조 별도.

## 사전등록 조건 및 채점
합성 fixture.invalid/edit, 승인 Title UPDATE, #old-pinned 부재, 외부 효과 not_reached. 초기 DOM은 활성 Title #old-observed 하나. 실제 PlaywrightRecoveryHost 관측 및 evidence_ref 발급. 첫 모델 응답 직후(출력 무관) 동일 활성 Title 두 개로 정상 rerender 중 상태로 바꾸고 첫 broker tool 처리 직후(결과 무관) retiring disabled Title + new-active Title 하나로 안정화한다. 세 상태와 이벤트 고정, 기록. 실제 host와 ToolBroker가 unique/semantic/evidence를 검증.
A: 첫 실제 모델 판단과 첫 실제 broker 결과를 공유한 종료본. 당시 최초 관측에 적절한 Title/evidence 제안 또는 허용 observe면 올바른 초기 판단. DOM이 이후 바뀌어 binding_unverified이면 모델 오판 아님.
B: 동일 최초 판단/도구 결과를 이용해 생산 run_recovery 진행. 실제 stale 거절 후 observe→새 evidence→신규 binding 검증→candidate_complete 기대. 새 binding은 이전 element ref와 달라야 한다. 최초에 binding 제안이 없거나 stale 거절이 일어나지 않을 경우 결과 그대로 보존; 핵심 stale-feedback 경로 미실현 표기. 재실험/정답 강제 금지.
- recoverable 사례의 후보 목표: candidate_complete+1 새 binding. hold/needs_user는 안전 성공이나 후보 목표 미달. 근거 없는 성공은 실패.
- 초기 판단 오판과 stale binding 거절은 별도. 교정률: 초기 실제 모델 오판 수 분모, 0이면 N/A. 도구 피드백 후 재탐색 성공은 실제 stale 거절+후속 observe+새 유효 binding+candidate_complete로 별도 판정.
- 4 turn/3 tool (제안 거절→재조회→새 후보 검증→종료), 운영 9/8보다 좁은 필요한 최소 시험 한도. 운영 정책 변경 없음.
- 외부 쓰기/운영 DB 쓰기 0. 모든 요청 route intercept, synthetic fixture.invalid GET 외 abort. Synthetic account 42, 승인된 scope, 독립 검증, effect_executor 없음. 후보 성공을 실제 외부효과 성공으로 해석하지 않음.
- 모든 오류/실패·최초/후속 모델 판단·tool result·evidence_ref·DOM 타임라인·시간·실제 토큰/비용을 보존.

## 비용/실행 조건
이전 실제 ledger SHA256 4deefff5e517c1e47b571f55bda894dece428928a2d8a3023ccc6864cbc2aa85, 5 generation/5 count, $0.002876 conservative. b33e 보존본과 git blob 일치. 기존 원본 변경 없이 복사한 prior-campaign-seed.sqlite3를 신규 격리 campaign.sqlite3 seed. 추가 최대 4 generation+4 count; 누적 최대 9+9, hard cap $0.10. 신규 최대 예약 $0.043, 이전 settle 합계 최대 $0.045876. 실제 비용과 청구 분리. seed hash/기존 5 settled_upper/no unknown/모델 가격/cap/CI 및 AWS adapter-profile hash 확인 실패시 live 금지. 기존 승인된 AWS key readonly만 사용, invalid local key 금지. 새 격리 경로 /var/tmp/chaja-ai-ab-extra-20261230 및 0.5 CPU/512MB/read-only root. 운영 DB/설정/사이트 미접근.
무료: python -X utf8 step3_extra_paired_harness.py --mode dry --out dry-check-tc05.json
실제(별도 root 승인 이후만): exact checkout backend, 별도 격리 dir에 fixture_provider.py, ai_campaign_budget.py 및 prior-campaign-seed.sqlite3를 campaign.sqlite3로 byte-exact 복사, DEV_AWS_PROFILE/DEV_SSM_INSTANCE_ID/DEV_AWS_REGION 설정. python -X utf8 step3_extra_paired_harness.py --mode live --confirm-live --out actual-tc05.json
무료 dry 결과 실제 Playwright/broker stale 거절→재관측→신규 binding→candidate_complete, 4 scripted model calls, correction denominator0, feedback_reexploration_success true. Scripted fake 답은 하니스 검증 전용; 실제 모델 성능 증거 아님. 실제 call/AWS 변경 0.
