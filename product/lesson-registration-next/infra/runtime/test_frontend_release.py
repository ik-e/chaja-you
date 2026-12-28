import tempfile
import unittest
from pathlib import Path

from build_frontend_release import render


class FrontendReleaseTests(unittest.TestCase):
    def test_client_id_release_id_and_versioned_assets_are_injected(self):
        source = Path(__file__).parents[2] / "frontend"
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp) / "site"
            render(source, output, "abc123", "123456-test.apps.googleusercontent.com",
                   "https://d111111abcdef8.cloudfront.net")
            root = (output / "index.html").read_text(encoding="utf-8")
            login = (output / "login/index.html").read_text(encoding="utf-8")
            self.assertIn('name="deployment-release" content="abc123"', root)
            self.assertIn('name="deployment-release" content="abc123"', login)
            self.assertIn('name="google-client-id" content="123456-test.apps.googleusercontent.com"', login)
            self.assertIn("/__releases/abc123/src/main.js", root)
            self.assertIn("/__releases/abc123/src/login.js", login)
            self.assertTrue((output / "__releases/abc123/src/main.js").is_file())

    def test_invalid_public_origin_is_rejected(self):
        source = Path(__file__).parents[2] / "frontend"
        with tempfile.TemporaryDirectory() as tmp, self.assertRaises(ValueError):
            render(source, Path(tmp) / "site", "abc123", "x.apps.googleusercontent.com",
                   "http://example.com")


if __name__ == "__main__":
    unittest.main()
