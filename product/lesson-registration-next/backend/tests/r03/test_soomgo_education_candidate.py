"""Pure mapping tests only. No actual platform or save contract is claimed."""
import pytest
from app.services.lesson.soomgo_education_candidate import (
    EducationFact, credential_to_education, education_to_credential,
    explicit_education_records, public_completed_education,
)


def test_observed_completed_date_roundtrip():
    fact = public_completed_education("Test University", "Music", "2018년 3월 - 2022년 2월")
    assert fact == EducationFact("Test University", "Music", "2018-03", "2022-02", False)
    record = education_to_credential(fact)
    assert credential_to_education(record) == fact
    assert record["description"] == "학교: Test University\n전공: Music"


def test_explicit_ongoing_no_graduation_and_optional_major():
    fact = EducationFact("Test University", "", "2024-03", None, True)
    assert credential_to_education(education_to_credential(fact)) == fact


@pytest.mark.parametrize("updates", [
    {"start_month": None}, {"start_month": "2022-13"}, {"end_month": "2017-03"},
    {"ongoing": True}, {"ongoing": "true"}, {"description": "Test University"},
    {"description": "학교: " + "x"*51}, {"description": "학교: A\n전공: " + "x"*21},
    {"description": "학교: A\n학교: B"},
])
def test_missing_or_ambiguous_data_not_inferred(updates):
    base = education_to_credential(EducationFact("Test University", "Music", "2018-03", "2022-02", False))
    with pytest.raises(ValueError):
        credential_to_education({**base, **updates})


def test_list_preserves_order_and_distinguishes_other_career_types():
    records = [EducationFact("A", "", "2018-03", "2022-02", False), EducationFact("B", "", "2024-03", None, True)]
    supplied = [education_to_credential(records[0]), {"type": "공연", "description": "Recital"}, education_to_credential(records[1])]
    assert explicit_education_records(supplied) == tuple(records)
    with pytest.raises(ValueError):
        explicit_education_records([supplied[0], supplied[0]])
    with pytest.raises(ValueError):
        explicit_education_records([])
    with pytest.raises(ValueError):
        explicit_education_records([education_to_credential(EducationFact(str(i), "", "2018-03", "2022-02", False)) for i in range(11)])


def test_public_reader_never_guesses_unknown_dates():
    for dates in ("2024년 3월 - 재학 중", "2018년 3월 - 2017년 2월", "2018년"):
        with pytest.raises(ValueError):
            public_completed_education("Test University", "", dates)

from copy import deepcopy
from app.services.lesson.soomgo_education_candidate import (
    native_education_fact, native_existing_rows, planned_existing_update,
    native_update_matches, native_postread_matches,
)


def _native(id=1, school="A", major="Music", image="https://example.invalid/proof"):
    return {"id": id, "school": school, "major": major,
            "startYear": 2018, "startMonth": 3, "endYear": 2022, "endMonth": 2,
            "inprogress": False, "imageUrl": image}


def test_native_whole_collection_preserves_other_rows_ids_and_proof():
    first, second = _native(), _native(2, "B", "Other")
    original = {"data": [first, second]}
    expected = planned_existing_update(original, selected_id=1,
        prior=native_education_fact(first),
        desired=EducationFact("A", "Composition", "2018-03", "2022-02", False))
    assert expected["education"]["updatedIds"] == [1]
    assert expected["education"]["deletedIds"] == []
    assert expected["education"]["data"][1] == second
    assert expected["education"]["data"][0]["imageUrl"] == first["imageUrl"]
    assert expected["education"]["data"][0]["id"] == 1
    assert original["data"][0]["major"] == "Music"
    assert native_postread_matches({"data": expected["education"]["data"]}, expected)
    assert native_update_matches(expected, expected)


@pytest.mark.parametrize("tamper", [
    lambda x: x["education"]["data"][0].update(imageUrl=""),
    lambda x: x["education"]["data"][1].update(major="Wrong"),
    lambda x: x["education"]["data"][0].update(id=True),
    lambda x: x["education"].update(deletedIds=[2]),
    lambda x: x["education"].update(updatedIds=[1, 2]),
    lambda x: x["education"]["data"].reverse(),
    lambda x: x["education"].update(extra=True),
])
def test_unapproved_native_changes_are_never_accepted(tamper):
    original = {"data": [_native(), _native(2, "B")]}
    expected = planned_existing_update(original, selected_id=1,
        prior=native_education_fact(original["data"][0]),
        desired=EducationFact("A", "Composition", "2018-03", "2022-02", False))
    actual = deepcopy(expected)
    tamper(actual)
    assert not native_update_matches(actual, expected)


@pytest.mark.parametrize("bad", [
    {"data": [{"missing": True}]}, {"data": [_native(), _native()]},
    {"data": [_native(id=True)]}, {"data": [_native() | {"unknown": 1}]},
    {"data": [_native() | {"inprogress": 0}]}, {"data": [_native() | {"startMonth": 13}]},
    {"data": [_native() | {"imageUrl": None}]}, {"data": [], "unknown": True},
])
def test_unknown_native_rows_fail_closed(bad):
    with pytest.raises(ValueError):
        native_existing_rows(bad)


def test_write_plan_requires_exact_existing_prior_and_real_change():
    first = _native()
    current = native_education_fact(first)
    desired = EducationFact("A", "Composition", "2018-03", "2022-02", False)
    for selected_id, prior, new in [(99, current, desired), (1, desired, current), (1, current, current)]:
        with pytest.raises(ValueError):
            planned_existing_update({"data":[first]}, selected_id=selected_id, prior=prior, desired=new)

from app.services.lesson.soomgo_education_candidate import (
    native_education_projection, observed_education_records,
    single_education_delta, identify_native_education_update,
)


def test_native_projection_keeps_dates_not_id_or_proof():
    education = {"data": [_native(), _native(2, "B")]}
    records = native_education_projection(education)
    assert len(records) == 2
    assert records[0] == {"type": "학력", "description": "학교: A\n전공: Music",
                          "start_month": "2018-03", "end_month": "2022-02", "ongoing": False}
    assert native_education_projection({"data": []}) == []
    assert "imageUrl" not in str(records) and "id" not in records[0]


def test_approval_delta_resolves_exact_current_identity_preserving_full_list():
    education = {"data": [_native(), _native(2, "B")]}
    before = native_education_projection(education)
    after = deepcopy(before)
    after[1]["description"] = "학교: B\n전공: New major"
    expected = identify_native_education_update(education, before, after)
    assert expected["education"]["updatedIds"] == [2]
    assert expected["education"]["data"][0] == education["data"][0]
    stale = deepcopy(education)
    stale["data"][0]["major"] = "External modification"
    with pytest.raises(ValueError):
        identify_native_education_update(stale, before, after)


@pytest.mark.parametrize("case", ["nochange", "reorder", "delete", "add", "duplicate", "unknown"])
def test_approval_scope_rejects_unapproved_membership_or_ambiguity(case):
    before = native_education_projection({"data": [_native(), _native(2, "B")]})
    after = deepcopy(before)
    if case == "reorder":
        after.reverse()
    elif case == "delete":
        after.pop()
    elif case == "add":
        after.append(education_to_credential(EducationFact("C", "", "2018-03", "2022-02", False)))
    elif case == "duplicate":
        before[1] = before[0]
    elif case == "unknown":
        before[0]["native_id"] = 1
    with pytest.raises(ValueError):
        single_education_delta(before, after)

def test_actual_import_projection_full_academic_records_no_native_data():
    from app.services.import_projection import project_soomgo_form
    education = {"data": [_native(), _native(2, "B")]}
    projected = project_soomgo_form({"SOOMGO-P06.1-F01": "Teacher",
        "SOOMGO-EDUCATION-RECORDS": native_education_projection(education)})
    assert projected is not None
    assert projected.content["profile"]["credentials"] == native_education_projection(education)
    assert "imageUrl" not in str(projected.content)
    assert project_soomgo_form({"SOOMGO-EDUCATION-RECORDS": [{"type": "학력",
        "description": "학교: A", "start_month": "2018-03", "end_month": "2022-02",
        "imageUrl": "https://example.invalid/proof"}]}) is None
    assert project_soomgo_form({"SOOMGO-EDUCATION-RECORDS": [],
        "SOOMGO-EDUCATION-SCHOOL": "A"}) is None
