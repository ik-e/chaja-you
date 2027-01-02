"""Candidate education data bridge, independent of native save/request contract.

Public profile date rendering and editor fields observed on 2027-01-02.
Do not enable the writer from this module: exact native collection save, identity,
attachment preservation and independent readback must be established separately.
"""
from dataclasses import dataclass
import re
from typing import Optional

MONTH = re.compile(r"(?!0000)[0-9]{4}-(?:0[1-9]|1[0-2])\Z")
PUBLIC_DATE = re.compile(r"([0-9]{4})년 (1[0-2]|[1-9])월 - ([0-9]{4})년 (1[0-2]|[1-9])월\Z")


@dataclass(frozen=True)
class EducationFact:
    school: str
    major: str
    start_month: str
    end_month: Optional[str]
    ongoing: bool


def _text(value, limit, *, required=False):
    if not isinstance(value, str) or value != value.strip() or len(value) > limit or "\r" in value or "\n" in value:
        raise ValueError("education text invalid")
    if required and not value:
        raise ValueError("education school required")
    return value


def _validated(fact):
    _text(fact.school, 50, required=True)
    _text(fact.major, 20)
    if not isinstance(fact.start_month, str) or not MONTH.fullmatch(fact.start_month):
        raise ValueError("education start required")
    if type(fact.ongoing) is not bool:
        raise ValueError("education status required")
    if fact.ongoing:
        if fact.end_month is not None:
            raise ValueError("ongoing education cannot have graduation date")
    elif (not isinstance(fact.end_month, str) or not MONTH.fullmatch(fact.end_month)
          or fact.end_month < fact.start_month):
        raise ValueError("education end invalid")
    return fact


def public_completed_education(school, major, displayed_dates):
    """Parse the exactly observed completed education rendering, not guessed ongoing text."""
    if not isinstance(displayed_dates, str):
        raise ValueError("education dates not observed")
    match = PUBLIC_DATE.fullmatch(displayed_dates)
    if not match:
        raise ValueError("education date rendering not observed")
    a, b, c, d = match.groups()
    return _validated(EducationFact(school, major, f"{a}-{int(b):02}", f"{c}-{int(d):02}", False))


def credential_to_education(record):
    """Only explicitly titled school/major lines; never infer the institution or dates."""
    if not isinstance(record, dict) or record.get("type") != "학력":
        raise ValueError("not an education credential")
    text = record.get("description")
    if not isinstance(text, str):
        raise ValueError("education description required")
    lines = text.split("\n")
    if len(lines) not in (1, 2) or not lines[0].startswith("학교: "):
        raise ValueError("explicit school label required")
    if len(lines) == 2 and not lines[1].startswith("전공: "):
        raise ValueError("explicit major label required")
    return _validated(EducationFact(
        lines[0][len("학교: "):], lines[1][len("전공: "):] if len(lines) == 2 else "",
        record.get("start_month"), record.get("end_month"), record.get("ongoing", False),
    ))


def education_to_credential(fact):
    fact = _validated(fact)
    description = "학교: " + fact.school
    if fact.major:
        description += "\n전공: " + fact.major
    result = {"type": "학력", "description": description,
              "start_month": fact.start_month, "ongoing": fact.ongoing}
    if fact.end_month is not None:
        result["end_month"] = fact.end_month
    return result


def explicit_education_records(credentials):
    """Select only explicitly supplied academic records, in order. Never infer deletion."""
    if not isinstance(credentials, list):
        raise ValueError("education records unavailable")
    records = [credential_to_education(row) for row in credentials
               if isinstance(row, dict) and row.get("type") == "학력"]
    if not 1 <= len(records) <= 10 or len(set(records)) != len(records):
        raise ValueError("education selection ambiguous or out of bounds")
    return tuple(records)
# Native structure observed from the same-owner GET and static browser source.
# The native editor updates one existing row and sends the whole collection.
# Neither IDs nor image URLs are projected to lesson content or logged.
NATIVE_EDUCATION_KEYS = frozenset({
    "id", "school", "major", "startYear", "startMonth", "endYear",
    "endMonth", "inprogress", "imageUrl",
})


def _native_month(year, month):
    if type(year) is not int or type(month) is not int or not 1960 <= year <= 9999 or not 1 <= month <= 12:
        raise ValueError("native education date invalid")
    return f"{year:04}-{month:02}"


def native_education_fact(row):
    """Validate exact observed fields; future enrollment rendering remains a separate hold."""
    if not isinstance(row, dict) or set(row) != NATIVE_EDUCATION_KEYS:
        raise ValueError("native education row shape unknown")
    if type(row["id"]) is not int or row["id"] <= 0:
        raise ValueError("native education identity unknown")
    if type(row["imageUrl"]) is not str:
        raise ValueError("native education proof unknown")
    if type(row["inprogress"]) is not bool:
        raise ValueError("native education status unknown")
    start = _native_month(row["startYear"], row["startMonth"])
    if row["inprogress"]:
        if row["endYear"] is not None or row["endMonth"] is not None:
            raise ValueError("native ongoing end not confirmed")
        end = None
    else:
        end = _native_month(row["endYear"], row["endMonth"])
    return _validated(EducationFact(row["school"], row["major"], start, end, row["inprogress"]))


def native_existing_rows(education):
    """Exact own-provider profile GET collection; unknown fields are not discarded."""
    if not isinstance(education, dict) or set(education) != {"data"}:
        raise ValueError("native education collection shape unknown")
    rows = education["data"]
    if not isinstance(rows, list) or len(rows) > 10:
        raise ValueError("native education collection count invalid")
    identities = set()
    for row in rows:
        native_education_fact(row)
        if row["id"] in identities:
            raise ValueError("ambiguous native education identity")
        identities.add(row["id"])
    return rows


def planned_existing_update(education, *, selected_id, prior, desired):
    """Produce exact expected native body for ONE already identified row.

    Does not send requests. The actual native UI must emit this exact body;
    every other row, imageUrl, and ID must be identical. Never delete or add.
    """
    from copy import deepcopy

    rows = native_existing_rows(education)
    if type(selected_id) is not int or selected_id <= 0:
        raise ValueError("selected education identity invalid")
    _validated(prior)
    _validated(desired)
    if prior == desired:
        raise ValueError("no education change")
    selected = next((row for row in rows if row["id"] == selected_id), None)
    if selected is None or native_education_fact(selected) != prior:
        raise ValueError("education prior no longer matches")
    replacement = dict(selected)
    sy, sm = map(int, desired.start_month.split("-"))
    ey, em = map(int, desired.end_month.split("-")) if desired.end_month else (None, None)
    replacement.update(school=desired.school, major=desired.major, startYear=sy,
                       startMonth=sm, endYear=ey, endMonth=em, inprogress=desired.ongoing)
    expected = [replacement if row["id"] == selected_id else row for row in rows]
    # No UUID is sent: the observed editor strips the transient client UUID.
    return {"education": {"updatedIds": [selected_id], "deletedIds": [],
                          "data": deepcopy(expected)}}


def native_update_matches(actual, expected):
    """Type-exact body verification; booleans are never equal to integers."""
    import json

    def encode(value):
        return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False)

    try:
        return encode(actual) == encode(expected)
    except (TypeError, ValueError):
        return False


def native_postread_matches(after, expected):
    """Fresh private GET must preserve every row, every ID and every proof URL."""
    try:
        rows = native_existing_rows(after)
    except ValueError:
        return False
    return native_update_matches(rows, expected.get("education", {}).get("data"))

EDUCATION_RECORDS_FIELD = "SOOMGO-EDUCATION-RECORDS"


def native_education_projection(education):
    """Project only business facts: never persist native IDs or proof URLs."""
    return [education_to_credential(native_education_fact(row))
            for row in native_existing_rows(education)]


def observed_education_records(records):
    """Strictly validate the lossless public observation format.

    Existing zero rows are distinct from absent/unobserved; order is retained.
    Duplicate facts do not establish a unique target and are rejected for write.
    """
    if not isinstance(records, list) or len(records) > 10:
        raise ValueError("education observation invalid")
    parsed = []
    for record in records:
        if not isinstance(record, dict) or not set(record) <= {
            "type", "description", "start_month", "end_month", "ongoing"
        }:
            raise ValueError("education observation contains non-business facts")
        fact = credential_to_education(record)
        parsed.append(fact)
    return tuple(parsed)


def single_education_delta(observed, source_credentials):
    """A safe first approval scope: exactly one existing academic record changes.

    No new/deleted records, reordering, implicit omission or ambiguous duplicates.
    A later explicit membership operation may expand this contract.
    """
    before = observed_education_records(observed)
    after = explicit_education_records(source_credentials)
    if not before or len(before) != len(after) or len(set(before)) != len(before):
        raise ValueError("education identity or membership ambiguous")
    changes = [(i, a, b) for i, (a, b) in enumerate(zip(before, after)) if a != b]
    if len(changes) != 1:
        raise ValueError("exactly one existing education change required")
    index, prior, desired = changes[0]
    return index, prior, desired


def identify_native_education_update(native, observed, source_credentials):
    """Resolve a pinned prior ordered business projection to exact live row identity.

    Compare the complete collection before any writes. Native IDs and signed proof
    URLs remain transient in a browser worker and never become lesson fields.
    """
    rows = native_existing_rows(native)
    index, prior, desired = single_education_delta(observed, source_credentials)
    if native_education_projection(native) != [education_to_credential(f) for f in observed_education_records(observed)]:
        raise ValueError("external education changed after approval")
    return planned_existing_update(native, selected_id=rows[index]["id"], prior=prior, desired=desired)
