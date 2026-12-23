import os
import subprocess
import tempfile
import unittest
from contextlib import redirect_stderr
from io import StringIO
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from load_origin_secret import fetch_origin_secret, main, write_origin_secret_env

SECRET = "A" * 43


class OriginSecretTests(unittest.TestCase):
    def test_fetch_uses_decryption_without_echoing_value_in_arguments(self):
        calls = []

        def run(args, **kwargs):
            calls.append((args, kwargs))
            return SimpleNamespace(stdout=SECRET + "\n")

        self.assertEqual(fetch_origin_secret("/chaja/cell01/origin", run), SECRET)
        args, kwargs = calls[0]
        self.assertIn("--with-decryption", args)
        self.assertIn("/chaja/cell01/origin", args)
        self.assertNotIn(SECRET, args)
        self.assertFalse(kwargs["shell"])
        self.assertEqual(kwargs["stderr"], subprocess.DEVNULL)
        self.assertEqual(kwargs["timeout"], 15)

    def test_rejects_invalid_parameter_names_and_values(self):
        with self.assertRaises(ValueError):
            fetch_origin_secret("/chaja/../other", lambda *_a, **_k: None)
        with self.assertRaises(ValueError):
            fetch_origin_secret(
                "/chaja/cell01/origin", lambda *_a, **_k: SimpleNamespace(stdout="short\n")
            )

    def test_secret_file_is_atomic_and_contains_only_environment_assignment(self):
        with tempfile.TemporaryDirectory() as root:
            path = Path(root) / "origin-secret.env"
            write_origin_secret_env(path, SECRET)
            self.assertEqual(path.read_text(encoding="ascii"), f"ORIGIN_SECRET={SECRET}\n")
            self.assertEqual([p.name for p in Path(root).iterdir()], ["origin-secret.env"])
            if os.name != "nt":
                self.assertEqual(path.stat().st_mode & 0o777, 0o640)

    def test_invalid_secret_does_not_replace_existing_file(self):
        with tempfile.TemporaryDirectory() as root:
            path = Path(root) / "origin-secret.env"
            path.write_text("ORIGIN_SECRET=" + SECRET + "\n", encoding="ascii")
            with self.assertRaises(ValueError):
                write_origin_secret_env(path, "short")
            self.assertEqual(path.read_text(encoding="ascii"), f"ORIGIN_SECRET={SECRET}\n")

    def test_cli_failure_message_does_not_include_secret(self):
        output = StringIO()
        with (
            patch.dict(os.environ, {"ORIGIN_SECRET_PARAMETER_NAME": "/chaja/cell01/origin"}),
            patch("load_origin_secret.fetch_origin_secret", side_effect=RuntimeError(SECRET)),
            redirect_stderr(output),
        ):
            self.assertEqual(main(["--output", "unused.env"]), 1)
        self.assertEqual(output.getvalue(), "Caddy origin secret refresh failed\n")
        self.assertNotIn(SECRET, output.getvalue())


if __name__ == "__main__":
    unittest.main()
