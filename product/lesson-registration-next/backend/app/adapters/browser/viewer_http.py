"""Same-origin transport of the remote login viewer: one page and one WebSocket (REMOTE-BROWSER-TRANSPORT-V01).

    app.router.routes.extend(viewer_routes(viewer, authenticate, settings.trusted_origins))     # composed by R03

GET /viewer/{id}         the service session must own this live viewer; the page carries a one-time connection permit.
WS  /viewer/{id}/stream  Origin, service session, ownership and the permit are checked before the upgrade is accepted.
Server -> client: JPEG frames (binary). Client -> server: one JSON input event per message (viewer.parse_input).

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
MAX_VIEWER_FRAME = 1024 * 1024   # JPEG frames are larger than the 1 KiB input-event limit.
ENDED, REPLACED = 4000, 4001                   # close codes the page understands

_PAGE = """<!doctype html>
<html lang="ko"><head><meta charset="utf-8"><title>플랫폼 로그인</title>
<meta name="viewport" content="width=device-width">
<style nonce="__NONCE__">
body{margin:0;background:#1d2126;color:#fff;font:15px/1.5 system-ui,sans-serif}
#bar{padding:10px 16px}
#screen{display:block;max-width:100%;margin:0 auto;background:#fff;outline:none}
#typing{position:fixed;left:0;bottom:0;width:1px;height:1px;opacity:0}
#again{margin-left:12px}
#back{margin-right:8px}
</style></head><body>
<div id="bar"><button id="back" type="button" aria-label="플랫폼 이전 페이지로">← 뒤로</button><span id="state" role="status">화면을 불러오고 있습니다.</span><button id="again" hidden>다시 연결</button></div>
<canvas id="screen" width="__WIDTH__" height="__HEIGHT__" tabindex="0" aria-label="플랫폼 로그인 화면"></canvas>
<textarea id="typing" autocomplete="off" autocapitalize="off" spellcheck="false" aria-label="입력"></textarea>
<script nonce="__NONCE__">
(() => {
  const PERMIT = __PERMIT__, PROTOCOL = __PROTOCOL__, KEYS = new Set(__KEYS__);
  const $ = (id) => document.getElementById(id), screen = $('screen'), typing = $('typing'), pen = screen.getContext('2d');
  const say = (text, again) => { $('state').textContent = text; $('again').hidden = !again; };
  $('again').onclick = () => location.reload();
  const address = location.href.replace(/^http/, 'ws').replace(/[?#].*$/, '') + '/stream';
  const line = new WebSocket(address, [PROTOCOL, PERMIT]);
  line.binaryType = 'blob';
  line.onmessage = async (m) => {
    const picture = await createImageBitmap(m.data);
    pen.drawImage(picture, 0, 0, screen.width, screen.height); picture.close();
    if (!screen.dataset.live) { screen.dataset.live = '1'; say('플랫폼에 직접 로그인해 주세요. 로그인이 확인되면 이 화면은 자동으로 끝납니다.'); }
  };
  line.onclose = (e) => {
    delete screen.dataset.live;
    if (e.code === __ENDED__) say('로그인 화면이 끝났습니다. 이 창을 닫고 작업 화면을 확인해 주세요.');
    else if (e.code === __REPLACED__) say('다른 창에서 로그인 화면을 열었습니다.');
    else say('연결이 끊겼습니다.', true);
  };
  const send = (event) => { if (line.readyState === 1) line.send(JSON.stringify(event)); };
  $('back').onclick = () => send({t: 'nav', a: 'back'});
  const at = (e) => { const r = screen.getBoundingClientRect(); const c = (v, m) => Math.min(m, Math.max(0, v));
    return {x: c((e.clientX - r.left) * screen.width / r.width, screen.width),
            y: c((e.clientY - r.top) * screen.height / r.height, screen.height)}; };
  let moved = 0;
  screen.onpointermove = (e) => { if (e.timeStamp - moved > 40) { moved = e.timeStamp; send({t: 'mouse', a: 'move', ...at(e)}); } };
  screen.onpointerdown = (e) => { if (e.button) return; e.preventDefault(); screen.setPointerCapture(e.pointerId);
    typing.focus({preventScroll: true}); send({t: 'mouse', a: 'down', ...at(e)}); };
  screen.onpointerup = (e) => { if (!e.button) send({t: 'mouse', a: 'up', ...at(e)}); };
  screen.onfocus = () => typing.focus({preventScroll: true});
  screen.addEventListener('wheel', (e) => { e.preventDefault();
    send({t: 'wheel', ...at(e), dy: Math.max(-2000, Math.min(2000, e.deltaY))}); }, {passive: false});
  const flush = () => { const v = typing.value.replace(/[\\r\\n\\t]/g, ''); typing.value = '';
    for (let i = 0; i < v.length; i += 100) send({t: 'text', v: v.slice(i, i + 100)}); };
  typing.oninput = (e) => { if (!e.isComposing) flush(); };
  typing.addEventListener('compositionend', flush);
  typing.onkeydown = (e) => { if (e.isComposing || e.ctrlKey || e.metaKey || e.altKey || !KEYS.has(e.key)) return;
    e.preventDefault(); send({t: 'key', k: e.key}); };
  typing.onpaste = (e) => e.preventDefault();
})();
</script></body></html>"""


def _missing() -> Response:
    return JSONResponse({"code": "NOT_FOUND", "message": "대상을 찾을 수 없습니다.", "data": None}, status_code=404,
                        headers={"Cache-Control": "no-store"})


def _render(viewer: PlaywrightRemoteViewer, session: LoginSession) -> Response:
    nonce = secrets.token_urlsafe(16)
    values = {"__NONCE__": nonce, "__WIDTH__": str(viewer.settings.width), "__HEIGHT__": str(viewer.settings.height),
              "__PERMIT__": json.dumps(session.issue_token()), "__PROTOCOL__": json.dumps(PROTOCOL),
              "__KEYS__": json.dumps(sorted(VIEWER_KEYS)), "__ENDED__": str(ENDED), "__REPLACED__": str(REPLACED)}
    page = _PAGE
    for name, value in values.items():
        page = page.replace(name, value)
    return HTMLResponse(page, headers={
        "Cache-Control": "no-store", "Referrer-Policy": "no-referrer", "X-Content-Type-Options": "nosniff",
        "Content-Security-Policy": f"default-src 'none'; script-src 'nonce-{nonce}'; style-src 'nonce-{nonce}'; "
                                   "connect-src 'self'; base-uri 'none'; form-action 'none'; frame-ancestors 'self'"})


def viewer_routes(viewer: PlaywrightRemoteViewer, authenticate: Callable[[str | None], int | None],
                  trusted_origins: Sequence[str],
                  authenticate_request: Callable[[Request | WebSocket], int | None] | None = None
                  ) -> list[Route | WebSocketRoute]:
    """`authenticate` maps the service session cookie to an active account id, or None (it may read the database)."""

    async def own_session(request, session_id: str) -> LoginSession | None:
        if authenticate_request is None:
            account_id = await run_in_threadpool(authenticate, request.cookies.get(SESSION_COOKIE))
        else:
            account_id = await run_in_threadpool(authenticate_request, request)
        return None if account_id is None else viewer.find(account_id, session_id)

    async def page(request: Request) -> Response:
        session = await own_session(request, request.path_params["session_id"])
        return _missing() if session is None else _render(viewer, session)

    async def stream(socket: WebSocket) -> None:
        offered = socket.scope.get("subprotocols") or []
        session = None
        if socket.headers.get("origin") in trusted_origins and len(offered) == 2 and offered[0] == PROTOCOL:
            session = await own_session(socket, socket.path_params["session_id"])
        loop, fresh = asyncio.get_running_loop(), asyncio.Event()
        state: dict = {"frame": None, "over": False}

        def deliver(frame: bytes | None) -> None:           # called from the browser thread
            def put() -> None:
                if frame is None:
                    state["over"] = True
                else:
                    state["frame"] = frame                  # a slow client only misses frames, nothing piles up
                fresh.set()
            try:
                loop.call_soon_threadsafe(put)
            except RuntimeError:
                pass                                        # the server is shutting down

        if session is None or not session.connect(offered[1], deliver):
            await socket.close(1008)                        # before accept: the upgrade is refused (HTTP 403)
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
                pass                                        # the client is gone; the login keeps waiting
            scope.cancel()

        try:
            async with anyio.create_task_group() as group:
                group.start_soon(until_done, frames, group.cancel_scope)
                group.start_soon(until_done, events, group.cancel_scope)
        finally:
            session.disconnect(deliver)

    return [Route("/viewer/{session_id}", page, methods=["GET"]),
            WebSocketRoute("/viewer/{session_id}/stream", stream)]


def worker_viewer_routes(client, authenticate: Callable[[str | None], int | None], trusted_origins: Sequence[str]):
    """Same-origin public viewer proxy; browser worker stays private and receives only account-scoped headers."""
    async def page(request: Request) -> Response:
        account_id = await run_in_threadpool(authenticate, request.cookies.get(SESSION_COOKIE))
        if account_id is None:
            return _missing()
        request.state.audit_account_id = account_id
        content = await run_in_threadpool(client.viewer_page, request.path_params["session_id"], account_id)
        return _missing() if content is None else Response(content, media_type="text/html", headers={
            "Cache-Control": "no-store", "Referrer-Policy": "no-referrer", "X-Content-Type-Options": "nosniff"})

    async def stream(socket: WebSocket) -> None:
        offered = socket.scope.get("subprotocols") or []
        account_id = await run_in_threadpool(authenticate, socket.cookies.get(SESSION_COOKIE))
        if account_id is not None:
            socket.state.audit_account_id = account_id
        if account_id is None or socket.headers.get("origin") not in trusted_origins or len(offered) != 2 or offered[0] != PROTOCOL:
            await socket.close(1008)
            return
        from urllib.parse import quote

        import websockets
        from websockets.exceptions import WebSocketException
        base = client.base_url.replace("http://", "ws://", 1).replace("https://", "wss://", 1)
        uri = base + "/viewer/" + quote(socket.path_params["session_id"], safe="") + "/stream"
        try:
            async with websockets.connect(uri, subprotocols=offered, additional_headers={
                    "Origin": socket.headers.get("origin", ""), "X-Browser-Worker-Token": client.token,
                    "X-Viewer-Account": str(account_id)}, max_size=MAX_VIEWER_FRAME, open_timeout=10) as remote:
                await socket.accept(subprotocol=PROTOCOL)
                async def to_worker():
                    while True:
                        message = await socket.receive()
                        if message.get("type") == "websocket.disconnect":
                            return
                        payload = message.get("text") if message.get("text") is not None else message.get("bytes")
                        if payload is not None:
                            await remote.send(payload)
                async def to_user():
                    async for message in remote:
                        if isinstance(message, bytes):
                            await socket.send_bytes(message)
                        else:
                            await socket.send_text(message)
                async def run(work, scope):
                    try:
                        await work()
                    finally:
                        scope.cancel()
                async with anyio.create_task_group() as tasks:
                    tasks.start_soon(run, to_worker, tasks.cancel_scope)
                    tasks.start_soon(run, to_user, tasks.cancel_scope)
        except (OSError, RuntimeError, WebSocketDisconnect, WebSocketException, TimeoutError):
            try:
                await socket.close(1011)
            except RuntimeError:
                return

    return [Route("/viewer/{session_id}", page, methods=["GET"]),
            WebSocketRoute("/viewer/{session_id}/stream", stream)]
