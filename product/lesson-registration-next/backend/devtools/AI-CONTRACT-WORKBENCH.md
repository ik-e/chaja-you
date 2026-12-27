# Local AI contract workbench (development only)

Run from backend: `.venv\Scripts\python.exe -m devtools.ai_contract_workbench`
Open http://127.0.0.1:15174/ (same Windows machine).

## Provider configuration

Set only one of OPENAI_API_KEY or OPENAI_API_KEY_FILE, and OPENAI_MODEL.
The process reads these from product/lesson-registration-next/.env (git-ignored)
on each live test, with process environment taking precedence. Prefer a local
secret file outside the Git worktree; do not paste a key into the test UI,
chat, logs, or committed files. Example placeholders:

    OPENAI_API_KEY_FILE=C:/path/to/local/private/key.txt
    OPENAI_MODEL=<model available to the API project and supporting structured outputs>

Use the provider configuration status refresh in the UI. Model selection is not
inferred. The fixed test-only input bound is 12,000 UTF-8 bytes as conservatively
estimated by the runtime, output cap is 1,500 tokens per call; W03 max 3 turns.
The test does not change production account consent or production token limits.
The live button requires explicit confirmation for each run. No API call on
startup, status refresh, mock, denied, invalid-output, or provider-failure tests.

## Scenarios and acceptance

| Case | Input | Positive result |
|---|---|---|
| W03 | Synthetic pre-effect structural change, observed title element | independently admitted binding and candidate_complete |
| MA | Synthetic old and observed title mapping | verified_candidate, never persisted |

For each scenario the same production composition and adapter are used. The
mock modes exercise fake HTTP response bodies, real schema/runtime checks,
domain verification and consent denial before transport. Each run displays
HTTP status, synthetic input, runtime result, validated candidate, and usage.
A2 model invocation was retired by R01; all lesson conversion is code/user input.
The test deliberately imports local regression fixtures; do not include in
a production server or deployment. No real account, platform browser, database,
or external write is available. Live OpenAI success is necessary but not
sufficient to establish production service E2E, actual browser recovery,
reference publication, or production D08 consent behavior.


## 2026-12-27 actual synthetic campaign

Only W03 and MA are eligible. Cases have six clear semantics, three
uncertain, and three blocked scenarios. The test-only durable SQLite ledger
reserves cost before token counting and generation, counts both conservatively,
retains unknown reservations across restart, limits the first campaign stage
to USD 6 (local hard cap USD 18, total requested budget USD 20), and allows only
gpt-6-luna / gpt-6.1-terra. Provider-side billing limits and production
budget controls remain separate. No actual platform writes.

Actual Luna: 72/72 final synthetic cases, four real-model service fixtures
passed after repair. Details in docs/artifacts/planning/AI-LIVE-TEST-RESULT-20261227.json.
W03's provider output is a nested exclusive tool_call / final_disposition;
it receives the worker-confirmed current_page_ref and paired prior_tool_calls
/ tool_results, not raw selectors or credentials. The browser worker remains
the owner of execution permission and independent effect verification.
