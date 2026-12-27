from app.services.preparation.engine import (
    _public_location_text, _kmong_classroom_included, _prompie_composition,
    _kmong_timetable, _kmong_location_value, UnresolvedMapping,
)
import pytest

ONLINE = {"mode": "ONLINE", "online_meeting_place": "Zoom"}
OFFLINE = {"mode": "IN_PERSON", "region": "서울 마포구", "address_visibility": "REGION_ONLY", "negotiable": True}
SLOTS = [{"day": "MON", "start": "18:00", "end": "19:00"}]

def test_independent_rows_same_conversion_as_combined():
    separate={"schedule":[{"location": ONLINE},{"available_times": SLOTS}]}
    combined={"schedule":[{"location": ONLINE,"available_times": SLOTS}]}
    assert _public_location_text([[separate]]) == _public_location_text([[combined]]) == "온라인 · Zoom"
    assert _kmong_classroom_included([[],[separate]]) == [False]
    for field in ("day", "start", "end"):
        assert _kmong_timetable([[separate]],field) == _kmong_timetable([[combined]],field)
    assert _kmong_location_value([[ONLINE]],"online") is True
    assert "월 18:00~19:00" in _prompie_composition([[separate],""],details=True)

def test_time_only_cannot_invent_location():
    with pytest.raises(UnresolvedMapping):
        _public_location_text([[{"schedule":[{"available_times": SLOTS}]}]])

def test_location_only_and_time_only_independent():
    p={"schedule":[{"location": OFFLINE},{"available_times": SLOTS}]}
    assert _public_location_text([[p]]) == "대면 · 서울 마포구"
    assert _kmong_timetable([[p]],"day") == ["월"]

def test_different_locations_remain_ambiguous():
    with pytest.raises(UnresolvedMapping):
        _public_location_text([[{"schedule":[{"location": ONLINE},{"location": OFFLINE},{"available_times": SLOTS}]}]])
