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

def _kmong_place(region):
    return [[{**OFFLINE, "region": region}]]

@pytest.mark.parametrize("region", ["서울특별시 강북구 수유역 인근", "서울 강북구 수유동"])
def test_kmong_suyu_maps_to_observed_options(region):
    # Options read from the real Kmong form on 2026-12-31.
    assert _kmong_location_value(_kmong_place(region), "region") == "강북/도봉/노원"
    assert _kmong_location_value(_kmong_place(region), "detail") == "수유"

@pytest.mark.parametrize("region", ["서울 강북구", "서울 관악구 수유역", "서울 관악구에서 이전한 강북구 수유역 서울대입구역"])
def test_kmong_detail_is_not_guessed_when_missing_or_conflicting(region):
    with pytest.raises(UnresolvedMapping):
        _kmong_location_value(_kmong_place(region), "detail")
