"""Development-only, owner-scoped laptop viewer for synthetic fixtures.

No external provider navigation, browser credentials, work claims or production
records. A stopped device cannot reconnect with its spent pairing permit.
"""
from __future__ import annotations

import asyncio
import contextlib
import hmac
import json
import re
import secrets
from dataclasses import dataclass, field
from time import monotonic
from urllib.parse import urlsplit

from fastapi import Depends, Request, WebSocket
from starlette.responses import HTMLResponse, JSONResponse, Response
from starlette.websockets import WebSocketDisconnect

PROTOCOL = "chajayou.viewer.v1"
DEVICE_PROTOCOL = "chajayou.demo.device.v1"
WIDTH, HEIGHT = 640, 400
TTL, PAIR_TTL = 600, 120
MAX_FRAME, MAX_EVENT = 1024 * 1024, 1024
TOKEN = re.compile(r"[A-Za-z0-9_-]{43}")


def configured_owner(env, origins):
    if env.get("CHAJAYOU_DEV_LOCAL_DEMO_ENABLED") != "true":
        return None
    from app.services.reference.service import development_qa_enabled
    origin = env.get("CHAJAYOU_DEV_QA_ORIGIN", "")
    if (not development_qa_enabled(env, origins)
            or env.get("DEV_QA_CELL_NAME") != "DevCell01"
            or env.get("PUBLIC_ORIGIN") != origin
            or not urlsplit(origin).hostname.endswith(".cloudfront.net")):
        raise ValueError("local demo requires exact development cell and origin")
    raw = env.get("CHAJAYOU_DEV_LOCAL_DEMO_OWNER_ID", "")
    if not re.fullmatch(r"[1-9][0-9]{0,17}", raw):
        raise ValueError("local demo requires explicit owner")
    return int(raw)


def _missing():
    return Response(status_code=404, headers={"Cache-Control": "no-store"})


def _match(token, expected):
    return isinstance(token, str) and bool(expected) and hmac.compare_digest(token.encode("utf-8"), expected.encode("utf-8"))


@dataclass(eq=False)
class DemoSession:
    owner: int
    session_token: str
    id: str = field(default_factory=lambda: secrets.token_urlsafe(32))
    pairing: str | None = field(default_factory=lambda: secrets.token_urlsafe(32))
    created: float = field(default_factory=monotonic)
    permit: str | None = None
    permit_deadline: float = 0
    generation: int = 0
    alive: bool = True
    device: WebSocket | None = None
    viewer: WebSocket | None = None
    frame: bytes | None = None
    fresh: asyncio.Event = field(default_factory=asyncio.Event)
    device_send: asyncio.Lock = field(default_factory=asyncio.Lock)
    viewer_closed: asyncio.Event = field(default_factory=asyncio.Event)

    def __post_init__(self):
        self.viewer_closed.set()

    def active(self):
        return self.alive and monotonic() < self.created + TTL

    def issue(self):
        self.permit = secrets.token_urlsafe(32)
        self.permit_deadline = monotonic() + PAIR_TTL
        return self.permit

    def clear(self):
        self.alive = False
        self.pairing = self.permit = self.frame = None
        self.session_token = ""
        self.fresh.set()
        self.viewer_closed.set()


class LocalDemoRelay:
    """One process / one demo session. Process restart invalidates all permits."""

    def __init__(self, owner, origin, authenticate, *, csrf_dependency, page_template, parse_event, keys):
        self.owner = owner
        self.origin = origin
        self.authenticate = authenticate
        self.csrf = csrf_dependency
        self.page_template = page_template
        self.parse_event = parse_event
        self.keys = keys
        self.session = None
        self.lock = asyncio.Lock()

    async def authenticated(self, cookie):
        if not cookie:
            return False
        try:
            return await asyncio.wait_for(asyncio.to_thread(self.authenticate, cookie), 3) == self.owner
        except Exception:
            return False

    async def valid(self, s):
        return s is self.session and s.active() and await self.authenticated(s.session_token)

    async def own(self, request, id):
        s = self.session
        token = request.cookies.get("session")
        if (s is None or not TOKEN.fullmatch(id) or not _match(id, s.id)
                or not _match(token, s.session_token) or not await self.valid(s)):
            return None
        return s

    async def stop(self, s, code=4000):
        s.clear()
        device, viewer = s.device, s.viewer
        s.device = s.viewer = None
        for socket in (viewer, device):
            if socket is not None:
                with contextlib.suppress(Exception):
                    await asyncio.wait_for(socket.close(code), 2)

    async def send_device(self, s, command):
        # Serialize user input and connection-reset events. A slow consumer fails closed.
        async with s.device_send:
            if not s.active() or s.device is None:
                raise RuntimeError("device not active")
            await asyncio.wait_for(s.device.send_json(command), 2)

    def install(self, app):
        @app.get("/viewer/local-demo/control", include_in_schema=False)
        async def control(request: Request):
            if not await self.authenticated(request.cookies.get("session")):
                return _missing()
            nonce = secrets.token_urlsafe(16)
            release = json.dumps(getattr(request.app.state, "release_id", ""))
            html = """<!doctype html><html lang="ko"><meta charset="utf-8">
<title>올리오 개발용 모의 브라우저</title>
<style nonce="__NONCE__">body{font:16px system-ui;max-width:700px;margin:36px auto;padding:16px}
button,a{margin:8px}pre{white-space:pre-wrap;overflow-wrap:anywhere}strong{color:#ab3444}</style>
<h1>노트북 모의 브라우저</h1><strong>개발용 · 실제 외부 플랫폼과 연결되지 않습니다.</strong>
<p>연결을 준비한 후 노트북의 모의 실행기에 연결 정보를 입력하세요. 인증 코드는 다른 사람에게 공유하지 마세요.</p>
<button id="pair">연결 준비</button><button id="revoke" disabled>연결 종료</button>
<pre id="info" aria-live="polite"></pre><a id="viewer" hidden target="_blank" rel="noopener">모의 브라우저 열기</a>
<script nonce="__NONCE__">
const info=document.querySelector('#info'),v=document.querySelector('#viewer'),p=document.querySelector('#pair'),r=document.querySelector('#revoke');
let path=null;
function headers(){let x=document.cookie.split('; ').find(x=>x.startsWith('XSRF-TOKEN='));
return {'X-CSRF-Token':x?decodeURIComponent(x.slice(11)):'','X-Client-Release':__RELEASE__}}
p.onclick=async()=>{p.disabled=true;try{
let res=await fetch('/viewer/local-demo/pair',{method:'POST',headers:headers(),credentials:'same-origin'});
if(!res.ok)throw Error('연결 준비 실패');
let data=await res.json();path=data.viewer_path;
info.textContent='세션 번호: '+data.session_id+'\\n일회용 인증 코드: '+data.pairing_permit+'\\n2분 이내 연결하세요.';
v.href=path;v.hidden=false;r.disabled=false;
}catch(e){info.textContent='연결을 준비할 수 없습니다. 기존 연결 종료 또는 다시 로그인 후 시도하세요.';p.disabled=false}};
r.onclick=async()=>{if(!path)return;try{await fetch(path+'/revoke',{method:'POST',headers:headers(),credentials:'same-origin'});}finally{info.textContent='연결 종료 요청';v.hidden=true;r.disabled=true;p.disabled=false;path=null}};
</script></html>"""
            html = html.replace("__NONCE__", nonce).replace("__RELEASE__", release)
            return HTMLResponse(html, headers={"Cache-Control": "no-store", "Referrer-Policy": "no-referrer",
                "X-Content-Type-Options": "nosniff",
                "Content-Security-Policy": f"default-src 'none'; script-src 'nonce-{nonce}'; style-src 'nonce-{nonce}'; "
                                           "connect-src 'self'; base-uri 'none'; form-action 'none'; frame-ancestors 'none'"})
        @app.post("/viewer/local-demo/pair", include_in_schema=False)
        async def pair(request: Request, ctx=Depends(self.csrf)):
            if ctx.account.id != self.owner or request.headers.get("origin") != self.origin:
                return _missing()
            cookie = request.cookies.get("session")
            if not await self.authenticated(cookie):
                return _missing()
            async with self.lock:
                old = self.session
                if old is not None and old.active():
                    return JSONResponse({"code": "DEMO_BUSY"}, status_code=409, headers={"Cache-Control": "no-store"})
                if old is not None:
                    await self.stop(old)
                s = self.session = DemoSession(self.owner, cookie)
                return JSONResponse({"mode": "local_synthetic_demo", "session_id": s.id,
                                     "pairing_permit": s.pairing,
                                     "viewer_path": f"/viewer/local-demo/{s.id}",
                                     "pairing_expires_in": PAIR_TTL, "session_expires_in": TTL},
                                    headers={"Cache-Control": "no-store", "Referrer-Policy": "no-referrer"})

        @app.post("/viewer/local-demo/{id}/revoke", include_in_schema=False)
        async def revoke(id: str, request: Request, ctx=Depends(self.csrf)):
            s = await self.own(request, id)
            if ctx.account.id != self.owner or s is None:
                return _missing()
            await self.stop(s)
            return Response(status_code=204, headers={"Cache-Control": "no-store"})

        @app.get("/viewer/local-demo/{id}", include_in_schema=False)
        async def page(id: str, request: Request):
            s = await self.own(request, id)
            if s is None:
                return _missing()
            # A disconnected viewer must finish resetting input before issuing a fresh permit.
            if s.viewer is not None:
                # An authenticated reload/reopen explicitly replaces this same owner's view.
                # Close first: waiting for a browser navigation to disconnect can deadlock.
                try:
                    await asyncio.wait_for(s.viewer.close(4001), 1)
                    await asyncio.wait_for(s.viewer_closed.wait(), 2)
                except (TimeoutError, RuntimeError, OSError):
                    return JSONResponse({"code": "DEMO_VIEWER_BUSY"}, status_code=409,
                                        headers={"Cache-Control": "no-store"})
                if not await self.valid(s):
                    return _missing()
            # Reloading invalidates an unconsumed permit; current socket owns its generation.
            nonce, permit = secrets.token_urlsafe(16), s.issue()
            result = self.page_template.replace('<div id="bar">', '<div id="bar"><strong>LOCAL MOCK DEMO — 외부 플랫폼 미연동</strong> ')
            result = result.replace("플랫폼에 직접 로그인해 주세요. 로그인이 확인되면 이 화면은 자동으로 닫힙니다.", "모의 브라우저에 연결되었습니다.")
            result = result.replace("플랫폼 로그인", "모의 브라우저")
            values = {"__NONCE__": nonce, "__WIDTH__": str(WIDTH), "__HEIGHT__": str(HEIGHT),
                      "__PERMIT__": json.dumps(permit), "__PROTOCOL__": json.dumps(PROTOCOL),
                      "__KEYS__": json.dumps(sorted(self.keys)), "__ENDED__": "4000", "__REPLACED__": "4001"}
            for name, value in values.items():
                result = result.replace(name, value)
            return HTMLResponse(result, headers={"Cache-Control": "no-store", "Referrer-Policy": "no-referrer",
                "X-Content-Type-Options": "nosniff",
                "Content-Security-Policy": f"default-src 'none'; script-src 'nonce-{nonce}'; style-src 'nonce-{nonce}'; "
                                           "connect-src 'self'; base-uri 'none'; form-action 'none'; frame-ancestors 'self'"})

        @app.websocket("/viewer/local-demo/{id}/device")
        async def device(id: str, ws: WebSocket):
            s = self.session
            offered = ws.scope.get("subprotocols", [])
            if (s is None or not _match(id, s.id) or not await self.valid(s)
                    or monotonic() >= s.created + PAIR_TTL
                    or len(offered) != 2 or offered[0] != DEVICE_PROTOCOL
                    or not _match(offered[1], s.pairing) or s.device is not None
                    or ws.headers.get("origin") is not None):
                await ws.close(1008)
                return
            # No await between final permit validation/consumption and reservation.
            s.pairing = None
            s.device = ws
            try:
                await ws.accept(subprotocol=DEVICE_PROTOCOL)
                while await self.valid(s):
                    try:
                        message = await asyncio.wait_for(ws.receive(), 2)
                    except TimeoutError:
                        continue
                    if message["type"] == "websocket.disconnect":
                        break
                    frame = message.get("bytes")
                    if (not isinstance(frame, bytes) or len(frame) > MAX_FRAME
                            or not frame.startswith(b"\xff\xd8") or not frame.endswith(b"\xff\xd9")):
                        break
                    s.frame = frame
                    s.fresh.set()
            except (WebSocketDisconnect, RuntimeError, OSError):
                pass
            finally:
                if s.device is ws:
                    await self.stop(s)

        @app.websocket("/viewer/local-demo/{id}/stream")
        async def stream(id: str, ws: WebSocket):
            s = await self.own(ws, id)
            offered = ws.scope.get("subprotocols", [])
            if (s is None or ws.headers.get("origin") != self.origin or len(offered) != 2
                    or offered[0] != PROTOCOL or monotonic() >= s.permit_deadline
                    or not _match(offered[1], s.permit) or s.device is None or s.viewer is not None):
                await ws.close(1008)
                return
            s.permit = None
            s.generation += 1
            generation = s.generation
            s.viewer = ws
            s.viewer_closed.clear()
            s.fresh.set()
            async def events():
                while await self.valid(s) and s.viewer is ws:
                    try:
                        event = await asyncio.wait_for(ws.receive(), 2)
                    except TimeoutError:
                        continue
                    if event["type"] == "websocket.disconnect":
                        return
                    raw = event.get("text")
                    if not isinstance(raw, str) or len(raw.encode("utf-8")) > MAX_EVENT:
                        return
                    try:
                        payload = json.loads(raw)
                        self.parse_event(payload, WIDTH, HEIGHT)
                    except (ValueError, TypeError, RecursionError):
                        return
                    if not await self.valid(s) or s.viewer is not ws:
                        return
                    await self.send_device(s, {"generation": generation, "event": payload})
            async def frames():
                while await self.valid(s) and s.viewer is ws:
                    try:
                        await asyncio.wait_for(s.fresh.wait(), 2)
                    except TimeoutError:
                        continue
                    s.fresh.clear()
                    if s.frame is not None:
                        await asyncio.wait_for(ws.send_bytes(s.frame), 2)
            tasks = []
            try:
                await ws.accept(subprotocol=PROTOCOL)
                tasks = [asyncio.create_task(events()), asyncio.create_task(frames())]
                await asyncio.wait(tasks, return_when=asyncio.FIRST_COMPLETED)
            except (WebSocketDisconnect, RuntimeError, OSError):
                pass
            finally:
                for task in tasks:
                    task.cancel()
                await asyncio.gather(*tasks, return_exceptions=True)
                if s.viewer is ws:
                    # Retain reservation until reset sent; no input from old generation afterward.
                    try:
                        if s.active() and s.device is not None:
                            await self.send_device(s, {"generation": generation, "event": {"t": "reset"}})
                    except Exception:
                        await self.stop(s)
                    finally:
                        if s.viewer is ws:
                            s.viewer = None
                            s.viewer_closed.set()
                with contextlib.suppress(Exception):
                    await ws.close(4000 if not s.active() else 1008)
