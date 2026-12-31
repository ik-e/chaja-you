"""Observed Mule point-ledger structure, offline DOM and plan comparison only."""
from dataclasses import replace
import json
from pathlib import Path
from html import escape
import pytest
from app.adapters.browser.mule_form import TITLE, BODY, CATEGORY, pinned_v5_observation, read_mule_form
from app.adapters.browser.mule_native_contract import (POINT_PAGE, inspect_mule_points_dom,
    compare_mule_point_delta, compare_mule_native_dom, prepare_native_mule, reject_unadmitted_mule)
from app.adapters.browser.mule_read import ORIGIN
from app.adapters.browser.write_plan import WritePlanRejected
from app.ports.external import EffectState
from app.ports.types import Purpose
from app.schemas.contract import CONTRACT
from tests.test_mule_native_contract import OTHER, owned_dom, cmd
from tests.test_mule_native_form_candidate import (CATEGORY_OPTIONS, POST, TARGET, FixturePage,
    browser, page, render, owner, row)

V5=json.loads((Path(__file__).parents[1]/'app/adapters/platform_seed/reference_candidates/mule-v5-observation.json').read_text(encoding='utf8'))['reference']
CREDIT='\uc801\ub9bd'; DEBIT='\ucc28\uac10'; CREATE='\uc0c8\ub85c\uc6b4 \uae00 \uc791\uc131'; DELETE='\uae30\uc874\uae00 \uc0ad\uc81c'
OLD=(CREDIT,'100P',CREATE,'2026-12-30 10:00'); OLDER=(DEBIT,'-100P',DELETE,'2026-12-30 09:00')
NEW=(CREDIT,'100P',CREATE,'2026-12-31 11:43'); REMOVE=(DEBIT,'-100P',DELETE,'2026-12-31 11:48')


def points(page,accumulated,available,entries,*,extra='',balance_text=None):
    vals=balance_text or f'\ub204\uc801: {accumulated:,}P (\uac00\uc6a9: {available:,}P)'
    rows=''.join('<tr><td>'+str(i+1)+'</td>'+''.join('<td>'+escape(v)+'</td>' for v in entry)+'</tr>' for i,entry in enumerate(entries))
    page.set_content('<ul class="header-icon"><li class="l-logout">Logout</li></ul>'
        '<div class="mymule-box"><table class="small-table"><tr><th>\ud56d\ubaa9</th><th>\uc815\ubcf4</th><th></th></tr>'
        '<tr><td>\ud3ec\uc778\ud2b8</td><td>'+escape(vals)+'</td></tr></table></div>'
        '<div class="mymule-box"><table class="small-table"><tr><th>\ubc88\ud638</th><th>\uc801\ub9bd/\ucc28\uac10</th><th>\ud3ec\uc778\ud2b8</th><th>\uba54\uc138\uc9c0</th><th>\ub4f1\ub85d\uc77c</th></tr>'+rows+'</table></div>'+extra)
    return inspect_mule_points_dom(FixturePage(page,POINT_PAGE),V5)


def test_v5_point_controls_transient_comparison_standard_plan_without_effect(page):
    CONTRACT.validate_component('DB_PlatformReference',V5)
    assert pinned_v5_observation(V5)
    initial=points(page,1000,200,(OLD,OLDER))
    created=points(page,1100,300,(NEW,OLD,OLDER))
    removed=points(page,1100,200,(REMOVE,NEW,OLD,OLDER))
    initial_form=read_mule_form(render(page),V5,Purpose.CREATE)
    c=replace(cmd(Purpose.CREATE,(row(TITLE,'New lesson'),row(BODY,'Trial body'),row(CATEGORY,CATEGORY_OPTIONS[0]))),reference_version=5)
    create=prepare_native_mule(c,V5,initial_form,owner(OTHER))
    assert 'POINT_LEDGER_CONTROL_UNVERIFIED' not in create.blockers
    assert 'INDEPENDENT_POINT_LEDGER_READ_UNVERIFIED' in create.blockers
    assert compare_mule_point_delta(create,initial,created)
    assert not compare_mule_point_delta(create,created,created)
    form=read_mule_form(render(page,edit=True),V5,Purpose.UPDATE,target=TARGET,owner_evidence=owner(POST,OTHER))
    u=replace(cmd(Purpose.UPDATE,(row(TITLE,'Updated',before='Old lesson'),)),reference_version=5)
    update=prepare_native_mule(u,V5,form,owner(POST,OTHER))
    assert compare_mule_point_delta(update,created,created)
    assert not compare_mule_point_delta(update,initial,created)
    d=replace(cmd(Purpose.DELETE,target=TARGET),reference_version=5)
    delete=prepare_native_mule(d,V5,form,owner(POST,OTHER),recommendations=0)
    assert compare_mule_point_delta(delete,created,removed)
    result=compare_mule_native_dom(delete,owned_dom(page,(OTHER,)),before_points=created,after_points=removed)
    assert result.point_match and result.exact_owned_id_set_match and not result.external_effect_confirmed
    assert not result.retry_allowed and not delete.execution_admitted
    assert reject_unadmitted_mule(d,V5).effect is EffectState.NOT_REACHED
    assert not created.independent_read_verified
    assert not compare_mule_native_dom(delete,owned_dom(page,(OTHER,)),before_points=created).point_match


@pytest.mark.parametrize('kind', ['wrong_balance','wrong_accumulated','wrong_reason','extra_event','duplicate_event','missing_prior'])
def test_v5_point_mismatch_does_not_certify_delete(page,kind):
    before=points(page,1100,300,(NEW,OLD,OLDER))
    entries=(REMOVE,NEW,OLD,OLDER);accumulated,available=1100,200
    if kind=='wrong_balance': available=201
    elif kind=='wrong_accumulated': accumulated=1000
    elif kind=='wrong_reason': entries=((DEBIT,'-100P','Other',REMOVE[3]),*entries[1:])
    elif kind=='extra_event': entries=(REMOVE,(CREDIT,'100P',CREATE,'2026-12-31 11:46'),NEW,OLD,OLDER)
    elif kind=='duplicate_event': entries=(REMOVE,REMOVE,NEW,OLD,OLDER)
    elif kind=='missing_prior': entries=(REMOVE,OLDER,OLD,OLDER)
    after=points(page,accumulated,available,entries) if kind!='missing_prior' else replace(before,available=200,newest=(before.newest[2],before.newest[0],before.newest[1]))
    form=read_mule_form(render(page,edit=True),V5,Purpose.UPDATE,target=TARGET,owner_evidence=owner(POST,OTHER))
    d=replace(cmd(Purpose.DELETE,target=TARGET),reference_version=5)
    plan=prepare_native_mule(d,V5,form,owner(POST,OTHER),recommendations=0)
    assert not compare_mule_point_delta(plan,before,after)
    result=compare_mule_native_dom(plan,owned_dom(page,(OTHER,)),before_points=before,after_points=after)
    assert not result.point_match and 'NATIVE_POINT_DELTA_UNVERIFIED' in result.missing and not result.external_effect_confirmed


def test_v5_ledger_drift_empty_or_bad_sign_held(page):
    with pytest.raises(WritePlanRejected): points(page,1000,200,(),balance_text='unknown')
    with pytest.raises(WritePlanRejected): points(page,1000,200,())
    with pytest.raises(WritePlanRejected): points(page,1000,200,((CREDIT,'-100P',CREATE,OLD[3]),))
    good=points(page,1000,200,(OLD,OLDER));assert good.row_count==2
    with pytest.raises(WritePlanRejected): inspect_mule_points_dom(FixturePage(page,ORIGIN+'/mymule/mybbs'),V5)
