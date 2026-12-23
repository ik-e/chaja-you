import os
import sys

from app.adapters.platform_seed import seed_all
from app.adapters.postgres import PostgresSettings, PostgresUnitOfWorkFactory


def main(argv: list[str]) -> int:
    allowed = {"--check", "--append-reviewed-version"}
    if (
        set(argv) - allowed
        or len(argv) != len(set(argv))
        or ("--check" in argv and "--append-reviewed-version" in argv)
    ):
        print(
            "usage: python -m app.adapters.platform_seed [--check | --append-reviewed-version]",
            file=sys.stderr,
        )
        return 2
    results = seed_all(
        PostgresUnitOfWorkFactory(PostgresSettings.from_env(os.environ)),
        check_only="--check" in argv,
        append_version="--append-reviewed-version" in argv,
    )
    for key, result in results.items():
        print(f"{key}: {result}")
    return 1 if {"not_committed", "unknown"} & set(results.values()) else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
