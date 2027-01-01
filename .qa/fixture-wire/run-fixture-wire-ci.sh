#!/usr/bin/env bash
set -Eeuo pipefail
# This script runs only on the authorized GitHub-hosted QA job.
test "${GITHUB_ACTIONS:-}" = true
test "${RUNNER_OS:-}" = Linux
test "${GITHUB_REF:-}" = refs/heads/qa/r01-fixture-final-20-20270101
test "${CANDIDATE_SHA:-}" = 1f2b35fde801c98ba2f32179d11f5f7136fa8887
test "$(git rev-parse HEAD^)" = "$CANDIDATE_SHA"
nonce="qa-wire-${GITHUB_RUN_ID}-${GITHUB_RUN_ATTEMPT}"
[[ "$nonce" =~ ^qa-wire-[0-9]+-[0-9]+$ ]]
pg="$nonce-pg"
sock="$nonce-socket"
db="$nonce-db"
api="$nonce-api"
img="allio-wire-smoke:$nonce"
art="$RUNNER_TEMP/allio-smoke-artifacts"
src="$(mktemp -d "$RUNNER_TEMP/allio-fixture-source.XXXXXX")"
cleanup() {
  local rc=$?
  docker rm -f "$api" "$pg" >/dev/null 2>&1 || true
  docker volume rm "$sock" "$db" >/dev/null 2>&1 || true
  exit "$rc"
}
trap cleanup EXIT
trap 'exit 130' INT TERM
git archive "$CANDIDATE_SHA" product/lesson-registration-next | tar -x -C "$src"
product="$src/product/lesson-registration-next"
mkdir -p "$product/backend/devtools"
cp .qa/fixture-wire/fixture_load_wire.py "$product/backend/devtools/fixture_load_wire.py"
cp .qa/fixture-wire/fixture_recovery_contention.py "$product/backend/devtools/fixture_recovery_contention.py"
# Build has dependency download only. Runtime is --network none; no secret mounts/arguments.
docker build --file .qa/fixture-wire/Dockerfile.fixture-wire --tag "$img" "$product"
pg_pin=postgres@sha256:00bac32e99d4924150fa2a55aa5ae7ef0cea493b04f9484af55219ca20152a57
docker pull "$pg_pin"
pg_image="$(docker image inspect "$pg_pin" --format '{{.Id}}')"
docker image inspect "$pg_pin" --format '{{json .RepoDigests}}' > "$art/postgres-digests.json"
docker run --rm --network none "$pg_image" postgres --version > "$art/postgres-version.txt"
grep -Eq 'PostgreSQL\) 17\.12([[:space:]]|$)' "$art/postgres-version.txt"
docker image inspect "$img" --format '{{.Id}}' > "$art/runner-image-id.txt"
docker volume create "$sock" >/dev/null
docker volume create "$db" >/dev/null
docker run -d --name "$pg" --network none --cpus 1 --memory 1g --pids-limit 128 \
  --mount "type=volume,source=$sock,target=/var/run/postgresql" \
  --mount "type=volume,source=$db,target=/var/lib/postgresql/data" \
  -e POSTGRES_USER=fixture -e POSTGRES_DB=allio_fixture_admin \
  -e POSTGRES_PASSWORD=fixture-only "$pg_image" >/dev/null
for i in $(seq 1 60); do
  if docker exec "$pg" pg_isready -q -h /var/run/postgresql -U fixture -d allio_fixture_admin; then break; fi
  test "$i" -lt 60 || exit 1
  sleep 2
done
test "$(docker inspect "$pg" --format '{{.HostConfig.NetworkMode}}')" = none
create_fixture() {
  local out="$1"; shift
  docker create --name "$api" --network none --cpus 2 --memory 2g --pids-limit 256 \
    --mount "type=volume,source=$sock,target=/var/run/postgresql" \
    --mount "type=bind,source=$out,target=/artifacts" \
    -e CHAJA_FIXTURE_LOAD_WIRE=1 -e "CHAJA_FIXTURE_CANDIDATE_SHA=$CANDIDATE_SHA" \
    -e "CHAJA_FIXTURE_DB_DSN=host=/var/run/postgresql user=fixture password=fixture-only dbname=allio_fixture_admin" \
    "$@" >/dev/null
  test "$(docker inspect "$api" --format '{{.HostConfig.NetworkMode}}')" = none
}
run_fixture() {
  local timeout_s="$1"
  timeout --signal=TERM --kill-after=10s "$timeout_s" docker start -a "$api" || return 1
  test "$(docker inspect "$api" --format '{{.State.ExitCode}}')" = 0 || return 1
  docker rm "$api" >/dev/null
}
printf 'api=none\npostgres=none\napi_cpus=2\npg_cpus=1\napi_memory=2GiB\npg_memory=1GiB\n' > "$art/isolation.txt"
# Same-candidate wire smoke first. Preserve original smoke evidence even on failure.
smoke="$art/smoke"
mkdir "$smoke"
create_fixture "$smoke" "$img" --stage SMOKE --seed 20270101 --ramp-sec 30 --warm-up-sec 30 --measure-sec 60 --drain-sec 60 --fixture-target-sec .05 --artifact-dir /artifacts
if ! run_fixture 300s; then
  test ! -f "$smoke/summary.json" || cp "$smoke/summary.json" "$art/final-smoke-summary.json"
  exit 1
fi
cp "$smoke/summary.json" "$art/final-smoke-summary.json"
python3 - "$art/final-smoke-summary.json" <<'PY'
import json,sys
d=json.load(open(sys.argv[1]))
assert d['candidate_sha']=='1f2b35fde801c98ba2f32179d11f5f7136fa8887'
assert d['stage']=='SMOKE' and d['verdict']=='PASS_STARTER' and not d['stop_reasons']
assert d['completed']==d['sessions']==3 and d['mock_confirmed']==9
assert d['duplicate_claims']==d['mock_remaining']==d['actual_external_calls']==d['actual_model_calls']==0
PY
# Recovery contention: actual app helper, no model/browser network and separate database.
create_fixture "$art" --entrypoint /qa/backend/.venv/bin/python "$img" -m devtools.fixture_recovery_contention
run_fixture 300s
python3 - "$art/recovery-contention.json" <<'PY'
import json,sys
d=json.load(open(sys.argv[1]))
assert d['candidate_sha']=='1f2b35fde801c98ba2f32179d11f5f7136fa8887'
assert not d['failed'] and len(d['cases'])==12
assert d['actual_model_calls']==d['external_calls']==0
PY
# API-by-API measurement in mixed realistic session workload; no real external browser.
create_fixture "$art" "$img" --stage 20 --seed 20270101 --ramp-sec 120 --warm-up-sec 240 --measure-sec 600 --drain-sec 360 --fixture-target-sec .05 --artifact-dir /artifacts
run_fixture 1800s
python3 - "$art/summary.json" <<'PY'
import json,sys
d=json.load(open(sys.argv[1]))
assert d['candidate_sha']=='1f2b35fde801c98ba2f32179d11f5f7136fa8887'
assert d['stage']=='20' and d['verdict']=='PASS_STAGE20_FIXTURE' and not d['stop_reasons']
assert d['actual_external_calls']==d['actual_model_calls']==0
assert d['mock_remaining']==d['duplicate_claims']==0
assert d['completed']==d['sessions'] and d['drops']==0
assert d['effect_terminal_p95_s']<=300 and d['queue_observed_upper_p95_s']<=30
assert all(d['measured_agency_mix'].values())
assert all(v['p95_ms']<=2000 and v['p99_ms']<=5000 and v['success_rate']>=.99 for v in d['routes'].values())
print('API+DB synthetic stage20 only; not actual external browser-worker or AWS capacity.')
PY
