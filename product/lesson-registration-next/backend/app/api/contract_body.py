"""FastAPI dependency: JSON body -> OpenAPI 17.5 validation -> typed model.

Schema violations are 400 BAD_REQUEST, except when `semantic` says the body is structurally valid and only a
semantic constraint failed (e.g. latest without a meaningful value) — then 422 UNPROCESSABLE per the detailed contract.
"""

import json
from collections.abc import Awaitable, Callable
from typing import Any, TypeVar

from fastapi import Request
from pydantic import BaseModel, ValidationError

from app.api.errors import ApiError
from app.schemas.contract import CONTRACT, ContractViolation

M = TypeVar("M", bound=BaseModel)
_MESSAGE = "요청 형식이 올바르지 않습니다."


def _bad_request() -> ApiError:
    return ApiError(400, "BAD_REQUEST", _MESSAGE)


def _no_duplicate_keys(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate key")
        result[key] = value
    return result


def _reject_constant(_: str) -> None:
    raise ValueError("NaN/Infinity not allowed")


def _storable(data: Any) -> bool:
    """False when a string holds NUL or an unpaired surrogate; PostgreSQL jsonb can store neither."""
    pending = [data]
    while pending:
        node = pending.pop()
        if isinstance(node, dict):
            pending.extend(node)
            pending.extend(node.values())
        elif isinstance(node, list):
            pending.extend(node)
        elif isinstance(node, str) and any(c == "\0" or "\ud800" <= c <= "\udfff" for c in node):
            return False
    return True


def contract_body(
    op_id: str, model: type[M], semantic: tuple[Callable[[Any], bool], str] | None = None
) -> Callable[[Request], Awaitable[M]]:
    async def dependency(request: Request) -> M:
        media_type = request.headers.get("content-type", "").split(";")[0].strip().lower()
        if media_type != "application/json":
            raise _bad_request()
        try:
            data = json.loads(
                await request.body(),
                object_pairs_hook=_no_duplicate_keys,
                parse_constant=_reject_constant,
            )
        except (ValueError, RecursionError):  # RecursionError: nested too deeply to parse
            raise _bad_request() from None
        if not _storable(data):
            raise _bad_request()
        try:
            CONTRACT.validate_request(op_id, data)
        except RecursionError:
            raise _bad_request() from None
        except ContractViolation:
            if semantic is not None and semantic[0](data):
                raise ApiError(422, "UNPROCESSABLE", semantic[1]) from None
            raise _bad_request() from None
        try:
            return model.model_validate(data)
        except ValidationError:
            raise _bad_request() from None

    return dependency


def _valid(op_id: str, data: Any) -> bool:
    try:
        CONTRACT.validate_request(op_id, data)
        return True
    except (ContractViolation, KeyError):
        return False


LATEST_EMPTY = "최신본에는 비어 있지 않은 내용이 하나 이상 필요합니다."


def latest_save_semantic(data: Any) -> bool:
    """L05: structurally a valid Save (L04 shape) but no meaningful latest value."""
    return _valid("L04", data)


def latest_create_semantic(data: Any) -> bool:
    """L01: snapshot_type=latest body that would be valid as a draft create."""
    return (
        isinstance(data, dict)
        and data.get("snapshot_type") == "latest"
        and _valid("L01", {**data, "snapshot_type": "draft"})
    )
