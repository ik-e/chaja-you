# 사용자 흐름 v0.2
R01 독립 비교안. 기준 docs/design/api/IMPLEMENTATION-BASELINE.json 및 openapi-v17.5.json. R04 변경 지시 아님.
```mermaid
flowchart TD
 A[Google 인증] --> B[레슨]
 A --> C[플랫폼]
 B --> D[목록에서 선택 또는 신규 작성]
 D --> E[내용 조회 및 입력]
 E --> F[편집본 저장 또는 최신본 확정]
 D --> G[외부 업무 선택]
 F --> G
 C --> H[플랫폼 선택]
 H --> G
 H --> I[등록물 조회]
 G --> J[나머지 대상 선택]
 J --> K[준비 검토]
 K -->|보완 필요| E
 K -->|승인| L[실행 요청]
 I --> M[업무 상태 조회]
 L --> M
 M -->|인증 필요| N[직접 인증]
 N --> M
 M -->|종료| O[대상별 결과]
 O -->|확인된 미연결 등록물| P[불러오기 목적지 선택]
 P --> M
 O --> B
 O --> C
```
레슨에서 시작하면 lesson_id, 플랫폼에서 시작하면 platform_id 유지. UPDATE/DELETE는 정확한 반영 대상 확인; CREATE/UPDATE 최신본 필요, DELETE 최신본 강제 금지. 조회는 W02, 불러오기 I01, 쓰기는 W01/W03. W04는 상태 조회만 수행. 불명 자동 재실행 금지. 계정 A02/A05/A04/A03은 보조 접근. 로그인 완료와 외부 접근 판정 별개.
