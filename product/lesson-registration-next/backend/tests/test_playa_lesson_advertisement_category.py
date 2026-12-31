"""Deterministic category for actual lesson offers, not incidental music topics."""
import pytest
from dataclasses import replace

from app.services.preparation.engine import ConversionEngine, StaticRules
from app.services.preparation.platform_rules import candidate_rule_sets
from app.services.lesson.playa_observation import CATEGORY, TITLE, BODY
from app.ports.types import Purpose
from tests.test_backend_candidate_conversion import _request, _seed
from tests.r03.test_external_read import setup
from tests.r03.test_preparation import seed_lesson, prepare


SEED = _seed('hiphopplaya')
OFFER = {"title":"힙합 싱글 음원 제작 레슨","subject":"랩","keywords":["랩"],
         "description":"앨범 발매, 공연 준비, 믹싱과 마스터링까지 실제 수업으로 안내합니다.",
         "packages":[{"title":"4회 레슨","pricing":{"amount":62500,"price_time_unit":"PER_CLASS","minutes_per_class":90,"class_count":4}}]}


@pytest.mark.parametrize(('lesson','expected'), [
    (OFFER, '홍보'),
    ({"title":"피아노 입문 레슨","description":"성인 음악 수업"},'홍보'),
    ({"title":"싱글 제작 입문","subject":"랩","packages":OFFER['packages']},'홍보'),
    ({"title":"새 앨범 발매","keywords":["랩"]},None),
    ({"title":"피아노","keywords":["피아노"]},None),
    ({"title":"랩 강사 모집 및 레슨","subject":"랩"},None),
    ({"title":"보컬 레슨 및 앨범 홍보","subject":"보컬"},None),
    ({"title":"웹 개발 레슨","subject":"개발"},None),
    ({"title":"rhythmic vocal coaching","description":"individual guidance"},None),
    ({**OFFER,"keywords":["랩","음악홍보","홍보"]},None),
    ({**OFFER,"keywords":["랩","음악홍보"]},'음악홍보'),
    ({**OFFER,"keywords":["랩","구인"]},'구인'),
    ({**OFFER,"keywords":["랩","홍보"]},'홍보'),
])
def test_lesson_category_reference_bound_in_conversion_and_preview(lesson,expected):
    engine=ConversionEngine(StaticRules(list(candidate_rule_sets())))
    req=_request(SEED,latest={"lesson":lesson})
    result=engine.convert(req)
    form=engine.convert_form(req.latest,req.snapshot.platform_id,snapshot=req.snapshot)
    for view in (result,form):
        item=next(i for i in view.items if i['field_id']==CATEGORY)
        assert item['value']==expected,item
        assert item['status']==('READY' if expected else 'NEEDS_INPUT'),item


@pytest.mark.parametrize(('lesson','executable'),[(OFFER,True),({"title":"랩 강사 모집 및 레슨","description":"강사 채용","subject":"랩"},False)])
def test_actual_w01_prepares_only_unambiguous_lesson_offer(lesson,executable):
    h,client,csrf,account,_=setup()
    h.db.platforms.seed(SEED['name'],SEED['homepage_url'],SEED['reference'])
    h.app.state.services.converter=ConversionEngine(StaticRules(list(candidate_rule_sets())))
    lid=seed_lesson(h,account,latest={'lesson':lesson})
    response=prepare((client,csrf,account),'CREATE',(lid,2))
    assert response.status_code==200,response.text
    data=response.json()['data']
    target=data['targets'][0]
    assert target['executable'] is executable,target
    assert ('preparation_id' in data) is executable,data
    if executable:
        assert not target.get('errors'),target
        fields={i['field_id']:i['value'] for i in target['inputs']}
        assert fields[CATEGORY]=='홍보'
        assert '회당 62,500원' in fields['HIPHOPPLAYA-P05-F03']
        assert '회당 90분' in fields['HIPHOPPLAYA-P05-F03']
        assert '총 4회' in fields['HIPHOPPLAYA-P05-F03']
    else:
        assert target.get('errors') or target.get('missing'),target


def test_native_paragraph_separators_do_not_create_false_body_change():
    engine=ConversionEngine(StaticRules(list(candidate_rule_sets())))
    request=_request(SEED,latest={"lesson":OFFER},purpose=Purpose.UPDATE)
    form=engine.convert_form(request.latest,request.snapshot.platform_id,snapshot=request.snapshot)
    expected={row['field_id']:row['value'] for row in form.items if row['field_id'] in {CATEGORY,TITLE,BODY}}
    body=expected[BODY]
    assert '</p><p>' in body
    native={**expected,BODY:body.replace('</p><p>','</p>\n<p>')}
    request=replace(request,target_url='https://hiphopplaya.com/g2/bbs/board.php?bo_table=advertise&wr_id=314',
                    applied={'content':{'lesson':{'title':'stale title','description':'stale body'}}},observed_fields=native)
    result=engine.convert(request)
    assert result.readiness=='READY_FOR_APPROVAL' and not result.items and not result.unresolved
    changed=engine.convert(replace(request,observed_fields={**native,TITLE:'external earlier title'}))
    assert changed.readiness=='READY_FOR_APPROVAL' and not changed.unresolved
    assert [(i['field_id'],i['applied_value'],i['value']) for i in changed.items]==[
        (TITLE,'external earlier title',expected[TITLE])]
