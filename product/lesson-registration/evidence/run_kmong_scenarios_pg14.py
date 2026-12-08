"""Run selected R03 Kmong synthetic browser scenarios against the disposable PG14 target."""
from __future__ import annotations

import argparse
import os
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "evidence"))
sys.path.insert(0, str(ROOT / "tests/modules/app"))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("scenarios", nargs="*", help="scenario IDs, e.g. KM-T05 KM-T06")
    args = parser.parse_args()
    from run_pg14_tests import prepare_test_module, require_disposable_dsn

    dsn = require_disposable_dsn()
    os.environ["LR_ENVIRONMENT"] = "mock"
    prepare_test_module(dsn, "kmong_scenarios", False)
    import e2e_kmong_scenarios
    return e2e_kmong_scenarios.main(set(args.scenarios) if args.scenarios else None)


if __name__ == "__main__":
    raise SystemExit(main())
