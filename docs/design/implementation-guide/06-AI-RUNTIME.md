# AI 활용 및 런타임 설계

현행 기준: [구현 기준 원장](../api/IMPLEMENTATION-BASELINE.json). OpenAPI 17.5 및 FILE-01 우선. 이 문서는 조회용이며 구현·실행 검증 완료를 의미하지 않는다.

원본: [AI-RUNTIME-CONTRACTS-V01.json](https://github.com/ik-e/chaja-you/blob/649cfb0a04fd07ca5e9f7157420cfae0bf6fbfac/docs/members/R01/workspace/api-design-20261216/AI-RUNTIME-CONTRACTS-V01.json) · [AI-RUNTIME-GUARDRAILS-V01.json](https://github.com/ik-e/chaja-you/blob/649cfb0a04fd07ca5e9f7157420cfae0bf6fbfac/docs/members/R01/workspace/api-design-20261216/AI-RUNTIME-GUARDRAILS-V01.json) · [SYSTEM-SEQUENCES-20261220.md](https://github.com/ik-e/chaja-you/blob/649cfb0a04fd07ca5e9f7157420cfae0bf6fbfac/docs/members/R01/workspace/api-design-20261216/SYSTEM-SEQUENCES-20261220.md)

## 활용 경계

| 역할 | 호출 조건 | 입력 | 출력 및 후속 |
|---|---|---|---|
| MA (R03) | P3 코드로 의미 매핑 불가 | 범위 제한 base, 관측, 후보, 근거, 허용 변경 유형 | 매핑 후보/불명; 코드 diff·merge·검증 |
| A2 (R04) | D2, CREATE/UPDATE, 사용자 확정 latest, 코드 우선 미해결 | meta, untrusted_sources, tasks | task_id별 분류/선택/인용; 플랫폼 배치 0~1회, 코드 4단계 검증 |
| S04 specialist (R03, R05 코드 관문) | 동일 범위 양쪽 Reference 실패, 쓰기 복구는 미전송 입증 | 승인 대상·값, 실패 근거, 마스킹 관측, 범위·예산 | PlanProposal 또는 HOLD; R05 독립 검증 및 운영자 허용 |

AI specialist S04는 시스템 복구 시퀀스 S04와 다른 ID 공간이다. 모델 직접 도구·브라우저·DB 쓰기 없음. S06/S07 코드 전용이며 과거 목록 관측 제외 문구는 현행 기준으로 대체된다.

## 공통 호출 관문

| 단계 | 검사 |
|---|---|
| G01 | 호출자 및 agent/profile/schema allowlist |
| G02 | 도메인 선행 조건과 범위 |
| G03 | 최소화·스키마·비밀/세션 정보 차단 |
| G04 | 원자적 용량 및 예산 예약 |
| G05 | 도구 없는 제한 호출, deadline, SDK retry 비활성 |
| G06 | 지연·잘못된 스키마·도구 요청·민감 출력 거절 |
| G07 | 호출자 독립 의미·승인·근거·효과 검증 |
| G08 | 실제 종료 후 자원 반환 및 사용량 정산 |

결과 상태: ok, capacity_exceeded, timeout, provider_failure, invalid_output, policy_denied, unknown. ok도 후보일 뿐 권한이 아니다. 자동 retry/fallback 금지, 사용량 불명은 0으로 간주하지 않는다. 원문 prompt/DOM/응답/비밀은 로그에 남기지 않는다. 수치 예산과 모델 설정은 실측 및 별도 결정 대상이다.
