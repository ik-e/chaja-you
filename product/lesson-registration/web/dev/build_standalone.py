"""화면을 서버 없이 열리는 HTML 한 파일로 묶는다(시연·공유용). 사용: python3 dev/build_standalone.py <출력 경로>

브라우저 안의 모의 서버(dev/sim-server.js)가 fetch를 대신하므로 실제 R03·R02·R05와는 무관하다. 외부 주소로는 아무것도 보내지 않는다.
"""
import json
import re
import sys
from pathlib import Path

WEB = Path(__file__).resolve().parent.parent
IMPORT = re.compile(r'from\s+"\./([\w-]+\.js)"')


def main(out):
    modules = {p.name: p.read_text(encoding="utf-8") for p in sorted((WEB / "js").glob("*.js"))}
    modules["sim-server.js"] = (WEB / "dev" / "sim-server.js").read_text(encoding="utf-8")
    old = "\"서버 연결됨\""
    if old not in modules["main.js"]:
        raise SystemExit("main.js의 연결 표시 문구를 찾지 못했습니다")
    modules["main.js"] = modules["main.js"].replace(old, "\"모의 서버(시연용)\"")

    # 의존하는 모듈이 먼저 만들어지도록 정렬(순환 없음)
    order, seen = [], set()

    def visit(name):
        if name in seen:
            return
        seen.add(name)
        for dep in IMPORT.findall(modules[name]):
            visit(dep)
        order.append(name)

    visit("main.js")
    visit("sim-server.js")
    payload = json.dumps({"order": order, "src": {n: modules[n] for n in order}}, ensure_ascii=False).replace("</", "<\\/")

    html = (WEB / "index.html").read_text(encoding="utf-8")
    css = (WEB / "styles" / "app.css").read_text(encoding="utf-8")
    html = html.replace('<link rel="stylesheet" href="styles/app.css">', f"<style>\n{css}\n</style>")
    sim_note = ('<div class="notice" role="note" style="background:#fff7d6"><div class="wrap notice-row"><span class="tag" style="background:#8a6d00">시연용</span>'
                '<span>서버 없이 이 파일만으로 동작하는 시연본입니다. 브라우저 안의 모의 서버가 응답하며 실제 R02·R03·R05와 연결되지 않습니다. 입력은 이 탭에만 남습니다.</span></div></div>')
    if '<main id="app">' not in html:
        raise SystemExit("index.html에서 main 시작 줄을 찾지 못했습니다")
    html = html.replace('<main id="app">', sim_note + '\n<main id="app">', 1)
    boot = """<script id="lr-src" type="application/json">%s</script>
<script>
(async () => {
  const { order, src } = JSON.parse(document.getElementById("lr-src").textContent);
  const urls = {};
  for (const name of order) {
    const code = src[name].replace(/from\\s+"\\.\\/([\\w-]+\\.js)"/g, (_, d) => 'from "' + urls[d] + '"');
    urls[name] = URL.createObjectURL(new Blob([code], { type: "text/javascript" }));
  }
  const sim = await import(urls["sim-server.js"]);
  window.fetch = sim.createSimFetch(); // 이 시연본의 모든 서버 호출은 브라우저 안 모의 서버로 간다
  window.__LR_SIM__ = true; // 시연 조건 중 서버가 결과를 정하는 것(크몽 명시 거부)도 켠다
  await import(urls["main.js"]);
})().catch((e) => { document.body.insertAdjacentHTML("afterbegin", '<p style="padding:16px;color:#b00">시연본을 시작하지 못했습니다: ' + String(e.message).replace(/</g, "&lt;") + "</p>"); });
</script>""" % payload
    html = re.sub(r'<script type="module" src="js/main.js"></script>', lambda _: boot, html)
    if "lr-src" not in html:
        raise SystemExit("index.html에서 main.js 불러오는 줄을 찾지 못했습니다")
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    Path(out).write_text(html, encoding="utf-8")
    print(f"wrote {out} ({len(html) // 1024} KiB)")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    main(sys.argv[1])
