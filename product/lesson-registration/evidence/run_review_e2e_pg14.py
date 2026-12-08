"""Run the existing F01/F03 MOCK browser scenario against a loopback test DB."""
from __future__ import annotations

import argparse
import os
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
TESTS = ROOT / "tests/modules/app"
WEB = ROOT / "web/dev"
sys.path.insert(0, str(ROOT / "evidence"))
sys.path.insert(0, str(WEB))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--only", nargs="*", choices=("R04-F1", "R04-F3"))
    args = parser.parse_args()
    from run_pg14_tests import prepare_test_module, require_disposable_dsn

    dsn = require_disposable_dsn()
    os.environ["LR_ENVIRONMENT"] = "mock"
    prepare_test_module(dsn, "review_e2e", False)
    import e2e_review_values_r03
    return e2e_review_values_r03.main(set(args.only) if args.only else None)


if __name__ == "__main__":
    raise SystemExit(main())
