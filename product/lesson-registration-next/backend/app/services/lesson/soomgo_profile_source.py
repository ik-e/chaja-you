"""Read-only common lesson source for an independently linked Soomgo profile."""
from copy import deepcopy
from uuid import UUID
from app.services.operations.digest import canonical_digest


def source_projection(content, *, include_education=False):
    """Project only explicitly profile-scoped inputs from a common lesson.

    A quote's lesson description and FAQ are not account-wide profile intent.
    The public profile converter's historical /lesson/description slot is
    populated only from the distinct instructor/profile description input.
    """
    projection = {}
    profile = content.get("profile")
    if isinstance(profile, dict):
        values = {key: deepcopy(profile[key]) for key in ("activity_name", "summary") if key in profile}
        if include_education and isinstance(profile.get("credentials"), list):
            records = [deepcopy(c) for c in profile["credentials"] if isinstance(c, dict) and c.get("type") == "학력"]
            if records:
                values["credentials"] = records
        if values:
            projection["profile"] = values
        if "description" in profile:
            projection["lesson"] = {"description": deepcopy(profile["description"])}
    return projection


def source_pin(row):
    return {"lesson_id":str(row.id),"lesson_version":row.version,
            "latest_digest":"sha256:"+canonical_digest(row.latest)}


def match_source(uow,account_id,pin):
    try:
        row=uow.lessons.get(UUID(pin["lesson_id"]),account_id)
        return row is not None and row.retired_at is None and row.latest is not None and source_pin(row)==pin
    except (TypeError,ValueError,KeyError):
        return False
