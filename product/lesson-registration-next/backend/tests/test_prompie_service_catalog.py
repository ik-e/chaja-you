import pytest

from app.adapters.browser.prompie_service_catalog import (
    OfferedService, membership_delta, music_service_label, resolve_offered_service,
)


@pytest.mark.parametrize(("subject","expected"),[
    ("랩","랩 레슨"),("기타","기타 레슨"),("일렉기타","일렉 기타 레슨"),
    ("베이스","베이스 기타 레슨"),("건반","피아노·키보드 레슨"),
    ("미디","미디·컴퓨터작곡 레슨"),("음악",None),("믹싱",None),
    ("음향",None),(None,None),
])
def test_exact_subject_mapping(subject,expected):
    assert music_service_label(subject) == expected


def test_owned_menu_uses_selected_service_not_first():
    offers = [OfferedService("랩 레슨","actual_a"), OfferedService("기타 레슨","actual_b")]
    assert resolve_offered_service("기타 레슨", offers).code == "actual_b"
    with pytest.raises(ValueError):
        resolve_offered_service("보컬 레슨", offers)


def test_duplicate_or_untrusted_code_cannot_resolve():
    for offers in (
        [OfferedService("랩 레슨","a"),OfferedService("랩 레슨","b")],
        [OfferedService("랩 레슨","a"),OfferedService("기타 레슨","a")],
        [OfferedService("랩 레슨","https://other.test")],
    ):
        with pytest.raises(ValueError):
            resolve_offered_service("랩 레슨",offers)


def test_membership_add_and_remove_preserves_unrelated_memberships():
    before={"랩 레슨","피아노·키보드 레슨"}
    after=membership_delta(before,"기타 레슨",add=True)
    assert after == before | {"기타 레슨"}
    assert membership_delta(after,"기타 레슨",add=False) == before
    with pytest.raises(ValueError):
        membership_delta(before,"랩 레슨",add=True)
    with pytest.raises(ValueError):
        membership_delta(before,"기타 레슨",add=False)


def test_verified_hierarchy_requires_exact_child_cover():
    from app.adapters.browser.prompie_service_catalog import verify_service_groups
    from app.adapters.browser.prompie_lesson import LIST, EDIT
    child=EDIT.format(lessonId="child")
    groups=[dict(code="rap",label="Rap",url=LIST.format(service_code="rap"),curriculum_urls=[child]),
            dict(code="guitar",label="Guitar",url=LIST.format(service_code="guitar"),curriculum_urls=[])]
    assert verify_service_groups(groups,{child}) == tuple(groups)
    with pytest.raises(ValueError):
        verify_service_groups(groups,set())
    with pytest.raises(ValueError):
        verify_service_groups([groups[0],{**groups[1],"curriculum_urls":[child]}],{child})


def test_read_projection_keeps_parent_groups_separate_from_import_targets():
    from datetime import datetime, timezone
    from app.adapters.browser.prompie_lesson import LIST, EDIT
    from app.ports.types import PlatformList
    from app.ports.external import ObservationEvidence, ObservationScope, ObservationStatus, FieldState, ObservedField
    from app.services.external import verify_read, element_is_safe
    target=PlatformList(3)
    now=datetime.now(timezone.utc)
    child=EDIT.format(lessonId="child")
    result_item={"url":child,"title":"Curriculum","observation":{
        "registration_status":{"state":"present","value":"registered","observed_at":now.isoformat()},
        **{k:{"state":"unsupported","observed_at":now.isoformat()} for k in ("exposure_status","review","student_requests")}}}
    groups=[dict(code="rap",label="Rap",url=LIST.format(service_code="rap"),curriculum_urls=[child]),
            dict(code="guitar",label="Guitar",url=LIST.format(service_code="guitar"),curriculum_urls=[])]
    e=ObservationEvidence(target,ObservationScope.LIST,ObservationStatus.CONFIRMED,
        items=(result_item,),fields=(ObservedField("prompie_service_groups",FieldState.PRESENT,groups),),observed_at=now)
    r=verify_read(target,ObservationScope.LIST,e,{})
    assert r.status is ObservationStatus.CONFIRMED
    assert [i["url"] for i in r.items]==[child]
    assert len(r.prompie_services)==2
    assert element_is_safe("ReadResult",{"platform_id":3,"items":list(r.items),
          "read_status":"confirmed","prompie_services":list(r.prompie_services)})


def test_reverse_service_identity_survives_curriculum_import():
    from app.services.import_projection import project_prompie_form
    prefix="PROMPIE-P18-"
    raw={"F01":"Title","F02":"Hobby","F03":"Beginner","F04":"Online",
         "F05":"Four classes","F06":"private","F07":"90분","F08":"62500",
         "F10":"Description","F11":["Stage"],"F12":["Practice"]}
    result=project_prompie_form({prefix+k:v for k,v in raw.items()},
        service_identity={"code":"actual-rap","label":"랩 레슨"})
    assert result is not None
    lesson=result.content["lesson"]
    assert lesson["subject"]=="랩"
    assert lesson["platform_source"]["prompie_service"]=={"code":"actual-rap","label":"랩 레슨"}
    assert lesson["packages"][0]["pricing"]["amount"]==62500
    assert project_prompie_form({prefix+k:v for k,v in raw.items()},
        service_identity={"code":"https://bad.test","label":"Rap"}) is None


def test_create_service_selection_uses_exact_current_native_service():
    from app.adapters.browser.prompie_service_catalog import select_curriculum_service, music_service_label, _OBSERVED_LABELS
    groups=[{"code":"actual-rap","label":"랩 레슨"},{"code":"actual-vocal","label":"보컬 레슨"}]
    assert len(_OBSERVED_LABELS)==36
    assert all(music_service_label(label)==label for label in _OBSERVED_LABELS)
    assert select_curriculum_service({"lesson":{"subject":"보컬"}},groups)==groups[1]
    with pytest.raises(ValueError,match="PROMPIE_SERVICE_REGISTRATION_REQUIRED"):
        select_curriculum_service({"lesson":{"subject":"기타"}},groups)
    with pytest.raises(ValueError,match="PROMPIE_SERVICE_MAPPING_REQUIRED"):
        select_curriculum_service({"lesson":{"title":"랩 레슨","subject":"음악"}},groups)
