# 강사 가이드 요구 대응표

이 대응표는 고정 강사 가이드 snapshot `940a285075af7695cdb4cdffb02c45c77c851571`의 Step5 세 HTML 가이드에 대해, 검토용 문서에서 각 요구를 어디에 반영했는지와 현재 증거의 한계를 연결한다. 가이드 요구 충족 표시가 기능 검증 완료를 뜻하지는 않는다.

| 문서 / 절 | 필수 내용 대응 위치 | 구현·검증 근거 | 상태/경계 |
|---|---|---|---|
| 기능 설명서 1. UI/UX 명세 | [01 §1](01-web-application-features.md#1-uiux-명세), §6 | acdf frontend routes/UI modules; QA-01~26 | 5개 업무 화면군으로 구성; 실제 URL route 수와 구분 |
| 기능 설명서 2. 스트리밍 구현 결과 | [01 §2](01-web-application-features.md#2-스트리밍-구현-결과) | W03/W04 contracts, QA-20/30; backend/frontend source | LLM token SSE 근거 없음. 업무 상태 갱신·원격 browser viewer와 구분 |
| 기능 설명서 3. 가시화 구현 기록 | [01 §3](01-web-application-features.md#3-가시화-구현-기록) | QA-15~21, QA-30, monitoring config | 만료 오표시 등 결함도 같이 기재 |
| 기능 설명서 4. 배포 · 무중단 · 확장 | [01 §4](01-web-application-features.md#4-배포--무중단--확장), [03 §§1,4](03-deployment-architecture.md) | deploy run + single-cell compose/CDK | actual single-cell deploy only; no zero-downtime or autoscale proof |
| 기능 설명서 5. 배포 · 성능 결과 | [01 §5](01-web-application-features.md#5-배포--성능-결과) | deployment addendum + load README/fixtures | SHA/environment/duration separated; D20_LONG p95 misses target |
| 기능 설명서 6. 사용자 화면 명세 | [01 §6](01-web-application-features.md#6-사용자-화면-명세) | QA case IDs and API mappings | actual capture images not included |
| 기능 설명서 7. 시연 시나리오 | [01 §7](01-web-application-features.md#7-시연-시나리오) | QA-01~16, QA-30 | internal flow and failure demo; external writes not scripted |
| 기능 설명서 8. 화면 캡처 | [01 §8](01-web-application-features.md#8-화면-캡처) | fixed QA results, no publishable screen images | post-final-deploy capture checklist, no fabricated captures |
| 통합 테스트 1. 예외 테스트 결과 | [02 §1](02-integration-test-result.md#1-예외-테스트-결과) | QA-06/08/15/18~23/30; deploy smoke | PASS/FAIL/BLOCKED separated |
| 통합 테스트 2. 결함 조치 및 재검증 | [02 §2](02-integration-test-result.md#2-결함-조치-및-재검증) | QA fixed evidence only | Open rows retained; no unobserved fixes/closures |
| 통합 테스트 3. 연계 증빙 | [02 §3](02-integration-test-result.md#3-연계-증빙), [05](05-implementation-test-trace.md) | API contract, Postman assets, DB tests, frontend tests, CI, actual QA | R02/R03 attribution and full Newman run evidence missing; not invented |
| 통합 테스트 4. E2E 테스트 명세 및 결과 | [02 §4](02-integration-test-result.md#4-e2e-테스트-명세-및-결과) | QA IDs + load evidence | actual UI vs fixture separated; no browser concurrency claim |
| 통합 테스트 5. 결함 관리 | [02 §5](02-integration-test-result.md#5-결함-관리) | issue-level status with current observations | external unknown is not recast as fail/success; no retry |
| 통합 테스트 6. 요약 | [02 §6](02-integration-test-result.md#6-요약) | combined fixed evidence | readiness/coverage limits retained |
| 배포 설계 1. AWS 배포 구성 | [03 §1](03-deployment-architecture.md#1-aws-배포-구성) | CDK cell stacks, runtime compose, CI deploy evidence | static relation + one dev cell, not all paths independently proven |
| 배포 설계 2. 컨테이너 구성 | [03 §2](03-deployment-architecture.md#2-컨테이너-구성) | runtime/monitoring compose, Dockerfiles | dev vs local services differentiated |
| 배포 설계 3. GitHub Actions CI/CD | [03 §3](03-deployment-architecture.md#3-github-actions-cicd) | workflow and runs 52433008908 / 52436818570 | publish/deploy passed; delete/rollback not evidenced |
| 배포 설계 4. 오토스케일링 정책 | [03 §4](03-deployment-architecture.md#4-오토스케일링-정책) | single-cell compose/CDK | scale-up/out/cell-out described as unverified |
| 배포 설계 5. 배포 검증 결과 | [03 §5](03-deployment-architecture.md#5-배포-검증-결과) | actual run and 4-path smoke | authenticated end-to-end, monitoring post-metrics not in smoke |
| 배포 설계 6. 공통 식별자 · 팀별 적용 | [03 §6](03-deployment-architecture.md#6-공통-식별자--팀별-적용) | SHA/release/image/cell IDs | one dev cell evidence only |
| 배포 설계 7. 배포 구성 요소 | [03 §7](03-deployment-architecture.md#7-배포-구성-요소) | code/deployment manifests | active vs configured observability noted |
| 배포 설계 8. 배포 절차 | [03 §8](03-deployment-architecture.md#8-배포-절차) | workflow source and successful runs | rollback/delete not run |
| 배포 설계 9. 장애 및 보안 운영 | [03 §9](03-deployment-architecture.md#9-장애-및-보안-운영) | compose hardening, OIDC, secrets paths, monitoring files | implementation configuration is not equivalent to complete operational drill |

## 공통 가이드 조건 체크

| 공통 조건 | 반영 위치 | 확인 상태 |
|---|---|---|
| 머리말의 URL/시각/문서버전/source SHA/image tag/environment/기간/status | 01, 02, 03 머리말 | image concrete digest 공개 근거가 없어 미기재로 표시 |
| 5개 주요 페이지 사용자 흐름/API/상태 | 01 §§1,6 | 화면군 및 route 관계 기재; 다섯 개 route로 오해되지 않게 명시 |
| SSE/LLM streaming과 W04·remote viewer 구분 | 01 §2 | 구현 주장을 제한하고 transport 미확인 경계 표시 |
| platform 조회·상세·import·create/update/delete support 및 실검증 구분 | 02 §§1,3~6; 05 | QA별 확인 범위와 외부 effect 분리; CRUD 전면 검증 주장 없음 |
| 외부 게시글형 역변환 제외 | 02 §6; 05 | 제외 범위로 명시 |
| 20VU가 실제 browser 20개가 아님 | 01 §5; 02 §4; 05 | 반복 명시 |
| 실제/합성/미검증 시험 및 코드 SHA 구분 | 02 §§3,4; 05 | 각 증거 행에 분류/환경/SHA |
| 실제 QA 정상·오류·미확인 포함 | 01, 02, 05 | QA-01~31 중 주요 범위, 실패/blocked/unknown을 포함 |
| 캡처에 화면 ID/test ID/release/time, 민감값 차단 | 01 §8; 06 | 증거 없는 이미지는 생성하지 않고 캡처 목록 제공 |
| A/B 통합 후 수치·상태·화면 업데이트 | 06 | 정확한 신규 개발 상태/branch가 fixed evidence에 없어 후속 갱신으로 남김 |
