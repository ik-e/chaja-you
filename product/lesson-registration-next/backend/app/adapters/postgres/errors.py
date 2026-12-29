"""Map psycopg failures onto the port failure semantics (ports v0.2).

Before commit every failure rolls the whole transaction back, so it has no effect:
- a database rule refused the statement  -> RepositoryRejected
- connection / infrastructure / lock wait -> RepositoryUnavailable
Messages never carry row values, SQL text or connection details (public repository, logs).
"""

from collections.abc import Iterator
from contextlib import contextmanager

import psycopg
from psycopg import errors as pgerr

from app.ports.repositories import RepositoryRejected, RepositoryUnavailable

# SQLSTATE classes that mean "the data or a rule was refused": 22 data exception, 23 integrity violation,
# P0 PL/pgSQL RAISE (V12 guard triggers).
_REJECTED_CLASSES = ("22", "23", "P0")


def _sqlstate_class(exc: psycopg.Error) -> str:
    return (exc.sqlstate or "")[:2]


@contextmanager
def mapped_errors() -> Iterator[None]:
    try:
        yield
    except pgerr.LockNotAvailable:
        # lock_timeout: the lock holder may still be committing; never report this as "absent".
        raise RepositoryUnavailable("lock wait timed out") from None
    except psycopg.Error as exc:
        if _sqlstate_class(exc) in _REJECTED_CLASSES:
            raise RepositoryRejected(
                f"database rule refused the statement ({exc.sqlstate})"
            ) from None
        if isinstance(exc, (psycopg.OperationalError, psycopg.InterfaceError)) or _sqlstate_class(
            exc
        ) in ("08", "53", "57", "58", "40"):
            raise RepositoryUnavailable(
                f"database unavailable ({exc.sqlstate or 'connection'})"
            ) from None
        raise  # programming errors (bad SQL, wrong types) are bugs, not storage outcomes
