# Next implementation environment

Preparation only; no product feature, external execution or deployment authorization.
Design authority: [implementation baseline](../../docs/design/api/IMPLEMENTATION-BASELINE.json) at 218650dd6c2242f0d423bac1429d3e5009f2a7ac. Legacy product is optional reference only.
Existing AGENTS, TASK, branch/PR and ENV-01–03 rules remain applicable except obsolete paths, ownership and design references. New environment uses independent dependency environments and read-only CI. R03 owns backend composition and shared dependencies; R05 owns adapters and database; R04 owns frontend and independent verification; R01 owns infrastructure, monitoring, integration and system verification. R02 is not a blocking dependency.

## Environment readiness
Successful environment execution: https://github.com/ik-e/chaja-you/actions/runs/50702438082 (backend bootstrap, static HTML/CSS/JS, offline CDK synthesis, PostgreSQL V12 schema 4 tables / 33 columns, Compose isolation, Prometheus and Grafana readiness).
Dependency locks are not a preparation gate; implementation owners generate and maintain them when dependencies are selected.
Local startup: copy .env.example to .env, set a disposable password, run docker compose up -d --build --wait. Backend 18000, frontend 15173, Prometheus 19090, Grafana 13000; all host ports bind loopback. Stop with docker compose down; use -v only for disposable reset.
Frontend uses vanilla JavaScript, not React/Vite. Backend and infra use independent Python 3.12 uv environments. AWS CDK synthesis is offline; no deployment.
Product feature tests, detailed dependencies, remote browser process boundary and AWS resources belong to implementation plans. External execution remains disabled.

## Quality checks

Ruff rules and format options are defined in `ruff.toml`; its version is pinned in `quality/pyproject.toml` and `quality/uv.lock`. ESLint and Prettier are development-only frontend tools, configured by `frontend/eslint.config.js` and `.prettierrc.json`. SQLFluff is pinned in the same isolated quality-tool environment and uses the selected PostgreSQL rules in `quality/.sqlfluff`. The CI commands and pinned actionlint/Hadolint images are defined in [lesson-product-next-quality.yml](../../.github/workflows/lesson-product-next-quality.yml).

Frontend source and tooling files are excluded from mandatory formatting and lint checks. Prettier checks shared infrastructure/workflow configuration only. Static frontend syntax and runtime dependency checks remain required; development-only package.json dependencies are allowed.

Run the local checks from the repository root:

```powershell
uv sync --project product/lesson-registration-next/quality --locked --group dev
uv run --project product/lesson-registration-next/quality ruff check product/lesson-registration-next --statistics
uv run --project product/lesson-registration-next/quality ruff format product/lesson-registration-next --check
uv run --project product/lesson-registration-next/quality sqlfluff lint --config product/lesson-registration-next/quality/.sqlfluff docs/design/api/db-v12-schema-corrected.sql product/lesson-registration-next/database/schema/001-baseline.sql product/lesson-registration-next/backend/tests/r03/work_contract_v12.sql product/lesson-registration-next/backend/tests/r03/select_v12_schema.sql
npm ci --prefix product/lesson-registration-next/frontend
npm exec --prefix product/lesson-registration-next/frontend -- prettier --config product/lesson-registration-next/.prettierrc.json --check product/lesson-registration-next/.prettierrc.json product/lesson-registration-next/compose.yaml product/lesson-registration-next/monitoring/prometheus/prometheus.yml product/lesson-registration-next/infra/cdk.json .github/workflows/lesson-product-next-check.yml .github/workflows/prototype-baseline-check.yml .github/workflows/lesson-product-next-quality.yml
```

Apply SQL formatting only to the design DDL source, using the configured selected rules, then copy it to `database/schema/001-baseline.sql`. Do not run the general `sqlfluff format` command: it applies its own stable formatter rule set rather than only the enabled lint rules. The quality workflow runs the selected SQLFluff lint rules and checks the canonical file against the product copy byte for byte. PostgreSQL 17 DDL and adapter tests remain required.

To format and synchronize the canonical DDL from the repository root:

```powershell
uv run --project product/lesson-registration-next/quality sqlfluff fix --config product/lesson-registration-next/quality/.sqlfluff --rules LT01,LT02,LT04,LT12,CP01 docs/design/api/db-v12-schema-corrected.sql
Copy-Item docs/design/api/db-v12-schema-corrected.sql product/lesson-registration-next/database/schema/001-baseline.sql
if ((Get-FileHash docs/design/api/db-v12-schema-corrected.sql).Hash -ne (Get-FileHash product/lesson-registration-next/database/schema/001-baseline.sql).Hash) { throw 'Canonical DDL mismatch' }
```
