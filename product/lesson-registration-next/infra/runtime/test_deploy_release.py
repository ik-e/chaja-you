"""Tests for the production host adapter; the stateful lock path runs on Linux CI."""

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
OLD_API = "123456789012.dkr.ecr.ap-northeast-2.amazonaws.com/chaja-you-dev@sha256:" + "c" * 64
OLD_WORKER = "123456789012.dkr.ecr.ap-northeast-2.amazonaws.com/chaja-you-dev@sha256:" + "d" * 64
REPOSITORY = API.split("@", 1)[0]


class ReleaseHelperTests(unittest.TestCase):
    def test_initial_release_writes_env_before_first_compose_pull(self):
        with tempfile.TemporaryDirectory() as directory:
            state = Path(directory)
            candidate = {"release_id": "initial", "api_image": API, "worker_image": WORKER}
            order = []
            with (
                patch.object(release, "STATE", state),
                patch.object(release, "write_json"),
                patch.object(release, "_configured_google_client_id", return_value="dev.apps.googleusercontent.com"),
                patch.object(release, "run"),
                patch.object(release, "write_release_env", side_effect=lambda *_: order.append("env")),
                patch.object(release, "pull_images", side_effect=lambda *_: order.append("pull")),
                patch.object(release, "compose", side_effect=lambda *_: order.append("compose")),
                patch.object(release, "healthy", return_value=True),
            ):
                self.assertEqual(release._deploy(candidate, "dev.apps.googleusercontent.com"), 0)
            self.assertEqual(order[:3], ["env", "pull", "compose"])

    def test_image_pair_must_be_digest_pinned_to_one_repository(self):
        self.assertTrue(release.validate_pair(API, WORKER, REPOSITORY))
        self.assertFalse(release.validate_pair(API, OLD_WORKER.replace("chaja-you-dev", "other"), REPOSITORY))
        self.assertFalse(release.validate_pair(API.replace("@sha256:", ":latest@sha256:"), WORKER, REPOSITORY))


@unittest.skipIf(release.fcntl is None, "the production host adapter requires Linux file locking")
class LinuxReleaseStateTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.state = Path(self.tmp.name) / "state"
        self.state.mkdir()
        self.old = {"release_id": "old-release", "api_image": OLD_API, "worker_image": OLD_WORKER}
        self.candidate = {"release_id": "new-release", "api_image": API, "worker_image": WORKER}

    def tearDown(self):
        self.tmp.cleanup()

    def invoke(self, *, gate=0, healthy=(True,), journal=None):
        if journal is not None:
            release.write_json(self.state / "release.json", journal)
        with (
            patch.object(release, "STATE", self.state),
            patch.object(release, "pull_images") as pull,
            patch.object(release, "compose", return_value=SimpleNamespace(returncode=gate, stdout="")) as compose,
            patch.object(release, "healthy", side_effect=list(healthy)) as health,
            patch.object(release, "write_release_env") as env_write,
            patch.object(release, "_configured_google_client_id", return_value="dev.apps.googleusercontent.com"),
            patch.object(release, "run", return_value=SimpleNamespace(returncode=0, stdout="", stderr="")) as run,
            patch.dict(os.environ, {"EXPECTED_IMAGE_REPOSITORY": REPOSITORY}),
            patch("sys.argv", ["deploy_release.py", "--operation", "deploy", "--release-id", self.candidate["release_id"],
                               "--api-image", API, "--browser-worker-image", WORKER,
                               "--google-client-id", "dev.apps.googleusercontent.com"]),
        ):
            result = release.main()
        return result, compose, health, pull, run, env_write

    def test_candidate_failure_restores_actual_previous_pair_and_release_id(self):
        release.write_json(self.state / "active.json", self.old)
        result, compose, health, _pull, run, env_write = self.invoke(healthy=(False, True))
        self.assertEqual(result, 6)
        self.assertEqual(json.loads((self.state / "active.json").read_text()), self.old)
        journal = json.loads((self.state / "release.json").read_text())
        self.assertEqual(journal["phase"], "rolled_back")
        self.assertEqual(journal["previous"], self.old)
        self.assertEqual(compose.call_args_list[-1].args[0:2], (OLD_API, OLD_WORKER))
        self.assertEqual(env_write.call_args.args, ("old-release",))
        self.assertIn("start", run.call_args.args[0])
        self.assertEqual(health.call_count, 2)

    def test_unresolved_work_blocks_release_before_pull_or_migration(self):
        release.write_json(self.state / "active.json", self.old)
        result, compose, _health, pull, _run, _env = self.invoke(gate=1, healthy=(True,))
        self.assertEqual(result, 6)
        pull.assert_not_called()
        self.assertFalse(any("maintenance" in args for args, _kwargs in compose.call_args_list))
        self.assertEqual(json.loads((self.state / "active.json").read_text()), self.old)
        self.assertEqual(json.loads((self.state / "release.json").read_text())["detail"], "ACTIVE_WORK_BLOCKED")

    def test_unresolved_journal_prevents_a_second_candidate(self):
        release.write_json(self.state / "active.json", self.old)
        prior = {"phase": "rollback_unresolved", "release_id": "old-release", "api_image": OLD_API,
                 "worker_image": OLD_WORKER, "previous": None}
        result, compose, _health, pull, _run, _env = self.invoke(journal=prior)
        self.assertEqual(result, 4)
        compose.assert_not_called()
        pull.assert_not_called()


if __name__ == "__main__":
    unittest.main()
