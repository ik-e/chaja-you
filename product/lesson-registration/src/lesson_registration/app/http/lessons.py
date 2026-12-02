"""Lesson routes (R03 design 12/02). Option B: these routes answer errors with their own ``Problem`` shape.

The common ``Error`` shape used by H1-H9 is closed and stays untouched. ``Problem`` adds the fields lesson
conflicts need (``conflicts``, ``has_open_draft``, ``reason``) and the 410 receipt-expired code.
"""
import re

from fastapi import Request
from starlette.concurrency import run_in_threadpool
from starlette.responses import JSONResponse

from ..errors import AppError
from ..lessons import COMMIT_KIND, RETIRE_KIND, ReceiptExpired
from .parsing import invalid

_LESSON_ID = re.compile(r"^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$")


def problem_response(exc) -> JSONResponse:
    body = {"code": exc.code, "message": exc.message}
    for field in ("conflicts", "has_open_draft", "reason", "kind", "expires_at"):
        if getattr(exc, field, None) is not None:
            body[field] = getattr(exc, field)
    return JSONResponse(body, status_code=exc.status, headers={"Cache-Control": "no-store"})


def _lesson_id(value: str) -> str:
    if not _LESSON_ID.match(value):
        raise invalid()
    return value


def _int(value, minimum=0) -> int:
    if isinstance(value, bool) or not isinstance(value, int) or value < minimum:
        raise invalid()
    return value


def _draft_input(data: dict) -> dict:
    allowed = {"base_revision", "draft_generation", "content", "save_token"}
    if set(data) - allowed or not allowed <= set(data):  # every field, the token included, is required
        raise invalid()
    token = data["save_token"]
    if not isinstance(token, str) or not 1 <= len(token) <= 64:
        raise invalid()
    if not isinstance(data["content"], dict):
        raise invalid()
    return {"base_revision": _int(data["base_revision"]), "draft_generation": _int(data["draft_generation"]),
            "content": data["content"], "save_token": token}


def register_lesson_routes(app, lessons, *, owner, read_json) -> None:
    async def run(handler):
        try:
            return await handler()
        except (AppError, ReceiptExpired) as exc:
            return problem_response(exc)

    @app.put("/v1/lessons/{lesson_id}/draft")
    async def save_draft(lesson_id: str, request: Request):
        async def handler():
            identity = await owner(request)
            fields = _draft_input(await read_json(request))
            saved = await run_in_threadpool(lambda: lessons.save_draft(identity, _lesson_id(lesson_id), **fields))
            return JSONResponse(saved, headers={"Cache-Control": "no-store"})
        return await run(handler)

    @app.get("/v1/lessons/{lesson_id}/draft")
    async def get_draft(lesson_id: str, request: Request):
        async def handler():
            identity = await owner(request)
            draft = await run_in_threadpool(lessons.get_draft, identity, _lesson_id(lesson_id))
            return JSONResponse(draft, headers={"Cache-Control": "no-store"})
        return await run(handler)

    @app.get("/v1/lessons/{lesson_id}")
    async def get_lesson(lesson_id: str, request: Request):
        async def handler():
            identity = await owner(request)
            lesson = await run_in_threadpool(lessons.get_lesson, identity, _lesson_id(lesson_id))
            return JSONResponse(lesson, headers={"Cache-Control": "no-store"})
        return await run(handler)

    @app.post("/v1/lessons/{lesson_id}/revisions")
    async def confirm(lesson_id: str, request: Request):
        async def handler():
            identity = await owner(request)
            data = await read_json(request)
            if set(data) != {"request_key", "base_revision", "draft_generation"}:
                raise invalid()
            key = data["request_key"]
            if not isinstance(key, str) or not 1 <= len(key) <= 128:
                raise invalid()
            outcome, receipt = await run_in_threadpool(lambda: lessons.confirm_with_status(
                identity, _lesson_id(lesson_id), request_key=key, base_revision=_int(data["base_revision"]),
                draft_generation=_int(data["draft_generation"])))
            status = {"created": 201, "replayed": 200, "pending": 202}[outcome]
            return JSONResponse(receipt, status_code=status, headers={"Cache-Control": "no-store"})
        return await run(handler)

    @app.get("/v1/commands/{kind}/{request_key}")
    async def command(kind: str, request_key: str, request: Request):
        async def handler():
            identity = await owner(request)
            if kind not in (COMMIT_KIND, RETIRE_KIND) or not 1 <= len(request_key) <= 128:
                raise AppError("NOT_FOUND", "command not found")
            result = await run_in_threadpool(lessons.command_result, identity, kind, request_key)
            return JSONResponse(result, status_code=202 if result["state"] == "reserved" else 200,
                                headers={"Cache-Control": "no-store"})
        return await run(handler)

    @app.get("/v1/lessons/{lesson_id}/deletion-impact")
    async def deletion_impact(lesson_id: str, request: Request):
        async def handler():
            identity = await owner(request)
            impact = await run_in_threadpool(lessons.deletion_impact, identity, _lesson_id(lesson_id))
            return JSONResponse(impact, headers={"Cache-Control": "no-store"})
        return await run(handler)

    @app.post("/v1/lessons/{lesson_id}/retirement")
    async def retirement(lesson_id: str, request: Request):
        async def handler():
            identity = await owner(request)
            data = await read_json(request)
            if set(data) != {"request_key", "base_revision", "impact_ref", "approved"} or data["approved"] is not True:
                raise invalid()
            key, ref = data["request_key"], data["impact_ref"]
            if not isinstance(key, str) or not 1 <= len(key) <= 128 or not isinstance(ref, str) or not ref:
                raise invalid()
            receipt = await run_in_threadpool(lambda: lessons.retire(
                identity, _lesson_id(lesson_id), request_key=key, base_revision=_int(data["base_revision"]),
                impact_ref=ref))
            return JSONResponse(receipt, headers={"Cache-Control": "no-store"})
        return await run(handler)

    @app.get("/v1/lessons/{lesson_id}/registration-summary")
    async def registration_summary(lesson_id: str, request: Request):
        async def handler():
            identity = await owner(request)
            body = await run_in_threadpool(lessons.registration_summary, identity, _lesson_id(lesson_id))
            return JSONResponse(body, headers={"Cache-Control": "no-store"})
        return await run(handler)
