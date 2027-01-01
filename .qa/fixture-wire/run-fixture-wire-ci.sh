#!/usr/bin/env bash
set -Eeuo pipefail
# This script runs only on the authorized GitHub-hosted QA job.
test "${GITHUB_ACTIONS:-}" = true
test "${RUNNER_OS:-}" = Linux
test "${GITHUB_REF:-}" = refs/heads/qa/r01-fixture-stage1000-pg2-20270102
test "${CANDIDATE_SHA:-}" = c9cc1bf19180bc1f415f8a29b7ee20fe0531d3f7
test "$(git rev-parse HEAD^)" = "$CANDIDATE_SHA"
nonce="qa-wire-${GITHUB_RUN_ID}-${GITHUB_RUN_ATTEMPT}"
[[ "$nonce" =~ ^qa-wire-[0-9]+-[0-9]+$ ]]
pg="$nonce-pg"
sock="$nonce-socket"
db="$nonce-db"
api="$nonce-api"
img="allio-wire-smoke:$nonce"
root_art="$RUNNER_TEMP/allio-smoke-artifacts"
art="$root_art"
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
restart_pg() {
  docker rm -f "$pg" >/dev/null 2>&1 || true
  docker volume rm "$sock" "$db" >/dev/null 2>&1 || true
docker volume create "$sock" >/dev/null
docker volume create "$db" >/dev/null
docker run -d --name "$pg" --network none --cpus 2 --memory 1g --pids-limit 128 \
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
     "pids":pids,"pids_max":pid_max,"cpu_usage_usec":usage,"cpu_throttled_usec":throttled,"cpu_quota":2,
     "cpu_pct":None,"cpu_over90_count":0}
if path.exists() and path.stat().st_size:
    prior=json.loads(path.read_text().splitlines()[-1])
    row["cpu_pct"]=(usage-prior["cpu_usage_usec"])/1e6/(now-prior["epoch_s"])/2*100
    row["cpu_over90_count"]=prior["cpu_over90_count"]+1 if row["cpu_pct"]>=90 else 0
if row["memory_pct"]>=80 or 100*pids/pid_max>=80 or row["cpu_over90_count"]>=2:
    stop.write_text("postgres cgroup resource guard")
with path.open("a") as out:out.write(json.dumps(row)+"\n")
PY
      fi
      python3 - "$art/host-stats.jsonl" <<'PY'
import json,sys,time
from pathlib import Path
p=Path(sys.argv[1]);stat=list(map(int,Path("/proc/stat").read_text().splitlines()[0].split()[1:9]))
total=sum(stat);idle=stat[3]+stat[4]
m={x.split(":",1)[0]:int(x.split()[1]) for x in Path("/proc/meminfo").read_text().splitlines() if x.startswith(("MemTotal:","MemAvailable:"))}
row={"epoch_s":time.time(),"cpu_total":total,"cpu_idle":idle,"cpu_pct":None,"memory_available_kib":m["MemAvailable"],"memory_total_kib":m["MemTotal"]}
if p.exists() and p.stat().st_size:
    prev=json.loads(p.read_text().splitlines()[-1]);dt=total-prev["cpu_total"]
    if dt>0:row["cpu_pct"]=100*(1-(idle-prev["cpu_idle"])/dt)
    if (row["cpu_pct"] is not None and row["cpu_pct"]>=90 and prev.get("cpu_pct") is not None and prev["cpu_pct"]>=90) or row["memory_available_kib"]/row["memory_total_kib"]<.15:
        guard=p.parent/"resource-stop.txt"
        if not guard.exists():guard.write_text("runner host resource guard")
with p.open("a") as out:out.write(json.dumps(row)+"\n")
PY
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
printf 'api=none\npostgres=none\napi_cpus=2\npg_cpus=2\napi_memory=2GiB\npg_memory=1GiB\n' > "$root_art/isolation.txt"
restart_pg
art="$root_art/stage1000"
mkdir "$art"
gate="$PWD/.qa/fixture-wire/previous-stage-summary.json"
test "$(sha256sum "$gate" | cut -d' ' -f1)" = 8cfa0bc56438717648f039c7b60558d3e4edd73e3f3526376b87c86d418900cd
create_fixture "$art" --mount "type=bind,source=$gate,target=/gate/summary.json,readonly" "$img" --stage 1000 --previous-summary /gate/summary.json --seed 20270101 --ramp-sec 120 --warm-up-sec 240 --measure-sec 600 --drain-sec 360 --fixture-target-sec .05 --artifact-dir /artifacts
run_fixture 2400s
python3 - "$art" "$CANDIDATE_SHA" <<'PY'
import json,sys
from pathlib import Path
p=Path(sys.argv[1]);d=json.loads((p/"summary.json").read_text())
assert d["candidate_sha"]==sys.argv[2] and d["stage"]=="1000" and d["verdict"]=="PASS_STAGE1000_FIXTURE" and not d["stop_reasons"]
assert d["actual_external_calls"]==d["actual_model_calls"]==d["mock_remaining"]==d["duplicate_claims"]==d["drops"]==0
assert d["completed"]==d["sessions"]
assert d["effect_terminal_p95_s"]<=300 and d["queue_observed_upper_p95_s"]<=30
assert all(d["measured_agency_mix"].values()) and all(v["p95_ms"]<=2000 and v["p99_ms"]<=5000 and v["success_rate"]>=.99 for v in d["routes"].values())
a=d["driver_started_epoch_s"]+d["measured_start_s"];b=d["driver_started_epoch_s"]+d["measured_end_s"]
rows=[r for line in (p/"pg-cgroup-stats.jsonl").read_text().splitlines() if line for r in [json.loads(line)] if a<=r["epoch_s"]<=b]
peak_cpu=max((r["cpu_pct"] for r in rows if r["cpu_pct"] is not None),default=999);peak_mem=max((r["memory_pct"] for r in rows),default=999)
peak_pid=max((100*r["pids"]/r["pids_max"] for r in rows),default=999)
gate=len(rows)>=10 and peak_cpu<80 and peak_mem<80 and peak_pid<80 and not (p/"resource-stop.txt").exists()
result={"stage":"1000","postgres_quota_cpu":2,"pg_samples":len(rows),"pg_peak_cpu_pct":peak_cpu,"pg_peak_memory_pct":peak_mem,"pg_peak_pid_pct":peak_pid,"pg_headroom_gate":gate}
host=[json.loads(l) for l in (p/"host-stats.jsonl").read_text().splitlines() if l]
hm=[x for x in host if a<=x["epoch_s"]<=b]
assert len(hm)>=10
result["host_peak_cpu_pct"]=max(x["cpu_pct"] for x in hm if x["cpu_pct"] is not None)
result["host_min_free_memory_pct"]=min(100*x["memory_available_kib"]/x["memory_total_kib"] for x in hm)
result["host_samples"]=len(hm)
(p/"pg-resource-gate.json").write_text(json.dumps(result,indent=2))
print(json.dumps(result))
assert gate,"PostgreSQL resource headroom gate failed"
PY
