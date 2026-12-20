# OpenAPI v17.1 전체 API 사례 검사
기준 380d838442b0a0a6895183d5f3574421e7482f45
자체 제한 JS 검사기, 17개 API의 선언된 요청 body/path/cookie, 성공/오류 envelope 및 누락/추가 반례. 실제 HTTP 실행 및 표준 validator 아님. 표준 검증기 환경에 설치되지 않음. 의미 제약과 header 실제 전송은 별도.
총 270 / 불일치 0
```json
[
  {
    "id": "A01",
    "label": "request valid",
    "expected": true,
    "actual": true
  },
  {
    "id": "A01",
    "label": "request missing",
    "expected": false,
    "actual": false
  },
  {
    "id": "A01",
    "label": "request extra",
    "expected": false,
    "actual": false
  },
  {
    "id": "A01",
    "label": "parameter valid",
    "expected": true,
    "actual": true
  },
  {
    "id": "A01",
    "label": "parameter wrong type",
    "expected": false,
    "actual": false
  },
  {
    "id": "A01",
    "label": "redirect location",
    "expected": true,
    "actual": true
  },
  {
    "id": "A01",
    "label": "redirect invalid type",
    "expected": false,
    "actual": false
  },
  {
    "id": "A02",
    "label": "response 200",
    "expected": true,
    "actual": true
  },
  {
    "id": "A02",
    "label": "response missing data 200",
    "expected": false,
    "actual": false
  },
  {
    "id": "A02",
    "label": "response 401",
    "expected": true,
    "actual": true
  },
  {
    "id": "A02",
    "label": "response missing data 401",
    "expected": false,
    "actual": false
  },
  {
    "id": "A02",
    "label": "response 403",
    "expected": true,
    "actual": true
  },
  {
    "id": "A02",
    "label": "response missing data 403",
    "expected": false,
    "actual": false
  },
  {
    "id": "A02",
    "label": "response 500",
    "expected": true,
    "actual": true
  },
  {
    "id": "A02",
    "label": "response missing data 500",
    "expected": false,
    "actual": false
  },
  {
    "id": "A02",
    "label": "response 503",
    "expected": true,
    "actual": true
  },
  {
    "id": "A02",
    "label": "response missing data 503",
    "expected": false,
    "actual": false
  },
  {
    "id": "A03",
    "label": "response 200",
    "expected": true,
    "actual": true
  },
  {
    "id": "A03",
    "label": "response missing data 200",
    "expected": false,
    "actual": false
  },
  {
    "id": "A03",
    "label": "response 401",
    "expected": true,
    "actual": true
  },
  {
    "id": "A03",
    "label": "response missing data 401",
    "expected": false,
    "actual": false
  },
  {
    "id": "A03",
    "label": "response 403",
    "expected": true,
    "actual": true
  },
  {
    "id": "A03",
    "label": "response missing data 403",
    "expected": false,
    "actual": false
  },
  {
    "id": "A03",
    "label": "response 409",
    "expected": true,
    "actual": true
  },
  {
    "id": "A03",
    "label": "response missing data 409",
    "expected": false,
    "actual": false
  },
  {
    "id": "A03",
    "label": "response 500",
    "expected": true,
    "actual": true
  },
  {
    "id": "A03",
    "label": "response missing data 500",
    "expected": false,
    "actual": false
  },
  {
    "id": "A03",
    "label": "response 503",
    "expected": true,
    "actual": true
  },
  {
    "id": "A03",
    "label": "response missing data 503",
    "expected": false,
    "actual": false
  },
  {
    "id": "A04",
    "label": "response 200",
    "expected": true,
    "actual": true
  },
  {
    "id": "A04",
    "label": "response missing data 200",
    "expected": false,
    "actual": false
  },
  {
    "id": "A04",
    "label": "response 403",
    "expected": true,
    "actual": true
  },
  {
    "id": "A04",
    "label": "response missing data 403",
    "expected": false,
    "actual": false
  },
  {
    "id": "A04",
    "label": "response 500",
    "expected": true,
    "actual": true
  },
  {
    "id": "A04",
    "label": "response missing data 500",
    "expected": false,
    "actual": false
  },
  {
    "id": "A04",
    "label": "response 503",
    "expected": true,
    "actual": true
  },
  {
    "id": "A04",
    "label": "response missing data 503",
    "expected": false,
    "actual": false
  },
  {
    "id": "L01",
    "label": "request valid",
    "expected": true,
    "actual": true
  },
  {
    "id": "L01",
    "label": "request missing",
    "expected": false,
    "actual": false
  },
  {
    "id": "L01",
    "label": "request extra",
    "expected": false,
    "actual": false
  },
  {
    "id": "L01",
    "label": "response 201",
    "expected": true,
    "actual": true
  },
  {
    "id": "L01",
    "label": "response missing data 201",
    "expected": false,
    "actual": false
  },
  {
    "id": "L01",
    "label": "response 400",
    "expected": true,
    "actual": true
  },
  {
    "id": "L01",
    "label": "response missing data 400",
    "expected": false,
    "actual": false
  },
  {
    "id": "L01",
    "label": "response 401",
    "expected": true,
    "actual": true
  },
  {
    "id": "L01",
    "label": "response missing data 401",
    "expected": false,
    "actual": false
  },
  {
    "id": "L01",
    "label": "response 403",
    "expected": true,
    "actual": true
  },
  {
    "id": "L01",
    "label": "response missing data 403",
    "expected": false,
    "actual": false
  },
  {
    "id": "L01",
    "label": "response 409",
    "expected": true,
    "actual": true
  },
  {
    "id": "L01",
    "label": "response missing data 409",
    "expected": false,
    "actual": false
  },
  {
    "id": "L01",
    "label": "response 422",
    "expected": true,
    "actual": true
  },
  {
    "id": "L01",
    "label": "response missing data 422",
    "expected": false,
    "actual": false
  },
  {
    "id": "L01",
    "label": "response 500",
    "expected": true,
    "actual": true
  },
  {
    "id": "L01",
    "label": "response missing data 500",
    "expected": false,
    "actual": false
  },
  {
    "id": "L01",
    "label": "response 503",
    "expected": true,
    "actual": true
  },
  {
    "id": "L01",
    "label": "response missing data 503",
    "expected": false,
    "actual": false
  },
  {
    "id": "L02",
    "label": "response 200",
    "expected": true,
    "actual": true
  },
  {
    "id": "L02",
    "label": "response missing data 200",
    "expected": false,
    "actual": false
  },
  {
    "id": "L02",
    "label": "response 401",
    "expected": true,
    "actual": true
  },
  {
    "id": "L02",
    "label": "response missing data 401",
    "expected": false,
    "actual": false
  },
  {
    "id": "L02",
    "label": "response 403",
    "expected": true,
    "actual": true
  },
  {
    "id": "L02",
    "label": "response missing data 403",
    "expected": false,
    "actual": false
  },
  {
    "id": "L02",
    "label": "response 500",
    "expected": true,
    "actual": true
  },
  {
    "id": "L02",
    "label": "response missing data 500",
    "expected": false,
    "actual": false
  },
  {
    "id": "L02",
    "label": "response 503",
    "expected": true,
    "actual": true
  },
  {
    "id": "L02",
    "label": "response missing data 503",
    "expected": false,
    "actual": false
  },
  {
    "id": "L03",
    "label": "parameter valid",
    "expected": true,
    "actual": true
  },
  {
    "id": "L03",
    "label": "parameter wrong type",
    "expected": false,
    "actual": false
  },
  {
    "id": "L03",
    "label": "response 200",
    "expected": true,
    "actual": true
  },
  {
    "id": "L03",
    "label": "response missing data 200",
    "expected": false,
    "actual": false
  },
  {
    "id": "L03",
    "label": "response 400",
    "expected": true,
    "actual": true
  },
  {
    "id": "L03",
    "label": "response missing data 400",
    "expected": false,
    "actual": false
  },
  {
    "id": "L03",
    "label": "response 401",
    "expected": true,
    "actual": true
  },
  {
    "id": "L03",
    "label": "response missing data 401",
    "expected": false,
    "actual": false
  },
  {
    "id": "L03",
    "label": "response 403",
    "expected": true,
    "actual": true
  },
  {
    "id": "L03",
    "label": "response missing data 403",
    "expected": false,
    "actual": false
  },
  {
    "id": "L03",
    "label": "response 404",
    "expected": true,
    "actual": true
  },
  {
    "id": "L03",
    "label": "response missing data 404",
    "expected": false,
    "actual": false
  },
  {
    "id": "L03",
    "label": "response 500",
    "expected": true,
    "actual": true
  },
  {
    "id": "L03",
    "label": "response missing data 500",
    "expected": false,
    "actual": false
  },
  {
    "id": "L03",
    "label": "response 503",
    "expected": true,
    "actual": true
  },
  {
    "id": "L03",
    "label": "response missing data 503",
    "expected": false,
    "actual": false
  },
  {
    "id": "L06",
    "label": "parameter valid",
    "expected": true,
    "actual": true
  },
  {
    "id": "L06",
    "label": "parameter wrong type",
    "expected": false,
    "actual": false
  },
  {
    "id": "L06",
    "label": "response 200",
    "expected": true,
    "actual": true
  },
  {
    "id": "L06",
    "label": "response missing data 200",
    "expected": false,
    "actual": false
  },
  {
    "id": "L06",
    "label": "response 400",
    "expected": true,
    "actual": true
  },
  {
    "id": "L06",
    "label": "response missing data 400",
    "expected": false,
    "actual": false
  },
  {
    "id": "L06",
    "label": "response 401",
    "expected": true,
    "actual": true
  },
  {
    "id": "L06",
    "label": "response missing data 401",
    "expected": false,
    "actual": false
  },
  {
    "id": "L06",
    "label": "response 403",
    "expected": true,
    "actual": true
  },
  {
    "id": "L06",
    "label": "response missing data 403",
    "expected": false,
    "actual": false
  },
  {
    "id": "L06",
    "label": "response 404",
    "expected": true,
    "actual": true
  },
  {
    "id": "L06",
    "label": "response missing data 404",
    "expected": false,
    "actual": false
  },
  {
    "id": "L06",
    "label": "response 409",
    "expected": true,
    "actual": true
  },
  {
    "id": "L06",
    "label": "response missing data 409",
    "expected": false,
    "actual": false
  },
  {
    "id": "L06",
    "label": "response 500",
    "expected": true,
    "actual": true
  },
  {
    "id": "L06",
    "label": "response missing data 500",
    "expected": false,
    "actual": false
  },
  {
    "id": "L06",
    "label": "response 503",
    "expected": true,
    "actual": true
  },
  {
    "id": "L06",
    "label": "response missing data 503",
    "expected": false,
    "actual": false
  },
  {
    "id": "L04",
    "label": "request valid",
    "expected": true,
    "actual": true
  },
  {
    "id": "L04",
    "label": "request missing",
    "expected": false,
    "actual": false
  },
  {
    "id": "L04",
    "label": "request extra",
    "expected": false,
    "actual": false
  },
  {
    "id": "L04",
    "label": "parameter valid",
    "expected": true,
    "actual": true
  },
  {
    "id": "L04",
    "label": "parameter wrong type",
    "expected": false,
    "actual": false
  },
  {
    "id": "L04",
    "label": "response 200",
    "expected": true,
    "actual": true
  },
  {
    "id": "L04",
    "label": "response missing data 200",
    "expected": false,
    "actual": false
  },
  {
    "id": "L04",
    "label": "response 400",
    "expected": true,
    "actual": true
  },
  {
    "id": "L04",
    "label": "response missing data 400",
    "expected": false,
    "actual": false
  },
  {
    "id": "L04",
    "label": "response 401",
    "expected": true,
    "actual": true
  },
  {
    "id": "L04",
    "label": "response missing data 401",
    "expected": false,
    "actual": false
  },
  {
    "id": "L04",
    "label": "response 403",
    "expected": true,
    "actual": true
  },
  {
    "id": "L04",
    "label": "response missing data 403",
    "expected": false,
    "actual": false
  },
  {
    "id": "L04",
    "label": "response 404",
    "expected": true,
    "actual": true
  },
  {
    "id": "L04",
    "label": "response missing data 404",
    "expected": false,
    "actual": false
  },
  {
    "id": "L04",
    "label": "response 409",
    "expected": true,
    "actual": true
  },
  {
    "id": "L04",
    "label": "response missing data 409",
    "expected": false,
    "actual": false
  },
  {
    "id": "L04",
    "label": "response 422",
    "expected": true,
    "actual": true
  },
  {
    "id": "L04",
    "label": "response missing data 422",
    "expected": false,
    "actual": false
  },
  {
    "id": "L04",
    "label": "response 500",
    "expected": true,
    "actual": true
  },
  {
    "id": "L04",
    "label": "response missing data 500",
    "expected": false,
    "actual": false
  },
  {
    "id": "L04",
    "label": "response 503",
    "expected": true,
    "actual": true
  },
  {
    "id": "L04",
    "label": "response missing data 503",
    "expected": false,
    "actual": false
  },
  {
    "id": "L07",
    "label": "parameter valid",
    "expected": true,
    "actual": true
  },
  {
    "id": "L07",
    "label": "parameter wrong type",
    "expected": false,
    "actual": false
  },
  {
    "id": "L07",
    "label": "response 200",
    "expected": true,
    "actual": true
  },
  {
    "id": "L07",
    "label": "response missing data 200",
    "expected": false,
    "actual": false
  },
  {
    "id": "L07",
    "label": "response 400",
    "expected": true,
    "actual": true
  },
  {
    "id": "L07",
    "label": "response missing data 400",
    "expected": false,
    "actual": false
  },
  {
    "id": "L07",
    "label": "response 401",
    "expected": true,
    "actual": true
  },
  {
    "id": "L07",
    "label": "response missing data 401",
    "expected": false,
    "actual": false
  },
  {
    "id": "L07",
    "label": "response 403",
    "expected": true,
    "actual": true
  },
  {
    "id": "L07",
    "label": "response missing data 403",
    "expected": false,
    "actual": false
  },
  {
    "id": "L07",
    "label": "response 404",
    "expected": true,
    "actual": true
  },
  {
    "id": "L07",
    "label": "response missing data 404",
    "expected": false,
    "actual": false
  },
  {
    "id": "L07",
    "label": "response 409",
    "expected": true,
    "actual": true
  },
  {
    "id": "L07",
    "label": "response missing data 409",
    "expected": false,
    "actual": false
  },
  {
    "id": "L07",
    "label": "response 500",
    "expected": true,
    "actual": true
  },
  {
    "id": "L07",
    "label": "response missing data 500",
    "expected": false,
    "actual": false
  },
  {
    "id": "L07",
    "label": "response 503",
    "expected": true,
    "actual": true
  },
  {
    "id": "L07",
    "label": "response missing data 503",
    "expected": false,
    "actual": false
  },
  {
    "id": "L05",
    "label": "request valid",
    "expected": true,
    "actual": true
  },
  {
    "id": "L05",
    "label": "request missing",
    "expected": false,
    "actual": false
  },
  {
    "id": "L05",
    "label": "request extra",
    "expected": false,
    "actual": false
  },
  {
    "id": "L05",
    "label": "parameter valid",
    "expected": true,
    "actual": true
  },
  {
    "id": "L05",
    "label": "parameter wrong type",
    "expected": false,
    "actual": false
  },
  {
    "id": "L05",
    "label": "response 200",
    "expected": true,
    "actual": true
  },
  {
    "id": "L05",
    "label": "response missing data 200",
    "expected": false,
    "actual": false
  },
  {
    "id": "L05",
    "label": "response 400",
    "expected": true,
    "actual": true
  },
  {
    "id": "L05",
    "label": "response missing data 400",
    "expected": false,
    "actual": false
  },
  {
    "id": "L05",
    "label": "response 401",
    "expected": true,
    "actual": true
  },
  {
    "id": "L05",
    "label": "response missing data 401",
    "expected": false,
    "actual": false
  },
  {
    "id": "L05",
    "label": "response 403",
    "expected": true,
    "actual": true
  },
  {
    "id": "L05",
    "label": "response missing data 403",
    "expected": false,
    "actual": false
  },
  {
    "id": "L05",
    "label": "response 404",
    "expected": true,
    "actual": true
  },
  {
    "id": "L05",
    "label": "response missing data 404",
    "expected": false,
    "actual": false
  },
  {
    "id": "L05",
    "label": "response 409",
    "expected": true,
    "actual": true
  },
  {
    "id": "L05",
    "label": "response missing data 409",
    "expected": false,
    "actual": false
  },
  {
    "id": "L05",
    "label": "response 422",
    "expected": true,
    "actual": true
  },
  {
    "id": "L05",
    "label": "response missing data 422",
    "expected": false,
    "actual": false
  },
  {
    "id": "L05",
    "label": "response 500",
    "expected": true,
    "actual": true
  },
  {
    "id": "L05",
    "label": "response missing data 500",
    "expected": false,
    "actual": false
  },
  {
    "id": "L05",
    "label": "response 503",
    "expected": true,
    "actual": true
  },
  {
    "id": "L05",
    "label": "response missing data 503",
    "expected": false,
    "actual": false
  },
  {
    "id": "P01",
    "label": "response 200",
    "expected": true,
    "actual": true
  },
  {
    "id": "P01",
    "label": "response missing data 200",
    "expected": false,
    "actual": false
  },
  {
    "id": "P01",
    "label": "response 401",
    "expected": true,
    "actual": true
  },
  {
    "id": "P01",
    "label": "response missing data 401",
    "expected": false,
    "actual": false
  },
  {
    "id": "P01",
    "label": "response 403",
    "expected": true,
    "actual": true
  },
  {
    "id": "P01",
    "label": "response missing data 403",
    "expected": false,
    "actual": false
  },
  {
    "id": "P01",
    "label": "response 500",
    "expected": true,
    "actual": true
  },
  {
    "id": "P01",
    "label": "response missing data 500",
    "expected": false,
    "actual": false
  },
  {
    "id": "P01",
    "label": "response 503",
    "expected": true,
    "actual": true
  },
  {
    "id": "P01",
    "label": "response missing data 503",
    "expected": false,
    "actual": false
  },
  {
    "id": "W01",
    "label": "request valid",
    "expected": true,
    "actual": true
  },
  {
    "id": "W01",
    "label": "request missing",
    "expected": false,
    "actual": false
  },
  {
    "id": "W01",
    "label": "request extra",
    "expected": false,
    "actual": false
  },
  {
    "id": "W01",
    "label": "response 200",
    "expected": true,
    "actual": true
  },
  {
    "id": "W01",
    "label": "response missing data 200",
    "expected": false,
    "actual": false
  },
  {
    "id": "W01",
    "label": "response 400",
    "expected": true,
    "actual": true
  },
  {
    "id": "W01",
    "label": "response missing data 400",
    "expected": false,
    "actual": false
  },
  {
    "id": "W01",
    "label": "response 401",
    "expected": true,
    "actual": true
  },
  {
    "id": "W01",
    "label": "response missing data 401",
    "expected": false,
    "actual": false
  },
  {
    "id": "W01",
    "label": "response 403",
    "expected": true,
    "actual": true
  },
  {
    "id": "W01",
    "label": "response missing data 403",
    "expected": false,
    "actual": false
  },
  {
    "id": "W01",
    "label": "response 409",
    "expected": true,
    "actual": true
  },
  {
    "id": "W01",
    "label": "response missing data 409",
    "expected": false,
    "actual": false
  },
  {
    "id": "W01",
    "label": "response 422",
    "expected": true,
    "actual": true
  },
  {
    "id": "W01",
    "label": "response missing data 422",
    "expected": false,
    "actual": false
  },
  {
    "id": "W01",
    "label": "response 500",
    "expected": true,
    "actual": true
  },
  {
    "id": "W01",
    "label": "response missing data 500",
    "expected": false,
    "actual": false
  },
  {
    "id": "W01",
    "label": "response 503",
    "expected": true,
    "actual": true
  },
  {
    "id": "W01",
    "label": "response missing data 503",
    "expected": false,
    "actual": false
  },
  {
    "id": "W02",
    "label": "request valid",
    "expected": true,
    "actual": true
  },
  {
    "id": "W02",
    "label": "request missing",
    "expected": false,
    "actual": false
  },
  {
    "id": "W02",
    "label": "request extra",
    "expected": false,
    "actual": false
  },
  {
    "id": "W02",
    "label": "response 202",
    "expected": true,
    "actual": true
  },
  {
    "id": "W02",
    "label": "response missing data 202",
    "expected": false,
    "actual": false
  },
  {
    "id": "W02",
    "label": "response 400",
    "expected": true,
    "actual": true
  },
  {
    "id": "W02",
    "label": "response missing data 400",
    "expected": false,
    "actual": false
  },
  {
    "id": "W02",
    "label": "response 401",
    "expected": true,
    "actual": true
  },
  {
    "id": "W02",
    "label": "response missing data 401",
    "expected": false,
    "actual": false
  },
  {
    "id": "W02",
    "label": "response 403",
    "expected": true,
    "actual": true
  },
  {
    "id": "W02",
    "label": "response missing data 403",
    "expected": false,
    "actual": false
  },
  {
    "id": "W02",
    "label": "response 409",
    "expected": true,
    "actual": true
  },
  {
    "id": "W02",
    "label": "response missing data 409",
    "expected": false,
    "actual": false
  },
  {
    "id": "W02",
    "label": "response 422",
    "expected": true,
    "actual": true
  },
  {
    "id": "W02",
    "label": "response missing data 422",
    "expected": false,
    "actual": false
  },
  {
    "id": "W02",
    "label": "response 500",
    "expected": true,
    "actual": true
  },
  {
    "id": "W02",
    "label": "response missing data 500",
    "expected": false,
    "actual": false
  },
  {
    "id": "W02",
    "label": "response 503",
    "expected": true,
    "actual": true
  },
  {
    "id": "W02",
    "label": "response missing data 503",
    "expected": false,
    "actual": false
  },
  {
    "id": "W03",
    "label": "request valid",
    "expected": true,
    "actual": true
  },
  {
    "id": "W03",
    "label": "request missing",
    "expected": false,
    "actual": false
  },
  {
    "id": "W03",
    "label": "request extra",
    "expected": false,
    "actual": false
  },
  {
    "id": "W03",
    "label": "response 202",
    "expected": true,
    "actual": true
  },
  {
    "id": "W03",
    "label": "response missing data 202",
    "expected": false,
    "actual": false
  },
  {
    "id": "W03",
    "label": "response 400",
    "expected": true,
    "actual": true
  },
  {
    "id": "W03",
    "label": "response missing data 400",
    "expected": false,
    "actual": false
  },
  {
    "id": "W03",
    "label": "response 401",
    "expected": true,
    "actual": true
  },
  {
    "id": "W03",
    "label": "response missing data 401",
    "expected": false,
    "actual": false
  },
  {
    "id": "W03",
    "label": "response 403",
    "expected": true,
    "actual": true
  },
  {
    "id": "W03",
    "label": "response missing data 403",
    "expected": false,
    "actual": false
  },
  {
    "id": "W03",
    "label": "response 404",
    "expected": true,
    "actual": true
  },
  {
    "id": "W03",
    "label": "response missing data 404",
    "expected": false,
    "actual": false
  },
  {
    "id": "W03",
    "label": "response 409",
    "expected": true,
    "actual": true
  },
  {
    "id": "W03",
    "label": "response missing data 409",
    "expected": false,
    "actual": false
  },
  {
    "id": "W03",
    "label": "response 422",
    "expected": true,
    "actual": true
  },
  {
    "id": "W03",
    "label": "response missing data 422",
    "expected": false,
    "actual": false
  },
  {
    "id": "W03",
    "label": "response 500",
    "expected": true,
    "actual": true
  },
  {
    "id": "W03",
    "label": "response missing data 500",
    "expected": false,
    "actual": false
  },
  {
    "id": "W03",
    "label": "response 503",
    "expected": true,
    "actual": true
  },
  {
    "id": "W03",
    "label": "response missing data 503",
    "expected": false,
    "actual": false
  },
  {
    "id": "W04",
    "label": "parameter valid",
    "expected": true,
    "actual": true
  },
  {
    "id": "W04",
    "label": "parameter wrong type",
    "expected": false,
    "actual": false
  },
  {
    "id": "W04",
    "label": "response 200",
    "expected": true,
    "actual": true
  },
  {
    "id": "W04",
    "label": "response missing data 200",
    "expected": false,
    "actual": false
  },
  {
    "id": "W04",
    "label": "response 400",
    "expected": true,
    "actual": true
  },
  {
    "id": "W04",
    "label": "response missing data 400",
    "expected": false,
    "actual": false
  },
  {
    "id": "W04",
    "label": "response 401",
    "expected": true,
    "actual": true
  },
  {
    "id": "W04",
    "label": "response missing data 401",
    "expected": false,
    "actual": false
  },
  {
    "id": "W04",
    "label": "response 403",
    "expected": true,
    "actual": true
  },
  {
    "id": "W04",
    "label": "response missing data 403",
    "expected": false,
    "actual": false
  },
  {
    "id": "W04",
    "label": "response 404",
    "expected": true,
    "actual": true
  },
  {
    "id": "W04",
    "label": "response missing data 404",
    "expected": false,
    "actual": false
  },
  {
    "id": "W04",
    "label": "response 500",
    "expected": true,
    "actual": true
  },
  {
    "id": "W04",
    "label": "response missing data 500",
    "expected": false,
    "actual": false
  },
  {
    "id": "W04",
    "label": "response 503",
    "expected": true,
    "actual": true
  },
  {
    "id": "W04",
    "label": "response missing data 503",
    "expected": false,
    "actual": false
  },
  {
    "id": "I01",
    "label": "request valid",
    "expected": true,
    "actual": true
  },
  {
    "id": "I01",
    "label": "request missing",
    "expected": false,
    "actual": false
  },
  {
    "id": "I01",
    "label": "request extra",
    "expected": false,
    "actual": false
  },
  {
    "id": "I01",
    "label": "response 202",
    "expected": true,
    "actual": true
  },
  {
    "id": "I01",
    "label": "response missing data 202",
    "expected": false,
    "actual": false
  },
  {
    "id": "I01",
    "label": "response 400",
    "expected": true,
    "actual": true
  },
  {
    "id": "I01",
    "label": "response missing data 400",
    "expected": false,
    "actual": false
  },
  {
    "id": "I01",
    "label": "response 401",
    "expected": true,
    "actual": true
  },
  {
    "id": "I01",
    "label": "response missing data 401",
    "expected": false,
    "actual": false
  },
  {
    "id": "I01",
    "label": "response 403",
    "expected": true,
    "actual": true
  },
  {
    "id": "I01",
    "label": "response missing data 403",
    "expected": false,
    "actual": false
  },
  {
    "id": "I01",
    "label": "response 404",
    "expected": true,
    "actual": true
  },
  {
    "id": "I01",
    "label": "response missing data 404",
    "expected": false,
    "actual": false
  },
  {
    "id": "I01",
    "label": "response 409",
    "expected": true,
    "actual": true
  },
  {
    "id": "I01",
    "label": "response missing data 409",
    "expected": false,
    "actual": false
  },
  {
    "id": "I01",
    "label": "response 422",
    "expected": true,
    "actual": true
  },
  {
    "id": "I01",
    "label": "response missing data 422",
    "expected": false,
    "actual": false
  },
  {
    "id": "I01",
    "label": "response 500",
    "expected": true,
    "actual": true
  },
  {
    "id": "I01",
    "label": "response missing data 500",
    "expected": false,
    "actual": false
  },
  {
    "id": "I01",
    "label": "response 503",
    "expected": true,
    "actual": true
  },
  {
    "id": "I01",
    "label": "response missing data 503",
    "expected": false,
    "actual": false
  }
]
```
잔여: 표준 OpenAPI 3.1 검증, 서버 의미 검증. 기존 기본안 유지. 팀원 설계 변경 없음.
