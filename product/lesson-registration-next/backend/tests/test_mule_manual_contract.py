"""Mule manual evidence contract; all native evidence here is synthetic."""
from dataclasses import replace

import pytest

from app.adapters.browser.mule_form import (
    BODY, CATEGORY, CREATE_PAGE, EDIT_TEMPLATE, PRICE, REGION, TITLE, WEBSITE,
    MuleFormState, UNSPECIFIED_REGION,
)
from app.adapters.browser.mule_manual import (
    DELETE_ALERT, FREE_PREMIUM_LABEL, UPDATE_ALERT, ManualReceipt, NativeOwnerList,
    assess_manual_receipt, compare_manual_mule_fields, inspect_manual_mule_read, prepare_manual_mule,
)
from app.adapters.browser.write_plan import WritePlanRejected
from app.ports.types import Purpose
from tests.test_mule_offline_product_contract import LATEST, ORIGIN, REFERENCE, make_harness
from tests.r03.test_preparation import seed_lesson

OLD = ORIGIN + "/bbs/info/lesson?v=v&idx=101"
NEW = ORIGIN + "/bbs/info/lesson?v=v&idx=102"


def owner(*urls):
    return NativeOwnerList(urls, complete=True, fresh=True)


def blank():
    return MuleFormState(CREATE_PAGE,Purpose.CREATE,None,
        tuple(sorted({TITLE:"",BODY:"",CATEGORY:"",REGION:UNSPECIFIED_REGION,
                      PRICE:None,WEBSITE:""}.items())),False)


def edit(values, target=NEW, rich=False):
    return MuleFormState(EDIT_TEMPLATE.replace("{postId}",target.split("idx=")[-1]),
                         Purpose.UPDATE,target,tuple(sorted(dict(values).items())),rich)


def fixture_row(field,value,status="READY"):
    return {"field_id":field,"value":value,"status":status}


def create_plan():
    return prepare_manual_mule(REFERENCE,Purpose.CREATE,blank(),
        conversion_fields=[fixture_row(TITLE,"New lesson"),fixture_row(BODY,"90 min / 62500 per class"),
                           fixture_row(CATEGORY,"기타레슨"),
                           fixture_row(PRICE,None,"NOT_CONVERTED")],
        owner_list=owner(OLD))


def create_receipt(plan):
    return ManualReceipt(NEW,owner(OLD,NEW),edit(plan.expected_values),True,
        user_confirmed_action=True, terms_assented_by_user=True,premium_choice=FREE_PREMIUM_LABEL,
        premium_return_url=NEW,ledger_delta=100,usable_before=1200,usable_after=1300)


def test_real_product_conversion_preview_manual_handoff_and_reverse(monkeypatch):
    # Uses actual app route, in-memory adapters, and sentinel forbidding traffic.
    h,user,external=make_harness()
    client,csrf,account=user
    monkeypatch.setenv("CHAJAYOU_TEST_PREVIEW_ENABLED","true")
    lid=seed_lesson(h,account,latest=LATEST)
    before=len(h.db.state.operations)
    response=client.get(f"/lessons/{lid}/conversion-form/1")
    assert response.status_code==200
    plan=prepare_manual_mule(REFERENCE,Purpose.CREATE,blank(),
        conversion_fields=response.json()["data"]["fields"],owner_list=owner(OLD))
    assert not plan.automation_admitted and plan.requires_native_terms and plan.free_premium_only
    expected=dict(plan.expected_values)
    assert expected[TITLE]==LATEST["lesson"]["title"]
    assert "65,000" in expected[BODY] and "90" in expected[BODY]
    assert expected[PRICE] is None and PRICE in plan.unsupported_inputs
    assert expected[WEBSITE]=="https://example.test/lessons"
    receipt=create_receipt(plan)
    decision=assess_manual_receipt(REFERENCE,plan,owner(OLD),receipt)
    assert decision.status=="MATCHED_MANUAL_SCALARS"
    assert not decision.external_effect_confirmed and not decision.retry_allowed and not decision.automatic_import_allowed
    reverse=inspect_manual_mule_read(REFERENCE,receipt.owner_list,receipt.after_form)
    comparison=compare_manual_mule_fields(REFERENCE,receipt.owner_list,receipt.after_form,response.json()["data"]["fields"])
    assert TITLE in comparison.matches and BODY in comparison.matches and PRICE in comparison.unresolved
    assert comparison.differences==() and not comparison.complete_equivalence_proved
    changed=dict(expected);changed[TITLE]="Native older title"
    comparison=compare_manual_mule_fields(REFERENCE,receipt.owner_list,edit(changed),response.json()["data"]["fields"])
    assert comparison.differences==((TITLE,"Native older title",expected[TITLE]),)
    assert reverse.content=={"lesson":{"title":expected[TITLE],"description":expected[BODY]}}
    assert "packages" not in reverse.content["lesson"] and not reverse.automated_import_admitted
    assert len(h.db.state.operations)==before and not external.calls


@pytest.mark.parametrize("change,reason",[
    ({"user_confirmed_action":False},"EXACT_USER_ACTION_CONFIRMATION_NOT_PROVED"),
    ({"terms_assented_by_user":None},"NATIVE_TERMS_ASSENT_NOT_PROVED"),
    ({"premium_choice":"Pay"},"FREE_SAME_ID_RETURN_NOT_PROVED"),
    ({"paid_or_premium_activated":True},"PAID_BRANCH_NOT_AUTHORIZED"),
    ({"premium_return_url":OLD},"FREE_SAME_ID_RETURN_NOT_PROVED"),
    ({"owner_list":owner(OLD)},"EXACT_NEW_OWNER_ID_NOT_PROVED"),
    ({"ledger_delta":None},"INDEPENDENT_USABLE_POINT_DELTA_NOT_PROVED"),
    ({"usable_after":1200},"INDEPENDENT_USABLE_POINT_DELTA_NOT_PROVED"),
    ({"submitted_once":False},"SINGLE_ATTEMPT_NOT_PROVED"),
    ({"after_form":None},"SAME_ID_NATIVE_FORM_NOT_PROVED"),
])
def test_create_ambiguous_or_paid_receipt_is_unknown_not_retryable(change,reason):
    plan=create_plan()
    result=assess_manual_receipt(REFERENCE,plan,owner(OLD),replace(create_receipt(plan),**change))
    assert result.status=="UNKNOWN" and reason in result.reasons
    assert not result.retry_allowed and not result.external_effect_confirmed


def test_update_compares_all_six_scalars_and_only_approved_title_delta():
    initial=create_plan()
    baseline=edit(initial.expected_values)
    plan=prepare_manual_mule(REFERENCE,Purpose.UPDATE,baseline,
        conversion_fields=[fixture_row(BODY,"Different source body")],
        explicit_values={TITLE:"Updated lesson"},owner_list=owner(OLD,NEW))
    assert plan.changes==((TITLE,"New lesson","Updated lesson"),)
    assert not plan.requires_native_terms and not plan.free_premium_only and plan.point_delta==0
    receipt=ManualReceipt(NEW,owner(OLD,NEW),edit(plan.expected_values),True,
        user_confirmed_action=True, alert=UPDATE_ALERT,ledger_delta=0,usable_before=1300,usable_after=1300,
        all_unedited_native_fields_reviewed=True)
    assert assess_manual_receipt(REFERENCE,plan,owner(OLD,NEW),receipt).status=="MATCHED_MANUAL_SCALARS"
    touched=dict(plan.expected_values);touched[BODY]="Different source body"
    wrong=replace(receipt,after_form=edit(touched))
    assert "DIRECT_NATIVE_SCALAR_MISMATCH" in assess_manual_receipt(REFERENCE,plan,owner(OLD,NEW),wrong).reasons
    assert "UNEDITED_NATIVE_FIELDS_NOT_REVIEWED" in assess_manual_receipt(REFERENCE,plan,owner(OLD,NEW),
        replace(receipt,all_unedited_native_fields_reviewed=False)).reasons
    assert "SAME_OWNER_ID_NOT_PROVED" in assess_manual_receipt(REFERENCE,plan,owner(OLD,NEW),
        replace(receipt,owner_list=owner(NEW))).reasons
    with pytest.raises(WritePlanRejected):
        prepare_manual_mule(REFERENCE,Purpose.UPDATE,replace(baseline,body_has_elements=True),
            explicit_values={BODY:"Changed rich body"},owner_list=owner(OLD,NEW))


@pytest.mark.parametrize("recommendations,delta",[(0,-100),(2,-200)])
def test_delete_exact_current_cost_same_id_absent_and_balance(recommendations,delta):
    plan=prepare_manual_mule(REFERENCE,Purpose.DELETE,edit(create_plan().expected_values),
        owner_list=owner(OLD,NEW),recommendations=recommendations)
    assert plan.point_delta==delta and plan.target_url==NEW
    receipt=ManualReceipt(NEW,owner(OLD),None,True,user_confirmed_action=True,alert=DELETE_ALERT,
        ledger_delta=delta,usable_before=1300,usable_after=1300+delta,
        delete_confirmation_delta=delta,user_approved_delete_delta=delta,recommendations_at_delete=recommendations)
    result=assess_manual_receipt(REFERENCE,plan,owner(OLD,NEW),receipt)
    assert result.status=="MATCHED_MANUAL_SCALARS" and not result.external_effect_confirmed
    for change,reason in [
        ({"recommendations_at_delete":recommendations+1},"DELETE_CURRENT_POINT_COST_NOT_PROVED"),
        ({"user_approved_delete_delta":None},"DELETE_CURRENT_POINT_COST_NOT_PROVED"),
        ({"delete_confirmation_delta":None},"DELETE_CURRENT_POINT_COST_NOT_PROVED"),
        ({"owner_list":owner(OLD,NEW)},"EXACT_OWNER_ID_ABSENCE_NOT_PROVED"),
        ({"owner_list":owner()},"EXACT_OWNER_ID_ABSENCE_NOT_PROVED"),
        ({"alert":None},"DELETE_ALERT_NOT_PROVED"),
        ({"ledger_delta":None},"INDEPENDENT_USABLE_POINT_DELTA_NOT_PROVED"),
    ]:
        result=assess_manual_receipt(REFERENCE,plan,owner(OLD,NEW),replace(receipt,**change))
        assert result.status=="UNKNOWN" and reason in result.reasons and not result.retry_allowed


def test_owner_snapshot_binding_and_reject_missing_or_duplicate_current_owner():
    plan=create_plan()
    receipt=create_receipt(plan)
    assert "BEFORE_OWNER_LIST_NOT_BOUND_TO_PLAN" in assess_manual_receipt(
        REFERENCE,plan,owner(),receipt).reasons
    result=assess_manual_receipt(REFERENCE,plan,owner(OLD),replace(receipt,owner_list=replace(owner(OLD,NEW),fresh=False)))
    assert result.status=="UNKNOWN" and not result.retry_allowed
    for bad in (None, owner(OLD,OLD), replace(owner(OLD),complete=False)):
        with pytest.raises(WritePlanRejected):
            prepare_manual_mule(REFERENCE,Purpose.CREATE,blank(),owner_list=bad)
    with pytest.raises(WritePlanRejected):
        prepare_manual_mule(REFERENCE,Purpose.DELETE,edit(plan.expected_values),owner_list=owner(OLD),recommendations=0)
    with pytest.raises(WritePlanRejected):
        prepare_manual_mule(REFERENCE,Purpose.DELETE,edit(plan.expected_values),owner_list=owner(OLD,NEW),recommendations=None)

def test_manual_crud_chain_one_fixture_id_no_net_usable_point_change():
    created=create_plan()
    c_receipt=create_receipt(created)
    assert assess_manual_receipt(REFERENCE,created,owner(OLD),c_receipt).status=="MATCHED_MANUAL_SCALARS"
    read=inspect_manual_mule_read(REFERENCE,c_receipt.owner_list,c_receipt.after_form)
    assert read.target_url==NEW and read.content["lesson"]["title"]=="New lesson"
    with pytest.raises(WritePlanRejected):
        inspect_manual_mule_read(REFERENCE,owner(OLD),c_receipt.after_form)
    updated=prepare_manual_mule(REFERENCE,Purpose.UPDATE,c_receipt.after_form,
        explicit_values={TITLE:"Updated lesson"},owner_list=c_receipt.owner_list)
    u_receipt=ManualReceipt(NEW,c_receipt.owner_list,edit(updated.expected_values),True,
        user_confirmed_action=True,alert=UPDATE_ALERT,ledger_delta=0,
        usable_before=c_receipt.usable_after,usable_after=c_receipt.usable_after,
        all_unedited_native_fields_reviewed=True)
    assert assess_manual_receipt(REFERENCE,updated,c_receipt.owner_list,u_receipt).status=="MATCHED_MANUAL_SCALARS"
    deleted=prepare_manual_mule(REFERENCE,Purpose.DELETE,u_receipt.after_form,
        owner_list=u_receipt.owner_list,recommendations=0)
    d_receipt=ManualReceipt(NEW,owner(OLD),None,True,user_confirmed_action=True,alert=DELETE_ALERT,
        ledger_delta=-100,usable_before=u_receipt.usable_after,usable_after=1200,
        delete_confirmation_delta=-100,user_approved_delete_delta=-100,recommendations_at_delete=0)
    decisions=[assess_manual_receipt(REFERENCE,deleted,u_receipt.owner_list,d_receipt)]
    assert decisions[0].status=="MATCHED_MANUAL_SCALARS"
    assert d_receipt.usable_after==c_receipt.usable_before
    assert all(not x.external_effect_confirmed and not x.retry_allowed for x in decisions)
