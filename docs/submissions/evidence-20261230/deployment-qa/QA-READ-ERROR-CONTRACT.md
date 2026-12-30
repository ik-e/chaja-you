# W02 → W04 error contract regression (2026-12-30 11:28 KST)

Exact source e0de0c13. Isolated in-memory Harness and synthetic browser response (no external request, no deployed database change). W02 accepted; persisted goal END then W04 result read.

| Synthetic observation reason | W02 | Stored goal status | ReadResult schema valid | W04 |
|---|---:|---|---|---|
| mule_empty_unconfirmed | 202 | unknown | false | 503 UNAVAILABLE |
| mule_page_incomplete | 202 | unknown | false | 503 UNAVAILABLE |
| ownership_unconfirmed | 202 | unknown | false | 503 UNAVAILABLE |
| read_support_unverified (control) | 202 | unknown | true | 200 SUCCESS |

Root cause: app/services/external.py ReadObservation.error exposes reason_code directly; app/services/read_work.py validates incomplete ReadResult before appending error; app/services/work_status.py terminal validates completed stored result. The first three reason codes are not accepted by current OpenAPI enum, so terminal lookup fails. This is a reproduced contract defect, not an observed live Mule 503. The AWS Mule read support gate remains unverified and must not be raised to exercise this defect.

Recommended fix: define/contract-test allowable public read reason codes, preserve internal diagnostics separately, ensure final full error-bearing wire is validated before persisting; then test W02→END→W04 for all reason codes and preserve UNKNOWN (never infer empty list success). No product modifications performed.
