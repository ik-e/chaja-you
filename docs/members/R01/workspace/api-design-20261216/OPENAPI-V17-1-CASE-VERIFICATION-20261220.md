# OpenAPI v17.1 사례 검증
기준 380d838442b0a0a6895183d5f3574421e7482f45
제한된 자체 JS 검사기: ref/type/enum/const/pattern/required/additionalProperties/if/then/else/not/contains/oneOf/anyOf/allOf/dependentRequired/array bounds 검사. format 및 전체 OpenAPI 표준 검증 아님.
```json
[
  {
    "i": 1,
    "schema": "Preparation",
    "expected": true,
    "actual": true
  },
  {
    "i": 2,
    "schema": "Preparation",
    "expected": false,
    "actual": false
  },
  {
    "i": 3,
    "schema": "Preparation",
    "expected": false,
    "actual": false
  },
  {
    "i": 4,
    "schema": "Preparation",
    "expected": true,
    "actual": true
  },
  {
    "i": 5,
    "schema": "PreparationTarget",
    "expected": false,
    "actual": false
  },
  {
    "i": 6,
    "schema": "PreparationTarget",
    "expected": false,
    "actual": false
  },
  {
    "i": 7,
    "schema": "PreparationTarget",
    "expected": false,
    "actual": false
  },
  {
    "i": 8,
    "schema": "WriteResult",
    "expected": true,
    "actual": true
  },
  {
    "i": 9,
    "schema": "WriteResult",
    "expected": false,
    "actual": false
  },
  {
    "i": 10,
    "schema": "WriteResult",
    "expected": true,
    "actual": true
  },
  {
    "i": 11,
    "schema": "WriteResult",
    "expected": false,
    "actual": false
  },
  {
    "i": 12,
    "schema": "ImportResult",
    "expected": false,
    "actual": false
  },
  {
    "i": 13,
    "schema": "ImportResult",
    "expected": true,
    "actual": true
  },
  {
    "i": 14,
    "schema": "Work",
    "expected": true,
    "actual": true
  },
  {
    "i": 15,
    "schema": "Work",
    "expected": false,
    "actual": false
  },
  {
    "i": 16,
    "schema": "Work",
    "expected": false,
    "actual": false
  },
  {
    "i": 17,
    "schema": "Work",
    "expected": false,
    "actual": false
  },
  {
    "i": 18,
    "schema": "ReadItem",
    "expected": false,
    "actual": false
  },
  {
    "i": 19,
    "schema": "Material",
    "expected": false,
    "actual": false
  },
  {
    "i": 20,
    "schema": "Material",
    "expected": true,
    "actual": true
  }
]
```
서버 의미 제약(소유권, 최신본 의미값, 복합 중복, 승인, 자료 실제 경로)은 별도. 전체 API 요청/응답 사례 및 표준 validator 미실행. 팀원 설계 변경 없음.
