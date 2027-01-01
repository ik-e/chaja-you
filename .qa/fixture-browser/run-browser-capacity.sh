#!/usr/bin/env bash
set -Eeuo pipefail
test "${GITHUB_ACTIONS:-}" = true
test "${RUNNER_OS:-}" = Linux
test "${GITHUB_REF:-}" = refs/heads/qa/r01-fixture-browser-capacity-20270101
test "${CANDIDATE_SHA:-}" = 1f2b35fde801c98ba2f32179d11f5f7136fa8887
test "$(git rev-parse HEAD^)" = "$CANDIDATE_SHA"
nonce="qa-browser-${GITHUB_RUN_ID}-${GITHUB_RUN_ATTEMPT}"
[[ "$nonce" =~ ^qa-browser-[0-9]+-[0-9]+$ ]]
container="$nonce-context"; profile="$nonce-profiles"; img="allio-browser-fixture:$nonce"
art="$RUNNER_TEMP/allio-browser-artifacts"
src="$(mktemp -d "$RUNNER_TEMP/allio-browser-source.XXXXXX")"
cleanup() {
  local rc=$?
  docker rm -f "$container" >/dev/null 2>&1 || true
  docker volume rm "$profile" >/dev/null 2>&1 || true
  exit "$rc"
}
trap cleanup EXIT
trap 'exit 130' INT TERM
git archive "$CANDIDATE_SHA" product/lesson-registration-next | tar -x -C "$src"
product="$src/product/lesson-registration-next"
mkdir -p "$product/backend/devtools"
cp .qa/fixture-browser/fixture_browser_capacity.py "$product/backend/devtools/"
docker build --file .qa/fixture-browser/Dockerfile.browser-fixture --tag "$img" "$product"
docker image inspect "$img" --format '{{.Id}}' > "$art/runner-image-id.txt"
docker volume create "$profile" >/dev/null
# Only this synthetic artifact dir is writable to fixture uid10001. No credential mounts.
chmod 0777 "$art"
docker create --name "$container" --network none --cpus 2 --memory 2g --pids-limit 512 \
  --user 10001:10001 --read-only --cap-drop ALL --security-opt no-new-privileges:true \
  --tmpfs /tmp:rw,noexec,nosuid,size=128m,mode=1777 \
  --mount "type=volume,source=$profile,target=/var/lib/chajayou/browser-profiles" \
  --mount "type=bind,source=$art,target=/artifacts" \
  -e CHAJA_BROWSER_FIXTURE=1 -e "CHAJA_FIXTURE_CANDIDATE_SHA=$CANDIDATE_SHA" "$img" >/dev/null
test "$(docker inspect "$container" --format '{{.HostConfig.NetworkMode}}')" = none
printf 'network=none\ncpus=2\nmemory=2GiB\npids=512\nuid=10001\nread_only=true\nmode=headed_Xvfb\n' > "$art/isolation.txt"
timeout --signal=TERM --kill-after=15s 900s docker start -a "$container"
test "$(docker inspect "$container" --format '{{.State.ExitCode}}')" = 0
python3 - "$art/browser-capacity.json" <<'PY'
import json,sys
d=json.load(open(sys.argv[1]))
assert d["candidate_sha"]=="1f2b35fde801c98ba2f32179d11f5f7136fa8887"
assert d["actual_model_calls"]==d["external_calls"]==0
assert d["last_passed_contexts"]>=1
assert all(x["cleanup_process_leak"]==0 and x["fixture_profile_cleanup"] for x in d["stages"] if not x["stop_reasons"])
print("Measured last passed contexts:",d["last_passed_contexts"],"; stopped at:",d["stopped_at_contexts"])
PY
