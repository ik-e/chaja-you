# Backend
R03: API, schemas, services, ports and AI runtime. R05: database, storage, proof and browser adapters. R01: system integration and verification. FastAPI/Uvicorn, Python 3.12, uv.

## Runtime composition

`app.main:create_runtime_app` composes PostgreSQL and Google proof verification when `DB_DSN`, `SESSION_SECRET` and `GOOGLE_CLIENT_ID` are configured. `S3_BUCKET` additionally requires `MATERIALS_BASE_URL` and `UPLOAD_GRANT_BUDGET_BYTES`.

`FILE_CLEANUP_GRACE_SECONDS` defaults to 3600 and must exceed `UPLOAD_GRANT_TTL_SECONDS`. The S03 sweeper applies it to staging and unreferenced final objects. Referenced or unresolved files stay fenced; interrupted and unknown deletes retry from their durable Operations task.

The hidden `/_internal/metrics` endpoint is disabled unless `METRICS_BEARER_TOKEN` or `METRICS_BEARER_TOKEN_FILE` supplies at least 32 bytes. It exposes bounded HTTP route-template/method/status counters and latency histograms only; do not put request IDs, account IDs, URLs, or free-form errors in labels. Production scrape credentials and private network routing remain deployment responsibilities.

For the optional local Compose scrape, create an ignored random token with `uv run --no-project python tools/create_local_metrics_secret.py` from `product/lesson-registration-next`, then use `docker compose -f compose.yaml -f compose.observability.yaml up -d backend prometheus`. Both containers read the same local-only secret file; the default Compose setup remains unchanged.

The Reference-bound browser reader is composed when `BROWSER_PROFILE_ROOT` is set to an absolute, dedicated directory. It uses the newest compatible Reference rows already stored in PostgreSQL; seed data is not loaded automatically. `REMOTE_VIEWER_BASE_URL` is optional, must be HTTPS and must exactly match an origin in `TRUSTED_ORIGINS`. The login viewer additionally requires at least one compatible Reference and configured service identity. The viewer routes use the service session cookie and trusted Origin check.

The browser adapter can observe access and read listings/details. Its write method always returns `not_reached`; setting `EXTERNAL_EXECUTION_ENABLED` does not enable platform writes. The default platform support projection remains `unverified` until purpose-specific evidence is connected.

`OPENAI_MODEL` selects a configurable model. `OPENAI_API_KEY` or `OPENAI_API_KEY_FILE` attaches the OpenAI Responses API provider; the key sources are mutually exclusive and the model is required when a key is present. `A2_MAX_INPUT_TOKENS` and `A2_MAX_OUTPUT_TOKENS` must both be set to compose the strict A2 profile and connect it to D2; with either absent, the provider port may exist but AI invocation is not composed. `AI_TOKEN_POOL` (default `100000`) bounds the tokens reserved by running calls and by calls whose usage is still unknown; it must hold at least one call. Unknown usage is settled at the reserved maximum after 10 minutes, on the next AI call, with an `ai_usage_estimated` incident. No executable platform conversion rules are admitted yet, so W01 remains fail-closed. The provider sends no tools or stored conversation and does not log payloads. Do not configure a live key until provider cost/data policy and model profile limits are approved.

## Local interactive mock

To explore API flows without PostgreSQL, Google, S3, a model provider, or a real platform, run `uv run --no-project python -m devtools.mock_server` from this directory and open `http://127.0.0.1:18001/__dev`. The page signs in a synthetic account; `/docs` provides the API explorer. The fake platform and its supported conversion are explicitly demo-only, all state is in memory, and stopping the process discards it. The F01 demo upload URL accepts the granted image bytes on the same loopback server. This mock does not establish real platform support, production conversion behavior, or external-service integration.
