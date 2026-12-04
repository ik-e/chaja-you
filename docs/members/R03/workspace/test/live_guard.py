"""Browser-level write guard for the supervised live Kmong runner (R01 12/4 safety conditions).

While locked, every state-changing request (POST/PUT/PATCH/DELETE) to the target hosts is aborted in the
browser, so filling the form cannot save or submit anything. The guard also pins the one listing being edited:
if the main frame leaves that listing's edit page, ``check()`` raises. Only the operator unlocks it, after the
account owner has reviewed every value; the final click is still the owner's own action.

Limits: WebSocket frames and requests made by a service worker are not seen by Playwright routing.
"""
from urllib.parse import urlparse

MUTATING = frozenset({"POST", "PUT", "PATCH", "DELETE"})
EDIT_PREFIX = "/my-gigs/edit/"


def kmong_host(host):
    return host == "kmong.com" or host.endswith(".kmong.com")


def listing_id(url, is_target=kmong_host, scheme="https"):
    """The listing id of an edit page URL on a target host, else None."""
    parsed = urlparse(url)
    if parsed.scheme != scheme or not is_target(parsed.hostname or "") or not parsed.path.startswith(EDIT_PREFIX):
        return None
    rest = parsed.path[len(EDIT_PREFIX):].strip("/")
    return rest if rest and "/" not in rest else None


class WriteGuard:
    def __init__(self, pinned_id, is_target=kmong_host, scheme="https"):
        if not pinned_id:
            raise ValueError("편집할 상품 번호가 필요합니다.")
        self.pinned_id, self.is_target, self.scheme = pinned_id, is_target, scheme
        self.locked = True
        self.blocked = []      # (method, path) aborted while locked
        self.violation = None  # first URL that left the pinned listing

    async def install(self, context, page):
        """Block writes from every tab of the context; pin navigation only on the tab being filled."""
        await context.route("**/*", self._route)
        self._watch(page)

    def _watch(self, page):
        page.on("framenavigated", lambda frame: self._navigated(page, frame))

    def _navigated(self, page, frame):
        if frame != page.main_frame or self.violation:
            return
        if listing_id(frame.url, self.is_target, self.scheme) != self.pinned_id:
            self.violation = frame.url

    async def _route(self, route):
        request = route.request
        parsed = urlparse(request.url)
        if self.locked and request.method in MUTATING and self.is_target(parsed.hostname or ""):
            self.blocked.append((request.method, parsed.path))
            await route.abort("blockedbyclient")
            return
        await route.continue_()

    def check(self):
        if self.violation:
            raise RuntimeError(f"고정한 상품({self.pinned_id})의 편집 화면을 벗어났습니다: {self.violation}")

    def unlock(self):
        self.check()
        self.locked = False


def pick_edit_tab(tabs):
    """The one open tab showing a listing edit page. Kmong may open '편집하기' in a new tab."""
    edits = [t for t in tabs if listing_id(t.url)]
    ids = {listing_id(t.url) for t in edits}
    if not edits:
        raise RuntimeError("열린 탭 중에 크몽 공고 편집 화면(https://kmong.com/my-gigs/edit/번호)이 없습니다. "
                           "현재 탭: " + ", ".join(t.url for t in tabs) + ". 새 등록 화면이면 제목·카테고리만 직접 "
                           "입력해 임시저장한 뒤 그 상품의 편집 화면을 열고 다시 실행하세요.")
    if len(ids) > 1:
        raise RuntimeError("서로 다른 상품의 편집 화면이 여러 개 열려 있습니다(" + ", ".join(sorted(ids)) +
                           "). 등록할 상품 하나만 남기고 닫은 뒤 다시 실행하세요.")
    return edits[-1]
