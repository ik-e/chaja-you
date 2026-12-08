#!/usr/bin/env python3
"""Recheck candidate fixtures with official validator; optional disposable PG14."""
import argparse
import json
import uuid
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPORT = json.loads((HERE / "r1-repair-verification-v02.json").read_text(encoding="utf-8"))
SCHEMA = json.loads((HERE / "integrated-schema-v04.json").read_text(encoding="utf-8"))
DDL = (HERE / "db28-candidate-v02.sql").read_text(encoding="utf-8")

def schema_test():
    from jsonschema import Draft202012Validator, FormatChecker
    Draft202012Validator.check_schema(SCHEMA)
    result = []
    for c in REPORT["fixtures"]:
        validator = Draft202012Validator(
            {"$schema": SCHEMA["$schema"], "$defs": SCHEMA["$defs"],
             "$ref": "#/$defs/" + c["definition"]}, format_checker=FormatChecker())
        actual = validator.is_valid(c["input"])
        result.append({"id": c["id"], "expected": c["expected"], "actual": actual,
                       "pass": actual == c["expected"]})
    return result

def pg_test(dsn):
    import psycopg
    from psycopg import sql
    result = []
    name = "r1_repair_" + uuid.uuid4().hex
    a, b = uuid.uuid4(), uuid.uuid4()
    with psycopg.connect(dsn, autocommit=True) as conn:
        version = int(conn.execute("SHOW server_version_num").fetchone()[0])
        if not 140000 <= version < 150000:
            raise RuntimeError("PostgreSQL 14 required")
        conn.execute(sql.SQL("CREATE SCHEMA {}").format(sql.Identifier(name)))
        try:
            conn.execute(sql.SQL("SET search_path TO {}").format(sql.Identifier(name)))
            conn.execute(DDL)
            def case(cid, stmt, params=(), expected=True):
                try:
                    conn.execute(stmt, params)
                    actual, state = True, None
                except psycopg.Error as e:
                    actual, state = False, e.sqlstate
                result.append({"id": cid, "expected": expected, "actual": actual,
                               "pass": actual == expected, "sqlstate": state})
            conn.execute("INSERT INTO accounts(google_sub) VALUES ('synthetic-a'),('synthetic-b')")
            case("PG01", "INSERT INTO lessons(id,account_id,draft) VALUES(%s,1,'{}')", (a,))
            case("PG02", "INSERT INTO lessons(id,account_id,draft) VALUES(%s,1,'{}')", (a,), False)
            case("PG03", "INSERT INTO lessons(id,account_id,draft) VALUES(%s,1,'{}')", (b,))
            case("PG04", "UPDATE lessons SET draft=NULL WHERE id=%s", (a,), False)
            case("PG05", "UPDATE lessons SET retired_at=clock_timestamp(),updated_at=clock_timestamp() WHERE id=%s", (a,))
            row = conn.execute("SELECT draft IS NOT NULL, retired_at IS NOT NULL FROM lessons WHERE id=%s", (a,)).fetchone()
            result.append({"id":"PG06","actual":list(row),"expected":[True,True],"pass":tuple(row)==(True,True)})
            case("PG07", "UPDATE lessons SET latest='{}',updated_at=clock_timestamp() WHERE id=%s", (b,))
            case("PG08", "UPDATE lessons SET draft=NULL,updated_at=clock_timestamp() WHERE id=%s", (b,))
            case("PG09", "INSERT INTO lessons(id,account_id) VALUES(%s,1)", (uuid.uuid4(),), False)
            case("PG10", "INSERT INTO operations(account_id,type,operation) VALUES(1,'WAIT','{}')", expected=False)
            case("PG11", "INSERT INTO operations(account_id,type,operation,record_refs) VALUES(1,'START','{}',ARRAY[0]::bigint[])", expected=False)
            case("PG12", "INSERT INTO operations(account_id,type,operation,record_refs) VALUES(1,'START','{}',ARRAY[9007199254740992]::bigint[])", expected=False)
            rid = conn.execute("INSERT INTO operations(account_id,type,operation) VALUES(1,'START','{}') RETURNING id").fetchone()[0]
            case("PG13", "INSERT INTO operations(account_id,type,record_refs,result) VALUES(1,'END',ARRAY[%s]::bigint[],'{}')", (rid,))
            case("PG14", "INSERT INTO operations(account_id,type,record_refs,result) VALUES(1,'END',ARRAY[%s]::bigint[],'{}')", (rid,), False)
        finally:
            conn.execute("ROLLBACK")
            conn.execute(sql.SQL("DROP SCHEMA {} CASCADE").format(sql.Identifier(name)))
    return result

if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--dsn", help="Explicit disposable PG14 DSN only, never production.")
    p.add_argument("--output", type=Path)
    a = p.parse_args()
    result = {"schema":schema_test(),"pg14":pg_test(a.dsn) if a.dsn else "NOT_RUN",
              "limits":["Raw DDL and schema fixtures only; actual writer/role/concurrency/HTTP/product tests separate."]}
    data = json.dumps(result, ensure_ascii=False, indent=2)
    if a.output:
        a.output.write_text(data + "\n", encoding="utf-8")
    print(data)
    flat = result["schema"] + (result["pg14"] if isinstance(result["pg14"],list) else [])
    raise SystemExit(1 if any(not x["pass"] for x in flat) else 0)
