# 찾아you · AI 보안 가드레일 설계 — 보완 후보

> DLV-08 · 2026-12-08 기준 / 12-09 제출 준비 · **팀장 검토용 개정 후보. 승인·공식 제출·배포 아님.**
> 설계 방향 1db8af53 / 구현 후보 153db7c1 / 기존 제출 기준 RB-03. 서로 다른 기준의 검증 결과를 합산하지 않는다.

## 1. 보호 경계

| 위험 | 설계 통제 | 검증 대상 |
| --- | --- | --- |
| 타 사용자 데이터 접근 | 서비스 인증·owner 확인, 비노출 | 두 계정 교차 접근 |
| 모델 프롬프트 인젝션 | 원문은 데이터; 도구 권한은 시스템 코드 | 위험 지시·권한 확대 차단 |
| 자격증명 및 세션 유출 | 직접 로그인, 별도 암호화 비밀 저장, 로그/UI 미노출 | 소유권·격리·실제 폐기 |
| 잘못된 외부 계정/자료 | 정확 계정·권리·목표·승인 검증 | 오인·승인 변경·이미지 권리 |
| 중복/불명 효과 | 단일 실행권·정확 독립 관측·재실행 차단 | 장애·경합·응답 유실 |
| 만료/철회/경합 | 사용 차단과 실제 자원 폐기 구분, 검증된 갱신만 허용 | 복원 실패·철회/동시성 |

## 2. 외부 인증 경로의 우선순위

서버 직접 인증 후 별도 동의에 의한 보존·재사용 신규 경로 우선. 기존 서버 임시 경로는 재사용 및 미보존 선택지. 로컬 실행/전달은 후순위. 별도 권한·지원·플랫폼 허용·안전 검증 및 실제 활성 승인 전 실제 사용 금지. 일반 DB settings에는 비밀 아닌 참조만. 저장소 종류/보존기간/키 관리 기술은 미선택.

| 계약 | 입력 | 출력/조건 |
| --- | --- | --- |
| preserve | Exact current verified authenticated context + owned connection + accepted current RETAIN consent + purpose/expiry + reserved resource_ref; source temporary context remains available only within limited auth TTL | PreserveAuthEnd private PUBLISHED + exact nonsecret collection/resource ref, or NOT_WRITTEN/CLEANUP_REQUIRED/UNKNOWN |
| restore | Exact owner/connection/current RETAIN and ACCESS authorization, resource ref, new execution purpose | Fresh verified short-lived access_ref or invalid/unknown; RestoreAuthEnd records only necessary fact |
| refresh | Current verified actual account/context, same authorized resource identity/version and retention scope | New exact validated resource or unchanged prior ref; no late stale publish |
| revoke_and_dispose | Exact owned connection/consent or account retirement scope and affected resources | Access block and actual deletion independently; PENDING/UNKNOWN unless exact evidence; no claim provider logout |

[보존·복원·철회·폐기 계약](https://github.com/ik-e/chaja-you/blob/1db8af5362d93ffe1ae5bd1828c4f4c40b90dc5e/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/retained-auth-contract-v01.json) 및 실제 인증/브라우저 수명 분리. 비밀번호·OTP를 별도 수집하지 않고, 승인된 최소 인증 상태만 격리 보존한다. 보존 승인과 외부 변경 승인 별개. 운영 보안 및 새 경로 실증은 아직 미완료. 12/18 결과 갱신 대상.

## 기준 및 증거
- [통합 설계와 적용 경계](https://github.com/ik-e/chaja-you/blob/1db8af5362d93ffe1ae5bd1828c4f4c40b90dc5e/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/README.md) · [정책 v04](https://github.com/ik-e/chaja-you/blob/1db8af5362d93ffe1ae5bd1828c4f4c40b90dc5e/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/effective-policy-v04.json) · [구현 순서](https://github.com/ik-e/chaja-you/blob/1db8af5362d93ffe1ae5bd1828c4f4c40b90dc5e/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/implementation-order-v01.json)
- [독립 구현 검증](https://github.com/ik-e/chaja-you/blob/57fc468aeeca2384f1357a79a3887d4f6fff22c8/docs/artifacts/evaluations/independent/IV-IMPLEMENTATION-20261207-CODEX-20261208-09DC8D6.json) (대상 09dc8d65), [보완 후보/미실행 기록](https://github.com/ik-e/chaja-you/blob/153db7c1e26e49228531491ad189c858dfbb1eb8/product/lesson-registration/evidence/R01-INTEGRATION-FIX-20261208-01.json) (153db7c1)
