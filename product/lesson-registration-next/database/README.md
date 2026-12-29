# Database
R05 owns PostgreSQL schema, migrations and tests. Use corrected V12 DDL pinned in implementation baseline.

## Layout
- `schema/001-baseline.sql` — byte-for-byte copy of `docs/design/api/db-v12-schema-corrected.sql`. Compose runs it on first database start, and CI checks it equals that file. Edit the canonical DDL and copy it here; never diverge. Every `.sql` in this folder runs at init, so keep rollback or test SQL out of it.
- `tests/test_v12_migration.py` — R05 constraint tests, standard library only, driven through `psql`. Each class uses its own throwaway database.

Schema name is `chajayou` (R01 approval 2026-12-21; renamed in place from the review name `chaja_db_review_v12`, design content unchanged). The backend receives it through its `DB_SCHEMA` setting.

## Run the tests
Any PostgreSQL server where you may create databases:

```bash
CHAJA_DB_TEST_DSN="host=localhost port=5432 user=postgres dbname=postgres" \
  python -m unittest discover -s product/lesson-registration-next/database/tests -v
```

Against the Compose database, as CI does (run inside `product/lesson-registration-next` after `docker compose up -d --wait`):

```bash
CHAJA_DB_PSQL="docker compose exec -T database psql" \
CHAJA_DB_TEST_DSN="user=next_bootstrap dbname=next_bootstrap" \
CHAJA_DB_REQUIRED=1 python3 -m unittest discover -s database/tests -v
```

Without `CHAJA_DB_TEST_DSN` every test is skipped, unless `CHAJA_DB_REQUIRED=1`, which makes the run fail instead.

## Coverage
- Schema lifecycle: byte copy of the canonical DDL; 4 tables, 33 columns, 11 functions, 6 triggers, 7 extra indexes; drop and apply again; second apply on top stops with "already exists".
- Accounts: default settings, unknown settings key, google_sub format and uniqueness, immutable identity.
- Lessons: content required, applied entries (duplicate, URL format), material targets, immutable owner, owner cannot be deleted.
- Platforms: reference generation uniqueness, published reference immutable and kept, session policy permission values.
- Operations: one response per request, one external claim per request and goal, claim fields and request reference, END outcome and once per task, missing reference, append-only rows.

## Status (2026-12-21, R05)
| Check | Result |
|---|---|
| 24 tests on PostgreSQL 17.12, direct connection and `CHAJA_DB_PSQL` command style | PASS |
| Negative control: copy without `uq_external_claim_goal` and `immutable_operations` | 4 matching tests fail, exit code 1 |
| `CHAJA_DB_REQUIRED=1` without a server | fails, exit code 1 |
| CI step `R05 database constraint tests` (PostgreSQL 17 Compose service) | pending first CI run on this PR |

Not a production migration or performance check.

## Open
- Migration runner: plain SQL files for now; a tool such as Alembic would be a shared backend dependency (R03).
- `operations` is marked provisional pending API in the DDL header; changes follow R03's API/Operations contract.
