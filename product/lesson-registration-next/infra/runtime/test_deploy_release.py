"""Offline checks for the actual host release adapter and rollback path."""

import json
import os
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import deploy_release as release

API = "123456789012.dkr.ecr.ap-northeast-2.amazonaws.com/chaja-you-dev@sha256:" + "a" * 64
WORKER = "123456789012.dkr.ecr.ap-northeast-2.amazonaws.com/chaja-you-dev@sha256:" + "b" * 64


class ReleaseHelperTests(unittest.TestCase):
    def test_compose_passes_only_ephemeral_docker_config_to_pull(self):
        with patch.object(release, "run", return_value=SimpleNamespace(stdout="")) as run:
            release.compose(API, WORKER, "pull", env={"DOCKER_CONFIG": "/tmp/docker-auth"})
        environment = run.call_args.kwargs["env"]
        self.assertEqual(environment["DOCKER_CONFIG"], "/tmp/docker-auth")
        self.assertEqual(environment["API_IMAGE"], API)
        self.assertEqual(environment["BROWSER_WORKER_IMAGE"], WORKER)

    def test_ecr_password_is_stdin_only_and_auth_directory_is_temporary(self):
        with tempfile.TemporaryDirectory() as root:
            class TempDir:
                def __enter__(self):
                    return root

                def __exit__(self, *_args):
                    return False

            with (
                patch.dict(os.environ, {"AWS_REGION": "ap-northeast-2"}),
                patch.object(release.tempfile, "TemporaryDirectory", return_value=TempDir()),
                patch.object(release, "run", return_value=SimpleNamespace(stdout="synthetic-token\n")) as aws,
                patch.object(release.subprocess, "run", return_value=SimpleNamespace(returncode=0)) as login,
                patch.object(release, "compose") as compose,
            ):
                release.pull_images(API, WORKER)
            self.assertNotIn("synthetic-token", " ".join(aws.call_args.args[0]))
            self.assertNotIn("synthetic-token", " ".join(login.call_args.args[0]))
            self.assertEqual(login.call_args.kwargs["input"], "synthetic-token\n")
            self.assertEqual(login.call_args.kwargs["env"]["DOCKER_CONFIG"], root)
            compose.assert_called_once()


@unittest.skipIf(release.fcntl is None, "host release locking is Linux-only")
class ReleaseStateTests(unittest.TestCase):
    def run_release(self, root: str, release_id: str, *, healthy, prior=None):
        state = Path(root) / "state"
        state.mkdir()
        journal = state / "release.json"
        if prior is not None:
            journal.write_text(json.dumps(prior), encoding="utf-8")
        with (
            patch.object(release, "STATE", state),
            patch.object(release, "pull_images"),
            patch.object(release, "compose") as compose,
            patch.object(release, "healthy", side_effect=healthy),
            patch.object(release, "run"),
            patch.dict(os.environ, {"EXPECTED_IMAGE_REPOSITORY": API.split("@", 1)[0]}),
            patch("sys.argv", ["deploy_release.py", "--release-id", release_id, "--api-image", API, "--browser-worker-image", WORKER]),
        ):
            result = release.main()
        value = json.loads(journal.read_text(encoding="utf-8"))
        return result, value, compose

    def test_candidate_reaches_healthy_state_and_records_terminal_release(self):
        with tempfile.TemporaryDirectory() as root:
            result, journal, _compose = self.run_release(root, "new-release", healthy=[True])
        self.assertEqual(result, 0)
        self.assertEqual(journal["phase"], "complete")

    def test_unready_candidate_restores_the_previous_pair(self):
        prior = {"phase": "complete", "release_id": "previous", "api_image": API, "worker_image": WORKER}
        candidate_worker = API.rsplit("a", 1)[0] + "c" * 64
        with tempfile.TemporaryDirectory() as root:
            result, journal, compose = self.run_release(
                root,
                "new-release",
                healthy=[False, True],
                prior=prior,
            )
        self.assertEqual(result, 6)
        self.assertEqual(journal["phase"], "rolled_back")
        self.assertGreaterEqual(compose.call_count, 2)

    def test_unresolved_previous_release_blocks_new_deployment(self):
        prior = {"phase": "activated", "release_id": "previous", "api_image": API, "worker_image": WORKER}
        with tempfile.TemporaryDirectory() as root:
            result, journal, compose = self.run_release(root, "new-release", healthy=[], prior=prior)
        self.assertEqual(result, 4)
        self.assertEqual(journal["phase"], "activated")
        compose.assert_not_called()


if __name__ == "__main__":
    unittest.main()
