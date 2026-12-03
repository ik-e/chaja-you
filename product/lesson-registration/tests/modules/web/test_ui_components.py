"""R04 화면(TASK-062) 구조 시험: 5단계 화면 골격과 안전 규칙을 정적으로 확인하고, JS 단위 시험(node)을 실행한다."""
from pathlib import Path
import shutil
import subprocess
import unittest

WEB_DIR = Path(__file__).resolve().parents[3] / "web"
JS_TESTS = Path(__file__).resolve().parent / "js"
STAGES = ["write", "ready", "login", "review", "result"]


class TestShell(unittest.TestCase):
    def test_five_stage_shell(self):
        html = (WEB_DIR / "index.html").read_text(encoding="utf-8")
        for stage in STAGES:
            self.assertIn(f'id="stage-{stage}"', html)
            self.assertIn(f'href="#{stage}"', html)
        self.assertIn("MOCK", html, "모의 환경 표시가 항상 보여야 한다")
        self.assertIn('type="module"', html)
        self.assertIn("no-referrer", html)

    def test_api_wrapper_safety_rules(self):
        api = (WEB_DIR / "js" / "api.js").read_text(encoding="utf-8")
        self.assertIn('cache: "no-store"', api)
        self.assertIn("X-Mock-Owner", api)
        self.assertIn('credentials: "omit"', api)

    def test_no_secret_storage(self):
        for path in (WEB_DIR / "js").glob("*.js"):
            text = path.read_text(encoding="utf-8")
            self.assertNotIn("localStorage", text, f"{path.name}: 영구 저장소 사용 금지")


@unittest.skipUnless(shutil.which("node"), "node가 없으면 JS 단위 시험을 건너뜀(미실행으로 기록)")
class TestJsUnits(unittest.TestCase):
    def test_node_unit_tests(self):
        proc = subprocess.run(["node", "--test", str(JS_TESTS)], capture_output=True, text=True, timeout=120)
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)


if __name__ == "__main__":
    unittest.main()
