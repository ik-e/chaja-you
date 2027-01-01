#!/usr/bin/env bash
set -Eeuo pipefail
test "${GITHUB_ACTIONS:-}" = true
test "${RUNNER_OS:-}" = Linux
test "${GITHUB_REF:-}" = refs/heads/qa/r01-fixture-w01-comparison-v3-20270101
test "${CANDIDATE_SHA:-}" = 1f2b35fde801c98ba2f32179d11f5f7136fa8887
test "$(git rev-parse HEAD^)" = "$CANDIDATE_SHA"
nonce="qa-w01-${GITHUB_RUN_ID}-${GITHUB_RUN_ATTEMPT}"
[[ "$nonce" =~ ^qa-w01-[0-9]+-[0-9]+$ ]]
pg="$nonce-pg"; sock="$nonce-socket"; db="$nonce-db"; api="$nonce-api"
art="$RUNNER_TEMP/allio-w01-artifacts"
src="$(mktemp -d "$RUNNER_TEMP/allio-w01-source.XXXXXX")"
cleanup() {
  local rc=$?
  docker rm -f "$api" "$pg" >/dev/null 2>&1 || true
  docker volume rm "$sock" "$db" >/dev/null 2>&1 || true
  exit "$rc"
}
trap cleanup EXIT
trap 'exit 130' INT TERM
patch_file="$PWD/.qa/fixture-wire/w01-candidate.patch"
rel=product/lesson-registration-next/backend/app/services/preparation/service.py
ref=product/lesson-registration-next/backend/app/services/reference/service.py
for variant in baseline_w01 candidate_request_snapshot; do
  mkdir "$src/$variant"
  git archive "$CANDIDATE_SHA" product/lesson-registration-next | tar -x -C "$src/$variant"
  test "$(git hash-object "$src/$variant/$rel")" = c4b5d27204f3e6cfe129caeabb7ef7935c8fd298
  test "$(git hash-object "$src/$variant/$ref")" = a75311974e56bb9e1265d21e318c896ffc9d212f
  if test "$variant" = candidate_request_snapshot; then
    (cd "$src/$variant" && git apply --check "$patch_file" && git apply "$patch_file")
  fi
  sha256sum "$src/$variant/$rel" | awk -v name="$variant" '{ print name, $1 }' >> "$art/variant-sha256.txt"
  sha256sum "$src/$variant/$ref" | awk -v name="$variant-reference" '{ print name, $1 }' >> "$art/variant-sha256.txt"
  product="$src/$variant/product/lesson-registration-next"
  mkdir -p "$product/backend/devtools"
  cp .qa/fixture-wire/{fixture_load_wire.py,fixture_w01_comparison.py} "$product/backend/devtools/"
  docker build --file .qa/fixture-wire/Dockerfile.fixture-wire --tag "allio-w01:$nonce-$variant" "$product"
done
pg_pin=postgres@sha256:00bac32e99d4924150fa2a55aa5ae7ef0cea493b04f9484af55219ca20152a57
docker pull "$pg_pin"
pg_image="$(docker image inspect "$pg_pin" --format '{{.Id}}')"
docker image inspect "$pg_pin" --format '{{json .RepoDigests}}' > "$art/postgres-digest.txt"
docker run --rm --network none "$pg_image" postgres --version > "$art/postgres-version.txt"
grep -Eq 'PostgreSQL\) 17\.12([[:space:]]|$)' "$art/postgres-version.txt"
docker volume create "$sock" >/dev/null
docker volume create "$db" >/dev/null
docker run -d --name "$pg" --network none --cpus 1 --memory 1g --pids-limit 128 \
  --mount "type=volume,source=$sock,target=/var/run/postgresql" \
  --mount "type=volume,source=$db,target=/var/lib/postgresql/data" \
  -e POSTGRES_USER=fixture -e POSTGRES_DB=allio_fixture_admin -e POSTGRES_PASSWORD=fixture-only "$pg_image" >/dev/null
for i in $(seq 1 60); do
  if docker exec "$pg" pg_isready -q -h /var/run/postgresql -U fixture -d allio_fixture_admin; then break; fi
  test "$i" -lt 60 || exit 1
  sleep 2
done
test "$(docker inspect "$pg" --format '{{.HostConfig.NetworkMode}}')" = none
# Targeted product regressions in the candidate overlay, no network, no real accounts.
reg="$art/regression"
mkdir "$reg"
timeout --signal=TERM --kill-after=10s 300s docker run --rm --network none --cpus 2 --memory 2g --pids-limit 256 \
  --mount "type=bind,source=$reg,target=/artifacts" \
  --entrypoint /qa/repo/product/lesson-registration-next/backend/.venv/bin/python "allio-w01:$nonce-candidate_request_snapshot" -m pytest -q \
  tests/r03/test_preparation.py tests/r03/test_applied_write.py tests/r03/test_work_admission.py \
  tests/r03/test_observed_update.py tests/r03/test_soomgo_quote_service_flow.py tests/test_backend_user_flow.py \
  --junitxml=/artifacts/targeted.xml
python3 - "$reg/targeted.xml" "$art/targeted-regression.json" <<'PY'
from pathlib import Path
import xml.etree.ElementTree as ET
import sys,json
root=ET.parse(sys.argv[1]).getroot()
suites=[root] if root.tag=="testsuite" else list(root.findall("testsuite"))
d={k:sum(int(s.attrib.get(k,0)) for s in suites) for k in ("tests","failures","errors","skipped")}
Path(sys.argv[2]).write_text(json.dumps(d,indent=2),encoding="utf8")
assert d["tests"]>0 and d["failures"]==d["errors"]==0
PY
# 3 paired repeats; order AB, BA, AB to reduce systematic timing bias.
for rep in 1 2 3; do
  order=(baseline_w01 candidate_request_snapshot)
  if test "$rep" = 2; then order=(candidate_request_snapshot baseline_w01); fi
  for variant in "${order[@]}"; do
    out="$art/$variant-$rep"
    mkdir "$out"
    docker create --name "$api" --network none --cpus 2 --memory 2g --pids-limit 256 \
      --mount "type=volume,source=$sock,target=/var/run/postgresql" \
      --mount "type=bind,source=$out,target=/artifacts" \
      -e CHAJA_FIXTURE_LOAD_WIRE=1 -e "CHAJA_FIXTURE_CANDIDATE_SHA=$CANDIDATE_SHA" \
      -e "CHAJA_FIXTURE_VARIANT=$variant" \
      -e "CHAJA_FIXTURE_DB_DSN=host=/var/run/postgresql user=fixture password=fixture-only dbname=allio_fixture_admin" \
      --entrypoint /qa/repo/product/lesson-registration-next/backend/.venv/bin/python "allio-w01:$nonce-$variant" -m devtools.fixture_w01_comparison >/dev/null
    test "$(docker inspect "$api" --format '{{.HostConfig.NetworkMode}}')" = none
    status=0
    timeout --signal=TERM --kill-after=10s 180s docker start -a "$api" || status=$?
    if test -f "$out/w01-comparison.json"; then cp "$out/w01-comparison.json" "$art/$variant-$rep.json"; fi
    test "$status" = 0
    test "$(docker inspect "$api" --format '{{.State.ExitCode}}')" = 0
    docker rm "$api" >/dev/null
  done
done
python3 - "$art" <<'PY'
from pathlib import Path
import json,sys,statistics
p=Path(sys.argv[1])
variants=("baseline_w01","candidate_request_snapshot")
records={}
for v in variants:
    records[v]=[json.loads((p/f"{v}-{rep}.json").read_text()) for rep in (1,2,3)]
    assert all(d["variant"]==v and d["candidate_sha"]=="1f2b35fde801c98ba2f32179d11f5f7136fa8887" and not d["failure"] and d["concurrency"]==d["success"]==20 and d["actual_model_calls"]==d["external_calls"]==d["duplicate_claims"]==d["mock_remaining"]==0 and d["mock_write_claims"]==d["mock_confirmed"]==6 for d in records[v])
def summary(v):
    r=records[v]
    return {"p95_ms":statistics.median(x["p95_ms"] for x in r),"p99_ms":statistics.median(x["p99_ms"] for x in r),
            "connect_calls":statistics.median(x["module_sql_histograms"]["db_query_duration_seconds/connect"]["calls"] for x in r),
            "select_calls":statistics.median(x["module_sql_histograms"]["db_query_duration_seconds/select"]["calls"] for x in r),
            "elapsed_s":statistics.median(x["elapsed_s"] for x in r)}
a,b=map(summary,variants)
dr=1-b["connect_calls"]/a["connect_calls"];sr=1-b["select_calls"]/a["select_calls"]
gate=(dr>=.30 and sr>=.15 and b["p95_ms"]<=2000 and b["p99_ms"]<=5000 and b["p95_ms"]<=a["p95_ms"]*1.1)
result={"base_sha":"1f2b35fde801c98ba2f32179d11f5f7136fa8887","scope":"QA-only W01 request-local cache overlay; not deployed",
        "repetitions":3,"concurrency":20,"requests_total":120,"all_semantic_outcomes_verified":True,
        "baseline":a,"candidate":b,"connect_reduction":dr,"select_reduction":sr,"performance_gate":gate}
(p/"comparison-summary.json").write_text(json.dumps(result,indent=2),encoding="utf8")
assert gate, "candidate performance gate failed"
print("Paired W01 candidate comparison passed safety and narrow performance gate; not deployed.")
PY
