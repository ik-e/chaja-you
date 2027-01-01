#!/usr/bin/env bash
set -Eeuo pipefail
# This script runs only on the authorized GitHub-hosted QA job.
test "${GITHUB_ACTIONS:-}" = true
test "${RUNNER_OS:-}" = Linux
test "${GITHUB_REF:-}" = refs/heads/qa/r01-fixture-browser-mixed-150-headless-diagnostic-20270102
test "${CANDIDATE_SHA:-}" = 9d82a173bbc19db2a85e0dae57a1e5e239347329
test "$(git rev-parse HEAD^)" = "$CANDIDATE_SHA"
nonce="qa-wire-${GITHUB_RUN_ID}-${GITHUB_RUN_ATTEMPT}"
[[ "$nonce" =~ ^qa-wire-[0-9]+-[0-9]+$ ]]
pg="$nonce-pg"
sock="$nonce-socket"
db="$nonce-db"
profile="$nonce-profiles"
api="$nonce-api"
img="allio-wire-smoke:$nonce"
root_art="$RUNNER_TEMP/allio-smoke-artifacts"
art="$root_art"
src="$(mktemp -d "$RUNNER_TEMP/allio-fixture-source.XXXXXX")"
cleanup() {
  local rc=$?
  docker rm -f "$api" "$pg" >/dev/null 2>&1 || true
  docker volume rm "$sock" "$db" "$profile" >/dev/null 2>&1 || true
  exit "$rc"
}
trap cleanup EXIT
trap 'exit 130' INT TERM
git archive "$CANDIDATE_SHA" product/lesson-registration-next | tar -x -C "$src"
product="$src/product/lesson-registration-next"
mkdir -p "$product/backend/devtools"
cp .qa/fixture-wire/fixture_load_wire.py "$product/backend/devtools/fixture_load_wire.py"
cp .qa/fixture-wire/fixture_browser_port.py "$product/backend/devtools/fixture_browser_port.py"
# Build has dependency download only. Runtime is --network none; no secret mounts/arguments.
docker build --file .qa/fixture-wire/Dockerfile.browser-mixed --tag "$img" "$product"
pg_pin=postgres@sha256:00bac32e99d4924150fa2a55aa5ae7ef0cea493b04f9484af55219ca20152a57
docker pull "$pg_pin"
pg_image="$(docker image inspect "$pg_pin" --format '{{.Id}}')"
docker image inspect "$pg_pin" --format '{{json .RepoDigests}}' > "$art/postgres-digests.json"
docker run --rm --network none "$pg_image" postgres --version > "$art/postgres-version.txt"
grep -Eq 'PostgreSQL\) 17\.12([[:space:]]|$)' "$art/postgres-version.txt"
docker image inspect "$img" --format '{{.Id}}' > "$art/runner-image-id.txt"
restart_pg() {
  docker rm -f "$pg" >/dev/null 2>&1 || true
  docker volume rm "$sock" "$db" "$profile" >/dev/null 2>&1 || true
docker volume create "$sock" >/dev/null
docker volume create "$db" >/dev/null
docker volume create "$profile" >/dev/null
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
}
create_fixture() {
  local out="$1"; shift
  chmod 0777 "$out"
  docker create --name "$api" --network none --cpus 2.5 --memory 2560m --pids-limit 512 \
    --user 10001:10001 --init --read-only --cap-drop ALL --security-opt no-new-privileges:true \
    --tmpfs /tmp:rw,noexec,nosuid,size=256m,mode=1777 \
    --mount "type=volume,source=$profile,target=/var/lib/chajayou/browser-profiles" \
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
      # Actual PostgreSQL cgroup charged memory and CPU, not Docker's cache-subtracted display.
      data=$(docker exec "$pg" cat /sys/fs/cgroup/memory.current /sys/fs/cgroup/memory.max /sys/fs/cgroup/pids.current /sys/fs/cgroup/pids.max /sys/fs/cgroup/cpu.stat 2>/dev/null) || data=""
      if test -n "$data"; then
        python3 - "$art/pg-cgroup-stats.jsonl" "$art/resource-stop.txt" "$data" <<'PY'
import json,sys,time
from pathlib import Path
path,stop=map(Path,sys.argv[1:3])
lines=sys.argv[3].splitlines()
memory,mem_max,pids,pid_max=map(int,lines[:4])
cpu=dict((k,int(v)) for k,v in (line.split() for line in lines[4:]))
usage,throttled=cpu["usage_usec"],cpu.get("throttled_usec",0)
now=time.time()
row={"epoch_s":now,"memory_bytes":memory,"memory_max":mem_max,"memory_pct":100*memory/mem_max,
     "pids":pids,"pids_max":pid_max,"cpu_usage_usec":usage,"cpu_throttled_usec":throttled,"cpu_quota":1,
     "cpu_pct":None,"cpu_over90_count":0}
if path.exists() and path.stat().st_size:
    prior=json.loads(path.read_text().splitlines()[-1])
    row["cpu_pct"]=(usage-prior["cpu_usage_usec"])/1e6/(now-prior["epoch_s"])/1*100
    row["cpu_over90_count"]=prior["cpu_over90_count"]+1 if row["cpu_pct"]>=90 else 0
if row["memory_pct"]>=80 or 100*pids/pid_max>=80 or row["cpu_over90_count"]>=2:
    stop.write_text("postgres cgroup resource guard")
with path.open("a") as out:out.write(json.dumps(row)+"\n")
PY
      fi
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
printf 'api+driver+browser=network-none\npostgres=network-none\napi_cpus=2.5\npg_cpus=1\napi_memory=2.5GiB\npg_memory=1GiB\napi_pids=512\nworker_admission=2\nheaded=false\ninit=true\n' > "$root_art/isolation.txt"
restart_pg
art="$root_art/stage150"
mkdir "$art"
gate="$PWD/.qa/fixture-wire/previous-stage-summary.json"
test "$(sha256sum "$gate" | cut -d' ' -f1)" = a4d966ad8fb5f29632c84a3a827120c548a25d447b65d649378dfcfd4f74c03c
create_fixture "$art" --mount "type=bind,source=$gate,target=/gate/summary.json,readonly" "$img" --stage 150 --previous-summary /gate/summary.json --seed 20270101 --ramp-sec 120 --warm-up-sec 240 --measure-sec 600 --drain-sec 360 --fixture-target-sec .05 --artifact-dir /artifacts
run_fixture 3600s
python3 - "$art" "$CANDIDATE_SHA" <<'PY'
import json,sys,statistics,math
from pathlib import Path
p=Path(sys.argv[1]);d=json.loads((p/"summary.json").read_text());assert d["candidate_sha"]==sys.argv[2] and d["verdict"]=="PASS_STAGE150_FIXTURE" and not d["stop_reasons"]
assert d["completed"]==d["sessions"] and d["actual_external_calls"]==d["actual_model_calls"]==d["mock_remaining"]==d["duplicate_claims"]==d["drops"]==0
assert d["actual_browser_jobs"]>0 and d["profile_cleanup"] is True and d["residual_browser_processes"]==0 and d["peak_browser_contexts"]<=2
assert all(v["p95_ms"]<=2000 and v["p99_ms"]<=5000 and v["success_rate"]>=.99 for v in d["routes"].values())
a=d["driver_started_epoch_s"]+d["measured_start_s"];b=d["driver_started_epoch_s"]+d["measured_end_s"]
jobs=[json.loads(x) for x in (p/"browser-jobs.jsonl").read_text().splitlines()]
resources=[json.loads(x) for x in (p/"browser-resource.jsonl").read_text().splitlines()]
measured=[x for x in jobs if a<=x["epoch_s"]<=b]
samples=[x for x in resources if a<=x["epoch_s"]<=b]
assert measured and samples and all(x["success"] for x in jobs)
def pct(values,p):
    return sorted(values)[math.ceil(p*len(values))-1] if values else None
def stats(rows,k):
    a=[r[k] for r in rows if r[k] is not None]
    return {"n":len(a),"mean":statistics.mean(a) if a else None,"p50":pct(a,.5),"p95":pct(a,.95),"p99":pct(a,.99)}
result={"jobs":len(measured),"jobs_per_s":len(measured)/600,"by_kind":{},"browser_resource_samples":len(samples),
        "peak_active":max(x["browser_active"] for x in samples),"mean_active":statistics.mean(x["browser_active"] for x in samples),
        "peak_waiting":max(x["browser_waiting"] for x in samples),"deferred":d["admission_final"]["browser_admission_deferred"],
        "peak_pid_pct":max(100*x["pids_current"]/x["pids_max"] for x in samples),
        "peak_memory_pct":max(100*x["mem_current"]/x["mem_max"] for x in samples),
        "peak_cpu_pct":max(x["cpu_pct_of_quota"] for x in samples if x["cpu_pct_of_quota"] is not None)}
for k in sorted({x["kind"] for x in measured}):
    rows=[x for x in measured if x["kind"]==k]
    result["by_kind"][k]={v:stats(rows,v) for v in ("queue_s","launch_s","login_wait_s","processing_s","cleanup_s","occupancy_s")}
pg=[json.loads(x) for x in (p/"pg-cgroup-stats.jsonl").read_text().splitlines()]
pgm=[x for x in pg if a<=x["epoch_s"]<=b]
assert len(pgm)>=10
result["pg_peak_cpu_pct"]=max(x["cpu_pct"] for x in pgm if x["cpu_pct"] is not None)
result["pg_peak_memory_pct"]=max(x["memory_pct"] for x in pgm)
result["pg_peak_pid_pct"]=max(100*x["pids"]/x["pids_max"] for x in pgm)
(p/"browser-mixed-summary.json").write_text(json.dumps(result,indent=2))
# Any deferred work or resource pressure blocks larger stage, not an external replay.
assert result["deferred"]==0 and result["peak_pid_pct"]<80 and result["peak_memory_pct"]<80 and result["pg_peak_cpu_pct"]<80 and result["pg_peak_memory_pct"]<80 and result["pg_peak_pid_pct"]<80 and not (p/"resource-stop.txt").exists()
print(json.dumps({"scope":"synthetic headless browser stage150 summary","verdict":d["verdict"],"completed":d["completed"],"sessions":d["sessions"],"route_stats":d["routes"],"browser":result},separators=(",",":")))
PY
