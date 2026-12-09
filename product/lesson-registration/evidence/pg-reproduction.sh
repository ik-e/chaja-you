#!/usr/bin/env bash
# R01 supporting reproduction of existing R03 PostgreSQL tests; not product acceptance.
set -euo pipefail
if [[ $# -gt 1 || ( $# -eq 1 && "${1:-}" != "--lessons-only" ) ]]; then
  echo "Usage: pg-reproduction.sh [--lessons-only]" >&2
  exit 2
fi
cd "$(dirname "$0")/.."
export LR_ENVIRONMENT=mock PYTHONPATH=.:src
if [[ "$(id -u)" == 0 ]]; then echo "Use a non-root account for disposable PostgreSQL." >&2; exit 2; fi
pg="${PG_NATIVE_BIN:-/usr/lib/postgresql/14/bin}"
test -x "$pg/initdb" && test -x "$pg/pg_ctl"
"$pg/postgres" --version
"$pg/postgres" --version | grep -Eq ' 14\.[0-9]+'
export PG_NATIVE_BIN="$(realpath "$pg")"
work="$(mktemp -d /tmp/lr-pg.XXXXXXXX)"
trap 'rm -rf -- "$work"' EXIT
export PG_BIN="$work/bin" PG_TEST_SOCKET_DIR="$work/socket"
mkdir -m 700 "$PG_BIN" "$PG_TEST_SOCKET_DIR"
# R03 FoundationTests calls Windows executable names. Translate only invocation
# and the Unix socket path; retain the real server, owner code and assertions.
cat > "$PG_BIN/initdb.exe" <<'SH'
#!/usr/bin/env bash
set -euo pipefail
exec "$PG_NATIVE_BIN/initdb" "$@"
SH
cat > "$PG_BIN/pg_ctl.exe" <<'SH'
#!/usr/bin/env bash
set -euo pipefail
args=("$@")
for ((i=0; i<${#args[@]}; i++)); do
  if [[ "${args[i]}" == "-o" ]]; then
    args[i+1]="${args[i+1]} -k $PG_TEST_SOCKET_DIR"
    break
  fi
done
exec "$PG_NATIVE_BIN/pg_ctl" "${args[@]}"
SH
chmod 700 "$PG_BIN/initdb.exe" "$PG_BIN/pg_ctl.exe"
git rev-parse HEAD
uv --version
uv lock --check
uv sync --locked --all-groups --python 3.12
uv run --locked --all-groups --python 3.12 python dev.py doctor
# Use the approved common lock. R03's runner is the source of the current module list.
uv run --locked --all-groups --python 3.12 python -c 'import sys, psycopg; from psycopg import pq; print(sys.version); print("psycopg", psycopg.__version__, pq.__impl__); assert psycopg.__version__ == "3.2.10" and pq.__impl__ == "binary"'
if [[ "${1:-}" == "--lessons-only" ]]; then
  uv run --locked --all-groups --python 3.12 python tests/modules/app/postgres/test_lessons.py
  exit
fi
uv run --locked --all-groups --python 3.12 python tests/modules/app/postgres/run_all.py | tee "$work/results.log"
# Distinguish the one owner-declared skip (R02 PR #79 not applied) from unexpected omissions.
python3 - "$work/results.log" <<'PY'
import ast, pathlib, re, sys
log = pathlib.Path(sys.argv[1]).read_text()
tree = ast.parse(pathlib.Path('tests/modules/app/postgres/run_all.py').read_text())
decl = next(n for n in tree.body if isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id == 'MODULES' for t in n.targets))
names = ast.literal_eval(decl.value)
assert len(names) >= 16 and len(set(names)) == len(names), names
rows = re.findall(r'^(test_\w+)\s+PASS\s+Ran (\d+) tests? in .*? OK(?: \(skipped=(\d+)\))?\s+\(', log, re.M)
assert len(rows) == len(names) and {n for n, _, _ in rows} == set(names), log
assert all(int(count) > 0 for _, count, _ in rows), log
assert all(not skipped or (n == 'test_r02_adapter' and skipped == '1') for n, _, skipped in rows), log
assert re.search(r'^ALL PASS$', log, re.M), log
count = sum(int(c) for _, c, _ in rows)
skips = sum(int(s or '0') for _, _, s in rows)
print(f'R03 PG supporting reproduction: {len(rows)}/{len(names)} modules, {count-skips} passed / {count} executions, {skips} skipped.')
if skips:
    print('PARTIAL: R02 PR #79 joint HTTP test not exercised; no L2 credit for the skipped case.')
PY
echo "Scope: actual PostgreSQL and R03 HTTP; remaining internal MOCK ports and any skipped cases exclude L3 acceptance."
