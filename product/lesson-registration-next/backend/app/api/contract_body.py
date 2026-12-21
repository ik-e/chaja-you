"""FastAPI dependency: JSON body -> OpenAPI 17.5 validation -> typed model. Any failure is 400 BAD_REQUEST."""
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


def contract_body(op_id: str, model: type[M]) -> Callable[[Request], Awaitable[M]]:
    async def dependency(request: Request) -> M:
        media_type = request.headers.get("content-type", "").split(";")[0].strip().lower()
        if media_type != "application/json":
            raise _bad_request()
        try:
            data = json.loads(await request.body(), object_pairs_hook=_no_duplicate_keys, parse_constant=_reject_constant)
            CONTRACT.validate_request(op_id, data)
            return model.model_validate(data)
        except (ValueError, ContractViolation, ValidationError):
            raise _bad_request() from None

    return dependency
