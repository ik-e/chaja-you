"""Laptop fixture runner. Connects only to a specified development CloudFront
viewer route; the rendered browser has no external network or real accounts.
Run in a temporary Python 3.12 venv with Playwright and websockets installed.
"""
import argparse
import asyncio
import getpass
import json
import re
from urllib.parse import urlsplit

from playwright.async_api import async_playwright
from websockets.asyncio.client import connect

FRAME_LIMIT = 1024 * 1024
DEVICE_PROTOCOL = "chajayou.demo.device.v1"
TOKEN = re.compile(r"[A-Za-z0-9_-]{43}")
WIDTH, HEIGHT = 640, 400
KEYS = {"Enter", "Tab", "Escape", "Backspace", "Delete", "Home", "End", "PageUp", "PageDown",
        "ArrowUp", "ArrowDown", "ArrowLeft", "ArrowRight"}
FIXTURE = """<!doctype html><meta charset=utf-8><style>
body{font:17px sans-serif;margin:20px;background:#fff;color:#18202a}
h2{font-size:20px}small{color:#a12c3c}input,select,button{font:inherit;padding:7px;margin:5px}
#result{padding:8px;white-space:pre-wrap;border:1px solid #d2d2d2}
</style><h2>올리오 · 플랫폼 모의 화면</h2>
<small>시연용 가상 데이터 · 실제 등록·계정·외부 사이트 연결 없음</small>
<div><select id=p><option>크몽</option><option>숨고</option><option>프람피</option>
<option>힙합플레이야</option><option>뮬</option><option>힙합LE</option></select>
<input id=t value="모의 랩 레슨" aria-label="시험 제목"></div>
<button id=c>모의 등록</button><button id=r>모의 조회</button><button id=u>모의 수정</button><button id=d>모의 삭제</button>
<pre id=result aria-live=polite>등록물 없음</pre>
<script>
const db=new Map(); let next=1; const p=document.querySelector('#p'), t=document.querySelector('#t'), out=document.querySelector('#result');
function display(m){out.textContent='[모의] '+p.value+' — '+m;out.style.background=db.has(p.value)?'#d8f1da':'#ffffff'}
function read(){display(db.has(p.value)?JSON.stringify(db.get(p.value)): '등록물 없음')}
document.querySelector('#c').onclick=()=>{if(db.has(p.value))return display('이미 등록됨');
db.set(p.value,{id:'MOCK-'+String(next++),title:t.value});read()};
document.querySelector('#r').onclick=read;
document.querySelector('#u').onclick=()=>{if(!db.has(p.value))return display('등록물 없음');db.get(p.value).title=t.value;read()};
document.querySelector('#d').onclick=()=>{db.delete(p.value);read()};p.onchange=read;
</script>"""


def endpoint(origin, session):
    p = urlsplit(origin)
    if (p.scheme != "https" or not p.hostname or not p.hostname.endswith(".cloudfront.net")
            or p.username or p.password or p.port is not None or p.path or p.query or p.fragment
            or not TOKEN.fullmatch(session)):
        raise ValueError("exact HTTPS development origin and pairing session required")
    return f"wss://{p.netloc}/viewer/local-demo/{session}/device"


async def run(address, permit):
    async with async_playwright() as pw:
        browser = await pw.chromium.launch(channel="chrome", headless=True,
            args=["--disable-background-networking", "--host-resolver-rules=MAP * ~NOTFOUND"])
        try:
            ctx = await browser.new_context(viewport={"width": WIDTH, "height": HEIGHT}, service_workers="block")
            await ctx.route("**/*", lambda route: route.abort())
            page = await ctx.new_page()
            await page.set_content(FIXTURE)
            async with connect(address, subprotocols=[DEVICE_PROTOCOL, permit],
                               max_size=2048, max_queue=2, open_timeout=10) as line:
                if line.subprotocol != DEVICE_PROTOCOL:
                    raise RuntimeError("device handshake rejected")
                generation = 0
                down = False
                async def frame():
                    image = await page.screenshot(type="jpeg", quality=60, timeout=3000)
                    if len(image) > FRAME_LIMIT:
                        raise RuntimeError("frame too large")
                    await asyncio.wait_for(line.send(image), 2)
                await frame()
                while True:
                    try:
                        raw = await asyncio.wait_for(line.recv(), .5)
                    except TimeoutError:
                        await frame()
                        continue
                    if not isinstance(raw, str):
                        raise ValueError("unexpected binary command")
                    msg = json.loads(raw)
                    if set(msg) != {"generation", "event"} or type(msg["generation"]) != int:
                        raise ValueError("invalid command")
                    g, e = msg["generation"], msg["event"]
                    if g < generation or not isinstance(e, dict):
                        continue
                    generation = g
                    kind = e.get("t")
                    if kind == "reset" and set(e) == {"t"}:
                        if down:
                            await page.mouse.move(0, 0)
                            await page.mouse.up()
                            down = False
                        generation = g + 1
                    elif kind in {"mouse", "wheel"}:
                        x, y = e.get("x"), e.get("y")
                        if not all(type(v) in (int,float) and 0 <= v <= bound for v,bound in ((x,WIDTH),(y,HEIGHT))):
                            raise ValueError("invalid coordinates")
                        await page.mouse.move(x,y)
                        if kind == "mouse" and set(e) == {"t","x","y","a"}:
                            action = e["a"]
                            if action == "down" and not down: await page.mouse.down(); down=True
                            elif action == "up" and down: await page.mouse.up(); down=False
                            elif action not in {"down","up","move"}: raise ValueError("bad action")
                        elif kind == "wheel" and set(e) == {"t","x","y","dy"} and type(e["dy"]) in (int,float) and -2000 <= e["dy"] <= 2000:
                            await page.mouse.wheel(0,e["dy"])
                        else: raise ValueError("invalid input")
                    elif kind == "text" and set(e) == {"t","v"} and isinstance(e["v"],str) and 0<len(e["v"])<=200 and e["v"].isprintable():
                        await page.keyboard.insert_text(e["v"])
                    elif kind == "key" and set(e) == {"t","k"} and isinstance(e["k"],str) and e["k"] in KEYS:
                        await page.keyboard.press(e["k"])
                    elif kind == "nav" and e == {"t":"nav","a":"back"}:
                        # The synthetic fixture contains no navigation history.
                        pass
                    else:
                        raise ValueError("unknown command")
                    await frame()
        finally:
            await browser.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Allio isolated local browser demo (synthetic only)")
    parser.add_argument("--origin", required=True)
    parser.add_argument("--session", required=True)
    args = parser.parse_args()
    token = getpass.getpass("One-time pairing permit: ")
    if not TOKEN.fullmatch(token):
        raise SystemExit("Invalid pairing permit")
    try:
        asyncio.run(run(endpoint(args.origin, args.session), token))
    except Exception:
        # Never include socket URLs, permits, typed values or frame content in logs.
        raise SystemExit("Local demo disconnected or denied. Start a new pairing.")
