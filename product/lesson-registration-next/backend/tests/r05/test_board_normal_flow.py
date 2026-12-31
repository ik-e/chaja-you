"""Offline browser normal paths. Never send real board writes from tests."""
import html
import json
from contextlib import contextmanager
from datetime import datetime, timedelta, UTC
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import ssl
from tempfile import TemporaryDirectory
from threading import Thread
from pathlib import Path
from types import SimpleNamespace
from uuid import UUID

import pytest
from playwright.sync_api import sync_playwright

from app.adapters.browser.board import LE, PLAYA, compile_board_plan, execute_board_page, _bind
from app.adapters.browser.write_plan import WritePlanRejected
from app.ports.external import EffectState, WriteCommand
from app.ports.types import CreateTarget, LinkedDetail, Purpose


ROOT=Path(__file__).resolve().parents[2]/"app/adapters/platform_seed/references"
LID=UUID("11111111-1111-4111-8111-111111111111")


def inputs(route, base, pairs):
    return tuple({"field_id":f"field-{i}","binding":{"page_url":base,"locator":selector,"locator_kind":"fixed"},"value":value}
                 for i,(selector,value) in enumerate(pairs))


def command(pid, target, purpose, ref, rows=()):
    return WriteCommand(8,7,1,target,purpose,ref["version"],rows,expected_effects=(f"EXTERNAL_{purpose.value}",))


@pytest.mark.parametrize("route,key,pid",[(LE,"hiphople",6),(PLAYA,"hiphopplaya",5)])
def test_compile_board_exact_target_and_required_body(route,key,pid):
    ref=json.loads((ROOT/f"{key}.json").read_text(encoding="utf8"))["reference"]
    value="27718911" if route is LE else "음악홍보"
    cmd=command(pid,CreateTarget(pid,LID),Purpose.CREATE,ref,inputs(route,route.create,[(route.title,"Test title"),(route.body,"<p>Test body</p>" if route is PLAYA else "Test body"),(route.category,value)]))
    assert len(compile_board_plan(cmd,ref,route.origin).rows)==3
    with pytest.raises(WritePlanRejected):
        compile_board_plan(command(pid,CreateTarget(pid,LID),Purpose.CREATE,ref,cmd.inputs[:1]),ref,route.origin)
    with pytest.raises(WritePlanRejected):
        compile_board_plan(command(pid,LinkedDetail(pid,LID,"https://elsewhere.example/456"),Purpose.DELETE,ref),ref,route.origin)


@contextmanager
def offline_board_browser(pw):
    """Keep HTTP redirects synthetic too; Playwright routes only the first hop.

    Chromium resolves both fixture hostnames to an ephemeral loopback TLS server.
    All other DNS resolutions fail. The server serves only registered fixture
    GET responses, never forwards traffic, and refuses any unhandled mutation.
    """
    from cryptography import x509
    from cryptography.hazmat.primitives import hashes, serialization
    from cryptography.hazmat.primitives.asymmetric import rsa
    from cryptography.x509.oid import NameOID

    hosts = ("hiphopplaya.com", "hiphople.com")
    bridge = SimpleNamespace(responder=None, hits=[])
    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            host = self.headers.get("Host", "")
            url = f"https://{host}{self.path}"
            bridge.hits.append(url)
            if host not in hosts or bridge.responder is None:
                self.send_error(404)
                return
            request = SimpleNamespace(method="GET", url=url)
            def fulfill(status=200, headers=None, body="", content_type=None):
                self.send_response(status)
                if content_type:
                    self.send_header("Content-Type", content_type)
                for name, value in (headers or {}).items():
                    self.send_header(name, value)
                self.end_headers()
                self.wfile.write(body.encode("utf8") if isinstance(body, str) else body)
            bridge.responder(SimpleNamespace(request=request, fulfill=fulfill, abort=lambda: self.send_error(404)))
        def do_POST(self):
            self.send_error(405)
        def log_message(self, *_):
            pass

    with TemporaryDirectory() as tmp:
        key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
        name = x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, "offline-board-fixture")])
        now = datetime.now(UTC)
        certificate = (x509.CertificateBuilder().subject_name(name).issuer_name(name)
            .public_key(key.public_key()).serial_number(x509.random_serial_number())
            .not_valid_before(now - timedelta(days=1)).not_valid_after(now + timedelta(days=1))
            .add_extension(x509.SubjectAlternativeName([x509.DNSName(host) for host in hosts]), critical=False)
            .sign(key, hashes.SHA256()))
        cert_path, key_path = Path(tmp) / "cert.pem", Path(tmp) / "key.pem"
        cert_path.write_bytes(certificate.public_bytes(serialization.Encoding.PEM))
        key_path.write_bytes(key.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8, serialization.NoEncryption()))
        server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        tls = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        tls.load_cert_chain(cert_path, key_path)
        server.socket = tls.wrap_socket(server.socket, server_side=True)
        worker = Thread(target=server.serve_forever, daemon=True)
        worker.start()
        try:
            mapping = ", ".join([f"MAP {host} 127.0.0.1:{server.server_port}" for host in hosts] + ["MAP * ~NOTFOUND"])
            try:
                browser = pw.chromium.launch(headless=True, args=[f"--host-resolver-rules={mapping}", "--no-proxy-server"])
            except Exception as exc:
                pytest.skip(f"browser not available: {type(exc).__name__}")
            try:
                yield browser, bridge
            finally:
                browser.close()
        finally:
            server.shutdown()
            server.server_close()
            worker.join(timeout=2)


def run_offline_flow(browser, route, key, pid, *, bridge, save_status=200, delay_editor=False, native_redirect=False, wrong_redirect=False, script_redirect=False, borrowed=False, monkeypatch=None, native_recovery=False, alert_before_delayed_save=False, alert_after_response=False, alert_on_detail=False, wrong_owner=False):
    ref=json.loads((ROOT/f"{key}.json").read_text(encoding="utf8"))["reference"]
    target_url=_bind(route.detail,"314")
    edit_url=_bind(route.edit,"314")
    delete_url=_bind(route.delete,"314")
    listing="https://hiphople.com/market" if route is LE else "https://hiphopplaya.com/g2/bbs/board.php?bo_table=advertise"
    value="27718911" if route is LE else "음악홍보"
    state={"exists":False,"title":"","body":"","category":value,"writes":[],"unexpected":[]}
    ctx=browser.new_context(service_workers="block", ignore_https_errors=True)
    ctx.route("**/*", lambda route: route.abort())  # offline guard survives borrowed action route removal
    def form():
        name="title" if route is LE else "wr_subject"
        category="category_srl" if route is LE else "ca_name"
        frame='class="cke_wysiwyg_frame"' if route is LE else 'id="editor_ifr"'
        submit="cmd_reg" if route is LE else "submit_button"
        if native_recovery and not state["exists"]:submit="changed-save"
        content=html.escape("<body contenteditable=true>"+(state["body"] if route is PLAYA else html.escape(state["body"]))+"</body>",quote=True)
        category_html = (
            f"<select name='{category}'><option value='{value}'>{value}</option></select>"
            if route is LE else "".join(
                f'<label><input type="radio" name="{category}" value="{option}" {"checked" if option==state["category"] else ""}>{option}</label>'
                for option in ("음악홍보", "구인", "홍보")
            )
        )
        write_url=route.origin+("/g2/bbs/write_update.php" if route is PLAYA else "/" if native_recovery and not state["exists"] else "/fixture-write")
        property_name="innerHTML" if route is PLAYA else "innerText"
        result_target=target_url+("&first_view=yes" if route is PLAYA else "")
        editor_api=("""
        <script>window.tinymce={get(id){return id==='editor'?{getBody(){return document.querySelector('#editor_ifr').contentDocument.body},setContent(h){this.getBody().innerHTML=h;fetch('/unexpected-autosave',{method:'POST'}).catch(()=>{})},save(){}}:null}}</script>
        """ if route is PLAYA else "")
        form_attrs = "name='fwrite' method='post' onsubmit='return fwrite_submit(this);'" if route is PLAYA else f"action='{write_url}' method='post'"
        iframe=f'<iframe {frame} srcdoc="{content}"></iframe>'
        if delay_editor and route is PLAYA and state["exists"]:
            # Real editor scripts can hydrate after DOMContentLoaded and URL change.
            iframe=f'<div id="editor-slot"></div><script>setTimeout(()=>document.querySelector("#editor-slot").innerHTML={json.dumps(iframe)},400)</script>'
        if native_redirect:
            # Native dynamic form submission matches the observed live action.
            finish="alert('실명 정보가 입력되지 않았습니다.');setTimeout(()=>f.submit(),150);return false" if alert_before_delayed_save else "return true"
            return f"""<form {form_attrs}><input name='{name}' value='{html.escape(state['title'],quote=True)}'>
            <textarea id='editor' name='body' hidden></textarea>{category_html}{iframe}
            <button id='{submit}' type='submit'>Save</button></form>{editor_api}
            <script>function fwrite_submit(f){{f.action='{write_url}';f.querySelector('#editor').value=document.querySelector('iframe').contentDocument.body.innerHTML;{finish}}}</script>"""
        submit_type="submit" if native_recovery and route is LE and not state["exists"] else "button"
        return f"""<form {form_attrs}><input name='{name}' value='{html.escape(state["title"],quote=True)}'>
        {"<textarea id='editor' hidden></textarea>" if route is PLAYA else ""}
        {category_html}
        {iframe}<button id='{submit}' type='{submit_type}'>Save</button></form>
        {editor_api}<script>document.querySelector('button').onclick=(e)=>{{e.preventDefault();
          const payload={{title:document.querySelector('input').value,body:document.querySelector('iframe').contentDocument.body.{property_name},category:document.querySelector('select, input[type=radio]:checked').value}};
          fetch('{write_url}',{{method:'POST',body:JSON.stringify(payload)}}).then(()=>location.href='{result_target}');
        }}</script>"""
    def handle(r):
        req=r.request;url=req.url
        if url in (route.origin+"/fixture-write",route.origin+"/g2/bbs/write_update.php",route.origin+"/") and req.method=="POST":
            if native_redirect:
                from urllib.parse import parse_qs
                params=parse_qs(req.post_data)
                state.update(title=params["wr_subject"][0],body=params["body"][0],category=params["ca_name"][0])
            else:
                state.update(json.loads(req.post_data))
            state["exists"]=True;state["writes"].append("save")
            if native_redirect:
                dest=(target_url.replace("advertise","topicbox") if wrong_redirect else target_url)+"&first_view=yes"
                if script_redirect or alert_after_response:
                    dest=dest+"&page=0&sca=&sfl=&stx=&sst=&sod=&spt=0&page=0&mode="
                    alert="alert('실명 정보가 입력되지 않았습니다.');" if alert_after_response else ""
                    r.fulfill(status=200,content_type="text/html; charset=utf-8",body=f"<script>{alert}location.replace('{dest}');</script>")
                else:r.fulfill(status=303,headers={"Location":dest},body="")
            else:r.fulfill(status=save_status,body="ok")
            return
        if url==route.origin+"/fixture-delete" and req.method=="POST":
            state["exists"]=False;state["writes"].append("delete");r.fulfill(status=200,body="ok");return
        if req.method!="GET":
            state["unexpected"].append((req.method,req.url))
            r.abort();return
        if url in (route.create,edit_url):
            r.fulfill(status=200,content_type="text/html; charset=utf-8",body=form());return
        if url==target_url or (route is PLAYA and url in (target_url+"&first_view=yes",target_url+"&first_view=yes&page=0&sca=&sfl=&stx=&sst=&sod=&spt=0&page=0&mode=")):
            if not state["exists"]:
                if route is PLAYA:
                    r.fulfill(status=302,headers={"Location":listing},body="");return
                r.fulfill(status=404,body="gone");return
            if route is LE: delete=f'<a href="{delete_url}">Delete</a>'
            else:
                delete="""<a href="javascript:del('delete.php?bo_table=advertise&amp;wr_id=314')">Delete</a><script>function del(url){if(confirm("Delete this post?"))fetch("/fixture-delete",{method:"POST"}).then(()=>location.href="LIST")}</script>""".replace("LIST",listing)
            owner_edit='' if wrong_owner else f'<a href="{edit_url}">Edit</a>'
            notice="<script>alert('실명 정보가 입력되지 않았습니다.');</script>" if alert_on_detail else ''
            r.fulfill(status=200,content_type="text/html; charset=utf-8",body=f'{notice}{owner_edit}{delete}');return
        if route is LE and url==delete_url:
            r.fulfill(status=200,content_type="text/html; charset=utf-8",body="""<button class="ab-btn" type="submit" onclick="fetch('/fixture-delete',{method:'POST'}).then(()=>location.href='LIST')">Delete</button>""".replace("LIST",listing));return
        if native_recovery and route is PLAYA and url=="https://hiphopplaya.com/g2/bbs/new.php?mb_id=fixture&mode=latest_new":
            state["owner_read_after_delete"] = not state["exists"] and "delete" in state["writes"]
            rows='<div class="my_article_row"><div class="my_article_col1_row2"><a href="'+_bind(route.detail,"999")+'">Existing listing</a></div></div>'
            if state["exists"]:rows+='<div class="my_article_row"><div class="my_article_col1_row2"><a href="'+target_url+'">'+html.escape(state["title"])+'</a></div></div>'
            r.fulfill(status=200,content_type="text/html; charset=utf-8",body=rows+'<div class="list_admin_button"><span class="float_right hidden">\ucd1d '+str(1+int(state["exists"]))+'\uac1c\uc758 \uae00</span></div>');return
        if native_recovery and route is PLAYA and url==listing and not state["exists"]:
            r.fulfill(status=200,content_type="text/html; charset=utf-8",body='<button id="top_login"><i class="fa-user">owner</i></button><div id="outlogin_show"><a href="/g2/bbs/new.php?mb_id=fixture&mode=latest_new">My posts</a></div><div id="list_table">List</div>');return
        if native_recovery and route is LE and url=="https://hiphople.com/index.php?mid=main&act=dispMemberOwnDocument":
            rows='<li><h3 class="cnt_title">Existing lesson</h3><a class="hx" href="https://hiphople.com/market/999">item</a><div class="info"><span>Category\ub808\uc2a8</span></div></li>'
            if state["exists"]:rows+=f'<li><h3 class="cnt_title">{html.escape(state["title"])}</h3><a class="hx" href="{target_url}">item</a><div class="info"><span>Category\ub808\uc2a8</span></div></li>'
            r.fulfill(status=200,content_type="text/html; charset=utf-8",body=f'Total: {1+int(state["exists"])} Page 1 / 1<div class="my_cnts"><ol class="bd_lst">{rows}</ol></div>');return
        if url==listing:
            # The listing may render asynchronously after a successful delete.
            r.fulfill(status=200,content_type="text/html; charset=utf-8",body="""<script>setTimeout(()=>{document.body.innerHTML='<div id="list_table">List</div>'},120)</script>""");return
        r.abort()
    bridge.responder=handle
    ctx.route("**/*",handle)
    settings=SimpleNamespace(navigation_timeout_ms=3000)
    try:
        page=ctx.new_page(); page.set_default_timeout(3000); page.set_default_navigation_timeout(3000)
        if borrowed:
            from app.adapters.browser import writer as writer_module
            from app.adapters.browser.profile import ReadProfile
            from app.adapters.browser.session import BrowserSettings
            from app.adapters.browser.writer import ReferenceBrowserWriter
            ctx.set_default_timeout(3000); ctx.set_default_navigation_timeout(3000)
            def fixture_guard(context, hosts, **options):
                context.route("**/*", handle)
                return handle
            monkeypatch.setattr(writer_module, "install_write_host_guard", fixture_guard)
            class Live:
                def run_authorized_write(self, owner, platform, work, run):
                    assert (owner,platform,work)==(1,pid,7)
                    return True, run(page)
            def unexpected_open(*args):
                pytest.fail("opened another browser")
            writer=ReferenceBrowserWriter({pid:ReadProfile(pid,route.origin,"/account","#owner","#login")},
                unexpected_open,BrowserSettings(navigation_timeout_ms=3000,block_service_workers=native_recovery),True,live=Live())
            if native_recovery:
                from app.adapters.browser import native_recovery as recovery_module
                from app.adapters.browser.recovery_session import RecoverySessions,RecoveryKey
                from app.services.operations.digest import canonical_digest
                from datetime import datetime,UTC
                # The real fence's route.fetch is tested separately on localhost.
                # Keep all test transport intercepted in this synthetic platform.
                class FixtureFence:
                    def __init__(self,context,pages,approved_reads,**_):
                        self.context=context;self.active=True;self.blocked=0
                        def guard(r):
                            if r.request.method in {"GET","HEAD"} and r.request.url in approved_reads and r.request.frame.page in pages:r.fallback()
                            else:self.blocked+=1;r.abort()
                        self.guard=guard;context.route("**/*",guard)
                    def complete(self):return self.active and self.blocked==0
                    def close(self):
                        self.active=False;self.context.unroute("**/*",self.guard)
                monkeypatch.setattr(recovery_module,"ReadOnlyEffectFence",FixtureFence)
                registry=RecoverySessions(writer.live,lambda:datetime.now(UTC))
                writer.recovery_sessions=registry
                read_urls={listing,route.create,"https://hiphopplaya.com/g2/bbs/new.php?mb_id=fixture&mode=latest_new"} if route is PLAYA else {route.create,"https://hiphople.com/index.php?mid=main&act=dispMemberOwnDocument"}
                writer.recovery_scopes={route.origin:(canonical_digest(ref),frozenset(read_urls),"Save","button")}

        def execute(cmd):
            if borrowed:
                result=writer.execute(cmd,ref)
                assert ctx.pages==[page]
                return result
            # Each real board action uses its own dedicated page. The Playa
            # gate deliberately stays attached and disarmed until page close.
            action=ctx.new_page() if route is PLAYA else page
            action.set_default_timeout(3000);action.set_default_navigation_timeout(3000)
            try:
                return execute_board_page(action,compile_board_plan(cmd,ref,route.origin),cmd,ref,settings)
            finally:
                if action is not page:action.close()
        create=command(pid,CreateTarget(pid,LID),Purpose.CREATE,ref,inputs(route,route.create,[(route.title,"Fixture title"),(route.body,"<p>Fixture <br>body</p>" if route is PLAYA else "Fixture body"),(route.category,value)]))
        result=execute(create)
        if native_recovery:
            from dataclasses import replace
            assert result.effect is EffectState.NOT_REACHED and result.reason_code=="structure_changed",result
            assert state["writes"]==[]
            assert registry.proof(1,pid,7,create.claim_record_id) is not None
            key_ref=RecoveryKey(1,pid,7,create.claim_record_id+1,"inv-native-save")
            assert registry.promote(key_ref,create.claim_record_id)["native_continuation"] is True
            observed=registry.step(key_ref,{"tool_call_id":"observe","tool_name":"observe","arguments":{"page_ref":"form","scope_ref":"save-control"}})
            element=observed["bounded_projection"]["elements"][0]
            candidate=registry.step(key_ref,{"tool_call_id":"binding","tool_name":"propose_runtime_binding","arguments":{"semantic_ref":"native-save","observed_element_ref":element["element_ref"],"evidence_refs":[element["evidence_ref"]]}})
            assert candidate["execution_status"]=="completed"
            assert registry.step(key_ref,{"tool_call_id":"bad-click","tool_name":"click","arguments":{"page_ref":"form","action_ref_or_runtime_binding_ref":"native-save"}})["execution_status"]=="not_reached"
            assert state["writes"]==[]
            result=registry.execute_native(key_ref)
            assert result is not None and result.claim_record_id==key_ref.claim_id and result.effect is EffectState.CONFIRMED,result
            assert registry.execute_native(key_ref) is None and state["writes"]==["save"]
            writer.recovery_sessions=None;writer.recovery_scopes={}
        if save_status!=200 or wrong_redirect or wrong_owner:
            assert result.effect is EffectState.UNKNOWN, result
            assert state["writes"]==["save"]
            return
        assert result.effect==EffectState.CONFIRMED and result.url==target_url, result
        target=LinkedDetail(pid,LID,target_url)
        changes=[(route.title,"Updated title")]
        if route is PLAYA:changes.append((route.body,"<p>Updated body</p>"))
        old_values={route.title:"Fixture title",route.body:"<p>Fixture <br>body</p>" if route is PLAYA else "Fixture body"}
        update_rows=tuple({**row,"expected_previous":old_values[row["binding"]["locator"]]} for row in inputs(route,route.edit,changes))
        update=command(pid,target,Purpose.UPDATE,ref,update_rows)
        result=execute(update)
        assert result.effect==EffectState.CONFIRMED, result
        delete=command(pid,target,Purpose.DELETE,ref)
        result=execute(delete)
        assert result.effect==EffectState.CONFIRMED and not state["exists"],(result,state,page.url)
        assert state["writes"]==["save","save","delete"]
        assert not state["unexpected"]
        if route is PLAYA:
            assert listing in bridge.hits or state.get("owner_read_after_delete"), (
                "DELETE must be verified by exact redirect/readback or a fresh complete owned list")
    finally:ctx.close()


@pytest.mark.parametrize("route,key,pid",[(LE,"hiphople",6),(PLAYA,"hiphopplaya",5)])
@pytest.mark.parametrize("borrowed", [False, True])
def test_board_browser_offline_create_update_delete(route,key,pid,borrowed,monkeypatch):
    with sync_playwright() as pw, offline_board_browser(pw) as (browser, bridge):
        run_offline_flow(browser,route,key,pid,borrowed=borrowed,monkeypatch=monkeypatch,bridge=bridge)


def test_owned_le_paginated_read_excludes_other_categories_and_boards():
    from app.adapters.browser.board_read import LE_OWN,read_le_own
    from app.ports.external import ObservationStatus
    ref=json.loads((ROOT/"hiphople.json").read_text(encoding="utf8"))["reference"]
    with sync_playwright() as pw:
        try:browser=pw.chromium.launch(headless=True)
        except Exception as e:pytest.skip(f"browser not available: {type(e).__name__}")
        ctx=browser.new_context()
        def row(url,title,category):
            return f'<li><div class="rt_area"><h3 class="cnt_title">{title}</h3><div class="info"><span>Category{category}</span></div></div><a class="hx" href="{url}">Read More</a></li>'
        def handle(r):
            if r.request.method!="GET":r.abort();return
            u=r.request.url
            if u==LE_OWN:
                body='<div class="my_cnts">Total: 3 Page 1/2<ol class="bd_lst">'+row("https://hiphople.com/market/1","Lesson 1","레슨")+row("https://hiphople.com/workroom/9","Unrelated","Hiphop")+'</ol></div><div class="bd_pg"><a class="direction" href="'+LE_OWN+'&amp;page=2">Next</a></div>'
            elif u==LE_OWN+"&page=2":
                body='<div class="my_cnts">Total: 3 Page 2/2<ol class="bd_lst">'+row("https://hiphople.com/market/2","Lesson 2","레슨")+'</ol></div>'
            else:r.abort();return
            r.fulfill(status=200,content_type="text/html; charset=utf-8",body=body)
        ctx.route("**/*",handle)
        try:
            status,items=read_le_own(ctx.new_page(),ref)
            assert status is ObservationStatus.CONFIRMED
            assert [r["url"] for r in items]==["https://hiphople.com/market/1","https://hiphople.com/market/2"]
        finally:ctx.close();browser.close()


@pytest.mark.parametrize(('draft_controls','counts'),[
    ('<div>2026-12-25 11:25:03 에 저장된 글이 있습니다.</div><button aria-label="임시 저장된 글 삭제">Delete draft</button>',(1,1,1,1)),
    ('<div style="display:none">2026-12-25 11:25:03 에 저장된 글이 있습니다.</div>',(1,0,0,0)),
    ('<button aria-label="임시 저장된 글 삭제">Delete draft</button>',(0,1,0,1)),
])
def test_playa_existing_draft_blocks_before_any_input_or_submit(draft_controls,counts,caplog):
    ref=json.loads((ROOT/"hiphopplaya.json").read_text(encoding="utf8"))["reference"]
    cmd=command(5,CreateTarget(5,LID),Purpose.CREATE,ref,inputs(PLAYA,PLAYA.create,[
        (PLAYA.title,"New test title"), (PLAYA.body,"<p>New test body</p>"), (PLAYA.category,"홍보")
    ]))
    with sync_playwright() as pw:
        try: browser=pw.chromium.launch(headless=True)
        except Exception as e: pytest.skip(f"browser not available: {type(e).__name__}")
        ctx=browser.new_context()
        writes=[]
        def handle(r):
            if r.request.method!="GET":
                writes.append(r.request.method)
                r.abort()
                return
            r.fulfill(status=200, content_type="text/html; charset=utf-8",body="""
                <input name="wr_subject" value="">
                """+draft_controls+"""<iframe id="editor_ifr" srcdoc="<body contenteditable=true>"></iframe>
                <input type="radio" name="ca_name" value="홍보">
                <button id="submit_button">글 등록</button>
                <script>
                document.addEventListener("input",()=>fetch("/unexpected",{method:"POST"}));
                document.addEventListener("change",()=>fetch("/unexpected",{method:"POST"}));
                document.addEventListener("click",()=>fetch("/unexpected",{method:"POST"}));
                </script>
            """)
        ctx.route("**/*",handle)
        try:
            page=ctx.new_page()
            page.set_default_timeout(3000)
            result=execute_board_page(page,compile_board_plan(cmd,ref,PLAYA.origin),cmd,ref,SimpleNamespace(navigation_timeout_ms=3000))
            assert result.effect is EffectState.NOT_REACHED
            assert result.reason_code=="precondition_failed"
            assert page.locator('[name="wr_subject"]').input_value()==""
            assert not page.locator('[name="ca_name"]').is_checked()
            assert writes==[]
            diagnostic=next(r.getMessage() for r in caplog.records if 'playa_draft_precondition' in r.getMessage())
            assert f'marker_count={counts[0]} delete_control_count={counts[1]} visible_marker_count={counts[2]} visible_delete_control_count={counts[3]}' in diagnostic
            assert '2026-12-25' not in diagnostic and 'New test title' not in diagnostic
        finally:ctx.close();browser.close()

def test_playa_own_list_count_exact_and_mixed_board():
    from app.adapters.browser.board_read import read_playa_own,PLAYA_LIST
    from app.ports.external import ObservationStatus
    ref=json.loads((ROOT/"hiphopplaya.json").read_text(encoding="utf8"))["reference"]
    with sync_playwright() as pw:
        try:browser=pw.chromium.launch(headless=True)
        except Exception as e:pytest.skip(f"browser not available: {type(e).__name__}")
        ctx=browser.new_context()
        own="https://hiphopplaya.com/g2/bbs/new.php?mb_id=fixture&mode=latest_new"
        counter=[2]
        def handle(r):
            if r.request.method!="GET":r.abort();return
            if r.request.url==PLAYA_LIST:
                body=f"""<div id='top_login' onclick="setTimeout(()=>document.querySelector('#outlogin_show').hidden=false,250)"><i class='fa-user'>Account</i></div><div id='outlogin_show' hidden><a href='{own}'>Own posts</a></div>"""
            elif r.request.url==own:
                body=f'<div class="list_admin_button"><div class="float_right hidden">총 {counter[0]} 개의 글</div></div>'
                for board,id,title in (("advertise",314,"Lesson"),("hiphoptalk",42,"Unrelated")):
                    body+=f'<div class="my_article_row"><div class="my_article_col1_row2"><a href="https://hiphopplaya.com/g2/bbs/board.php?bo_table={board}&amp;wr_id={id}">{title}</a></div></div>'
            else:r.abort();return
            r.fulfill(status=200,content_type="text/html; charset=utf-8",body=body)
        ctx.route("**/*",handle)
        try:
            page=ctx.new_page()
            status,items=read_playa_own(page,ref)
            assert status is ObservationStatus.CONFIRMED
            assert [item["url"] for item in items]==[_bind(PLAYA.detail,"314")]
            counter[0]=3
            status,items=read_playa_own(page,ref)
            assert status is ObservationStatus.PARTIAL and len(items)==1
        finally:ctx.close();browser.close()


def test_playa_html_scope_rejects_script_or_resource():
    ref=json.loads((ROOT/"hiphopplaya.json").read_text(encoding="utf8"))["reference"]
    for rich in ('<p><script>alert(1)</script></p>','<p><img src="https://other.example/img"></p>','<p onclick="foo()">bad</p>'):
        cmd=command(5,CreateTarget(5,LID),Purpose.CREATE,ref,inputs(PLAYA,PLAYA.create,[
            (PLAYA.title,"Title"),(PLAYA.body,rich),(PLAYA.category,"홍보")
        ]))
        with pytest.raises(WritePlanRejected):compile_board_plan(cmd,ref,PLAYA.origin)


def test_playa_editor_asset_allowlist_only_observed_read_resources():
    from app.adapters.browser.writer import _playa_editor_asset
    url="https://dev.mania.kr/common/module/tinymce/js/tinymce/tinymce.min.js"
    def req(u=url, method="GET", kind="script"):
        return SimpleNamespace(url=u,method=method,resource_type=kind)
    assert _playa_editor_asset(req())
    assert _playa_editor_asset(req(url+"?v=123"))
    assert _playa_editor_asset(req(method="HEAD"))
    assert not _playa_editor_asset(req(method="POST"))
    assert not _playa_editor_asset(req(kind="document"))
    assert not _playa_editor_asset(req(u="https://dev.mania.kr/account"))
    assert not _playa_editor_asset(req(u=url.replace("https:","http:")))
    assert not _playa_editor_asset(req(u=url.replace("dev.mania.kr","dev.mania.kr.evil.example")))


@pytest.mark.parametrize('late_post',[False,True])
def test_playa_realname_notice_without_receipt_is_unknown_and_late_write_blocked(late_post):
    ref=json.loads((ROOT/"hiphopplaya.json").read_text(encoding="utf8"))["reference"]
    cmd=command(5,CreateTarget(5,LID),Purpose.CREATE,ref,inputs(PLAYA,PLAYA.create,[
        (PLAYA.title,"New test title"),(PLAYA.body,"<p>New test body</p>"),(PLAYA.category,"\ud64d\ubcf4")
    ]))
    with sync_playwright() as pw:
        try: browser=pw.chromium.launch(headless=True)
        except Exception as e:pytest.skip(f"browser not available: {type(e).__name__}")
        ctx=browser.new_context()
        writes=[]
        def handle(r):
            if r.request.method != "GET":
                writes.append(r.request.url)
                r.abort()
                return
            if r.request.url != PLAYA.create:
                r.abort()
                return
            late=";setTimeout(()=>fetch('/g2/bbs/write_update.php',{method:'POST'}).catch(()=>{}),900)" if late_post else ""
            r.fulfill(status=200,content_type="text/html; charset=utf-8",body="""
                <form action="https://hiphopplaya.com/g2/bbs/write_update.php" method="post">
                <input name="wr_subject" value="">
                <iframe id="editor_ifr" srcdoc="<body contenteditable=true>"></iframe>
                <input type="radio" name="ca_name" value="\ud64d\ubcf4">
                <button type="button" onclick="alert('\uc2e4\uba85 \uc815\ubcf4\uac00 \uc785\ub825\ub418\uc9c0 \uc54a\uc558\uc2b5\ub2c8\ub2e4.')"""+late+"""" id="submit_button">Save</button>
                </form>
                <script>window.tinymce={get(){return {getBody(){return document.querySelector('#editor_ifr').contentDocument.body},setContent(h){this.getBody().innerHTML=h},save(){}}}};</script>
            """)
        ctx.route("**/*",handle)
        try:
            page=ctx.new_page(); page.set_default_timeout(3000)
            result=execute_board_page(page,compile_board_plan(cmd,ref,PLAYA.origin),cmd,ref,SimpleNamespace(navigation_timeout_ms=350))
            assert result.effect is EffectState.UNKNOWN, result
            assert result.reason_code=="response_lost"
            if late_post:page.wait_for_timeout(1100)
            assert not writes
        finally:ctx.close(); browser.close()


@pytest.mark.parametrize('scenario', ['before_delayed_save','after_response','on_detail','wrong_owner','wrong_board'])
def test_playa_realname_notice_requires_one_receipt_and_owned_readback(scenario):
    """The native alert is informational; exact accepted effect/readback rules remain."""
    with sync_playwright() as pw, offline_board_browser(pw) as (browser, bridge):
        run_offline_flow(browser,PLAYA,'hiphopplaya',5,bridge=bridge,native_redirect=True,
            alert_before_delayed_save=scenario=='before_delayed_save',
            alert_after_response=scenario in {'after_response','wrong_owner','wrong_board'},
            alert_on_detail=scenario=='on_detail',wrong_owner=scenario=='wrong_owner',wrong_redirect=scenario=='wrong_board')


def test_playa_edit_cosmetic_suffix_and_wrong_board_rejected():
    from app.adapters.browser.board import _playa_edit_matches
    expected=_bind(PLAYA.edit,"314")
    assert _playa_edit_matches(expected+"&page=&mode=", expected)
    assert not _playa_edit_matches(expected.replace("advertise","topicbox")+"&page=&mode=",expected)
    assert not _playa_edit_matches(expected.replace("314","315")+"&page=&mode=",expected)
    assert not _playa_edit_matches(expected+"&page=1&mode=",expected)
    assert not _playa_edit_matches(expected+"&page=&mode=&wr_id=315",expected)


def test_playa_comparable_html_only_interparagraph_newline():
    from app.services.lesson.playa_html import comparable_playa_html
    assert comparable_playa_html("<p>a</p>\n<p>b</p>")==comparable_playa_html("<p>a</p><p>b</p>")
    assert comparable_playa_html("<p>a b</p>")!=comparable_playa_html("<p>ab</p>")
    assert comparable_playa_html("<p>a\nb</p>")!=comparable_playa_html("<p>ab</p>")


def test_playa_delete_return_requires_exact_advertise_listing():
    from app.adapters.browser.board import _playa_listing_matches
    base="https://hiphopplaya.com/g2/bbs/board.php?bo_table=advertise"
    assert _playa_listing_matches(base)
    assert _playa_listing_matches(base+"&page=0&page=0&mode=")
    assert not _playa_listing_matches(base.replace("advertise","topicbox")+"&page=0&page=0&mode=")
    assert not _playa_listing_matches(base+"&wr_id=314")
    assert not _playa_listing_matches(base+"&page=1&page=0&mode=")


@pytest.mark.parametrize("save_status,delay_editor",[(200,True),(500,False)])
def test_playa_save_result_requires_response_and_waits_for_editor(save_status,delay_editor):
    with sync_playwright() as pw, offline_board_browser(pw) as (browser, bridge):
        run_offline_flow(browser,PLAYA,"hiphopplaya",5,save_status=save_status,delay_editor=delay_editor,bridge=bridge)


@pytest.mark.parametrize("wrong_redirect",[False,True])
def test_playa_native_post_redirect_must_identify_same_board(wrong_redirect):
    with sync_playwright() as pw, offline_board_browser(pw) as (browser, bridge):
        run_offline_flow(browser,PLAYA,"hiphopplaya",5,native_redirect=True,wrong_redirect=wrong_redirect,bridge=bridge)


def test_playa_200_native_script_result():
    with sync_playwright() as pw, offline_board_browser(pw) as (browser, bridge):
        run_offline_flow(browser,PLAYA,"hiphopplaya",5,native_redirect=True,script_redirect=True,bridge=bridge)

def test_playa_script_response_rejects_unrelated_or_ambiguous_targets():
    from app.adapters.browser.board import _playa_script_target
    target=_bind(PLAYA.detail,"314")
    assert _playa_script_target(f"<script>location.replace('{target}&page=0&mode=');</script>")=="314"
    assert _playa_script_target(f"<script>alert('notice');location.href='{target}';</script>")=="314"
    assert _playa_script_target(f"<p>location.href='{target}'</p>") is None
    assert _playa_script_target(f"<script>if(false)location.href='{target}';</script>") is None
    assert _playa_script_target(f"<script>location.href='{target.replace('advertise','topicbox')}';</script>") is None
    assert _playa_script_target(f"<script>location.href='{target}';</script><script>location.href='{target.replace('314','315')}';</script>") is None


def test_playa_browser_encoded_owner_and_result_url_separators():
    from app.adapters.browser.board import _playa_script_target,_playa_js_url
    target=_bind(PLAYA.detail,"314")
    encoded=target.replace("&",r"\x26")
    assert _playa_script_target(f"<script>location.replace('{encoded}');</script>")=="314"
    raw=r"./delete.php?bo_table=advertise\x26wr_id=314\x26page=\x26mode="
    assert _playa_js_url(raw)=="./delete.php?bo_table=advertise&wr_id=314&page=&mode="
    assert _playa_script_target(f"<script>location.href='{encoded.replace('advertise','topicbox')}';</script>") is None


def test_playa_observed_create_and_update_return_url_exact_defaults():
    from app.adapters.browser.board import _id
    target=_bind(PLAYA.detail,"177469")
    actual=target+"&first_view=yes&page=0&sca=&sfl=&stx=&sst=&sod=&spt=0&page=0&mode="
    assert _id(PLAYA.detail,actual)=="177469"
    assert _id(PLAYA.detail,actual.replace("advertise","topicbox")) is None
    assert _id(PLAYA.detail,actual+"&wr_id=177349") is None
    assert _id(PLAYA.detail,actual.replace("stx=","stx=unobserved")) is None
    assert _id(PLAYA.detail,actual+"&action=delete") is None
    assert _id(PLAYA.detail,actual.replace("page=0&page=0","page=0&page=1").replace("spt=0&page=0","spt=0&page=1")) is None


def test_playa_actual_native_writer_recovery_of_changed_save_control(monkeypatch):
    with sync_playwright() as pw, offline_board_browser(pw) as (browser, bridge):
        run_offline_flow(browser,PLAYA,"hiphopplaya",5,borrowed=True,native_recovery=True,monkeypatch=monkeypatch,bridge=bridge)


def test_le_actual_native_writer_recovery_of_changed_save_control(monkeypatch):
    with sync_playwright() as pw, offline_board_browser(pw) as (browser, bridge):
        run_offline_flow(browser,LE,"hiphople",6,borrowed=True,native_recovery=True,monkeypatch=monkeypatch,bridge=bridge)

@pytest.mark.parametrize(
    "case, expected",
    [("redirect_absent", True), ("missing", True), ("gone", True),
     ("present", False), ("wrong_board", False), ("forbidden", False),
     ("detail_still_present", False), ("wrong_target", False)],
)
def test_playa_delete_readback_exact_offline_evidence(case, expected):
    from app.adapters.browser.board import _playa_delete_readback

    target = _bind(PLAYA.detail, "314")
    other = _bind(PLAYA.detail, "999")
    listing = "https://hiphopplaya.com/g2/bbs/board.php?bo_table=advertise"
    wrong_board = listing.replace("advertise", "topicbox")
    requests = []

    def handle(route):
        request = route.request
        requests.append((request.method, request.url))
        assert request.method == "GET"
        if request.url == target:
            if case in {"missing", "gone", "forbidden", "detail_still_present"}:
                status = {"missing": 404, "gone": 410, "forbidden": 403, "detail_still_present": 200}[case]
                route.fulfill(status=status, content_type="text/html", body="<div id='writeSubject'>Detail</div>")
            else:
                destination = wrong_board if case == "wrong_board" else other if case == "wrong_target" else listing
                route.fulfill(status=302, headers={"Location": destination}, body="")
        elif request.url == other:
            route.fulfill(status=404, body="wrong target")
        elif request.url in {listing, wrong_board}:
            link = f"<a class='list_subject_a' href='{html.escape(target, quote=True)}'>Target</a>" if case == "present" else ""
            route.fulfill(status=200, content_type="text/html", body=f"<div id='list_table'>{link}List</div>")
        else:
            route.abort()

    with sync_playwright() as pw, offline_board_browser(pw) as (browser, bridge):
        context = browser.new_context(ignore_https_errors=True, service_workers="block")
        try:
            bridge.responder = handle
            context.route("**/*", handle)
            page = context.new_page()
            assert _playa_delete_readback(page, PLAYA, target, 3000) is expected
            assert requests[0] == ("GET", target)
            assert len([r for r in requests if r == ("GET", target)]) == 1
            if case in {"redirect_absent", "present", "wrong_board", "wrong_target"}:
                assert bridge.hits, "redirect request must reach local TLS fixture"
        finally:
            context.close()
