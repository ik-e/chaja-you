from app.adapters.browser.test_preview import TestPreview


def test_preview_owner_history_close_and_login_exclusion():
    class Locator:
        def __init__(self, count=0):
            self._count = count
        def count(self):
            return self._count

    class Page:
        url = "https://kmong.com/my-gigs/new"
        password = False
        count = 0
        def locator(self, _):
            return Locator(int(self.password))
        def screenshot(self, **_):
            self.count += 1
            return b"fixture"

    store = TestPreview(max_works=2, max_frames=2)
    page = Page()
    store.begin(1, 9)
    store.capture(1, 9, page, "start")
    page.password = True
    store.capture(1, 9, page, "login")
    page.password = False
    page.url = "https://nid.naver.com/login"
    store.capture(1, 9, page, "provider")
    page.url = "https://kmong.com/my-gigs/edit/123"
    store.capture(1, 9, page, "after")
    store.capture(1, 9, page, "end")
    assert page.count == 3
    store.finish(1, 9)
    assert store.get(2, 9) is None
    assert store.get(1, 9)["ended"]
    assert store.get(1, 9, 1)["frame"]["stage"] == "after"
    assert store.get(1, 9)["frame"]["stage"] == "end"
    assert len(store.get(1, 9)["frames"]) == 2
    store.close(1, 9)
    assert store.get(1, 9) is None


def test_new_work_replaces_old_view_for_same_account_only():
    store = TestPreview()
    store.begin(1, 9)
    store.begin(2, 10)
    store.begin(1, 11)
    assert store.get(1, 9) is None
    assert store.get(2, 10) is not None
    assert store.get(1, 11) is not None
