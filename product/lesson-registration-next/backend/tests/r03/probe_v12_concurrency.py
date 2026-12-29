"""Run against a disposable local database with 001-baseline.sql already loaded.

Set PGHOST to loopback and PGDATABASE to a name beginning with task076_.
Optional PSQL selects the executable; libpq supplies the port and authentication.
The probe commits synthetic Operations rows, so discard the test database afterward.
"""

import subprocess
from contextlib import ExitStack
from os import environ
from pathlib import Path
from queue import Empty, Queue
from subprocess import PIPE, STDOUT, Popen, TimeoutExpired
from threading import Thread
from time import monotonic, sleep
from uuid import uuid4


class Session:
    def __init__(self):
        self.output = Queue()
        self.process = Popen(
            [environ.get("PSQL", "psql"), "-X", "-qAt", "-v", "ON_ERROR_STOP=1"],
            stdin=PIPE,
            stdout=PIPE,
            stderr=STDOUT,
            text=True,
            encoding="utf-8",
            env={**environ, "PGCLIENTENCODING": "UTF8"},
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
        )
        self.reader = Thread(target=self._read, daemon=True)
        self.reader.start()

    def _read(self):
        for line in self.process.stdout:
            self.output.put(line.rstrip())
        self.output.put(None)

    def send(self, sql):
        marker = "probe_" + uuid4().hex
        self.process.stdin.write(f"{sql}\n\\echo {marker}\n")
        self.process.stdin.flush()
        return marker

    def rows(self, marker):
        deadline = monotonic() + 10
        rows = []
        while monotonic() < deadline:
            try:
                row = self.output.get(timeout=max(0, deadline - monotonic()))
            except Empty:
                break
            if row == marker:
                return rows
            if row is None:
                raise RuntimeError("psql exited before completing probe: " + repr(rows))
            if row:
                rows.append(row)
        raise TimeoutError("psql did not complete the probe")

    def query(self, sql):
        return self.rows(self.send(sql))

    def close(self):
        if self.process.poll() is None:
            self.process.stdin.close()
            try:
                self.process.wait(timeout=5)
            except TimeoutExpired:
                self.process.kill()
                self.process.wait(timeout=5)
        self.reader.join(timeout=5)
        self.process.stdout.close()


def session(stack):
    connection = Session()
    stack.callback(connection.close)
    selector = Path(__file__).with_name("select_v12_schema.sql")
    connection.query(selector.read_text(encoding="utf-8"))
    return connection


def ready(observer, waiting_pid, blocking_pid):
    deadline = monotonic() + 5
    while monotonic() < deadline:
        if observer.query(f"SELECT {blocking_pid} = ANY(pg_blocking_pids({waiting_pid}));") == [
            "t"
        ]:
            return
        sleep(0.02)
    raise AssertionError("did not observe a PostgreSQL session waiting on the writer")


def lock_for(preparation_id):
    return f"""BEGIN ISOLATION LEVEL READ COMMITTED;
        SET LOCAL lock_timeout = '8s';
        SELECT pg_advisory_xact_lock(hashtextextended('chajayou:scope:preparation:{preparation_id}', 0));"""


def acceptance_sql(owner_id, preparation_id):
    criteria = (
        f"account_id = {owner_id} AND type = 'REQUEST' AND action = 'W03' "
        f"AND data->>'preparation_id' = '{preparation_id}'"
    )
    # Query after the lock is acquired, in a separate READ COMMITTED statement.
    return f"""
        WITH stored AS (SELECT id FROM operations WHERE {criteria}),
        inserted AS (
            INSERT INTO operations(account_id, version, type, action, data)
            SELECT {owner_id}, 3, 'REQUEST', 'W03',
                   jsonb_build_object('request_id', 'probe', 'preparation_id', {preparation_id})
            WHERE NOT EXISTS (SELECT 1 FROM stored)
            RETURNING id
        )
        SELECT id FROM stored UNION ALL SELECT id FROM inserted;
    """


def probe():
    if environ.get("PGHOST") not in {"127.0.0.1", "::1", "localhost"}:
        raise SystemExit("Set PGHOST to a loopback address for the disposable test database.")
    if not environ.get("PGDATABASE", "").startswith("task076_"):
        raise SystemExit("Use a disposable database whose name begins with task076_.")
    with ExitStack() as stack:
        observer = session(stack)
        if observer.query(
            "SELECT (SELECT count(*) FROM accounts) + (SELECT count(*) FROM operations);"
        ) != ["0"]:
            raise SystemExit(
                "The database must have an empty baseline schema before running this probe."
            )
        print(
            "PostgreSQL",
            *observer.query("SHOW server_version;"),
            "schema",
            *observer.query("SELECT current_schema();"),
        )
        (owner_id,) = observer.query(
            "INSERT INTO accounts(version, google_sub) VALUES (1, 'synthetic-r03-concurrency') RETURNING id;"
        )
        writer, waiter = session(stack), session(stack)
        (writer_pid,) = writer.query("SELECT pg_backend_pid();")
        (waiter_pid,) = waiter.query("SELECT pg_backend_pid();")

        writer.query(lock_for(101))
        (original,) = writer.query(acceptance_sql(owner_id, 101))
        waiting = waiter.send(lock_for(101) + acceptance_sql(owner_id, 101) + "COMMIT;")
        ready(observer, waiter_pid, writer_pid)
        ignored_receipt = writer.send("COMMIT;")  # no result consumed before the independent reread
        assert waiter.rows(waiting) == [original]
        writer.rows(ignored_receipt)
        assert observer.query(
            "SELECT count(*) FROM operations WHERE data->>'preparation_id' = '101';"
        ) == ["1"]
        print("PASS same-lock READ COMMITTED returns exactly one work after commit")

        writer.query(lock_for(102))
        (abandoned,) = writer.query(acceptance_sql(owner_id, 102))
        waiting = waiter.send(lock_for(102) + acceptance_sql(owner_id, 102) + "COMMIT;")
        ready(observer, waiter_pid, writer_pid)
        writer.close()
        (replacement,) = waiter.rows(waiting)
        assert replacement != abandoned
        assert observer.query(
            "SELECT id FROM operations WHERE data->>'preparation_id' = '102';"
        ) == [replacement]
        print("PASS disconnect before commit rolls back; waiter can accept exactly once")

        claimant = session(stack)
        (claimant_pid,) = claimant.query("SELECT pg_backend_pid();")
        claim_sql = f"""
            INSERT INTO operations(account_id, version, type, action, record_refs, data)
            VALUES ({owner_id}, 3, 'TASK', 'DELETE_EXTERNAL', ARRAY[{original}]::bigint[],
                    '{{"goal_index":0,"scope_key":"task076-probe","platforms_version":1,"execution_claim":true}}')
            ON CONFLICT DO NOTHING RETURNING id;
        """
        claimant.query("BEGIN;")
        (winning_claim,) = claimant.query(claim_sql)
        waiting = waiter.send("BEGIN; SET LOCAL lock_timeout = '8s';" + claim_sql + "COMMIT;")
        ready(observer, waiter_pid, claimant_pid)
        claimant.query("COMMIT;")
        assert waiter.rows(waiting) == []
        assert observer.query(f"SELECT id FROM operations WHERE record_refs[1] = {original};") == [
            winning_claim
        ]
        print("PASS concurrent duplicate external claim is refused by the V12 unique index")

        claimant.query(lock_for(103))
        timing_out = session(stack)
        try:
            timing_out.query(
                "\\set VERBOSITY verbose\n"
                + lock_for(103).replace("'8s'", "'200ms'")
                + acceptance_sql(owner_id, 103)
            )
        except RuntimeError as error:
            assert "55P03" in str(error), "expected PostgreSQL lock timeout, not an empty read"
        else:
            raise AssertionError("lock timeout should end the waiting psql transaction")
        claimant.query("ROLLBACK;")
        assert observer.query(
            "SELECT count(*) FROM operations WHERE data->>'preparation_id' = '103';"
        ) == ["0"]
        print("PASS lock timeout produces SQLSTATE 55P03 and never reaches acceptance")


if __name__ == "__main__":
    probe()
