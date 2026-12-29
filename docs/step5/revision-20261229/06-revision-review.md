# 개정 검토 메모

## 작성 기준

- Step 4 수정 완료 기준은 corrected commit `0f02caa991bc8913e7eafa768742115012c5e7d3`다. 이 초안은 그 commit을 기준으로 만든 별도 Step 5 review branch의 문서다.
- 강사 가이드 snapshot: `940a285075af7695cdb4cdffb02c45c77c851571/Lecture/FinalProject/Doc/Step5/`의 기능 설명서·통합 테스트·배포 아키텍처 작성 가이드.
- 제품 소스 설명 기준: 배포 commit `acdf410cc1db2abccd405c3567b98e41eeef00bd`.
- 시험 evidence 기준: `140464fd0e0bc775e1e689ea8e2b3eeecddf3f11/docs/submissions/evidence-20261229/`.
- 이번 산출물은 검토용 Markdown 초안이다. `docs/step5/revision-20261229/`에서 기존 제출 문서를 대체하지 않는다.

## 작성 결과

| 파일 | 결과 | 핵심 검토 포인트 |
|---|---|---|
| [기능 설명서](01-web-application-features.md) | 가이드 8개 절 순서대로 작성 | five 업무 화면군, 업무 status·API, 토큰 streaming/W04/viewer 구분, 정상·실패 시연, 캡처 예정 목록 |
| [통합 테스트 결과서](02-integration-test-result.md) | 가이드 6개 절 순서대로 작성 | 실제/격리 시험 분리, QA-06 fail, W03/인증 결함 Open, CRUD·실플랫폼 경계 |
| [배포 아키텍처 및 운영 설계서](03-deployment-architecture.md) | 가이드 9개 절 순서대로 작성 | 실제 단일 개발 cell, CI publish/deploy, 자원/보안 경계, autoscale·rollback 미검증 |
| [가이드 요구 대응표](04-guide-coverage.md) | 8·6·9절 전부 연결 | 요구 절 → 초안 절 → 구현/시험 근거 → 제한 상태 |
| [구현·시험 추적표](05-implementation-test-trace.md) | 화면/업무/API/고정 QA 연결 | release/source/evidence SHA, 실제·fixture·미검증 분류와 결과 분모 |
| 이 메모 | 범위/갱신 조건 기록 | 제품 변경 및 최종 승인 전 추가해야 할 항목 |

## 고정 수치와 상태 해석 점검

| 항목 | 문서 반영 | 점검 결과 |
|---|---|---|
| 실제 dev source/release | `acdf410...`, dev URL, actions run IDs | 배포 검증 addendum와 일치 |
| read-only smoke | 4 경로 모두 HTTP 200 | 4/4로 기록, 인증 기능 결과와 분리 |
| 외부 플랫폼 동작 | QA-27 CREATE confirmed, QA-28 price field unobserved, QA-29 blocked, QA-30 update unknown, QA-31 cleanup blocked | 항목별 원본 상태 유지; 외부 full CRUD 성공 주장 없음 |
| public load A | 120/120, p95 860ms at prior release `5bb1dd1` | acdf 배포에 귀속하지 않음 |
| isolated D20 | 60/60 + 480/480 expected, 20 VU | 실제 브라우저 20개라고 하지 않음 |
| isolated D20_LONG | 200/200 + 1600/1600, duplicate 0, ASGI p95 2.202069s | 2s target fail 명시 |
| A/B 진행 수정 | 같은 QA를 다시 수행한 고정 evidence 없음 | Open/재검증 대기; 완료/Closed로 올리지 않음 |
| 캡처 | 공개 가능한 screenshot artifact 확인 안 됨 | 생성하지 않고 CAP-S01.. 목록만 기재 |

## 추가 갱신 목록 (A·B 통합/배포 후)

다음 근거가 준비될 때만 review copy를 갱신한다.

1. 실제 최종 배포 source SHA, release ID, API/worker image digest/tag, environment/확인 일시와 Actions run IDs.
2. QA-06 직접 click save 회귀와 QA-08 동시 수정 재시험; 수정 전·후 source SHA, API 요청 수 및 reload 결과.
3. W03 만료·취소·복수 대상 처리, login status display, 429/no-retry, UNKNOWN 안전성의 같은 QA ID 재실행. `unknown`이면 외부 재요청 없이 유지.
4. QA-23 CSRF 최초 오류 재현/원인 분석 및 정상 재로그인 회귀. 보안 검사를 약화한 해결은 허용 근거로 기록하지 않는다.
5. 크몽 QA-28 price field independent observation, QA-30 unknown external status follow-up 및 안전한 QA-31 cleanup 상태. 외부 실행/정리는 별도 허용 scope와 증거가 있어야 한다.
6. 플랫폼별 지원표: list, detail, import, create, update, delete를 코드 capability와 실제 실검증 각각 기록. 게시글형 reverse import 제외 유지.
7. R02/R03와 코디네이터의 owner-attributed evidence가 제공되면 시험 ID·source SHA·environment·test date를 연결한다. 지금 익명 요약을 이름별 시험에 할당하지 않는다.
8. Newman run artifact/pass summary, DB test 실행 로그, frontend/CI test summary를 실행 SHA·환경과 함께 추가한다. collection/test 파일만으로 결과 수를 만들지 않는다.
9. final release에서 캡처 CAP-S01..CAP-DEPLOY를 제작해 화면/test ID/SHA/time을 넣고 인증정보·계정·개인 식별 데이터를 가린다.
10. 배포 후 monitoring metrics/alerts, rollback, 무중단, scale-up/out/cell-out은 직접 실행 증거가 생길 때만 결과 상태를 바꾼다.
11. A의 20VU long-run을 다시 실행하더라도 virtual-user 정의와 original 2s criterion을 유지하고 결과가 새로 나오기 전에는 현재 fail을 바꾸지 않는다.

## 정적 검토 결과와 남은 한계

- 세 문서에 요청된 8/6/9 절을 정확히 유지했다. 대응표가 모든 절을 파일 내 anchor로 연결한다.
- Mermaid 배포 관계도는 Mermaid CLI 12.2.0으로 임시 SVG 렌더링 성공을 확인했다. 그림은 구성요소의 소스/manifest 관계를 표시하며, 배포 중 모든 network path, failover 및 operator runbook이 시험됐다는 뜻은 아니다.
- evidence URL은 고정 commit을 가리킨다. repo-local source 경로는 배포 SHA와 함께 표기했다.
- QA 결과를 대표 성공률로 합산하지 않았다. 서로 다른 분모/환경/작업 결과를 표별 유지했다.
- fixed evidence에 직접 기재되지 않은 concrete image digest, Newman execution count, owner별 시험 귀속, screenshot, autoscaling/rollback outcome을 만들지 않았다.
- 실제 강사 HTML의 세부 rubric 문장 전체를 별도 재현하지 않았으므로, 제출 직전 가이드 snapshot 원문과 최종 문장 대조가 필요하다. 현재 대응표는 요청된 절별 요구와 사용자가 제공한 상세 요구를 기준으로 검토한 결과다.

## 검토용 변경 경계

이번 산출물은 Step 5 review branch의 문서 6개뿐이다. 제품 코드, 기존 Step 1~4 제출 문서, 공식 제출본 및 main에는 변경을 적용하지 않는다. PDF/PPT/제출은 이 브랜치 결과의 사용자 최종 검토 뒤 별도 요청에서 다룬다.
