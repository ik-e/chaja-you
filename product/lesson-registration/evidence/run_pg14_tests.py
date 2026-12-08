"""Run the existing PostgreSQL tests against a loopback-only disposable PG14 DB.

LR_PG14_TEST_DSN must point to a database whose name starts with ``lr_test_``.
Before each existing module, this runner resets that database's public schema and
loads the same pinned DDL used by the owner test harness. The legacy deployment
module expects its base database to be literally named ``postgres``; that module
also requires the explicit ``--allow-postgres-db`` flag, which must only be used
for a disposable server instance. No DSN or credential is written to output.
This is supporting implementation evidence, not product gate acceptance.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import time
import unittest

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parents[1]
TESTS = ROOT / "tests/modules/app/postgres"
H1_MIGRATION = ROOT / "migrations/001_lesson_copies_nonempty.sql"


def require_disposable_dsn():
    dsn = os.environ.get("LR_PG14_TEST_DSN", "")
    if not dsn or not re.search(r"(?:host=127\.0\.0\.1|host=localhost|@127\.0\.0\.1(?::|/)|@localhost(?::|/))", dsn):
        raise SystemExit("LR_PG14_TEST_DSN must be loopback-only")
    database = re.search(r"(?:dbname=|/)(lr_test_[A-Za-z0-9_-]+)(?:\s|\?|$)", dsn)
    if database is None:
        raise SystemExit("test database name must start with lr_test_")
    return dsn


def module_names():
    source = (TESTS / "run_all.py").read_text(encoding="utf-8")
    import ast
    tree = ast.parse(source)
    assignment = next(n for n in tree.body if isinstance(n, ast.Assign)
                      and any(isinstance(t, ast.Name) and t.id == "MODULES" for t in n.targets))
    return ast.literal_eval(assignment.value)


def prepare_test_module(dsn, module_name, allow_postgres_db, apply_h1_migration=False):
    sys.path.insert(0, str(ROOT / "src"))
    sys.path.insert(0, str(TESTS))
    import psycopg
    from lesson_registration.app.store.postgres import PostgresStore
    import test_foundation

    if module_name == "test_deploy" and not allow_postgres_db:
        raise SystemExit("test_deploy requires --allow-postgres-db on a disposable server instance")

    def set_up_class(cls):
        cls.tmp = tempfile.TemporaryDirectory(prefix="r01-pg14-support-")
        # The legacy deployment test creates databases by replacing the literal
        # dbname=postgres in its base DSN. Keep that assumption inside this
        # disposable container, while the supplied safety target remains lr_test_*.
        cls.dsn = (re.sub(r"dbname=lr_test_[A-Za-z0-9_-]+", "dbname=postgres", dsn)
                   if module_name == "test_deploy" else dsn)
        cls.dsn += " password=synthetic-trust-auth"
        cls.password = "synthetic-trust-auth"
        with psycopg.connect(cls.dsn, autocommit=True) as conn:
            version = int(conn.execute("SHOW server_version_num").fetchone()[0])
            if not 140000 <= version < 150000:
                raise RuntimeError("PostgreSQL 14 is required")
            conn.execute("DROP SCHEMA IF EXISTS public CASCADE")
            conn.execute("CREATE SCHEMA public")
            conn.execute("GRANT ALL ON SCHEMA public TO CURRENT_USER")
            ddl = subprocess.check_output(
                ["git", "show", f"{test_foundation.DESIGN}:{test_foundation.DDL}"],
                cwd=REPO,
            ).decode("utf-8")
            conn.execute(ddl)
            if apply_h1_migration:
                conn.execute(H1_MIGRATION.read_text(encoding="utf-8"))
        cls.store = PostgresStore(cls.dsn)

    test_foundation.FoundationTests.setUpClass = classmethod(set_up_class)
    return test_foundation


def run_module(name, dsn, allow_postgres_db, apply_h1_migration=False):
    start = time.monotonic()
    test_foundation = prepare_test_module(dsn, name, allow_postgres_db, apply_h1_migration)
    module = __import__(name)
    loader = unittest.defaultTestLoader
    if apply_h1_migration:
        target_class = {"test_lessons": "LessonTests", "test_retire": "RetireTests",
                        "test_http": "HttpTests"}[name]
        suite = loader.loadTestsFromTestCase(getattr(module, target_class))
    else:
        suite = loader.loadTestsFromModule(module)
    deploy_observations = []
    if name == "test_deploy":
        original_run_module = module.run_module
        def observe_deploy_command(command, args, env):
            result = original_run_module(command, args, env)
            if command == "pg_admin" and args[:1] == ["apply-ddl"]:
                deploy_observations.append({"returncode": result.returncode,
                                            "stdout": result.stdout.strip(),
                                            "stderr": result.stderr.strip()})
            return result
        module.run_module = observe_deploy_command
    stream = __import__("io").StringIO()
    result = unittest.TextTestRunner(stream=stream, verbosity=1).run(suite)
    log = stream.getvalue()
    return {
        "module": name,
        "verdict": "pass" if result.wasSuccessful() else "fail",
        "tests": result.testsRun,
        "failures": len(result.failures),
        "errors": len(result.errors),
        "failed_test_ids": [test.id() for test, _ in result.failures + result.errors],
        "ddl_apply_observations": deploy_observations,
        "duration_seconds": round(time.monotonic() - start, 3),
        "log_sha256": hashlib.sha256(log.encode("utf-8")).hexdigest(),
        "last_lines": [line for line in log.splitlines()[-8:]
                       if not re.search(r"password=|postgresql://|host=", line, re.I)],
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--module", required=True, help="one existing module name or all")
    parser.add_argument("--output", type=Path)
    parser.add_argument("--allow-postgres-db", action="store_true",
                        help="allow test_deploy to reset the postgres database in a disposable server instance")
    parser.add_argument("--apply-h1-migration", action="store_true",
                        help="apply the R01 candidate migration after the pinned DDL (only for targeted modules)")
    args = parser.parse_args()
    dsn = require_disposable_dsn()
    modules = module_names()
    if args.module != "all" and args.module not in modules:
        raise SystemExit("unknown module")
    selected = modules if args.module == "all" else [args.module]
    if args.apply_h1_migration and (args.module == "all" or args.module not in
                                    ("test_lessons", "test_retire", "test_http")):
        raise SystemExit("--apply-h1-migration is limited to test_lessons, test_retire, or test_http")
    if args.module == "all":
        results = []
        for name in selected:
            command = [sys.executable, str(Path(__file__).resolve()), "--module", name]
            if name == "test_deploy" and args.allow_postgres_db:
                command.append("--allow-postgres-db")
            run = subprocess.run(command,
                                 cwd=ROOT, env=os.environ.copy(), capture_output=True, text=True)
            if run.returncode:
                try:
                    nested = json.loads(run.stdout)
                    result = nested["modules"][0]
                except Exception:
                    result = {"module": name, "verdict": "error", "summary": "runner failed"}
                results.append(result)
            else:
                nested = json.loads(run.stdout)
                results.append(nested["modules"][0])
    else:
        result = run_module(args.module, dsn, args.allow_postgres_db, args.apply_h1_migration)
        result["h1_migration"] = "applied" if args.apply_h1_migration else "not_applied"
        result["candidate"] = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=REPO, text=True).strip()
        result["postgresql"] = "14"
        result["scope"] = "existing R03 PostgreSQL tests; disposable loopback database; supporting evidence"
        results = [result]
    report = {"environment": "mock", "postgresql": "14",
              "candidate": subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=REPO, text=True).strip(),
              "modules": results,
              "counts": {"pass": sum(x.get("verdict") == "pass" for x in results),
                         "fail": sum(x.get("verdict") == "fail" for x in results),
                         "error": sum(x.get("verdict") == "error" for x in results)}}
    output = json.dumps(report, ensure_ascii=False, indent=2)
    if args.output:
        args.output.write_text(output + "\n", encoding="utf-8")
    print(output)
    return 1 if report["counts"]["fail"] or report["counts"]["error"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
