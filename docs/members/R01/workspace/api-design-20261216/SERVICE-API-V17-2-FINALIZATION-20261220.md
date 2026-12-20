# API v17.2 설계 기준선
상세 계약 b21c8b51090f6c01ad4704eb09b5b626d2bafe16 / 시퀀스 d2e10ad491eb492e2b914d04c0754ffc129870bd / OpenAPI 90409b793707ce32a572baacd1a7f6124141d541
```json
{
  "checks": [
    {
      "x": {},
      "expected": false,
      "actual": false
    },
    {
      "x": {
        "lesson": {}
      },
      "expected": false,
      "actual": false
    },
    {
      "x": {
        "lesson": {
          "title": " "
        }
      },
      "expected": false,
      "actual": false
    },
    {
      "x": {
        "lesson": {
          "title": "Guitar"
        }
      },
      "expected": true,
      "actual": true
    },
    {
      "x": {
        "a": [
          {},
          []
        ]
      },
      "expected": false,
      "actual": false
    },
    {
      "x": {
        "a": [
          false
        ]
      },
      "expected": true,
      "actual": true
    },
    {
      "x": {
        "a": 0
      },
      "expected": true,
      "actual": true
    }
  ],
  "refs": 96,
  "missing": [],
  "operations": 17,
  "priorBeforeLink": true,
  "contractRecovery": true,
  "runs": [
    {
      "name": "R01 OpenAPI standard check",
      "status": "queued",
      "conclusion": null,
      "url": "https://github.com/ik-e/chaja-you/actions/runs/50626175172"
    }
  ]
}
```
최신본 재귀 조건 자체 검사이며 표준 validator 아님. 구현 필수 테스트: I01 첫 202 유실 후 진행 중/완료 후 동일 ID 및 추가 작업·레슨·연결 0, 동시 동일 접수 1건, 다른 목적지/부분 중첩 409 및 기존 ID 미반환, 조회/커밋 불명 503 신규 0, 복합 중복 422; L01/L05 빈/공백/중첩 빈 422 및 L04 허용; W04 목표 누락/중복/추가/불일치 503. 실제 HTTP/DB 동시성 미실행. 계정 잠금과 실패 종료 재시도 새 W02는 설계 기본안. 표준 CI 성공 확인 전 최종 동결/병합 보류. 17개 API 유지, 팀원 설계 변경 없음.
