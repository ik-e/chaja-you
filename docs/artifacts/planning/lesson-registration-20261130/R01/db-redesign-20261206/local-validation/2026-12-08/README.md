# Local validation run — 2026-12-08

Status: completed local run with a requirement counterexample in the later B2 candidate. This is validation evidence for the independent R01 candidate, not team adoption or product readiness.

## Baseline and scope

- Repository: `https://github.com/ik-e/chaja-you`
- Target branch: `r01/db-redesign-20261206`
- Baseline commit: `7e7a57a3066c9ed149c8db5ee79a21172eb4ae68`
- Remote branch was fetched immediately before publication; its HEAD was exactly the baseline commit above (no divergence).
- Handoff ZIP SHA-256: `93e7764723014f1e8425dab44201bf371bcd5e0dc0774e4aebf7f524b1ca9d20`. All 30 entries in its manifest match the copied handoff sources in `reference/`.
- No credentials, real cookies, personal identifiers, external account access, external platform changes, cloud resources, or product DB were used. Fixtures contain synthetic markers only.
- The handoff DB29 v07/v04 contract and the later P03 B2 candidate are reported separately. The handoff contract is 4 tables/29 columns. The B2 candidate DDL adds `commands` and `works` and is a separate 6-table candidate.

## Actual environment

- Windows 11 `10.0.26300`; Python `3.12.10`; SQLite `3.49.1`.
- PostgreSQL EDB Windows x64 `14.25`, `server_version_num=140025`, bound to `127.0.0.1:55432`; disposable databases only. Server stopped after the run.
- psycopg `3.2.10`; Playwright `1.57.0`; Chrome `158.0.8127.108`; cryptography `46.0.4`; pywin32 `312`; psutil `7.2.2`; jsonschema `4.26.0`; boto3/botocore `1.43.18`.
- Requirements are listed in [requirements-windows.txt](requirements-windows.txt). PostgreSQL binaries were downloaded for the isolated run and are not committed. SHA-256: `1b27dfd62a1e1d5824d7ca64544a5c1ef668785e01e83a37020f928c16e55c47`.
- Validation worktree and Python environment were separate from product and main. PostgreSQL listened only on loopback. Browser tests used a synthetic local site and isolated profiles.

## Reproduction commands

Run in Windows PowerShell from the repository root. Install the pinned packages into a private Python 3.12 environment first; install or point to Chrome separately. Do not use live credentials. The PostgreSQL DSN must address a disposable local test database and must not be written to logs.

```powershell
$repo = (git rev-parse --show-toplevel).Trim()
$lv = Join-Path $repo 'docs/artifacts/planning/lesson-registration-20261130/R01/db-redesign-20261206/local-validation/2026-12-08'
$auth = Join-Path $lv 'reference/auth_browser_review'
$env:PYTHONPATH = $auth
$env:CHROMIUM_PATH = 'C:\Program Files\Google\Chrome\Application\chrome.exe'
Push-Location $auth
python -m unittest -v test_runtime
python -m unittest -v test_auth_store test_db_binding
python db29_reference/final_probe.py 1
Pop-Location
```

The first two commands replay the included handoff tests (46 and 50 tests). The third command runs the included v07 SQLite reference probe (39 checks). The test package is preserved byte-for-byte against its handoff manifest. Its AES fixture tests are synthetic tests and are not evidence of Windows DPAPI.

For PostgreSQL, initialize a fresh local PostgreSQL 14 cluster and create disposable databases named `db29_test_repro` and `four_core_test_20261208`. Set a local DSN in the process environment; do not commit it. The legacy handoff probe is explicitly v04-era:

```powershell
$env:DB29_TEST_DSN = 'host=127.0.0.1 port=55432 dbname=db29_test_repro user=postgres'
Push-Location (Join-Path $lv 'reference/pg_reference')
python pg_transaction_probe.py
Pop-Location
```

The v07 integration probe takes the DSN and exact branch DDL/schema paths as arguments. It requires a disposable database whose name starts with `db29_test`:

```powershell
$dsn = $env:DB29_TEST_DSN
$design = Join-Path $repo 'docs/artifacts/planning/lesson-registration-20261130/R01/db-redesign-20261206'
python (Join-Path $lv 'probes/pg_v07_probe.py') $dsn `
  (Join-Path $design 'db29-integrated-schema-v04.sql') `
  (Join-Path $design 'db29-review-schema-v07.json') `
  (Join-Path $lv 'evidence/pg-v07-probe-final.json')
```

For the later B2 counterexample, create a fresh database with that exact name, apply the unmodified candidate DDL, then run the included probe. It deliberately adds the suggested CHECK only inside that disposable database to demonstrate the narrow repair; the branch DDL remains unchanged.

```powershell
$pgbin = 'C:\path\to\postgresql-14.25\pgsql\bin'
& (Join-Path $pgbin 'psql.exe') -h 127.0.0.1 -p 55432 -U postgres -d four_core_test_20261208 -v ON_ERROR_STOP=1 -f (Join-Path $design 'db-four-core-schema-v01.sql')
python (Join-Path $lv 'probes/pg_four_core_probe.py') 'host=127.0.0.1 port=55432 dbname=four_core_test_20261208 user=postgres'
```

Windows DPAPI and runtime probes require the same Windows user that owns the synthetic DPAPI fixture, and an installed Chrome executable at the configured path:

```powershell
python (Join-Path $lv 'probes/dpapi_probe.py')
python (Join-Path $lv 'probes/dpapi_db_binding_tests.py')
python (Join-Path $lv 'probes/executor_crash_probe.py')
python -m unittest -v (Join-Path $lv 'probes/dpapi_runtime_integration.py')
```

The process-kill probe terminates only its own dedicated test worker and its captured Chromium children. It creates and removes a temporary synthetic profile. Do not run it against an interactive browser profile.

## Results and evidence

See [run-record.json](run-record.json) for machine-readable test status, command summaries, findings, untested scope, proposed action, and evidence SHA-256 values. Raw stdout/stderr and result JSON are in [evidence/](evidence/); custom probe source is in [probes/](probes/); the handoff's original test/reference source is in [reference/](reference/).

Actual engine/OS verification: PostgreSQL 14.25; DPAPI CurrentUser; Chrome process creation and force termination; filesystem ACL/tamper/reopen/delete; transaction and role behavior on disposable PostgreSQL. Synthetic-only: cookie values, signed-in identity marker, local test site, external effect driver, approvals and lesson contents. No live platform login/effect or AWS.

## Findings, failures, and limits

1. The handoff v07/v04 PostgreSQL probe passed 22/22 in its declared scope. The legacy v04 PostgreSQL probe passed 15/15 but is not a v07 integration result. The v07 SQLite reference passed 39/39.
2. The later P03 B2 DDL applies on PostgreSQL 14.25, but allows a lesson with `draft_content IS NULL`, `latest_content IS NULL`, and `applied IS NULL`. This violates the minimum-one-copy requirement. A test-only CHECK with `draft_content IS NOT NULL OR latest_content IS NOT NULL OR applied IS NOT NULL` rejected that row and accepted a synthetic one-copy row. No table or column is needed for this counterexample. The proposed constraint is separate from the unchanged candidate DDL and awaits R01 decision.
3. Raw SQL can bypass semantic owner/cause checks for `record_refs`; the service guard in the probe rejects dangling and foreign references. Runtime append-only enforcement passed only after creating a restricted role; the candidate DDL does not provision it.
4. Actual Windows DPAPI direct checks passed 9/9 and DB lifecycle checks 11/11. The DPAPI/browser/local-site/mock-effect integration passed 2/2. The handoff browser/DB and auth/DB suites passed 46/46 and 50/50. AES-only fixtures are not counted as DPAPI tests.
5. Force-killing the dedicated executor left no Chrome descendants. Its profile directory remained after termination and was explicitly removed. This does not prove remote/container process isolation or production supervision.
6. Other Windows user denial was NOT_RUN. Secure erase against forensic recovery was NOT_RUN; tested file deletion confirms only path removal. Actual external platform authentication and mutations, AWS resources, remote execution, real identity proof, and full production entry fencing were NOT_RUN.
7. The first broad `unittest` selection of the custom integration subclass inherited unrelated tests and produced expected verifier-semantics failures; the loader was narrowed to the two intended integration scenarios, which passed 2/2. Harness iterations also corrected a missing fixture `lesson_id`, a wrong replay-row selection, role teardown order, and a Windows `CREATOR OWNER RIGHTS` ACE assumption. Final intended probes passed. These were harness issues, not design-pass evidence.
8. The minimum-copy CHECK trial first hit the already inserted counterexample while installing the CHECK; a second attempt used an incomplete PostgreSQL composite constructor. After cleaning the isolated fixture and testing the invariant using a synthetic APPLIED value, the final probe passed. The discarded harness attempts do not change the reproduced B2 counterexample.
9. `tools/project_docs.py` and `tools/project_docs.py --check` are BLOCKED by the pre-existing `a6-bounded-counterexample-review-v01.json` missing required `schema_version` in the baseline. That file was not edited; the blocker output is preserved in `evidence/project-docs-blocker.txt`.
10. The run does not prove the overall design is complete or that the 4/29 candidate is sufficient across every service path. Candidate comparison/minimality and the R01 choice between physical and service-level minimum-copy enforcement remain open.

No original design DDL/schema, team contract, main branch, product implementation, or external account was changed. No credentials or sensitive data were committed.