#!/usr/bin/env bash
set -Eeuo pipefail
test "${GITHUB_ACTIONS:-}" = true
test "${RUNNER_OS:-}" = Linux
test "${GITHUB_REF:-}" = refs/heads/qa/r01-fixture-polling-comparison-20270101
test "${CANDIDATE_SHA:-}" = 1f2b35fde801c98ba2f32179d11f5f7136fa8887
test "$(git rev-parse HEAD^)" = "$CANDIDATE_SHA"
nonce="qa-poll-${GITHUB_RUN_ID}-${GITHUB_RUN_ATTEMPT}"
[[ "$nonce" =~ ^qa-poll-[0-9]+-[0-9]+$ ]]
pg="$nonce-pg"; sock="$nonce-socket"; db="$nonce-db"; api="$nonce-api"
art="$RUNNER_TEMP/allio-polling-artifacts"
src="$(mktemp -d "$RUNNER_TEMP/allio-polling-source.XXXXXX")"
cleanup() {
  local rc=$?
  docker rm -f "$api" "$pg" >/dev/null 2>&1 || true
  docker volume rm "$sock" "$db" >/dev/null 2>&1 || true
  exit "$rc"
}
trap cleanup EXIT
trap 'exit 130' INT TERM
patch_file="$PWD/.qa/fixture-wire/polling-candidate.patch"
rel=product/lesson-registration-next/backend/app/services/operations/structure_recovery.py
for variant in baseline_fixed_poll candidate_backoff; do
  mkdir "$src/$variant"
  git archive "$CANDIDATE_SHA" product/lesson-registration-next | tar -x -C "$src/$variant"
  test "$(git hash-object "$src/$variant/$rel")" = 6467a0cfa9fd5346765275496f8e85df3049714a
  if test "$variant" = candidate_backoff; then
    (cd "$src/$variant" && git apply --check "$patch_file" && git apply "$patch_file")
  fi
  sha256sum "$src/$variant/$rel" | awk -v name="$variant" '{ print name, $1 }' >> "$art/variant-sha256.txt"
  product="$src/$variant/product/lesson-registration-next"
  mkdir -p "$product/backend/devtools"
  cp .qa/fixture-wire/{fixture_load_wire.py,fixture_recovery_contention.py} "$product/backend/devtools/"
  docker build --file .qa/fixture-wire/Dockerfile.fixture-wire --tag "allio-poll:$nonce-$variant" "$product"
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
# 3 paired repeats; order AB, BA, AB to reduce systematic timing bias.
for rep in 1 2 3; do
  order=(baseline_fixed_poll candidate_backoff)
  if test "$rep" = 2; then order=(candidate_backoff baseline_fixed_poll); fi
  for variant in "${order[@]}"; do
    out="$art/$variant-$rep"
    mkdir "$out"
    docker create --name "$api" --network none --cpus 2 --memory 2g --pids-limit 256 \
      --mount "type=volume,source=$sock,target=/var/run/postgresql" \
      --mount "type=bind,source=$out,target=/artifacts" \
      -e CHAJA_FIXTURE_LOAD_WIRE=1 -e "CHAJA_FIXTURE_CANDIDATE_SHA=$CANDIDATE_SHA" \
      -e "CHAJA_FIXTURE_VARIANT=$variant" \
      -e "CHAJA_FIXTURE_DB_DSN=host=/var/run/postgresql user=fixture password=fixture-only dbname=allio_fixture_admin" \
      --entrypoint /qa/backend/.venv/bin/python "allio-poll:$nonce-$variant" -m devtools.fixture_recovery_contention >/dev/null
    test "$(docker inspect "$api" --format '{{.HostConfig.NetworkMode}}')" = none
    status=0
    timeout --signal=TERM --kill-after=10s 180s docker start -a "$api" || status=$?
    if test -f "$out/recovery-contention.json"; then cp "$out/recovery-contention.json" "$art/$variant-$rep.json"; fi
    test "$status" = 0
    test "$(docker inspect "$api" --format '{{.State.ExitCode}}')" = 0
    docker rm "$api" >/dev/null
  done
done
python3 - "$art" <<'PY'
from pathlib import Path
import json,sys,statistics
p=Path(sys.argv[1])
variants=("baseline_fixed_poll","candidate_backoff")
records={}
for v in variants:
    records[v]=[json.loads((p/f"{v}-{rep}.json").read_text()) for rep in (1,2,3)]
    assert all(d["variant"]==v and d["candidate_sha"]=="1f2b35fde801c98ba2f32179d11f5f7136fa8887" and not d["failed"] and len(d["cases"])==15 and d["actual_model_calls"]==d["external_calls"]==0 for d in records[v])
def med(v,n,mode,key):
    rows=[next(c for c in d["cases"] if c["followers"]==n and c["representative_mode"]==mode) for d in records[v]]
    if key=="connect": values=[r["sql_metrics"]["connect"]["calls"] for r in rows]
    elif key=="select": values=[r["sql_metrics"]["select"]["calls"] for r in rows]
    elif key=="uow": values=[r["repo_calls"]["uow"]["followers_total"] for r in rows]
    else: values=[r[key] for r in rows]
    return statistics.median(values)
rows=[]
for n in (2,10,25):
    for mode in ("fast","near","slow","failed","unknown"):
        a={k:med(variants[0],n,mode,k) for k in ("connect","select","uow","follower_p95_s","held_followers","confirmed_followers")}
        b={k:med(variants[1],n,mode,k) for k in a}
        rows.append({"followers":n,"mode":mode,"baseline":a,"candidate":b,
                     "connect_reduction":1-b["connect"]/a["connect"],"select_reduction":1-b["select"]/a["select"]})
slow25=next(x for x in rows if x["followers"]==25 and x["mode"]=="slow")
gate=(slow25["connect_reduction"]>=.35 and slow25["select_reduction"]>=.35
      and all(x["candidate"]["follower_p95_s"]<=6.5 for x in rows)
      and all(x["candidate"]["follower_p95_s"]<=x["baseline"]["follower_p95_s"]+.5 for x in rows if x["mode"]=="fast"))
result={"base_sha":"1f2b35fde801c98ba2f32179d11f5f7136fa8887","scope":"isolated QA-only code overlay; not deployed",
        "repetitions":3,"cases_total":90,"all_semantic_outcomes_verified":True,"performance_gate":gate,"rows":rows}
(p/"comparison-summary.json").write_text(json.dumps(result,indent=2),encoding="utf8")
assert gate, "candidate performance gate failed"
print("Paired candidate comparison passed safety and narrow performance gate; not deployed.")
PY
