"""Local API-test observation only: bounded frames, no live browser/control grant."""
from collections import OrderedDict
from threading import Lock
from urllib.parse import urlsplit
import base64


class TestPreview:
    __test__ = False

    def __init__(self, max_works=2, max_frames=72):
        self._lock = Lock()
        self._works = OrderedDict()
        self._max_works = max_works
        self._max_frames = max_frames

    def begin(self, owner, work):
        with self._lock:
            for key in list(self._works):
                if key[0] == owner:
                    self._works.pop(key)
            self._works[(owner, work)] = {"frames": [], "ended": False}
            while len(self._works) > self._max_works:
                self._works.popitem(last=False)

    def capture(self, owner, work, page, stage):
        # Never capture a login/provider page or a different account's browser.
        try:
            url = urlsplit(page.url)
            if url.hostname != "kmong.com" or not (
                url.path == "/my-gigs/new" or url.path.startswith("/my-gigs/edit/")
                or (url.path == "/my-gigs" and stage.startswith("delete_"))
            ):
                return
            if page.locator("input[type=password]").count():
                return
            frame = page.screenshot(type="jpeg", quality=45, timeout=1000)
            if len(frame) > 400_000:
                return
        except Exception:
            return  # observation must never alter the work outcome
        with self._lock:
            state = self._works.get((owner, work))
            if state is None or state["ended"]:
                return
            if len(state["frames"]) >= self._max_frames:
                state["frames"].pop(0)
            seq = state["frames"][-1]["seq"] + 1 if state["frames"] else 0
            state["frames"].append({"seq": seq, "stage": stage, "image": base64.b64encode(frame).decode("ascii")})

    def finish(self, owner, work):
        with self._lock:
            if (owner, work) in self._works:
                self._works[(owner, work)]["ended"] = True

    def get(self, owner, work, seq=None):
        with self._lock:
            state = self._works.get((owner, work))
            if state is None:
                return None
            frames = state["frames"]
            frame = (frames[-1] if frames else None) if seq is None else next((f for f in frames if f["seq"] == seq), None)
            return {
                "ended": state["ended"],
                "frames": [{"seq": f["seq"], "stage": f["stage"]} for f in frames],
                "frame": dict(frame) if frame else None,
            }

    def close(self, owner, work):
        with self._lock:
            self._works.pop((owner, work), None)
