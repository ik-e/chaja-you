# 시스템 처리 흐름

현행 기준: [구현 기준 원장](../api/IMPLEMENTATION-BASELINE.json). OpenAPI 17.5 및 FILE-01 우선. 이 문서는 조회용이며 구현·실행 검증 완료를 의미하지 않는다.

원본: [SYSTEM-SEQUENCES-20261220.md](https://github.com/ik-e/chaja-you/blob/649cfb0a04fd07ca5e9f7157420cfae0bf6fbfac/docs/members/R01/workspace/api-design-20261216/SYSTEM-SEQUENCES-20261220.md) · [SERVICE-API-SEQUENCES-20261220.md](https://github.com/ik-e/chaja-you/blob/649cfb0a04fd07ca5e9f7157420cfae0bf6fbfac/docs/members/R01/workspace/api-design-20261216/SERVICE-API-SEQUENCES-20261220.md) · [SESSION-LIFECYCLE-CONTRACT-V01.md](https://github.com/ik-e/chaja-you/blob/649cfb0a04fd07ca5e9f7157420cfae0bf6fbfac/docs/members/R01/workspace/api-design-20261216/SESSION-LIFECYCLE-CONTRACT-V01.md) · [FILE-01](../api/FILE-TRANSFER-CONTRACT-V01.md)

## 사용자 요청 흐름

```mermaid
flowchart TD
 U[사용자 요청] --> A[인증 및 소유권 확인]
 A --> L[레슨 저장 또는 조회]
 L --> P[Reference 및 지원 확인]
 P --> D[코드 우선 변환 및 검토]
 D --> C{사용자 승인}
 C -->|승인| W[작업 접수 및 실행 조건 확인]
 C -->|미승인| H[외부 효과 없음]
 W --> B[허용된 브라우저 실행]
 B --> V[독립 결과 관측]
 V --> O[Operations 결과 기록 및 저장본 반영]
 O --> R[결과 및 후속 안내]
```
대표 외부 등록·수정 흐름이며 조회·삭제·인증·파일 요청은 각 API 계약을 따른다. 불명 효과는 재전송하지 않고 관측으로 조정한다.

## 시스템 시작 흐름

| ID | 트리거 | 처리 | 종료 및 예외 |
|---|---|---|---|
| S01 | 일일 Reference 관측 | 독점 실행권 → 범위별 읽기 → 필요 시 MA → 코드 검증 → 새 버전 | 불완전은 변경 없음이 아님; 저장 불명 재조회 |
| S02 | Reference 사용 실패 | 현재/이전 버전 동일 범위 재현 → 이전 사용 가능 시 새 버전 복구 | 양쪽 실패 incident, 불명 hold; 새 버전만으로 incident 종료 금지 |
| S03 | 기한/종료 | 명령 차단 → 브라우저·viewer 반환 → 필요 시 profile 폐기 | cleanup 실패 별도 알림, 확정 효과 불변 |
| S04 | 중단·소유권 상실 | durable REQUEST 및 goal 기록 조회 → 안전한 읽기 → 누락 결과 조정 | 외부 쓰기 재실행 금지, 미해결 의무 유지 |
| S05 | 운영 수집 | 안전한 지표 → Prometheus → Grafana → 알림 | 업무 결과와 분리 |
| S06 | 일일 연결 목록 관측 | 동의·정책·lock 확인 → occurrence 확인 → W02 읽기 | 이전 확정값 보존, 로그인 자동 재생성 금지 |
| S07 | 유지 활동 기한 | 동의·세대·정책·기한·lock 확인 → 허용된 읽기 활동 | 만료/불명은 사용자 상호작용 필요 |

S01/S06/S07은 채택된 논리 흐름이며 운영 활성화 승인이 아니다. S06/S07은 코드 전용. FILE-01은 S03 파일 자원 정리까지 보완한다. 정확한 분기 및 메시지는 원본 시퀀스 참조.
