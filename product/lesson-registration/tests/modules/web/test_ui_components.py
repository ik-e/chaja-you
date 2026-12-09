"""R04 화면(TASK-062) 구조 시험: 홈(시안 A 온보딩)과 다섯 단계 메뉴 화면 골격, 안전 규칙을 정적으로 확인하고, JS 단위 시험(node)을 실행한다."""
from pathlib import Path
import shutil
import subprocess
import unittest

WEB_DIR = Path(__file__).resolve().parents[3] / "web"
JS_TESTS = Path(__file__).resolve().parent / "js"
STEPS = ["basic", "plan", "login", "review", "result"]
PANELS = ["write", "login", "review", "result"]


class TestShell(unittest.TestCase):
    def test_home_and_five_step_shell(self):
        html = (WEB_DIR / "index.html").read_text(encoding="utf-8")
        for step in STEPS:
            self.assertIn(f'href="#/{step}"', html)
        for panel in PANELS:
            self.assertIn(f'data-panel="{panel}"', html)
        self.assertIn('id="v-home"', html, "온보딩 홈")
        self.assertIn('id="start"', html, "가운데 시작하기 버튼")
        self.assertIn("시작하기", html)
        self.assertIn('id="guide"', html, "왼쪽 모의 진행 가이드")
        self.assertIn("One Lesson, Every Platform.", html, "시안 A 첫 화면 문구")
        self.assertIn("Write ONCE!", html)
        self.assertIn('id="modal-root"', html, "사이트별 로그인 모달 자리")
        self.assertIn("MOCK", html, "모의 환경 표시가 항상 보여야 한다")
        self.assertIn('type="module"', html)
        self.assertIn("no-referrer", html)

    def test_demo_only_features_are_gated(self):
        # 시연 전용 기능(시연 조건 패널, 응답 유실 흉내)은 시연 모드에서만. 기본(실서버·L3)에서는 서버 응답을 바꾸지 않는다.
        main = (WEB_DIR / "js" / "main.js").read_text(encoding="utf-8")
        self.assertIn("if (demo) mountScenarioPanel(scenario);", main)
        self.assertIn("const api = !demo ? base :", main)
        self.assertIn('demo: params.get("demo") === "1"', (WEB_DIR / "js" / "config.js").read_text(encoding="utf-8"))

    def test_viewer_harness_for_r05(self):
        # R05 화면 연결 시험용 고정 화면: 이전 UI 선택자 유지, 스크립트·저장소 없음.
        html = (WEB_DIR / "dev" / "viewer-harness.html").read_text(encoding="utf-8")
        self.assertIn('class="tab-btn" type="button" data-target="surface-auth"', html)
        self.assertIn('id="viewer-container"', html)
        self.assertNotIn("<script", html)
        self.assertNotIn("Storage", html)
        login = (WEB_DIR / "js" / "login.js").read_text(encoding="utf-8")
        self.assertIn('id="viewer-container" data-testid="kmong-viewer-slot"', login)

    def test_api_wrapper_safety_rules(self):
        api = (WEB_DIR / "js" / "api.js").read_text(encoding="utf-8")
        self.assertIn('cache: "no-store"', api)
        self.assertIn("X-Mock-Owner", api)
        self.assertIn('credentials: "omit"', api)

    def test_login_modal_has_no_credential_fields(self):
        # KM-T04·보안: 차자유는 아이디·비밀번호를 받지 않는다. 로그인 모달에 입력칸을 만들지 않는다.
        login = (WEB_DIR / "js" / "login.js").read_text(encoding="utf-8")
        self.assertNotIn('type="password"', login)
        self.assertNotRegex(login, r'<input[^>]*type=["\'](?:text|email|password)["\']')

    def test_result_reads_contract_reason_code(self):
        # F1: 계약의 judgment에는 verdict·prior_verdict만 있다. 사유는 이력 항목 최상위 reason_code에서 읽는다.
        result = (WEB_DIR / "js" / "result.js").read_text(encoding="utf-8")
        self.assertNotIn("judgment?.reason", result)
        self.assertIn("reasonOf(data.history.data", result)
        self.assertIn("data-reason-code", result)

    def test_local_mock_result_includes_read_only_backend_browser_view(self):
        result = (WEB_DIR / "js" / "result.js").read_text(encoding="utf-8")
        observer = (WEB_DIR / "js" / "browser-observer.js").read_text(encoding="utf-8")
        self.assertIn('data-browser-observer', result)
        self.assertIn(
            'browserObserver?.update(works.workId, accepted && !d.terminal, accepted && d.terminal)',
            result,
        )
        self.assertIn('function update(nextWorkId, active, completed)', observer)
        self.assertIn('showMessage(completed ?', observer)
        self.assertIn('"/remote/viewer/observe"', observer)
        self.assertIn('"127.0.0.1"', observer)
        self.assertIn('pointer-events:none', (WEB_DIR / "styles" / "app.css").read_text(encoding="utf-8"))

    def test_review_uses_server_values(self):
        # F2: 미리보기는 서버 검토값 모델을 쓰고, 입력값은 출처를 구분해 보여 준다.
        review = (WEB_DIR / "js" / "review.js").read_text(encoding="utf-8")
        self.assertIn("reviewModel({ review: rv(), st: input() })", review)
        self.assertIn("data-pkg-src", review)

    def test_rejected_approval_reloads_and_clears_agreement(self):
        # F3: 승인이 거절되면(검토 뒤 값 변경·선택 번호 변경) 서버 값을 다시 읽고 동의를 풀어, 옛 값으로 다시 승인하지 않게 한다.
        review = (WEB_DIR / "js" / "review.js").read_text(encoding="utf-8")
        self.assertEqual(review.count("await works.reload(); agree = false; consents = {};"), 2)
        self.assertIn('data-not-accepted="STALE_REVISION"', review)

    def test_login_shows_kmong_prerequisite(self):
        # F5: 크몽 가입·본인·전문가 인증은 강사가 미리 끝내야 하는 선행 조건(서비스가 대행하지 않음).
        login = (WEB_DIR / "js" / "login.js").read_text(encoding="utf-8")
        self.assertIn("data-prereq", login)
        self.assertIn("차자유가 대신하지 않습니다", login)

    def test_no_secret_storage(self):
        for path in (WEB_DIR / "js").glob("*.js"):
            text = path.read_text(encoding="utf-8")
            self.assertNotIn("localStorage", text, f"{path.name}: 영구 저장소 사용 금지")


@unittest.skipUnless(shutil.which("node"), "node가 없으면 JS 단위 시험을 건너뜀(미실행으로 기록)")
class TestJsUnits(unittest.TestCase):
    def test_node_unit_tests(self):
        # 디렉터리 인자는 Node 버전에 따라 모듈 경로로 해석되므로 시험 파일을 직접 넘긴다.
        files = sorted(str(p) for p in JS_TESTS.glob("*.test.mjs"))
        self.assertTrue(files, "node 시험 파일이 없습니다")
        proc = subprocess.run(["node", "--test", *files], capture_output=True, text=True, timeout=120)
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)


if __name__ == "__main__":
    unittest.main()
