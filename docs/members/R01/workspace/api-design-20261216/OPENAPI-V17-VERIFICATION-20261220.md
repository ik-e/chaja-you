# OpenAPI v17 검증
기준 상세 계약 95f97c9, 시퀀스 4437f66, OpenAPI blob d22f216cffef5cc6df2bb781f58d2ba7c5c3d12c
```json
{
  "expected": 17,
  "actual": 17,
  "missingOperations": [],
  "extraOperations": [],
  "refs": 90,
  "missing": [],
  "requiredErrors": []
}
```
검사 범위: JSON 파싱, HTTP method/path/ID 대조, 로컬 schema ref 및 required 키 확인. 전체 OpenAPI 표준 validator 및 사례별 JSON Schema 검증은 미수행. W01 preparation_id iff executable 및 효과/누락 조건, latest 의미 값, 자료 포인터, I01 복합 중복, 승인/소유권, A04 same-origin 예외 등 서버 의미 검증 필요. 공통 오류 코드를 넓게 선언했으므로 API별 실제 가능 오류 축소 및 응답 사례 검증 필요. 기존 DB 스키마 재사용; 물리 DB/실행/렌더 검증 별도. 팀원 설계 변경 없음. 최종 동결 전 명세 정밀 검증 필요.
