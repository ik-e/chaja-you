"""Offline contract for a comparable HipHopPlaya board witness, not I01 import."""
from datetime import datetime, timezone
from types import SimpleNamespace
from uuid import UUID

import pytest

from app.ports.external import FieldState, ObservationEvidence, ObservationScope, ObservationStatus, ObservedField
from app.ports.types import LinkedDetail, OperationType
from app.services.external import _platform_detail_fields
from app.services.lesson.playa_observation import BODY, CATEGORY, TITLE, exact_board_values, observed_board_values, reference_pin_matches

TIME = datetime(2026, 12, 31, tzinfo=timezone.utc)
ID = UUID("11111111-1111-4111-8111-111111111111")
URL = "https://hiphopplaya.com/g2/bbs/board.php?bo_table=advertise&wr_id=314"
TARGET = LinkedDetail(2, ID, URL)
EVIDENCE = "browser:2:0123456789abcdef01234567"
FORM = {"title": "Fixture title", "description": "Fixture body", "category": "\ud64d\ubcf4",
        "body_html": "<p>Fixture body</p>", "image_urls": [], "link_urls": [], "format_partial": False}


def observation(*forms):
    return ObservationEvidence(TARGET, ObservationScope.DETAIL, ObservationStatus.CONFIRMED,
                               observed_at=TIME, fields=forms)


def field(form):
    return ObservedField("playa_form", FieldState.PRESENT, form, EVIDENCE)


def test_comparable_board_values_and_wire_shape():
    values = observed_board_values(FORM)
    assert values == {CATEGORY: "\ud64d\ubcf4", TITLE: "Fixture title", BODY: "<p>Fixture body</p>"}
    assert exact_board_values(values) == values
    rows = _platform_detail_fields(observation(field(FORM)))
    assert {r["field_id"]: r["value"] for r in rows} == values
    assert all(r["observed_at"] == TIME.isoformat() and r["evidence_ref"] == EVIDENCE for r in rows)


@pytest.mark.parametrize("change", [
    {"format_partial": True}, {"format_partial": None}, {"body_html": None},
    {"body_html": "<p>Body<script>x</script></p>"}, {"body_html": "<p><img src='https://hiphopplaya.com/file/2612/test.png'></p>"},
    {"category": "unsupported"}, {"image_urls": ["https://hiphopplaya.com/file/2612/test.png"]},
    {"title": ""}, {"link_urls": None},
])
def test_partial_or_unsupported_form_has_no_comparable_rows(change):
    form = {**FORM, **change}
    assert observed_board_values(form) is None
    assert _platform_detail_fields(observation(field(form))) == []


def test_duplicate_form_and_missing_evidence_do_not_emit_fields():
    assert _platform_detail_fields(observation(field(FORM), field(FORM))) == []
    assert _platform_detail_fields(observation(ObservedField("playa_form",FieldState.PRESENT,FORM,None))) == []
    assert exact_board_values({TITLE:"Fixture"}) is None
    other_target = LinkedDetail(2,ID,"https://example.com/board/314")
    other = ObservationEvidence(other_target, ObservationScope.DETAIL, ObservationStatus.CONFIRMED,
                                observed_at=TIME, fields=(field(FORM),))
    assert _platform_detail_fields(other) == []


def test_reference_pin_needs_exact_owner_target_and_matching_generation():
    target = {"platform_id":2,"lesson_id":str(ID),"url":URL}
    request = SimpleNamespace(id=10, account_id=7, type=OperationType.REQUEST, action="W02", version=3,
                              data={"operation":"READ"})
    task = SimpleNamespace(account_id=7,version=3,data={"operation":"READ","target":target,
                                                      "reference_row_id":8,"reference_version":3})
    class Repo:
        def get(self,id):
            return request if id == 10 else None
        def find_by_first_ref(self,*args):
            return [task]
    uow=SimpleNamespace(operations=Repo())
    snapshot=SimpleNamespace(row_id=8,version=3)
    assert reference_pin_matches(uow,10,7,2,ID,URL,snapshot)
    assert not reference_pin_matches(uow,10,8,2,ID,URL,snapshot)
    assert not reference_pin_matches(uow,10,7,2,ID,URL.replace("314","315"),snapshot)
    assert not reference_pin_matches(uow,10,7,2,ID,URL,SimpleNamespace(row_id=9,version=3))
    assert not reference_pin_matches(uow,10,7,2,ID,URL,SimpleNamespace(row_id=8,version=4))
