"""Disposable loopback PostgreSQL for compatibility-route regression tests."""
from __future__ import annotations

import atexit
from contextlib import contextmanager
import os
from pathlib import Path
import secrets
import shlex
import shutil
import socket
import subprocess
import tempfile
from threading import Lock
from uuid import uuid4

import psycopg
from psycopg import sql
from psycopg.conninfo import make_conninfo

from lesson_registration.app.store import Store

_lock = Lock()
_dsn = None


def _binaries():
    candidates = [os.environ.get("PG_NATIVE_BIN"), os.environ.get("PG_BIN")]
    if os.name == "nt":
        candidates.append(str(Path(os.environ.get("ProgramFiles", r"C:\Program Files")) / "PostgreSQL/14/bin"))
    else:
        candidates.extend(str(p) for p in sorted(Path("/usr/lib/postgresql").glob("*/bin"), reverse=True))
    if pg_config := shutil.which("pg_config"):
        candidates.append(subprocess.check_output([pg_config, "--bindir"], text=True).strip())
    suffix = ".exe" if os.name == "nt" else ""
    for candidate in filter(None, candidates):
        binary = Path(candidate)
        initdb, ctl = binary / f"initdb{suffix}", binary / f"pg_ctl{suffix}"
        if initdb.is_file() and ctl.is_file():
            return initdb, ctl
    raise RuntimeError("PostgreSQL server binaries are required for the integration tests; set PG_BIN.")


def _test_dsn():
    global _dsn
    with _lock:
        if _dsn is not None:
            return _dsn
        initdb, ctl = _binaries()
        tmp = tempfile.TemporaryDirectory(prefix="lesson-pg-tests-")
        root, data = Path(tmp.name), Path(tmp.name) / "data"
        password = secrets.token_hex(24)
        pwfile = root / "password"
        pwfile.write_text(password, encoding="ascii")
        with socket.socket() as listener:
            listener.bind(("127.0.0.1", 0))
            port = listener.getsockname()[1]
        options = f"-h 127.0.0.1 -p {port}"
        if os.name != "nt":
            options += " -k " + shlex.quote(str(root))
        try:
            subprocess.run([initdb, "-D", data, "-U", "lr_test", "--pwfile=" + str(pwfile),
                            "-A", "scram-sha-256", "-E", "UTF8", "--no-locale"], check=True,
                           stdout=subprocess.DEVNULL)
            pwfile.unlink()
            subprocess.run([ctl, "-D", data, "-l", root / "postgres.log", "-o", options, "-w", "start"],
                           check=True, stdout=subprocess.DEVNULL)
        except BaseException:
            tmp.cleanup()
            raise

        def stop():
            subprocess.run([ctl, "-D", data, "-m", "fast", "-w", "stop"], check=True,
                           stdout=subprocess.DEVNULL)
            tmp.cleanup()

        atexit.register(stop)
        _dsn = make_conninfo(host="127.0.0.1", port=port, dbname="postgres", user="lr_test", password=password)
        return _dsn


def temp_store(case):
    """Allocate an isolated schema within this process's disposable server."""
    manager = temporary_store()
    store = manager.__enter__()
    case.addCleanup(manager.__exit__, None, None, None)
    return store


@contextmanager
def temporary_store():
    dsn, schema = _test_dsn(), "lr_test_" + uuid4().hex
    try:
        yield Store(dsn, schema=schema)
    finally:
        with psycopg.connect(dsn, autocommit=True) as conn:
            conn.execute(sql.SQL("DROP SCHEMA IF EXISTS {} CASCADE").format(sql.Identifier(schema)))
