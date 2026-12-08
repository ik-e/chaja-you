#!/usr/bin/env python3
"""R1 reproducible candidate checks. Run only against an explicitly supplied disposable PostgreSQL 14 DB.
Pinned snapshot: 39b2807998cf29313e975aaf6141d78239d6d931. No real platform or credentials. No product code execution.
"""
import argparse
import json
import re
import uuid
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPORT = json.loads((HERE / "r1-verification-v01.json").read_text(encoding="utf-8"))
SCHEMA = json.loads((HERE / "integrated-schema-v03.json").read_text(encoding="utf-8"))
DDL = (HERE / "db28-candidate.sql").read_text(encoding="utf-8")

def run_schema():
    from jsonschema import Draft202012Validator, FormatChecker
    Draft202012Validator.check_schema(SCHEMA)
    results = []
    for c in REPORT["fixture_schema_cases"]:
        v = Draft202012Validator({"$schema": SCHEMA["$schema"], "$defs": SCHEMA["$defs"],
                                  "$ref": "#/$defs/" + c["definition"]}, format_checker=FormatChecker())
        actual = v.is_valid(c["input"])
        results.append({"id": c["id"], "actual": actual, "expected": c["expected"], "pass": actual == c["expected"]})
    return results

def run_pg(dsn):
    import psycopg
    from psycopg import sql
    name = "r1_verify_" + uuid.uuid4().hex
    out = []
    with psycopg.connect(dsn, autocommit=True) as c:
        version = int(c.execute("SHOW server_version_num").fetchone()[0])
        if not 140000 <= version < 150000:
            raise RuntimeError(f"Require PG14, found {version}")
        c.execute(sql.SQL("CREATE SCHEMA {}").format(sql.Identifier(name)))
        try:
            c.execute(sql.SQL("SET search_path TO {}").format(sql.Identifier(name)))
            # DDL is only used in the isolated schema, no public objects.
            c.execute(DDL)
            def case(cid, statement, params=(), expected=True):
                try:
                    c.execute(statement, params)
                    actual, state = True, None
                except psycopg.Error as e:
                    actual, state = False, e.sqlstate
                out.append({"id": cid, "expected": expected, "actual": actual, "pass": expected == actual, "sqlstate": state})
            c.execute("INSERT INTO accounts(google_sub) VALUES ('synthetic-a'),('synthetic-b')")
            c.execute("INSERT INTO lessons(account_id,draft) VALUES(1,'{}'::jsonb)")
            case("PG01", "UPDATE lessons SET draft=NULL WHERE id=1", expected=True)  # Q19, known candidate conflict
            case("PG02", "INSERT INTO accounts(google_sub) VALUES ('synthetic-a')", expected=False)
            case("PG03", "INSERT INTO lessons(account_id,draft) VALUES(999,'{}')", expected=False)
            case("PG04", "INSERT INTO operations(account_id,type,operation) VALUES(1,'WAIT','{}')", expected=False)
            c.execute("INSERT INTO operations(account_id,type,operation) VALUES(1,'REQUEST','{\"definition_id\":\"Q10\",\"input\":{\"creation_ref\":\"a\",\"payload_digest\":\"test\"}}')")
            case("PG05", "INSERT INTO operations(account_id,type,operation) VALUES(1,'REQUEST','{\"definition_id\":\"Q11\",\"input\":{\"creation_ref\":\"a\"}}')", expected=False)
            case("PG06", "INSERT INTO operations(account_id,type,operation) VALUES(2,'REQUEST','{\"definition_id\":\"Q10\",\"input\":{\"creation_ref\":\"a\"}}')", expected=True)
            start = c.execute("INSERT INTO operations(account_id,type,operation,record_refs) VALUES(1,'START','{}',ARRAY[1]::bigint[]) RETURNING id").fetchone()[0]
            case("PG07", "INSERT INTO operations(account_id,type,record_refs,result) VALUES(1,'END',ARRAY[%s]::bigint[],'{}')", (start,), True)
            case("PG08", "INSERT INTO operations(account_id,type,record_refs,result) VALUES(1,'END',ARRAY[%s]::bigint[],'{}')", (start,), False)
            case("PG09", "INSERT INTO operations(account_id,type,operation,record_refs) VALUES(1,'START','{}',ARRAY[0]::bigint[])", expected=False)
            case("PG10", "INSERT INTO operations(account_id,type,operation,record_refs) VALUES(1,'START','{}',ARRAY[9007199254740992]::bigint[])", expected=False)
            # These statements deliberately show what raw DDL permits; actual application writer MUST reject them.
            for cid, stmt in [
                ("GATEWAY01", "INSERT INTO operations(account_id,type,operation,record_refs) VALUES(2,'START','{}',ARRAY[1]::bigint[])"),
                ("GATEWAY02", "INSERT INTO operations(account_id,type,operation,record_refs) VALUES(1,'START','{}',ARRAY[9999999]::bigint[])"),
                ("GATEWAY03", "INSERT INTO operations(account_id,type,operation,record_refs) VALUES(1,'START','{}',ARRAY[1,1]::bigint[])")
            ]:
                try:
                    c.execute(stmt)
                    out.append({"id": cid, "raw_ddl_allowed": True, "status": "SERVICE_GUARD_TEST_REQUIRED"})
                except psycopg.Error as e:
                    out.append({"id": cid, "raw_ddl_allowed": False, "sqlstate": e.sqlstate, "status": "SERVICE_GUARD_TEST_REQUIRED"})
        finally:
            # Roll back a failed explicit BEGIN in DDL, if any.
            c.execute("ROLLBACK")
            c.execute(sql.SQL("DROP SCHEMA {} CASCADE").format(sql.Identifier(name)))
    return out

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--dsn", help="Explicit DSN of disposable PG14 DB only; omitted = schema only")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    result = {"snapshot": REPORT["snapshot"], "schema": run_schema(), "pg14": run_pg(args.dsn) if args.dsn else "NOT_RUN"}
    result["limits"] = ["PG cases are raw DDL only; not actual writer/ordered admission/effect fence or crash tests.", "No browser/product/real platform calls.", "Formal schema cases are a limited fixture set."]
    data = json.dumps(result, ensure_ascii=False, indent=2)
    if args.output:
        args.output.write_text(data + "\n", encoding="utf-8")
    print(data)
    flat = result["schema"] + (result["pg14"] if isinstance(result["pg14"], list) else [])
    raise SystemExit(1 if any(x.get("pass") is False for x in flat) else 0)
