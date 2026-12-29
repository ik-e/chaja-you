"""Own-profile W02 / I01 service boundary with fake external observations."""
from uuid import UUID
from tests.r03.test_external_read import setup, accept
from tests.r03.support import NOW, mutate
from tests.test_backend_candidate_conversion import _seed
from app.main import compose_import_projector
from app.ports.external import ObservationEvidence,ObservationStatus,ObservationScope,ObservedField,FieldState
from app.ports.types import ExternalDetail, Purpose
from app.services.external import verify_read
from app.services.reference.service import LocalSoomgoValidationSupport, NoEvidenceSupport


def test_soomgo_profile_projection_distinguishes_profile_from_non_applicable_fields():
    target=ExternalDetail(2,"https://soomgo.com/profile/users/123")
    evidence=ObservationEvidence(target,ObservationScope.DETAIL,ObservationStatus.CONFIRMED,
        fields=(ObservedField("soomgo_form",FieldState.PRESENT,{"SOOMGO-P06.1-F01":"Teacher"}),
                ObservedField("registration_status",FieldState.PRESENT,"profile_exists"),
                *(ObservedField(key,FieldState.NOT_APPLICABLE) for key in
                  ("exposure_status","review","student_requests"))),observed_at=NOW)
    read=verify_read(target,ObservationScope.DETAIL,evidence,{})
    assert read.status is ObservationStatus.CONFIRMED
    body=read.items[0]["observation"]
    assert body["registration_status"]["value"]=="profile_exists"
    assert all(body[key]["state"]=="not_applicable" for key in
               ("exposure_status","review","student_requests"))

def test_own_profile_read_import_without_new_entity_or_category_url(monkeypatch):
    monkeypatch.setattr("app.adapters.mock.in_memory._now",lambda:NOW)
    h,client,csrf,account,browser=setup()
    seed=_seed("soomgo"); h.db.platforms.seed(seed["name"],seed["homepage_url"],seed["reference"])
    svc=h.app.state.services
    svc.support_policy=LocalSoomgoValidationSupport(svc.support_policy,seed["reference"])
    compose_import_projector(svc)
    url="https://soomgo.com/profile/users/123?from=my_info_preview"
    form={"SOOMGO-P06.1-F01":"Teacher","SOOMGO-P06.1-F02":"Music lessons",
          "SOOMGO-P06.2-F01":"Public music instruction.", "SOOMGO-OFFERED-SERVICES":["Rap","Recording"],
          "SOOMGO-EDUCATION-SCHOOL":"School"}
    def observe(owner,target,scope,reference,work):
        assert owner==account
        if scope is ObservationScope.LIST:
            items=[{"url":url,"title":"Teacher","observation":{"registration_status":{"state":"present","value":"registered","observed_at":NOW.isoformat()},"exposure_status":{"state":"unsupported"},"review":{"state":"unsupported"},"student_requests":{"state":"unsupported"}}}]
            return ObservationEvidence(target,scope,ObservationStatus.CONFIRMED,items=items,observed_at=NOW)
        assert target.url==url
        return ObservationEvidence(target,scope,ObservationStatus.CONFIRMED,
              fields=(ObservedField("soomgo_form",FieldState.PRESENT,form,"fixture:profile"),),
              items=({"url":url,"title":"Teacher"},),observed_at=NOW)
    browser.observe=observe
    response=accept(client,csrf,[{"platform_id":2}])
    assert response.status_code==202,response.text
    imported=mutate(client,"POST","/imports",csrf,json={"work_id":response.json()["data"]["work_id"],
        "targets":[{"platform_id":2,"url":url,"lesson_id":None}]})
    assert imported.status_code==202,imported.text
    result=client.get(imported.headers["location"]).json()["data"]["results"][0]
    assert result["result"]=="confirmed",result
    row=h.db.lessons.get(UUID(result["lesson_id"]),account)
    assert row.draft["lesson"]["keywords"]==["Rap","Recording"]
    assert row.draft["profile"]["activity_name"]=="Teacher"
    assert len(row.applied)==1 and row.applied[0]["url"]==url
    platform=next(r for r in h.db.platforms.list_all() if r.homepage_url=="https://soomgo.com")
    assert svc.support_policy.facts(2,platform,Purpose.CREATE).availability=="unsupported"
    assert svc.support_policy.facts(2,platform,Purpose.DELETE).availability=="unsupported"
    assert svc.support_policy.facts(2,platform,Purpose.UPDATE).availability=="unverified"
