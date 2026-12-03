"""Run every R03 PostgreSQL test module, each in its own process and its own disposable cluster.

    uv run --locked --python 3.12 --group app --with 'psycopg[binary]==3.2.10' --with jsonschema \
        python product/lesson-registration/tests/modules/app/postgres/run_all.py

Exit code 0 only when every module passes. Needs PostgreSQL server binaries (PG_BIN, default the Windows 14 path).
"""
from pathlib import Path
import subprocess
import sys
import time

MODULES = ["test_foundation", "test_lessons", "test_works", "test_accept", "test_exec", "test_result",
           "test_retire", "test_agreements", "test_http", "test_integration", "test_deploy", "test_r02_adapter",
           "test_catalog", "test_expiry", "test_fuzz", "test_rule_evaluator",
           "test_viewer_grant", "test_autoheal",
           "test_host_services", "test_viewer_route"]


def main():
    here, failed = Path(__file__).resolve().parent, []
    for name in MODULES:
        start = time.time()
        done = subprocess.run([sys.executable, str(here / f"{name}.py")], capture_output=True, text=True)
        tail = [line for line in (done.stderr or "").splitlines() if line.startswith(("Ran ", "OK", "FAILED"))]
        print(f"{name:18} {'PASS' if done.returncode == 0 else 'FAIL'}  {' '.join(tail)}  ({time.time() - start:.0f}s)",
              flush=True)
        if done.returncode:
            failed.append(name)
            print(done.stderr[-1500:])
    print("ALL PASS" if not failed else "FAILED: " + ", ".join(failed))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
