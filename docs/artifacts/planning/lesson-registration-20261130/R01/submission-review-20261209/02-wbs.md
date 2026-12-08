# 찾아you · WBS 및 변경 일정

> DLV-02 · 2026-12-08 기준 / 12-09 제출 준비 · **팀장 검토용 개정 후보. 승인·공식 제출·배포 아님.**
> 설계 방향 1db8af53 / 구현 후보 153db7c1 / 기존 제출 기준 RB-03. 서로 다른 기준의 검증 결과를 합산하지 않는다.

## 1. 변경 일정 및 실적

사용자 전달 2026-12-08: 12/7·12/8 휴강, 12/8 중간발표 → 12/10 변경, 12/9 점심시간 전 제출물 최신화. 실제로 진행한 휴강일 개발은 개발 실적에는 포함하되 수업 일지 의무와 구분. 내부 12/9 11:30 목표는 검토 버퍼를 둔 제안이다. 운영진의 정확한 발표 시간/순서 변경은 추가 확인 필요.

```mermaid
gantt
 title 찾아you — 12/8 관측 및 이후 목표
 dateFormat YYYY-MM-DD
 axisFormat %m/%d
 section 실적 및 검증
 기존 공통 설계·제출물 개정 :done, 2026-11-30, 2026-12-04
 DB·동작 재설계 및 검토 :active, 2026-12-05, 2026-12-08
 독립 구현·설계 검증 :2026-12-07, 2026-12-08
 section 교육·제출
 휴강 :2026-12-07, 2026-12-08
 제출물 검토·갱신 목표 :milestone, 2026-12-09, 0d
 중간 발표 :milestone, 2026-12-10, 0d
 협업 아키텍처 설계 :milestone, 2026-12-11, 0d
 보안·Auto-Healing :milestone, 2026-12-18, 0d
 section 최종 목표
 제품 내부 목표 :milestone, 2027-01-04, 0d
 웹·통합시험·배포 산출물 :milestone, 2027-01-05, 0d
 최종 발표·코드·영상 제출 :milestone, 2027-01-06, 0d
```

| 기간 | 계획/실적 | 상태와 증거 |
| --- | --- | --- |
| 11/30~12/4 | 공통 설계·제출 개정, 기존 구현 연결 | 5개 제출물 12/3 갱신; CI 정상 E2E 16단계, 부분 검증 |
| 12/5~8 | DB 및 서비스 재설계, 구현 독립 검증 | 설계 방향 승인; R1 반례 확인 및 보완 후보; 구현 전체 FAIL |
| 12/7~8 | 수업 휴강 | 일일 기록 제외; 개발 실적 보존 |
| 12/8 | 기존 MOCK MVP 목표 | 정상 모의 접수 확인; 전체 수용 미확정 |
| 12/9 점심 전 | 제출물 최신화, 팀장 검토 후 반영 | Drive 업로드 전 승인 필수; 시간 목표 |
| 12/10 | 중간 발표/PT 제출 | 재현된 정상 MOCK 경로 및 남은 문제 설명 |
| 12/11 | 멀티 에이전트 협업 설계서 | 공식 마감 |
| 12/18 | AI 보안·Auto-Healing 결과서 | 공식 마감 |
| 1/4 | 제품 내부 최종 목표 | 공식 제출일과 분리 |
| 1/5 | 대화형 웹, 통합 시험, 배포 아키텍처 | 대시보드 마감 |
| 1/6 | 최종 발표 PT, 코드, 시연 영상 | 대시보드 마감 |

## 2. 남은 작업 및 완료 기준

| 작업 | 의존 | 현재 상태 | 완료 증거 |
| --- | --- | --- | --- |
| 설계 변경분 확정 및 실제 DB/API 검증 | 독립 가능 | OPEN | Tested minimal DB/API contract and code delta; concrete failure evidence and decisions preserved. |
| 기존 제품 후보 재검증 및 남은 결함 보완 | 독립 가능 | CANDIDATE_NOT_RUNTIME_VERIFIED | Independent F01–F03 rerun with actual same candidate, product-level valid input and receipt. |
| Google SSO 및 DB/API/작업 처리 최소 변경 | R1 | OPEN | Existing flows pass and affected new contracts implemented and PG14 verified. |
| 서버 인증 보존·재사용 구현 | R1 exact storage and auth contract | OPEN | Synthetic/MOCK server retained path verified independently; separate actual activation gate. |
| 통합 검증 및 MVP 수용 | R2, R3, R4 | OPEN | Evidence reviewed by affected owners, actual gate outcomes recorded without counting supporting probes as product pass. Any actual platform test needs explicit authorization and conditions. |
| 공통 기준 채택/배포 및 확장 | R5 | HOLD_UNTIL_VERIFIED | Shared adoption and permitted rollout based on evidence, not inferred from this decision. |

R1 설계 검증 및 R2 기존 제품 재검증은 병렬 가능. R3과 R4는 관련 계약 확정 후 서로 다른 파일 소유권을 유지하며 진행. R5는 동일 통합 후보의 제품 수용 증거를 요구. R6는 별도 채택/배포 승인. 신규 공수 및 담당자 확약은 추정하지 않는다.

| 책임 영역 | 기존 분담의 역할 | 주요 인수 조건 |
| --- | --- | --- |
| PM/통합·QA | 공통 기준·검증·제출물·발표 | 정본 및 같은 SHA의 판정 |
| 정보 준비·플랫폼 제약 | 데이터·정확성 검증 | 입력/출력과 근거, 가격 충돌 시험 |
| 서버·저장/API | HTTP·저장·업무·결과 처리 | 실제 PG·HTTP·실행권 시험 |
| UI | 사용자 흐름·미리보기·오류/결과 | 실제 제출값 검토 및 E2E |
| 외부 실행/인증 | 런타임·브라우저·어댑터 | 정확 인증·격리·독립 결과 관측 |

## 3. 제출 작업 순서 및 승인

1. 최신 설계/구현/검증 스냅샷 고정 및 차이 확인.
2. 제출 후보 01~05 수정, 자기 성찰 결과서 미확인 범위 명시, 발표 자료 및 협업 설계 검토.
3. 가이드·피드백·산출물 간 일관성 검사 및 PDF/PT 렌더링 검토.
4. 팀장 확인 및 승인. 승인 전 Drive/공식 상태 변경 금지.
5. 팀 Drive에 산출물당 최신 최종본 하나만 유지; 최신 파일 및 링크 검증 후 이전 중복 정리. GitHub에서 역사 보존. 대시보드 상태/링크/수정일 갱신.
6. 시연 환경 재현 및 실패 시 대체 자료 준비.

기존 상세 WBS [12/3 WBS](https://github.com/ik-e/chaja-you/blob/0e3439b453241360a8516194bb6888f1f00f8054/docs/step1/submission-rb03/WBS_%EC%A0%9C%EC%B6%9C%EB%B3%B8.md)의 이전 계획·담당·인계 근거를 보존한다. 새 일정과 승인 경계를 우선 적용한다. 팀원 실제 작업일·잔여 공수·발표 시간은 확인 후 확정.

## 기준 및 증거
- [통합 설계와 적용 경계](https://github.com/ik-e/chaja-you/blob/1db8af5362d93ffe1ae5bd1828c4f4c40b90dc5e/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/README.md) · [정책 v04](https://github.com/ik-e/chaja-you/blob/1db8af5362d93ffe1ae5bd1828c4f4c40b90dc5e/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/effective-policy-v04.json) · [구현 순서](https://github.com/ik-e/chaja-you/blob/1db8af5362d93ffe1ae5bd1828c4f4c40b90dc5e/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/implementation-order-v01.json)
- [독립 구현 검증](https://github.com/ik-e/chaja-you/blob/57fc468aeeca2384f1357a79a3887d4f6fff22c8/docs/artifacts/evaluations/independent/IV-IMPLEMENTATION-20261207-CODEX-20261208-09DC8D6.json) (대상 09dc8d65), [보완 후보/미실행 기록](https://github.com/ik-e/chaja-you/blob/153db7c1e26e49228531491ad189c858dfbb1eb8/product/lesson-registration/evidence/R01-INTEGRATION-FIX-20261208-01.json) (153db7c1)
