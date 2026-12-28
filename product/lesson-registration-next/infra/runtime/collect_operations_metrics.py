"""Run bounded read-only Operations report in the existing private API runtime."""
from __future__ import annotations

import os
import re
import subprocess
import tempfile
from pathlib import Path

QUERY = Path("/opt/chaja-you/bin/operations_metrics_query.py")
DESTINATION = Path("/var/lib/chaja-you-dev/node-textfiles/operations.prom")
CONTAINER = "chaja-you-dev-cell01-api-1"
SAMPLE = re.compile(
    r'^chaja_ops_[a-z_]+(?:\{[a-z_]+="[A-Za-z0-9_.-]+"(?:,[a-z_]+="[A-Za-z0-9_.-]+")*\})? '
    r'(?:0|[1-9][0-9]*)(?:\.[0-9]+)?(?:[eE][+-]?[0-9]+)?$'
)


def atomic_write(text: str, path: Path = DESTINATION) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(prefix=".operations-", dir=path.parent)
    try:
        with os.fdopen(fd, "w", encoding="ascii", newline="\n") as f:
            f.write(text)
            f.flush()
            os.fsync(f.fileno())
        os.chmod(tmp, 0o644)
        os.replace(tmp, path)
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)


def collect() -> int:
    try:
        result = subprocess.run(
            ["docker", "exec", "-i", CONTAINER, "/app/.venv/bin/python", "-"],
            input=QUERY.read_bytes(), capture_output=True, timeout=50, check=False,
        )
        if result.returncode != 0:
            raise RuntimeError("report failed")
        text = result.stdout.decode("ascii")
        lines = text.splitlines()
        if not lines or lines[0] != "chaja_ops_report_up 1" or len(lines) > 5000:
            raise ValueError("invalid report")
        if not all(SAMPLE.fullmatch(line) for line in lines):
            raise ValueError("invalid metric format")
        atomic_write(text.rstrip("\n") + "\n")
        return 0
    except Exception:
        # Replace previous data rather than publishing stale successes or false zeros.
        atomic_write("chaja_ops_report_up 0\n")
        return 1


if __name__ == "__main__":
    raise SystemExit(collect())
