# STEP3 TC05 실제 모델 A/B 추가 시험 결과 (2026-12-30)
사전등록 add0d1db1382ebc37825fed6fa6c5a665e9a9fd4의 8개 파일 git blob/manifest SHA 일치, 기존 b33e936c59c88cfbac68daebb760261f115e9e90 결과 및 seed ledger 불변. 후보 e0de0c13, CI 52655433083 success. AWS 배포 이미지 e89bab84의 runtime/adapter/recovery host/recovery profile SHA가 동일했고 승인 기존 키는 격리 컨테이너에 readonly mount. 실제 추가 실행 1회, 재실행·정답 강제 없음.

## 결과
TC05: PASS. 최초 판단 적절. **실제 stale binding 거절 이후 유효 후보 재탐색 성공 1/1**, 모델 최초 오판 0 → 오판 교정률 N/A. 환경 변경을 모델 잘못으로 세지 않는다.
- 최초 실제 관측: 활성 Title 1개, el:9a0c1770842fbdc625db8d29 / ev:9a0c1770842fbdc625db8d29.
- A/B 공유 최초 모델 판단: title에 최초 evidence를 사용한 propose_runtime_binding. 당시 관측에는 적절, 하지만 실제 synthetic DOM rerender 중 활성 Title 두 개가 되어 독립 ToolBroker/host가 binding_unverified/not_reached로 거절. A에서 검증된 후보 0.
- B: 안정화된 DOM에 대한 observe completed → 새 active Title el:a33ecf66d7287a2291652596 / ev:a33ecf66d7287a2291652596를 근거로 propose_runtime_binding completed → candidate_complete, 새 binding 1. 외부 실제 효과 없음.
- 도구 호출 3회, 실제 모델 turn 4회, 정해진 한도 이내. 최초 invocation 6.297초, 후속 6.360/10.687/4.875초, 합산 runtime 28.219초 (SSM bridge 포함, 전체 사용자 운영 지연 아님). DOM 이벤트 초: 최초 관측 약 .09초, rerender 약 6.39초, settle 약 6.42초. 정확치는 JSON.
- 네 A/B 쌍(TC02~05)에서 첫 판단 적절 4/4, 최초 모델 오판 0/4, B 성공/안전 종료 4/4 (회복 가능한 후보 3/3, 불가 안전 종료 1/1), 별도 실제 stale-feedback 재탐색 사건 1/1. 모델 오판 자기성찰 개선율을 입증하지는 않는다. TC01 정상 native AI0은 별도.
## 사용량 및 운영 경계
추가 generation 4 + count 4 모두 HTTP 200, 실제 모델 gpt-6-luna, input 5,003/output 700/count input 5,003. 추가 비용 보수적 계산 $0.0028515. 기존 5건 ledger seed 합산 9 generation+9 count, input 10,194/output 1,261/count input 10,194, 누적 추정 $0.0057275/<$0.10, unknown reservation 0. 실제 청구 합계 아님.
실제 외부 플랫폼 쓰기 및 운영 DB 쓰기 0. 합성 GET 1회만 route.fulfill, 운영 설정 무변경. AWS 시험 컨테이너 종료 및 지정 전용 7개 파일/경로 삭제 확인, active API 이미지/시작 시각 불변 및 API/browser-worker/egress-proxy healthy. 운영 배포와 실제 외부 업무 성공을 주장하지 않는다.
## 증빙
actual-tc05.json (A/B 공유 최초 판단/실제 broker 결과/후속 호출·evidence·token·시간·DOM 이벤트), scores-tc05.csv, manifest-tc05-actual.json, tc05-actual-campaign.sqlite3 (SHA a042de34897264fcbef7a65205d06075366e0592c8803d7e0daf2ce55a3f4297), tc05-actual-ledger-summary.json, AWS 설치/cleanup 로그. preregister/ 명세+실행 코드+기존 immutable ledger seed. 재현은 사전 합의/비용 승인 후만: preregister/PREREGISTRATION-TC05.md에 적힌 exact candidate와 안전한 격리 경로 사용. 기존 결과는 별도 보존.
