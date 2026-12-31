"""R05 database tests: the V12 baseline schema (schema/001-baseline.sql) on a real PostgreSQL server.

Run against any server where you may create databases:

    CHAJA_DB_TEST_DSN="host=localhost port=5432 user=postgres dbname=postgres" \
        python -m unittest discover -s product/lesson-registration-next/database/tests -v

CHAJA_DB_PSQL overrides the psql command, e.g. to use the Compose database (as CI does):

    CHAJA_DB_PSQL="docker compose exec -T database psql" \
    CHAJA_DB_TEST_DSN="user=next_bootstrap dbname=next_bootstrap" python -m unittest ...

SQL is always sent on stdin, so the command may run inside a container.

Each test class creates its own throwaway database and drops it afterwards.
Without CHAJA_DB_TEST_DSN every test is skipped (no server is assumed).
Standard library only, so the shared backend lock (R03) is not touched.
"""
from __future__ import annotations

import os
import shlex
import shutil
import subprocess
import unittest
import uuid
from pathlib import Path

HERE = Path(__file__).resolve().parent
# The same file Compose mounts into docker-entrypoint-initdb.d; CI checks it equals the pinned DDL.
UP = HERE.parent / "schema" / "001-baseline.sql"
PINNED = HERE.parents[3] / "docs" / "design" / "api" / "db-v12-schema-corrected.sql"
SCHEMA = "chajayou"
DSN = os.environ.get("CHAJA_DB_TEST_DSN")
PSQL = shlex.split(os.environ.get("CHAJA_DB_PSQL", "psql"))
TOOLS = bool(PSQL) and shutil.which(PSQL[0]) is not None
if os.environ.get("CHAJA_DB_REQUIRED") == "1" and not (DSN and TOOLS):
    # CI sets this so a missing server or psql fails the job instead of silently skipping every test.
    raise RuntimeError("CHAJA_DB_REQUIRED=1 but CHAJA_DB_TEST_DSN or the psql command is unavailable")


def _conninfo(dbname: str) -> str:
    parts = [p for p in DSN.split() if not p.startswith("dbname=")]
    return " ".join(parts + [f"dbname={dbname}"])


def _psql(conninfo: str, script: str, *flags: str) -> subprocess.CompletedProcess:
    return subprocess.run([*PSQL, "-X", "-q", "-v", "ON_ERROR_STOP=1", *flags, "-d", conninfo],
                          input=script, capture_output=True, text=True, encoding="utf-8")


class PgDatabase:
    """A throwaway database driven through psql (one transaction per call)."""

    def __init__(self) -> None:
        self.name = f"chaja_r05_test_{uuid.uuid4().hex[:12]}"

    def _admin(self, statement: str) -> subprocess.CompletedProcess:
        return _psql(DSN, statement)

    def create(self) -> None:
        done = self._admin(f'CREATE DATABASE "{self.name}"')
        if done.returncode != 0:
            raise AssertionError(f"cannot create test database: {done.stderr}")

    def drop(self) -> None:
        self._admin(f'DROP DATABASE IF EXISTS "{self.name}" WITH (FORCE)')

    def run_file(self, path: Path) -> subprocess.CompletedProcess:
        return _psql(_conninfo(self.name), path.read_text(encoding="utf-8"))

    def sql(self, statements: str) -> subprocess.CompletedProcess:
        script = f"SET search_path = {SCHEMA}, pg_catalog;\n{statements}"
        return _psql(_conninfo(self.name), script, "-tA", "-1")

    def value(self, query: str) -> str:
        done = self.sql(query)
        if done.returncode != 0:
            raise AssertionError(done.stderr)
        return done.stdout.strip().splitlines()[-1] if done.stdout.strip() else ""


@unittest.skipUnless(DSN and TOOLS, "set CHAJA_DB_TEST_DSN and put psql on PATH")
class DbCase(unittest.TestCase):
    """Fresh database with the baseline schema applied; each test runs in its own rolled-back transaction."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.db = PgDatabase()
        cls.db.create()
        applied = cls.db.run_file(UP)
        if applied.returncode != 0:
            cls.db.drop()
            raise AssertionError(f"baseline schema failed: {applied.stderr}")

    @classmethod
    def tearDownClass(cls) -> None:
        cls.db.drop()

    # Every check runs inside BEGIN ... ROLLBACK so tests never see each other's rows.
    def ok(self, statements: str) -> str:
        done = self.db.sql(f"{statements}\nROLLBACK;")
        self.assertEqual(done.returncode, 0, done.stderr)
        return done.stdout

    def rejected(self, setup: str, attempt: str, reason: str) -> None:
        done = self.db.sql(f"{setup}\n{attempt}\nROLLBACK;")
        self.assertNotEqual(done.returncode, 0, f"expected rejection ({reason}) but statement succeeded")
        self.assertIn(reason, done.stderr)


ACCOUNT = "INSERT INTO accounts(version, google_sub) VALUES (1, 'sub-r05-test') RETURNING id \\gset acc_\n"
LESSON_ID = "11111111-1111-4111-8111-111111111111"


# ---------------------------------------------------------------- schema lifecycle
@unittest.skipUnless(DSN and TOOLS, "set CHAJA_DB_TEST_DSN and put psql on PATH")
class MigrationLifecycle(unittest.TestCase):
    def setUp(self) -> None:
        self.db = PgDatabase()
        self.db.create()
        self.addCleanup(self.db.drop)

    def test_schema_is_byte_copy_of_pinned_source(self) -> None:
        self.assertEqual(UP.read_bytes(), PINNED.read_bytes())

    def test_up_creates_expected_objects(self) -> None:
        self.assertEqual(self.db.run_file(UP).returncode, 0)
        self.assertEqual(self.db.value(
            f"SELECT string_agg(table_name, ',' ORDER BY table_name) FROM information_schema.tables WHERE table_schema='{SCHEMA}'"),
            "accounts,lessons,operations,platforms")
        self.assertEqual(self.db.value(
            f"SELECT count(*) FROM information_schema.columns WHERE table_schema='{SCHEMA}'"), "33")
        self.assertEqual(self.db.value(
            "SELECT count(*) FROM pg_trigger t JOIN pg_class c ON c.oid=t.tgrelid JOIN pg_namespace n ON n.oid=c.relnamespace "
            f"WHERE n.nspname='{SCHEMA}' AND NOT t.tgisinternal"), "6")
        self.assertEqual(self.db.value(
            f"SELECT count(*) FROM pg_proc p JOIN pg_namespace n ON n.oid=p.pronamespace WHERE n.nspname='{SCHEMA}'"), "11")
        self.assertEqual(self.db.value(
            f"SELECT count(*) FROM pg_indexes WHERE schemaname='{SCHEMA}' AND indexname NOT LIKE '%pkey' AND indexname NOT LIKE '%_key'"), "7")

    def test_drop_schema_then_apply_again(self) -> None:
        self.assertEqual(self.db.run_file(UP).returncode, 0)
        self.assertEqual(self.db.sql(f"DROP SCHEMA {SCHEMA} CASCADE;").returncode, 0)
        self.assertEqual(self.db.value(f"SELECT count(*) FROM pg_namespace WHERE nspname='{SCHEMA}'"), "0")
        self.assertEqual(self.db.run_file(UP).returncode, 0)

    def test_second_up_fails_instead_of_silently_passing(self) -> None:
        self.assertEqual(self.db.run_file(UP).returncode, 0)
        again = self.db.run_file(UP)
        self.assertNotEqual(again.returncode, 0)
        self.assertIn("already exists", again.stderr)


# ---------------------------------------------------------------- accounts
class Accounts(DbCase):
    def test_valid_account_gets_default_settings(self) -> None:
        out = self.ok(ACCOUNT + "SELECT settings FROM accounts WHERE id = :acc_id;")
        self.assertIn('"background_access": false', out)

    def test_settings_with_unknown_key_rejected(self) -> None:
        self.rejected("", "INSERT INTO accounts(version, google_sub, settings) VALUES (1, 's', '{\"background_access\":false,\"x\":1}');",
                      "accounts_settings_check")

    def test_google_sub_must_be_visible_ascii_and_unique(self) -> None:
        self.rejected("", "INSERT INTO accounts(version, google_sub) VALUES (1, 'has space');", "accounts_google_sub_check")
        self.rejected(ACCOUNT, "INSERT INTO accounts(version, google_sub) VALUES (1, 'sub-r05-test');", "accounts_google_sub_key")

    def test_identity_is_immutable_but_version_can_change(self) -> None:
        self.ok(ACCOUNT + "UPDATE accounts SET version = 2, updated_at = clock_timestamp() WHERE id = :acc_id;")
        self.rejected(ACCOUNT, "UPDATE accounts SET google_sub = 'other' WHERE id = :acc_id;", "immutable account identity")


# ---------------------------------------------------------------- lessons
APPLIED = '[{"platform_id":1,"url":"https://example.com/p/1","record_id":7,"content":{"lesson":{"title":"t"}}}]'


class Lessons(DbCase):
    def lesson(self, columns: str, values: str) -> str:
        return f"INSERT INTO lessons(id, version, account_id, {columns}) VALUES ('{LESSON_ID}', 1, :acc_id, {values});"

    def test_valid_draft_lesson(self) -> None:
        self.ok(ACCOUNT + self.lesson("draft", "'{\"lesson\":{\"title\":\"보컬 레슨\"}}'"))

    def test_live_lesson_needs_some_content(self) -> None:
        self.rejected(ACCOUNT, f"INSERT INTO lessons(id, version, account_id) VALUES ('{LESSON_ID}', 1, :acc_id);", "lessons_check1")

    def test_applied_platform_records(self) -> None:
        self.ok(ACCOUNT + self.lesson("applied", f"'{APPLIED}'"))
        dup = APPLIED[:-1] + ',' + APPLIED[1:]
        self.rejected(ACCOUNT, self.lesson("applied", f"'{dup}'"), "lessons_applied_check")
        bad_url = APPLIED.replace("https://example.com/p/1", "ftp://example.com/p/1")
        self.rejected(ACCOUNT, self.lesson("applied", f"'{bad_url}'"), "lessons_applied_check")

    def test_material_targets_must_point_to_existing_objects(self) -> None:
        good = '[{"url":"https://cdn.example.com/a.png","targets":["/draft/lesson"]}]'
        self.ok(ACCOUNT + self.lesson("draft, materials", f"'{{\"lesson\":{{}}}}', '{good}'"))
        missing = '[{"url":"https://cdn.example.com/a.png","targets":["/latest/lesson"]}]'
        self.rejected(ACCOUNT, self.lesson("draft, materials", f"'{{\"lesson\":{{}}}}', '{missing}'"), "lessons_check2")

    def test_owner_cannot_change_and_owner_cannot_be_deleted(self) -> None:
        setup = ACCOUNT + self.lesson("draft", "'{}'") + "\nINSERT INTO accounts(version, google_sub) VALUES (1, 'sub-2') RETURNING id \\gset b_\n"
        self.rejected(setup, f"UPDATE lessons SET account_id = :b_id WHERE id = '{LESSON_ID}';", "immutable lesson identity/owner")
        self.rejected(ACCOUNT + self.lesson("draft", "'{}'"), "DELETE FROM accounts WHERE id = :acc_id;", "lessons_account_id_fkey")


# ---------------------------------------------------------------- platforms
REFERENCE = '{"version":1,"pages":[{"page_url":"https://kmong.com/my-gigs/new","items":[]}]}'
PLATFORM = f"INSERT INTO platforms(version, name, homepage_url, reference) VALUES (1, '크몽', 'https://kmong.com', '{REFERENCE}') RETURNING id \\gset pl_\n"


class Platforms(DbCase):
    def test_valid_platform_reference(self) -> None:
        self.ok(PLATFORM)

    def test_same_homepage_and_reference_version_is_unique(self) -> None:
        self.rejected(PLATFORM, PLATFORM.split(" RETURNING")[0] + ";", "platforms_reference_generation_unique")

    def test_published_reference_is_immutable_and_kept(self) -> None:
        changed = REFERENCE.replace('"items":[]', '"items":[1]')
        self.rejected(PLATFORM, f"UPDATE platforms SET reference = '{changed}' WHERE id = :pl_id;", "immutable reference generation")
        self.rejected(PLATFORM, "DELETE FROM platforms WHERE id = :pl_id;", "preserve reference generation")

    def test_session_policy_permission_values(self) -> None:
        policy = ('{"idle_timeout_seconds":600,"absolute_timeout_seconds":null,"maintenance_interval_seconds":null,'
                  '"maintenance_action":null,"auth_check":null,"evidence":[],"automation_permission":"%s"}')
        ref = REFERENCE[:-1] + ',"session_policy":' + policy + '}'
        self.ok(f"INSERT INTO platforms(version, name, homepage_url, reference) VALUES (1, 'x', 'https://a.example', '{ref % 'unknown'}');")
        self.rejected("", f"INSERT INTO platforms(version, name, homepage_url, reference) VALUES (1, 'x', 'https://a.example', '{ref % 'maybe'}');",
                      "platforms_reference_check")


# ---------------------------------------------------------------- operations (event log)
REQUEST = ACCOUNT + "INSERT INTO operations(account_id, version, type, action) VALUES (:acc_id, 1, 'REQUEST', 'REGISTER_LESSON') RETURNING id \\gset req_\n"


def claim(goal: int, scope: str = "scope-a") -> str:
    data = f'{{"execution_claim":true,"goal_index":{goal},"scope_key":"{scope}","platforms_version":1}}'
    return f"INSERT INTO operations(account_id, version, type, action, record_refs, data) VALUES (:acc_id, 1, 'TASK', 'CREATE_EXTERNAL', ARRAY[:req_id]::bigint[], '{data}')"


class Operations(DbCase):
    def test_request_response_pair_once(self) -> None:
        response = "INSERT INTO operations(account_id, version, type, record_refs) VALUES (:acc_id, 1, 'RESPONSE', ARRAY[:req_id]::bigint[]);"
        self.ok(REQUEST + response)
        self.rejected(REQUEST + response, response, "uq_operations_response_request")

    def test_external_claim_is_unique_per_request_and_goal(self) -> None:
        # DB-level guard against registering the same goal twice for one approved request.
        self.ok(REQUEST + claim(0) + ";\n" + claim(1) + ";")
        self.rejected(REQUEST + claim(0) + ";", claim(0, "scope-b") + ";", "uq_external_claim_goal")

    def test_claim_needs_goal_scope_and_platform_version(self) -> None:
        bad = claim(0).replace(',"scope_key":"scope-a"', '')
        self.rejected(REQUEST, bad + ";", "operations_check4")

    def test_claim_must_point_to_a_request(self) -> None:
        task = "INSERT INTO operations(account_id, version, type, action) VALUES (:acc_id, 1, 'TASK', 'PREPARE') RETURNING id \\gset t_\n"
        bad = claim(0).replace("ARRAY[:req_id]", "ARRAY[:t_id]")
        self.rejected(REQUEST + task, bad + ";", "invalid claim request")

    def test_end_closes_a_task_with_outcome(self) -> None:
        setup = REQUEST + claim(0) + " RETURNING id \\gset c_\n"
        end = "INSERT INTO operations(account_id, version, type, record_refs, data) VALUES (:acc_id, 1, 'END', ARRAY[:c_id]::bigint[], '%s');"
        self.ok(setup + end % '{"outcome":"UNKNOWN","errors":["readback pending"]}')
        self.rejected(setup, end % '{"outcome":"FAILED"}', "operations_check2")
        self.rejected(setup + end % '{"outcome":"SUCCESS"}', end % '{"outcome":"SUCCESS"}', "uq_operations_end_task")

    def test_missing_reference_rejected(self) -> None:
        self.rejected(ACCOUNT, "INSERT INTO operations(account_id, version, type, record_refs) VALUES (:acc_id, 1, 'RESPONSE', ARRAY[999999]::bigint[]);",
                      "missing or self reference")

    def test_event_rows_are_immutable(self) -> None:
        self.rejected(REQUEST, "UPDATE operations SET data = '{\"x\":1}' WHERE id = :req_id;", "immutable operation record")
        self.rejected(REQUEST, "DELETE FROM operations WHERE id = :req_id;", "immutable operation record")


if __name__ == "__main__":
    unittest.main()


class RetryClaims(DbCase):
    def basis(self, *, outcome="FAILED", effect="not_reached", dispatches=0, changed=False):
        data='{"execution_claim":true,"goal_index":0,"scope_key":"scope-a","platforms_version":1,"lesson_version":1}'
        observations = "b"*64 if changed else "a"*64
        return REQUEST + f"""
INSERT INTO operations(account_id,version,type,action,record_refs,data) VALUES
 (:acc_id,1,'TASK','EXTERNAL_GOAL',ARRAY[:req_id]::bigint[],'{{}}') RETURNING id \\gset goal_
INSERT INTO operations(account_id,version,type,action,data) VALUES
 (:acc_id,1,'REQUEST','W01','{{}}') RETURNING id \\gset prep_
INSERT INTO operations(account_id,version,type,action,record_refs,data) VALUES
 (:acc_id,1,'TASK','CREATE_EXTERNAL',ARRAY[:req_id,:goal_id,:prep_id]::bigint[],'{data}') RETURNING id \\gset first_
INSERT INTO operations(account_id,version,type,record_refs,data) VALUES
 (:acc_id,1,'END',ARRAY[:first_id]::bigint[],jsonb_build_object('outcome','{outcome}', 'errors','[{{"code":"X"}}]'::jsonb,
 'result',jsonb_build_object('external_effect','{effect}','no_effect_proof',jsonb_build_object(
 'claim_record_id',:first_id,'command_digest','{'c'*64}','before_digest','{'a'*64}','after_digest','{observations}',
 'scope_complete',true,'effect_gate_never_opened',true,'effect_dispatches',{dispatches})))) RETURNING id \\gset end_
"""

    def second(self, attempt=2, scope="scope-a"):
        data=f'{{"execution_claim":true,"goal_index":0,"scope_key":"{scope}","platforms_version":1,"lesson_version":1,"attempt_no":{attempt}}}'
        return f"INSERT INTO operations(account_id,version,type,action,record_refs,data) VALUES (:acc_id,1,'TASK','CREATE_EXTERNAL',ARRAY[:req_id,:goal_id,:prep_id,:first_id,:end_id]::bigint[],'{data}');"

    def test_second_claim_with_complete_prior_proof(self):
        self.ok(self.basis()+self.second())

    def test_unknown_and_changed_effect_cannot_retry(self):
        for kwargs in ({"outcome":"UNKNOWN","effect":"unknown"},{"dispatches":1},{"changed":True}):
            with self.subTest(kwargs=kwargs):
                self.rejected(self.basis(**kwargs),self.second(),"second attempt lacks verified")

    def test_scope_change_third_and_duplicate_are_blocked(self):
        self.rejected(self.basis(),self.second(scope="scope-b"),"second attempt lacks verified")
        self.rejected(self.basis(),self.second(attempt=3),"operations_attempt_no_check")
        self.rejected(self.basis()+self.second(),self.second(),"uq_external_claim_goal")


class AITransferConsent(DbCase):
    def test_separate_consent_is_optional_versioned_and_strict(self):
        prefix=ACCOUNT
        def update(settings):
            return "UPDATE accounts SET settings='"+settings+"'::jsonb WHERE id=:acc_id;"
        valid='{"background_access":false,"ai_data_transfer":{"allowed":true,"policy_version":"notice-1"}}'
        self.ok(prefix+update(valid))
        for invalid in (
            '{"background_access":false,"ai_data_transfer":true}',
            '{"background_access":false,"ai_data_transfer":{"allowed":true}}',
            '{"background_access":false,"ai_data_transfer":{"allowed":"true","policy_version":"notice-1"}}',
            '{"background_access":false,"ai_data_transfer":{"allowed":true,"policy_version":"bad version"}}',
            '{"background_access":false,"ai_data_transfer":{"allowed":true,"policy_version":"notice-1","extra":true}}',
        ):
            with self.subTest(invalid=invalid): self.rejected(prefix,update(invalid),"accounts_settings_check")
