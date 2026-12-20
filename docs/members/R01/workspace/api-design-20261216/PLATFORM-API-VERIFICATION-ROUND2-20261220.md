# 플랫폼 API 2차 재검증
기준 100d0a6881b9d5f8e1651e4b2af1e273ae91c84c.
JS 독립 모형 사례 (실제 서비스/DB 실행 아님):
- null only: 2 / expected 2 PASS
- nonnull priority: 2 / expected 2 PASS
- max version: 2 / expected 2 PASS
- default false: unverified / expected unverified PASS
- effect only: unverified / expected unverified PASS
- complete: supported / expected supported PASS
- stale: unverified / expected unverified PASS
- denied: unsupported / expected unsupported PASS
- conflict: unverified / expected unverified PASS
- null reference: unverified / expected unverified PASS
T07~10 대응 규칙 보완. T11 READ/REFRESH 잠정 구분, 독립 사용자 업무 필요성 후속 확인. T12 오래된 ID 후속 거절 및 T13 선행조건 준비 API에서 검증. 12/15 논리 경로 정의, 3 후속. 실제 7개 플랫폼별 지원 근거 매핑 미작성, 내부 설정 후보이며 운영 배포/변경 절차 미확정. null-only 최대 id 대표는 후보. 실제 DB, 렌더링, 런타임 테스트 미수행. DB/OpenAPI/모듈 변경 없음.
