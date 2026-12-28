"""Non-mutating release fence: refuse a restart while durable work is unresolved."""

from __future__ import annotations

import os
import sys

from app.adapters.postgres.settings import PostgresSettings
from app.adapters.postgres.uow import PostgresUnitOfWorkFactory, unresolved_work_inventory


def main() -> int:
    try:
        factory = PostgresUnitOfWorkFactory(PostgresSettings.from_env(os.environ))
        active = unresolved_work_inventory(factory)()
    except Exception:
        print("release gate could not verify durable work; deployment blocked", file=sys.stderr)
        return 2
    if active:
        print("release gate found unresolved work; deployment blocked", file=sys.stderr)
        return 1
    print("release gate clear")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
