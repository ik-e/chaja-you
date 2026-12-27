# Runtime registry overlay (2026-12-28)

Current paired OpenAPI v17.5 artifacts expose **21 product operations** (20 previous operations plus W02_CANCEL). /health and /ready are system routes, not counted as product operations. Historical Operations Action Registry V02 is retained; active implementation registry is backend/app/services/operations/registry.py.

| Addition | Policy | Scope |
|---|---|---|
| F01, F02 | telemetry_only | file grants / download grants, no separate business records |
| W02_CANCEL | telemetry_only | POST /works/{work_id}/cancel-login, authenticated owner + CSRF + live W02 login wait; signal only, no duplicate REQUEST/RESPONSE. Original W02 work records terminal results, including skipped targets. HTTP middleware records route/method/status. |
| RECONCILE_APPLIED_DELETE | TASK | independently confirmed absence and matching link; distinct from external-write EFFECT tasks and prior immutable END. |

W04 may include current_checks from newer W02 facts. These are separate from immutable historical results and do not convert earlier UNKNOWN effects to confirmed. W01 permits supplement for CREATE and UPDATE, not DELETE. An unlinked UPDATE target returns HTTP 200 with target-level TARGET_NOT_LINKED; supplement does not bypass identity checks.

Runtime and design OpenAPI files are byte-identical; regression checks exact registry API set against contract. Product infra contains only a CDK bootstrap stack; its gateway behavior is not established. The future gateway must forward POST /works/{work_id}/cancel-login under existing authenticated /works path, preserve Origin and CSRF headers, prevent caching, and not rewrite this POST into a frontend static route. No production routing claim is made from local tests.
