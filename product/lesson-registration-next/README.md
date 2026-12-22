# Next implementation environment

Preparation only; no product feature, external execution or deployment authorization.
Design authority: [implementation baseline](../../docs/design/api/IMPLEMENTATION-BASELINE.json) at 218650dd6c2242f0d423bac1429d3e5009f2a7ac. Legacy product is optional reference only.
Existing AGENTS, TASK, branch/PR and ENV-01–03 rules remain applicable except obsolete paths, ownership and design references. New environment uses independent dependency environments and read-only CI. R03 owns backend composition and shared dependencies; R05 owns adapters and database; R04 owns frontend and independent verification; R01 owns infrastructure, monitoring, integration and system verification. R02 is not a blocking dependency.

## Environment readiness
Successful environment execution: https://github.com/ik-e/chaja-you/actions/runs/50702438082 (backend bootstrap, static HTML/CSS/JS, offline CDK synthesis, PostgreSQL V12 schema 4 tables / 33 columns, Compose isolation, Prometheus and Grafana readiness).
Dependency locks are not a preparation gate; implementation owners generate and maintain them when dependencies are selected.
Local startup: copy .env.example to .env, set a disposable password, run docker compose up -d --build --wait. Backend 18000, frontend 15173, Prometheus 19090, Grafana 13000, and PostgreSQL 15432; all host ports bind loopback. PostgreSQL is available to host-side adapter tests at 127.0.0.1:15432. Stop with docker compose down; use -v only for disposable reset.
Frontend uses vanilla JavaScript, not React/Vite. Backend and infra use independent Python 3.12 uv environments. AWS CDK synthesis is offline; no deployment.
Product feature tests, detailed dependencies, remote browser process boundary and AWS resources belong to implementation plans. External execution remains disabled.
