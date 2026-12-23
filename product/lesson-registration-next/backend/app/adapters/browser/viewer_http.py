"""Same-origin transport of the remote login viewer: one page and one WebSocket (REMOTE-BROWSER-TRANSPORT-V01).

    app.router.routes.extend(viewer_routes(viewer, authenticate, settings.trusted_origins))     # composed by R03

GET /viewer/{id}         the service session must own this live viewer; the page carries a one-time connection permit.
WS  /viewer/{id}/stream  Origin, service session, ownership and the permit are checked before the upgrade is accepted.
Server -> client: JPEG frames (binary). Client -> server: one JSON input event per message (viewer.parse_input);
the first one is the wanted screen size, so that a phone is not shown a shrunken desktop page.

The id alone gives nothing (another account gets the same 404 as for a missing id). The permit travels in the
WebSocket subprotocol, never in a URL, works once, and a reload of the page issues a new one while the login is
still being waited for (R03 2026-12-22: that new permit is the contract's "fresh grant"; W04 keeps one address).
Nothing the user types or sees is logged. Do not run the server with log level debug: the WebSocket library then
logs request headers, which include the permit and the service session cookie. The default (info) does not.
"""

import asyncio
import json
import secrets
from collections.abc import Callable, Sequence

import anyio
from starlette.concurrency import run_in_threadpool
from starlette.requests import Request
from starlette.responses import HTMLResponse, JSONResponse, Response
from starlette.routing import Route, WebSocketRoute
from starlette.websockets import WebSocket, WebSocketDisconnect

from app.adapters.browser.viewer import (
    VIEWER_KEYS,
    InvalidInput,
    LoginSession,
    PlaywrightRemoteViewer,
)

SESSION_COOKIE = "session"
PROTOCOL = "chajayou.viewer.v1"
MAX_MESSAGE = 1024
ENDED, REPLACED = 4000, 4001  # close codes the page understands

_PAGE = """<!doctype html>
<html lang="ko"><head><meta charset="utf-8"><title>플랫폼 로그인</title>
<meta name="viewport" content="width=device-width">
<style nonce="__NONCE__">
body{margin:0;background:#1d2126;color:#fff;font:15px/1.5 system-ui,sans-serif}
#bar{padding:10px 16px;min-height:45px}
#screen{display:block;max-width:100%;margin:0 auto;background:#fff;outline:none;touch-action:none}
#typing{position:fixed;left:0;bottom:0;width:1px;height:1px;opacity:0;font-size:16px}
#again{margin-left:12px}
</style></head><body>
<div id="bar"><span id="state" role="status">화면을 불러오고 있습니다.</span><button id="again" hidden>다시 연결</button></div>
<canvas id="screen" width="__WIDTH__" height="__HEIGHT__" tabindex="0" aria-label="플랫폼 로그인 화면"></canvas>
<textarea id="typing" autocomplete="off" autocapitalize="off" spellcheck="false" aria-label="입력"></textarea>
<script nonce="__NONCE__">
(() => {
  const PERMIT = __PERMIT__, PROTOCOL = __PROTOCOL__, KEYS = new Set(__KEYS__);
  const $ = (id) => document.getElementById(id), screen = $('screen'), typing = $('typing'), pen = screen.getContext('2d');
  const say = (text, again) => { $('state').textContent = text; $('again').hidden = !again; };
  $('again').onclick = () => location.reload();
  const send = (event) => { if (line.readyState === 1) line.send(JSON.stringify(event)); };
  const FULL = {w: __WIDTH__, h: __HEIGHT__};
  let view = FULL;                                  // size of the remote page; coordinates are in this size
  let fits = false;                                 // the picture on screen has that size; before that, no pointer events
  const point = (event) => { if (fits) send(event); };
  // A phone gets a page of its own width. Only a new width (rotation) changes it: an opening keyboard does not.
  const fit = () => {
    const small = innerWidth < 700 || (innerHeight < 500 && matchMedia('(pointer: coarse)').matches);
    const c = (v, low, high) => Math.round(Math.min(high, Math.max(low, v)));
    view = small ? {w: c(innerWidth, 320, FULL.w), h: c(innerHeight - $('bar').offsetHeight, 240, FULL.h)} : FULL;
    screen.style.width = view.w + 'px'; screen.style.aspectRatio = view.w + ' / ' + view.h; fits = false;
    send({t: 'size', ...view});
  };
  const address = location.href.replace(/^http/, 'ws').replace(/[?#].*$/, '') + '/stream';
  const line = new WebSocket(address, [PROTOCOL, PERMIT]);
  line.binaryType = 'blob';
  line.onopen = fit;
  line.onmessage = async (m) => {
    const picture = await createImageBitmap(m.data);
    if (Math.abs(picture.width - view.w) < 2 && Math.abs(picture.height - view.h) < 2) {   // else: still the old size
      fits = true;
      if (screen.width !== picture.width || screen.height !== picture.height) {
        screen.width = picture.width; screen.height = picture.height; }
      pen.drawImage(picture, 0, 0);
      if (!screen.dataset.live) { screen.dataset.live = '1'; say('플랫폼에 직접 로그인해 주세요. 로그인이 확인되면 이 화면은 자동으로 끝납니다.'); }
    }
    picture.close();
  };
  line.onclose = (e) => {
    delete screen.dataset.live;
    if (e.code === __ENDED__) say('로그인 화면이 끝났습니다. 작업 화면에서 진행 상태를 확인해 주세요.');
    else if (e.code === __REPLACED__) say('다른 창에서 로그인 화면을 열었습니다.');
    else say('연결이 끊겼습니다.', true);
  };
  const at = (e) => { const r = screen.getBoundingClientRect(); const c = (v, m) => Math.min(m, Math.max(0, v));
    return {x: c((e.clientX - r.left) * view.w / r.width, view.w),
            y: c((e.clientY - r.top) * view.h / r.height, view.h)}; };
  let width = innerWidth, later = 0, tapped = 0;
  addEventListener('resize', () => {
    if (innerWidth === width) { scrollTo(0, Math.max(0, tapped - innerHeight / 2)); return; }   // keep the field in sight
    clearTimeout(later); later = setTimeout(() => { width = innerWidth; fit(); }, 300);
  });

  // Mouse: as it is. Touch: a tap is a click, a swipe scrolls; the finger never holds the remote button down.
  let moved = 0, pressed = false, finger = null;
  const focus = () => { if (composing) typing.blur(); typing.focus({preventScroll: true}); };   // blur hands over a half-typed word
  const release = (e) => { if (pressed) { pressed = false; point({t: 'mouse', a: 'up', ...at(e)}); } };
  screen.onpointerdown = (e) => { if (e.button) return; e.preventDefault(); screen.setPointerCapture(e.pointerId);
    tapped = e.clientY + scrollY;
    if (e.pointerType === 'touch') { if (e.isPrimary) finger = {id: e.pointerId, from: at(e), last: at(e), swipe: false}; return; }
    focus(); pressed = true; point({t: 'mouse', a: 'down', ...at(e)}); };
  screen.onpointermove = (e) => {
    if (e.pointerType === 'touch') {
      if (!finger || finger.id !== e.pointerId) return;
      const now = at(e);
      if (!finger.swipe && Math.hypot(now.x - finger.from.x, now.y - finger.from.y) > 10) finger.swipe = true;
      if (finger.swipe && e.timeStamp - moved > 40) { moved = e.timeStamp;
        point({t: 'wheel', ...finger.from, dy: finger.last.y - now.y}); finger.last = now; }
      return;
    }
    if (e.timeStamp - moved > 40) { moved = e.timeStamp; point({t: 'mouse', a: 'move', ...at(e)}); } };
  screen.onpointerup = (e) => {
    if (e.pointerType !== 'touch') { release(e); return; }
    if (!finger || finger.id !== e.pointerId) return;
    const {from, last, swipe} = finger, now = at(e); finger = null;
    if (swipe) { if (last.y !== now.y) point({t: 'wheel', ...from, dy: last.y - now.y}); return; }
    focus(); point({t: 'mouse', a: 'down', ...from}); point({t: 'mouse', a: 'up', ...from}); };
  screen.onpointercancel = screen.onlostpointercapture = (e) => { release(e); if (finger && finger.id === e.pointerId) finger = null; };
  screen.onfocus = () => typing.focus({preventScroll: true});
  screen.addEventListener('wheel', (e) => { e.preventDefault();
    point({t: 'wheel', ...at(e), dy: Math.max(-2000, Math.min(2000, e.deltaY))}); }, {passive: false});

  // Phone keyboards send no key names, only what happened to the text. The mark is there to be deleted: when it is
  // gone, the user pressed backspace. A line break is their Enter.
  const MARK = '\\u200b';
  let composing = false;
  const reset = () => { typing.value = MARK; typing.setSelectionRange(1, 1); };
  const flush = () => { const v = typing.value; reset();
    if (!v.includes(MARK)) send({t: 'key', k: 'Backspace'});
    v.replaceAll(MARK, '').split(/\\r?\\n/).forEach((part, i) => { if (i) send({t: 'key', k: 'Enter'});
      const text = part.replace(/\\t/g, ''); for (let j = 0; j < text.length; j += 100) send({t: 'text', v: text.slice(j, j + 100)}); }); };
  reset();
  typing.oninput = (e) => { if (!e.isComposing) flush(); };
  typing.addEventListener('compositionstart', () => { composing = true; });
  typing.addEventListener('compositionend', () => { composing = false; flush(); });
  typing.onkeydown = (e) => { if (e.isComposing || e.ctrlKey || e.metaKey || e.altKey || !KEYS.has(e.key)) return;
    e.preventDefault(); send({t: 'key', k: e.key}); };
  typing.onpaste = (e) => e.preventDefault();
})();
</script></body></html>"""


def _missing() -> Response:
    return JSONResponse(
        {"code": "NOT_FOUND", "message": "대상을 찾을 수 없습니다.", "data": None},
        status_code=404,
        headers={"Cache-Control": "no-store"},
    )


def _render(viewer: PlaywrightRemoteViewer, session: LoginSession) -> Response:
    nonce = secrets.token_urlsafe(16)
    values = {
        "__NONCE__": nonce,
        "__WIDTH__": str(viewer.settings.width),
        "__HEIGHT__": str(viewer.settings.height),
        "__PERMIT__": json.dumps(session.issue_token()),
        "__PROTOCOL__": json.dumps(PROTOCOL),
        "__KEYS__": json.dumps(sorted(VIEWER_KEYS)),
        "__ENDED__": str(ENDED),
        "__REPLACED__": str(REPLACED),
    }
    page = _PAGE
    for name, value in values.items():
        page = page.replace(name, value)
    return HTMLResponse(
        page,
        headers={
            "Cache-Control": "no-store",
            "Referrer-Policy": "no-referrer",
            "X-Content-Type-Options": "nosniff",
            "Content-Security-Policy": f"default-src 'none'; script-src 'nonce-{nonce}'; style-src 'nonce-{nonce}'; "
            "connect-src 'self'; base-uri 'none'; form-action 'none'; frame-ancestors 'self'",
        },
    )


def viewer_routes(
    viewer: PlaywrightRemoteViewer,
    authenticate: Callable[[str | None], int | None],
    trusted_origins: Sequence[str],
) -> list[Route | WebSocketRoute]:
    """`authenticate` maps the service session cookie to an active account id, or None (it may read the database)."""

    async def own_session(cookies, session_id: str) -> LoginSession | None:
        account_id = await run_in_threadpool(authenticate, cookies.get(SESSION_COOKIE))
        return None if account_id is None else viewer.find(account_id, session_id)

    async def page(request: Request) -> Response:
        session = await own_session(request.cookies, request.path_params["session_id"])
        return _missing() if session is None else _render(viewer, session)

    async def stream(socket: WebSocket) -> None:
        offered = socket.scope.get("subprotocols") or []
        session = None
        if (
            socket.headers.get("origin") in trusted_origins
            and len(offered) == 2
            and offered[0] == PROTOCOL
        ):
            session = await own_session(socket.cookies, socket.path_params["session_id"])
        loop, fresh = asyncio.get_running_loop(), asyncio.Event()
        state: dict = {"frame": None, "over": False}

        def deliver(frame: bytes | None) -> None:  # called from the browser thread
            def put() -> None:
                if frame is None:
                    state["over"] = True
                else:
                    state["frame"] = frame  # a slow client only misses frames, nothing piles up
                fresh.set()

            try:
                loop.call_soon_threadsafe(put)
            except RuntimeError:
                pass  # the server is shutting down

        if session is None or not session.connect(offered[1], deliver):
            await socket.close(1008)  # before accept: the upgrade is refused (HTTP 403)
            return
        await socket.accept(subprotocol=PROTOCOL)

        async def frames() -> None:
            while not state["over"] or state["frame"] is not None:
                await fresh.wait()
                fresh.clear()
                frame, state["frame"] = state["frame"], None
                if frame is not None:
                    await socket.send_bytes(frame)
            await socket.close(REPLACED if session.alive else ENDED)

        async def events() -> None:
            while True:
                message = await socket.receive_text()
                try:
                    if len(message) > MAX_MESSAGE:
                        raise InvalidInput("size")
                    session.send(deliver, json.loads(message))
                except (InvalidInput, ValueError, RecursionError):
                    await socket.close(1008)
                    return

        async def until_done(work, scope: anyio.CancelScope) -> None:
            try:
                await work()
            except (WebSocketDisconnect, RuntimeError):
                pass  # the client is gone; the login keeps waiting
            scope.cancel()

        try:
            async with anyio.create_task_group() as group:
                group.start_soon(until_done, frames, group.cancel_scope)
                group.start_soon(until_done, events, group.cancel_scope)
        finally:
            session.disconnect(deliver)

    return [
        Route("/viewer/{session_id}", page, methods=["GET"]),
        WebSocketRoute("/viewer/{session_id}/stream", stream),
    ]
