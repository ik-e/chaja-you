#!/usr/bin/env python3
"""Install a digest-pinned API and Browser Worker release with fail-closed rollback."""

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
except ImportError:  # Windows can run the pure validation helpers, but not host releases.
    fcntl = None

ROOT = Path("/opt/chaja-you")
STATE = Path("/var/lib/chaja-you-dev")
COMPOSE = ROOT / "compose.dev.yaml"
API_RE = re.compile(r"^([0-9]{12}\.dkr\.ecr\.[a-z0-9-]+\.amazonaws\.com/[a-z0-9._/-]+)@sha256:[a-f0-9]{64}$")
RELEASE_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,79}$")


def run(args: list[str], *, check: bool = True, env: dict | None = None) -> subprocess.CompletedProcess:
    return subprocess.run(args, check=check, env=env, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, timeout=120, shell=False)


def compose(api: str, worker: str, *args: str, check: bool = True, env: dict | None = None):
    compose_env = os.environ.copy()
    if env is not None:
        compose_env.update(env)
    compose_env["API_IMAGE"] = api
    compose_env["BROWSER_WORKER_IMAGE"] = worker
    return run(["docker", "compose", "-f", str(COMPOSE), *args], check=check, env=compose_env)


def healthy(api: str, worker: str) -> bool:
    deadline = time.monotonic() + 180
    while time.monotonic() < deadline:
        try:
            ids = compose(api, worker, "ps", "--format", "json").stdout
            if '"Health":"healthy"' in ids and ids.count('"Health":"healthy"') >= 2:
                return True
        except Exception:
            pass
        time.sleep(5)
    return False


def pull_images(api: str, worker: str) -> None:
    repository = API_RE.fullmatch(api).group(1)
    registry = repository.split("/", 1)[0]
    region = os.environ.get("AWS_REGION", "")
    if not region:
        raise RuntimeError("AWS region is not configured")
    with tempfile.TemporaryDirectory(prefix="docker-auth-", dir="/run/chaja-you-dev") as docker_config:
        os.chmod(docker_config, 0o700)
        env = {**os.environ, "DOCKER_CONFIG": docker_config}
        token = run(["aws", "ecr", "get-login-password", "--region", region]).stdout
        if not token:
            raise RuntimeError("ECR authorization was not returned")
        login = subprocess.run(
            ["docker", "login", "--username", "AWS", "--password-stdin", registry],
            input=token,
            check=False,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            timeout=30,
            shell=False,
            env=env,
            text=True,
        )
        if login.returncode != 0:
            raise RuntimeError("ECR login failed")
        compose(api, worker, "pull", env=env)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--release-id", required=True)
    parser.add_argument("--api-image", required=True)
    parser.add_argument("--browser-worker-image", required=True)
    parser.add_argument("--bootstrap", action="store_true")
    args = parser.parse_args()
    repo = os.environ.get("EXPECTED_IMAGE_REPOSITORY", "")
    if (
        not RELEASE_RE.fullmatch(args.release_id)
        or not repo
        or not API_RE.fullmatch(args.api_image)
        or not API_RE.fullmatch(args.browser_worker_image)
    ):
        print("invalid release image", file=sys.stderr)
        return 2
    if API_RE.fullmatch(args.api_image).group(1) != repo or API_RE.fullmatch(args.browser_worker_image).group(1) != repo:
        print("release image is outside the configured repository", file=sys.stderr)
        return 2
    if fcntl is None:
        print("host release requires Linux file locking", file=sys.stderr)
        return 3
    STATE.mkdir(mode=0o700, parents=True, exist_ok=True)
    lock = open(STATE / "release.lock", "a+b")
    try:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        return 3
    journal_path = STATE / "release.json"
    prior = None
    try:
        prior = json.loads(journal_path.read_text())
        if prior.get("phase") not in ("complete", "rolled_back"):
            print("previous release unresolved; reconcile before retry", file=sys.stderr)
            return 4
    except FileNotFoundError:
        pass
    previous = None if prior is None else (prior.get("api_image"), prior.get("worker_image"))
    candidate = (args.api_image, args.browser_worker_image)
    if prior is not None and prior.get("release_id") == args.release_id and previous != candidate:
        print("release id was already used with different images", file=sys.stderr)
        return 2

    def record(phase: str, detail: str = ""):
        tmp = journal_path.with_suffix(".tmp")
        tmp.write_text(json.dumps({"phase": phase, "release_id": args.release_id, "api_image": candidate[0], "worker_image": candidate[1], "detail": detail}, separators=(",", ":")))
        os.chmod(tmp, 0o600)
        os.replace(tmp, journal_path)

    record("planned")
    try:
        run(["systemctl", "restart", "chaja-runtime-config.service"])
        pull_images(*candidate)
        compose(*candidate, "up", "-d", "--remove-orphans")
        record("activated")
        if not healthy(*candidate):
            raise RuntimeError("candidate readiness failed")
        record("complete")
        return 0
    except Exception:
        if previous is None:
            record("rollback_unavailable", "no prior release")
            return 5
        try:
            compose(*previous, "up", "-d", "--remove-orphans")
            if not healthy(*previous):
                raise RuntimeError("rollback readiness failed")
            record("rolled_back", "candidate did not become ready")
            return 6
        except Exception:
            record("rollback_unresolved", "inspect host before retry")
            return 7


if __name__ == "__main__":
    raise SystemExit(main())
