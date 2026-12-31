"""Read-only private practice-board candidate; no real external traffic or runtime admission."""
import json

import pytest
from playwright.sync_api import sync_playwright

from app.adapters.browser.board import PLAYA, _id, _playa_has_existing_draft, compile_board_plan
from app.adapters.browser.write_plan import WritePlanRejected
from app.adapters.platform_seed import load_read_roles, load_seeds
from app.ports.types import CreateTarget, LinkedDetail, Purpose
from tests.r05.test_board_normal_flow import ROOT, LID, command, inputs, offline_board_browser


CANDIDATE = json.loads((ROOT.parent/'reference_candidates/hiphopplaya-topicbox-observation.json').read_text(encoding='utf8'))
REF = json.loads((ROOT/'hiphopplaya.json').read_text(encoding='utf8'))['reference']
FORM = CANDIDATE['observed_create_form']
CREATE = 'https://hiphopplaya.com/g2/bbs/write.php?bo_table=topicbox'
# Arbitrary synthetic ID; never navigate to an existing owner's entry.
DETAIL = CANDIDATE['identity']['observed_detail_href_shape'].replace('{id}', '314159')


def test_candidate_not_loaded_or_admitted_for_production_writes():
    assert CANDIDATE['runtime_admission'] is False
    assert CANDIDATE['operation_status']['CREATE'] == 'alert_then_later_owned_post_present_receipt_unobserved'
    assert CANDIDATE['operation_status']['UPDATE'] == 'not_run'
    assert CANDIDATE['operation_status']['DELETE'] == 'not_run'
    assert CANDIDATE['draft_operation_status']['CREATE'] == 'native_save_and_reload_confirmed_existing_slot_explicitly_superseded'
    assert CANDIDATE['draft_operation_status']['independent_post_id_created'] is False
    assert CANDIDATE['draft_operation_status']['draft_slot_isolation_proven'] is False
    assert CANDIDATE['native_draft_evidence']['prior_disposable_slot_superseded_under_explicit_approval'] is True
    assert CANDIDATE['native_draft_evidence']['final_draft_marker_count'] == 0
    assert CANDIDATE['native_draft_evidence']['final_existing_post_2081_count'] == 1
    assert CANDIDATE['native_post_gate']['observed_scope'] == 'topicbox_only'
    assert CANDIDATE['separate_public_advertise_form_observation']['real_name_gate_on_advertise'] == 'later_native_alert_with_confirmed_publication_177857'
    assert CANDIDATE['native_post_gate']['later_owned_qa_post_present'] == '2085'
    assert CANDIDATE['separate_public_advertise_native_trial']['product_w03_crud_confirmed'] is False
    assert CANDIDATE['separate_public_advertise_native_trial']['final_exact_id_row_count'] == 0
    seed = next(s for s in load_seeds() if s.key == 'hiphopplaya')
    assert seed.reference == REF and seed.reference['version'] == 3
    assert 'topicbox' not in json.dumps(seed.reference)
    assert 'topicbox' not in json.dumps(load_read_roles()[PLAYA.origin])
    assert _id(PLAYA.detail, DETAIL) is None
    rows = inputs(PLAYA, CREATE, [(PLAYA.title, 'QA fixture'), (PLAYA.body, '<p>QA fixture</p>')])
    with pytest.raises(WritePlanRejected, match='approved_input_reference_mismatch'):
        compile_board_plan(command(5, CreateTarget(5,LID),Purpose.CREATE,REF,rows),REF,PLAYA.origin)
    for purpose in (Purpose.UPDATE,Purpose.DELETE):
        with pytest.raises(WritePlanRejected, match='reference_page_url_parameter_unresolved'):
            compile_board_plan(command(5,LinkedDetail(5,LID,DETAIL),purpose,REF),REF,PLAYA.origin)


@pytest.mark.parametrize('existing_draft', [True, False])
def test_private_practice_form_only_observation_never_authorizes_write(existing_draft):
    """Even a fixture with absent marker does not prove independence or enable writes."""
    saved = ('<div>2026-12-26 21:16:49 에 저장된 글이 있습니다.</div>'
             '<button aria-label="임시 저장된 글 삭제">임시 저장된 글 삭제</button>') if existing_draft else ''
    body = f'''<!doctype html><form method="POST">
        <input type="text" id="wr_subject" name="wr_subject" value="">
        <input type="hidden" name="bo_table">
        <iframe id="editor_ifr" title="서식 텍스트 영역" srcdoc="<body contenteditable=true>"></iframe>
        <input type="button" value="임시저장"><input type="submit" id="submit_button" value="글 등록">
        {saved}</form>'''
    with sync_playwright() as pw, offline_board_browser(pw) as (browser, bridge):
        def responder(route):
            if route.request.method == 'GET' and route.request.url == CREATE:
                route.fulfill(status=200, content_type='text/html; charset=utf-8',body=body)
            else:
                route.abort()
        bridge.responder = responder
        context = browser.new_context(ignore_https_errors=True)
        try:
            page=context.new_page()
            assert page.goto(CREATE).status == 200
            assert page.url == CREATE
            # Read-only form facts copied from the sanitized actual observation.
            for key in ('title_selector','body_selector','draft_save_selector','submit_selector'):
                node=page.locator(FORM[key]);assert node.count()==1 and node.is_visible()
            assert page.locator('select[name=ca_name]').count()==0
            assert page.locator('form').get_attribute('method').upper()=='POST'
            assert _playa_has_existing_draft(page) is existing_draft
            assert page.locator(FORM['title_selector']).input_value()==''
            assert CANDIDATE['identity']['draft_slot_identity'] is None
            assert CANDIDATE['identity']['draft_slot_isolation_from_other_boards']=='unknown'
            assert CANDIDATE['runtime_admission'] is False
            assert bridge.hits==[CREATE]
        finally:
            context.close()
