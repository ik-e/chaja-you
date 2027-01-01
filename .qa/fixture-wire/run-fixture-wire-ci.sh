#!/usr/bin/env bash
set -Eeuo pipefail
# This script runs only on the authorized GitHub-hosted QA job.
test "${GITHUB_ACTIONS:-}" = true
test "${RUNNER_OS:-}" = Linux
test "${GITHUB_REF:-}" = refs/heads/qa/r01-fixture-final-1000-20270101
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
  (
    while docker inspect "$api" >/dev/null 2>&1; do
      docker stats --no-stream --format '{{json .}}' "$api" "$pg" 2>/dev/null | python3 -c 'import json,sys,time; now=time.time(); names=sys.argv[1:]; fields=("CPUPerc","MemUsage","MemPerc","BlockIO","NetIO","PIDs"); [print(json.dumps({"epoch_s":now,"component":"api" if r["Name"]==names[0] else "postgresql",**{k:r.get(k) for k in fields}})) for line in sys.stdin if line.strip() for r in [json.loads(line)] if r.get("Name") in names]' "$api" "$pg" >> "$art/container-stats.jsonl" || true
      sleep 10
    done
  ) &
  monitor_pid=$!
  status=0
  timeout --signal=TERM --kill-after=10s "$timeout_s" docker start -a "$api" || status=$?
  kill "$monitor_pid" >/dev/null 2>&1 || true
  wait "$monitor_pid" >/dev/null 2>&1 || true
  test "$status" = 0 || return 1
  test "$(docker inspect "$api" --format '{{.State.ExitCode}}')" = 0 || return 1
  docker rm "$api" >/dev/null
}
printf 'api=none\npostgres=none\napi_cpus=2\npg_cpus=1\napi_memory=2GiB\npg_memory=1GiB\n' > "$art/isolation.txt"
# Previous-stage summary verified by workflow, and the runner itself checks it.
gate="$PWD/.qa/fixture-wire/previous-stage-summary.json"
test "$(sha256sum "$gate" | cut -d' ' -f1)" = 0cf9872e68a3809044e0c71dce591b7cc3b81e2845945d6d6b0f08b1d0428208
create_fixture "$art" --mount "type=bind,source=$gate,target=/gate/summary.json,readonly" "$img" --stage 1000 --previous-summary /gate/summary.json --seed 20270101 --ramp-sec 120 --warm-up-sec 240 --measure-sec 600 --drain-sec 360 --fixture-target-sec .05 --artifact-dir /artifacts
run_fixture 2400s
python3 - "$art/summary.json" <<'PY'
import json,sys
d=json.load(open(sys.argv[1]))
assert d['candidate_sha']=='1f2b35fde801c98ba2f32179d11f5f7136fa8887'
assert d['stage']=='1000' and d['verdict']=='PASS_STAGE1000_FIXTURE' and not d['stop_reasons']
assert d['actual_external_calls']==d['actual_model_calls']==d['mock_remaining']==d['duplicate_claims']==d['drops']==0
assert d['completed']==d['sessions']
assert d['effect_terminal_p95_s']<=300 and d['queue_observed_upper_p95_s']<=30
assert all(d['measured_agency_mix'].values())
assert all(v['p95_ms']<=2000 and v['p99_ms']<=5000 and v['success_rate']>=.99 for v in d['routes'].values())
print('Synthetic API+DB stage 1000 only; no real external browser or AWS capacity claim.')
PY
