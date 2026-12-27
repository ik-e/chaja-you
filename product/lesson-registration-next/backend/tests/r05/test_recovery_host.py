"""Same-context native Playwright recovery against a wholly synthetic page."""
from datetime import UTC,datetime,timedelta
import pytest
from playwright.sync_api import sync_playwright, Error
from app.adapters.browser.recovery_host import PlaywrightRecoveryHost, SemanticControl
from app.ai.work_recovery import FieldScope, HostResult, RecoveryScope, ToolBroker

URL="https://fixture.invalid/edit"
NOW=datetime(2026,12,27,tzinfo=UTC)


@pytest.mark.parametrize("mode",["unique","ambiguous","changed","no_effect_executor"])
def test_bound_playwright_host(mode):
    with sync_playwright() as pw:
        try: browser=pw.chromium.launch(headless=True)
        except Error: pytest.skip("test browser unavailable")
        ctx=browser.new_context();page=ctx.new_page();requests=[]
        duplicate='<label>Title<input id="duplicate"></label>' if mode=='ambiguous' else ''
        html=f'<form id="scope"><label>Title<input id="new-shape"></label>{duplicate}<input type="password" aria-label="Password" value="fixture-secret">' \
             '<label>Category<select id="category"><option>Rap</option><option>Vocal</option></select></label><button type="button" id="save">Save</button></form>'
        def route(r):
            requests.append(r.request.url)
            if r.request.url==URL and r.request.method=='GET':r.fulfill(status=200,content_type='text/html',body=html)
            else:r.abort()
        ctx.route('**/*',route)
        page.goto(URL)
        scopes=RecoveryScope(frozenset({'edit'}),{'edit':frozenset({'form'})},{'save':'edit'},
            {'title':FieldScope('edit',frozenset({'v1'})), 'category':FieldScope('edit',frozenset(),frozenset({'c1'}))})
        semantics={'title':SemanticControl('edit','form','textbox','Title','input','#old-shape'),
                   'category':SemanticControl('edit','form','combobox','Category','select','#category'),
                   'save':SemanticControl('edit','form','button','Save','button','#save')}
        effects=[]
        def native(call,locator,value):
            effects.append((call.tool_name,call.semantic_ref))
            if call.tool_name=='fill': locator.fill(value); assert locator.input_value()==value
            elif call.tool_name=='select_option':locator.select_option(label=value);assert locator.input_value()==value
            elif call.tool_name=='click':locator.click()
            return HostResult('completed','not_reached')  # local HTML only, no external business mutation
        host=PlaywrightRecoveryHost(page,pages={'edit':URL},scopes={('edit','form'):'#scope'},semantics=semantics,
                                   values={'v1':'Approved title','c1':'Vocal'},active=lambda:True,read_guard_active=lambda:True,
                                   effect_executor=native if mode!='no_effect_executor' else None)
        broker=ToolBroker(scopes,host,lambda:NOW,NOW+timedelta(seconds=120),8,'inv',lambda:True,current_page='edit')
        def call(n,name,**args):return broker.handle({'tool_call_id':str(n),'tool_name':name,'arguments':args})
        observed=call(1,'observe',page_ref='edit',scope_ref='form')
        elements=observed['bounded_projection']['elements'];assert 'fixture-secret' not in repr(elements)
        assert not any(e['label']=='Password' for e in elements)
        candidate=next(e for e in elements if e['label']=='Title')
        bound=call(2,'propose_runtime_binding',semantic_ref='title',observed_element_ref=candidate['element_ref'],evidence_refs=[candidate['evidence_ref']])
        if mode=='ambiguous': assert bound['execution_status']=='not_reached'
        else:
            ref=bound['bounded_projection']['runtime_binding_ref']
            if mode=='changed': page.locator('#new-shape').evaluate("el=>el.setAttribute('aria-label','Other')")
            done=call(3,'fill',page_ref='edit',field_ref_or_runtime_binding_ref=ref,approved_value_ref='v1')
            if mode=='unique':
                assert done['execution_status']=='completed' and page.locator('#new-shape').input_value()=='Approved title'
                assert call(4,'select_option',page_ref='edit',field_ref_or_runtime_binding_ref='category',approved_option_ref='c1')['execution_status']=='completed'
                assert call(5,'click',page_ref='edit',action_ref_or_runtime_binding_ref='save')['execution_status']=='completed'
                assert effects==[('fill','title'),('select_option','category'),('click','save')]
            else: assert done['execution_status']=='not_reached' and not effects
        assert set(requests)=={URL}
        ctx.close();browser.close()
