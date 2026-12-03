#!/usr/bin/env bash
# R01 supporting reproduction of existing R03 PostgreSQL tests; not product acceptance.
set -euo pipefail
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
# Existing R03 temporary dependency overlay. The shared dependency lock is unchanged.
uv run --locked --all-groups --python 3.12 --with 'psycopg[binary]==3.2.10' python -c 'import sys, psycopg; print(sys.version); print("psycopg", psycopg.__version__); assert psycopg.__version__ == "3.2.10"'
uv run --locked --all-groups --python 3.12 --with 'psycopg[binary]==3.2.10' python tests/modules/app/postgres/run_all.py | tee "$work/results.log"
# Require every named module to run nonzero tests without skipping; no false green.
python3 - "$work/results.log" <<'PY'
import pathlib, re, sys
log = pathlib.Path(sys.argv[1]).read_text()
names = "foundation lessons works accept exec result retire agreements http integration deploy".split()
rows = re.findall(r"^test_(\w+)\s+PASS\s+Ran (\d+) tests? in .*? OK\s+\(", log, re.M)
assert len(rows) == len(names) and {n for n, _ in rows} == set(names), log
assert all(int(count) > 0 for _, count in rows), log
assert re.search(r"^ALL PASS$", log, re.M), log
print(f"R03 PostgreSQL supporting reproduction: {len(rows)}/{len(names)} modules, {sum(int(c) for _, c in rows)} tests.")
PY
echo "Scope: actual PostgreSQL and R03 HTTP with explicit internal MOCK ports; not L3, independent platform readback, or external acceptance."
