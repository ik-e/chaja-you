"""Common converter -> V5 scalar comparison -> standard candidate, offline only."""
from copy import deepcopy
from dataclasses import replace
from datetime import datetime, timedelta, timezone

import pytest

from app.adapters.browser.mule_conversion_review import (
    review_mule_conversion, selected_mule_candidate_inputs,
)
from app.adapters.browser.mule_form import (
    BODY, CATEGORY, CORE, PRICE, REGION, TITLE, WEBSITE, LOCATORS, read_mule_form,
)
from app.adapters.browser.mule_native_contract import (
    compare_mule_native_dom, prepare_native_mule, reject_unadmitted_mule,
)
from app.adapters.browser.mule_observation import preview_mule_scalar_reverse
from app.adapters.browser.write_plan import WritePlanRejected
from app.ports.external import EffectState, ObservationStatus
from app.ports.types import Purpose
from app.services.operations.digest import canonical_digest
from app.services.preparation.engine import ConversionEngine, StaticRules
from app.services.preparation.platform_rules import candidate_rule_sets
from app.services.reference.service import ReferenceSnapshot
from tests.test_mule_native_contract import OTHER, owned_dom, cmd
from tests.test_mule_native_form_candidate import (
    POST, TARGET, CREATE_TARGET, browser, page, render, owner,
)
from tests.test_mule_offline_product_contract import LATEST, ORIGIN
from tests.test_mule_points_contract import V5, OLD, OLDER, NEW, REMOVE, points
from app.adapters.browser.reference_profile import to_selector


SNAP = ReferenceSnapshot(4, 4, 5, canonical_digest(V5), V5, ORIGIN)


def convert(content=LATEST):
    return ConversionEngine(StaticRules(candidate_rule_sets())).convert_form(
        content, SNAP.platform_id, snapshot=SNAP, materials=[],
    )


def synthetic_form(page, values, *, owned):
    """Only mutate about:blank test DOM; network denied by the page fixture."""
    p = render(page, edit=True)
    for key, value in dict(values).items():
        control = page.locator(to_selector(LOCATORS[key]))
        if key in (CATEGORY, REGION):
            control.select_option(str(value))
        elif key == BODY:
            control.evaluate("(el, text)=>{el.style.whiteSpace='pre-wrap';el.textContent=text}", value)
        else:
            control.fill("" if value is None else str(value))
    assert page.evaluate("()=>!window.didSave && !window.didDelete")
    return read_mule_form(p, V5, Purpose.UPDATE, target=TARGET, owner_evidence=owned)


def test_real_forward_conversion_v5_standard_candidate_crud_and_no_overwrite(page):
    source = convert()
    before = read_mule_form(render(page), V5, Purpose.CREATE)
    owner_before = owner(OTHER)
    review = review_mule_conversion(SNAP, CREATE_TARGET, before, owner_before, source)
    assert not review.execution_admitted and not review.complete_equivalence_proved
    assert set(CORE) <= {key for key, _, _ in review.changes}
    assert PRICE in review.unresolved and REGION in review.unresolved
    # Required public telephone is unresolved, not an inferred blank.
    assert "MULE-P04-F05" in review.unresolved
    create_inputs = selected_mule_candidate_inputs(
        review, tuple(key for key, _, _ in review.changes),
    )
    with pytest.raises(WritePlanRejected):
        selected_mule_candidate_inputs(review, tuple(CORE) + (PRICE,))
    c = replace(cmd(Purpose.CREATE, create_inputs), reference_version=5)
    create = prepare_native_mule(c,V5,before,owner_before)
    assert not create.execution_admitted and create.expected_point_delta == 100
    native_values = dict(create.expected_scalars)
    assert native_values[PRICE] is None
    assert "65,000" in native_values[BODY] and "90" in native_values[BODY]
    assert native_values[WEBSITE] == "https://example.test/lessons"

    owner_after = owner(POST,OTHER)
    on_site = synthetic_form(page, create.expected_scalars, owned=owner_after)
    original_points = points(page,1000,200,(OLD,OLDER))
    added_points = points(page,1100,300,(NEW,OLD,OLDER))
    created = compare_mule_native_dom(create,owned_dom(page,(POST,OTHER)),
                                      target_url=POST,after_form=on_site,
                                      before_points=original_points,after_points=added_points)
    assert created.scalar_match and created.exact_owned_id_set_match and created.point_match
    assert not created.external_effect_confirmed
    reverse = preview_mule_scalar_reverse(on_site,V5)
    assert reverse.content == {"lesson":{"title":native_values[TITLE],"description":native_values[BODY]}}
    assert "packages" not in reverse.content["lesson"]
    same = review_mule_conversion(SNAP,TARGET,on_site,owner_after,source)
    assert not same.changes and CORE <= set(same.matching)
    assert PRICE in same.unresolved and not same.complete_equivalence_proved
    with pytest.raises(WritePlanRejected):
        selected_mule_candidate_inputs(same,(TITLE,))

    # The display-only price may be a real external change; unknown from
    # canonical pricing does not become 0/blank/overwrite in candidate inputs.
    native_modified = dict(on_site.values)
    native_modified[PRICE] = 120000
    native_modified[REGION] = "\uc11c\uc6b8"
    on_site = synthetic_form(page,native_modified,owned=owner_after)
    revised = deepcopy(LATEST)
    revised["lesson"]["title"] = "Updated guitar lesson"
    update_review = review_mule_conversion(SNAP,TARGET,on_site,owner_after,convert(revised))
    assert update_review.changes == ((TITLE,native_values[TITLE],"Updated guitar lesson"),)
    assert PRICE in update_review.unresolved and REGION in update_review.unresolved
    inputs = selected_mule_candidate_inputs(update_review,(TITLE,))
    assert inputs[0]["expected_previous"] == native_values[TITLE]
    u = replace(cmd(Purpose.UPDATE,inputs),reference_version=5)
    update = prepare_native_mule(u,V5,on_site,owner_after)
    assert dict(update.expected_scalars)[PRICE] == 120000
    assert dict(update.expected_scalars)[REGION] == "\uc11c\uc6b8"
    assert not update.execution_admitted
    updated_form = synthetic_form(page,update.expected_scalars,owned=owner_after)
    updated = compare_mule_native_dom(update,owned_dom(page,(POST,OTHER)),after_form=updated_form,
                                      before_points=added_points,after_points=added_points)
    assert updated.scalar_match and updated.exact_owned_id_set_match and updated.point_match
    assert not updated.retry_allowed

    d = replace(cmd(Purpose.DELETE,target=TARGET),reference_version=5)
    delete = prepare_native_mule(d,V5,updated_form,owner_after,recommendations=0)
    returned_points = points(page,1100,200,(REMOVE,NEW,OLD,OLDER))
    deleted=compare_mule_native_dom(delete,owned_dom(page,(OTHER,)),
                                    before_points=added_points,after_points=returned_points)
    assert deleted.scalar_match and deleted.point_match and deleted.exact_owned_id_set_match
    assert returned_points.available == original_points.available
    assert all(not result.external_effect_confirmed and not result.retry_allowed
               for result in (created,updated,deleted))
    assert all(reject_unadmitted_mule(command,V5).effect is EffectState.NOT_REACHED
               for command in (c,u,d))


@pytest.mark.parametrize("change",["stale","partial","wrong_owner","wrong_platform","binding","duplicate","pin"])
def test_native_comparison_refuses_stale_or_ambiguous_evidence(page,change):
    result = convert()
    evidence = owner(POST,OTHER)
    reference = SNAP
    baseline = read_mule_form(render(page,edit=True),V5,Purpose.UPDATE,
                              target=TARGET,owner_evidence=evidence)
    if change == "stale":
        evidence=replace(evidence,observed_at=datetime.now(timezone.utc)-timedelta(minutes=6))
    elif change == "partial":
        evidence=replace(evidence,status=ObservationStatus.PARTIAL)
    elif change == "wrong_owner":
        evidence=owner(OTHER)
    elif change == "wrong_platform":
        evidence=owner(POST,OTHER,platform_id=5)
    elif change == "binding":
        items=deepcopy(result.items)
        item=next(i for i in items if i["field_id"]==TITLE)
        item["binding"]["locator"]="css=#unknown-title"
        result=replace(result,items=items)
    elif change == "duplicate":
        result=replace(result,items=[*result.items,result.items[0]])
    elif change == "pin":
        reference=replace(reference,digest="0"*64)
    with pytest.raises(WritePlanRejected):
        review_mule_conversion(reference,TARGET,baseline,evidence,result)


def test_rich_body_comparison_does_not_authorize_text_replacement(page):
    result=convert()
    evidence=owner(POST,OTHER)
    baseline=read_mule_form(render(page,edit=True,body_html="<p>Native rich body</p>"),
                            V5,Purpose.UPDATE,target=TARGET,owner_evidence=evidence)
    review=review_mule_conversion(SNAP,TARGET,baseline,evidence,result)
    assert BODY in review.unresolved and BODY not in review.matching
    assert BODY not in {key for key,_,_ in review.changes}
    assert review.rich_body_text_only
    with pytest.raises(WritePlanRejected):
        selected_mule_candidate_inputs(review,(BODY,))
