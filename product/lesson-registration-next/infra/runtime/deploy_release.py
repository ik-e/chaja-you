#!/usr/bin/env python3
"""Digest-pinned dev rollout with work fencing, client/API release matching and rollback."""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
import tempfile
import time
from pathlib import Path

try:
    import fcntl
except ImportError:  # The host adapter is Linux-only; validation helpers remain portable.
    fcntl = None

ROOT = Path("/opt/chaja-you")
STATE = Path("/var/lib/chaja-you-dev")
COMPOSE = ROOT / "compose.dev.yaml"
API_RE = re.compile(r"^([0-9]{12}\.dkr\.ecr\.[a-z0-9-]+\.amazonaws\.com/[a-z0-9._/-]+)@sha256:[a-f0-9]{64}$")
RELEASE_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,79}$")


def run(args: list[str], *, check: bool = True, env: dict | None = None) -> subprocess.CompletedProcess:
    return subprocess.run(args, check=check, env=env, stdin=subprocess.DEVNULL,
                          stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
                          timeout=180, shell=False)


def compose(api: str, worker: str, *args: str, check: bool = True, env: dict | None = None):
    compose_env = os.environ.copy()
    if env is not None:
        compose_env.update(env)
    compose_env["API_IMAGE"] = api
    compose_env["BROWSER_WORKER_IMAGE"] = worker
    return run(["docker", "compose", "-f", str(COMPOSE), *args], check=check, env=compose_env)


def write_json(path: Path, value: dict) -> None:
    path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    fd, name = tempfile.mkstemp(prefix="." + path.name + ".", suffix=".tmp", dir=path.parent)
    temp = Path(name)
    try:
        os.fchmod(fd, 0o600)
        with os.fdopen(fd, "w", encoding="utf-8") as stream:
            json.dump(value, stream, sort_keys=True, separators=(",", ":"))
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temp, path)
    finally:
        temp.unlink(missing_ok=True)


def write_release_env(release_id: str) -> None:
    path = Path("/run/chaja-you-dev/release.env")
    path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    temp = path.with_suffix(".tmp")
    fd = os.open(temp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w", encoding="ascii") as stream:
        stream.write(f"APP_RELEASE_ID={release_id}\n")
        stream.flush()
        os.fsync(stream.fileno())
    os.replace(temp, path)


def healthy(api: str, worker: str, release_id: str, *, timeout: int = 180) -> bool:
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        try:
            output = compose(api, worker, "ps", "--format", "json").stdout
            healthy_count = output.count('"Health":"healthy"')
            if healthy_count >= 3:
                import urllib.request

                with urllib.request.urlopen("http://127.0.0.1:8000/health", timeout=3) as response:
                    if response.headers.get("X-Deployment-Release") == release_id:
                        return True
        except Exception:
            pass
        time.sleep(3)
    return False


def pull_images(api: str, worker: str) -> None:
    repository = API_RE.fullmatch(api).group(1)
    registry = repository.split("/", 1)[0]
    # The exact digest-pinned ECR registry determines the region even when
    # the fixed SSM document did not export the host's runtime.env.
    region = registry.split(".")[3]
    if os.environ.get("AWS_REGION") not in (None, "", region):
        raise RuntimeError("AWS region differs from the pinned image repository")
    with tempfile.TemporaryDirectory(prefix="docker-auth-", dir="/run/chaja-you-dev") as docker_config:
        os.chmod(docker_config, 0o700)
        env = {**os.environ, "DOCKER_CONFIG": docker_config}
        token = run(["aws", "ecr", "get-login-password", "--region", region]).stdout
        if not token:
            raise RuntimeError("ECR authorization was not returned")
        login = subprocess.run(
            ["docker", "login", "--username", "AWS", "--password-stdin", registry],
            input=token, check=False, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
            timeout=30, shell=False, env=env, text=True,
        )
        if login.returncode != 0:
            raise RuntimeError("ECR login failed")
        compose(api, worker, "pull", env=env)


def validate_pair(api: str, worker: str, repository: str) -> bool:
    api_match = API_RE.fullmatch(api)
    worker_match = API_RE.fullmatch(worker)
    return bool(api_match and worker_match and api_match.group(1) == repository
                and worker_match.group(1) == repository)


def _load(path: Path) -> dict | None:
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return None
    if not isinstance(value, dict):
        raise RuntimeError("release state is invalid; inspect host before retry")
    return value


def _record(phase: str, release_id: str, api: str, worker: str, previous: dict | None, detail: str = "") -> None:
    write_json(STATE / "release.json", {
        "phase": phase, "release_id": release_id, "api_image": api,
        "worker_image": worker, "previous": previous, "detail": detail,
    })


def _start_pair(value: dict) -> None:
    write_release_env(value["release_id"])
    compose(value["api_image"], value["worker_image"], "up", "-d", "--remove-orphans")
    if not healthy(value["api_image"], value["worker_image"], value["release_id"]):
        raise RuntimeError("release health check failed")


def _restore(previous: dict | None, candidate: dict, *, reason: str) -> int:
    try:
        run(["systemctl", "stop", "chaja-caddy.service"])
    except Exception:
        _record("rollback_unresolved", candidate["release_id"], candidate["api_image"],
                candidate["worker_image"], previous, "INGRESS_FENCE_FAILED")
        return 8
    if previous is None:
        compose(candidate["api_image"], candidate["worker_image"], "stop", check=False)
        _record("rollback_unavailable", candidate["release_id"], candidate["api_image"],
                candidate["worker_image"], None, "NO_PREVIOUS_RELEASE")
        return 7
    try:
        _start_pair(previous)
        run(["systemctl", "start", "chaja-caddy.service"])
        write_json(STATE / "active.json", previous)
        _record("rolled_back", candidate["release_id"], candidate["api_image"],
                candidate["worker_image"], previous, reason)
        return 6
    except Exception:
        _record("rollback_unresolved", candidate["release_id"], candidate["api_image"],
                candidate["worker_image"], previous, "RECONCILE_HOST_BEFORE_RETRY")
        return 8


def _configured_google_client_id() -> str | None:
    path = Path("/run/chaja-you-dev/api.env")
    try:
        for line in path.read_text(encoding="ascii").splitlines():
            if line.startswith("GOOGLE_CLIENT_ID="):
                return line.partition("=")[2]
    except OSError:
        return None
    return None


def _deploy(candidate: dict, expected_google_client_id: str | None) -> int:
    prior_journal = _load(STATE / "release.json")
    if prior_journal and prior_journal.get("phase") not in {"complete", "rolled_back"}:
        print("previous release outcome is unresolved; reconcile before retry", file=sys.stderr)
        return 4
    previous = _load(STATE / "active.json")
    if expected_google_client_id is not None and _configured_google_client_id() != expected_google_client_id:
        print("frontend and API Google client IDs differ; deployment blocked", file=sys.stderr)
        return 2
    if previous == candidate:
        return 0
    if previous and not validate_pair(previous.get("api_image", ""), previous.get("worker_image", ""),
                                     os.environ.get("EXPECTED_IMAGE_REPOSITORY", "")):
        print("active release manifest is invalid; reconcile host", file=sys.stderr)
        return 4
    _record("planned", candidate["release_id"], candidate["api_image"], candidate["worker_image"], previous)
    try:
        # Stop ingress first, then stop the process that admits new work. Durable W02/W03 work is checked below.
        run(["systemctl", "stop", "chaja-caddy.service"])
        if previous:
            compose(previous["api_image"], previous["worker_image"], "stop", "--timeout", "30", "api")
            gate = compose(previous["api_image"], previous["worker_image"], "run", "--rm", "--no-deps",
                           "api", "uv", "run", "--locked", "--no-dev", "python", "-m",
                           "app.adapters.postgres.release_gate", check=False)
            if gate.returncode != 0:
                return _restore(previous, candidate, reason="ACTIVE_WORK_BLOCKED")
        # Compose resolves every service env_file even for pull/migration.
        # Write the candidate release marker after the work fence and before
        # the first Compose invocation; rollback restores the previous marker.
        write_release_env(candidate["release_id"])
        pull_images(candidate["api_image"], candidate["worker_image"])
        compose(candidate["api_image"], candidate["worker_image"], "--profile", "maintenance",
                "run", "--rm", "--no-deps", "migration")
        compose(candidate["api_image"], candidate["worker_image"], "up", "-d", "--remove-orphans")
        if not healthy(candidate["api_image"], candidate["worker_image"], candidate["release_id"]):
            raise RuntimeError("candidate release did not become ready")
        run(["systemctl", "start", "chaja-caddy.service"])
        write_json(STATE / "active.json", candidate)
        _record("complete", candidate["release_id"], candidate["api_image"],
                candidate["worker_image"], previous)
        return 0
    except Exception:
        return _restore(previous, candidate, reason="CANDIDATE_FAILED")


def _rollback() -> int:
    journal = _load(STATE / "release.json")
    if not journal or not isinstance(journal.get("previous"), (dict, type(None))):
        print("no rollback manifest is available", file=sys.stderr)
        return 7
    candidate = {key: journal.get(key) for key in ("release_id", "api_image", "worker_image")}
    try:
        run(["systemctl", "stop", "chaja-caddy.service"])
        return _restore(journal["previous"], candidate, reason="WORKFLOW_ROLLBACK")
    except Exception:
        _record("rollback_unresolved", candidate["release_id"], candidate["api_image"],
                candidate["worker_image"], journal["previous"], "RECONCILE_HOST_BEFORE_RETRY")
        return 8


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--operation", choices=("deploy", "rollback"), required=True)
    parser.add_argument("--release-id")
    parser.add_argument("--api-image")
    parser.add_argument("--browser-worker-image")
    parser.add_argument("--google-client-id")
    args = parser.parse_args()
    if fcntl is None:
        print("host release requires Linux file locking", file=sys.stderr)
        return 3
    if args.operation == "deploy":
        repository = os.environ.get("EXPECTED_IMAGE_REPOSITORY", "")
        if (not args.release_id or not RELEASE_RE.fullmatch(args.release_id) or not repository
                or not args.api_image or not args.browser_worker_image
                or not args.google_client_id
                or not re.fullmatch(r"[A-Za-z0-9._-]+\.apps\.googleusercontent\.com", args.google_client_id)
                or not validate_pair(args.api_image, args.browser_worker_image, repository)):
            print("invalid release manifest", file=sys.stderr)
            return 2
        candidate = {"release_id": args.release_id, "api_image": args.api_image,
                     "worker_image": args.browser_worker_image}
    else:
        candidate = None
    STATE.mkdir(mode=0o700, parents=True, exist_ok=True)
    with open(STATE / "release.lock", "a+b") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            print("another release or rollback is running", file=sys.stderr)
            return 3
        if args.operation == "rollback":
            return _rollback()
        return _deploy(candidate, args.google_client_id)


if __name__ == "__main__":
    raise SystemExit(main())
