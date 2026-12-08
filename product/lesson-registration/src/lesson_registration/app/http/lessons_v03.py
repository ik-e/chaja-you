"""RB-03 lesson routes A07, A09-A13, A15 over ``PgLessons``. Mock-only composition."""
from fastapi import Request
from starlette.concurrency import run_in_threadpool
from starlette.responses import JSONResponse
from urllib.parse import parse_qsl

from ..errors import AppError


def _problem(exc):
    return JSONResponse(exc.to_view(), status_code=exc.status, headers={"Cache-Control": "no-store"})


def _single_query(request, allowed):
    """Reject repeated or unexpected parameters; values are decoded once by the server."""
    try:
        pairs = parse_qsl(request.url.query, keep_blank_values=True, strict_parsing=bool(request.url.query),
                          errors="strict")
    except (ValueError, UnicodeDecodeError):
        raise AppError("INVALID_REQUEST", "요청 형식을 확인해 주세요.") from None
    result = {}
    for key, value in pairs:
        if key not in allowed or key in result:
            raise AppError("INVALID_REQUEST", "요청 형식을 확인해 주세요.")
        result[key] = value
    return result


def register_lesson_v03_routes(app, api, *, owner, read_json):
    async def run(handler):
        try:
            body, status = await run_in_threadpool(handler)
        except AppError as exc:
            return _problem(exc)
        return JSONResponse(body, status_code=status)

    @app.get("/v1/lessons")
    async def list_lessons(request: Request):
        identity = await owner(request)

        def handler():
            query = _single_query(request, {"view", "limit", "cursor"})
            if "limit" in query:
                if not query["limit"].isascii() or not query["limit"].isdecimal():
                    raise AppError("INVALID_REQUEST", "목록 개수를 확인해 주세요.")
                query["limit"] = int(query["limit"])
            return api.list_lessons(identity, query), 200
        return await run(handler)

    @app.get("/v1/lessons/{lesson_id}")
    async def get_lesson(lesson_id: str, request: Request):
        identity = await owner(request)

        def handler():
            query = _single_query(request, {"include_latest"})
            flag = query.get("include_latest", "false")
            if flag not in ("true", "false"):
                raise AppError("INVALID_REQUEST", "요청 형식을 확인해 주세요.")
            return api.get_lesson(identity, lesson_id, flag == "true"), 200
        return await run(handler)

    @app.get("/v1/lessons/{lesson_id}/draft")
    async def read_draft(lesson_id: str, request: Request):
        identity = await owner(request)
        return await run(lambda: (api.read_draft(identity, lesson_id), 200))

    @app.put("/v1/lessons/{lesson_id}/draft")
    async def save_draft(lesson_id: str, request: Request):
        identity = await owner(request)
        body = await read_json(request)
        return await run(lambda: api.save_draft(identity, lesson_id, body))

    @app.post("/v1/lessons/{lesson_id}/latest")
    async def commit_latest(lesson_id: str, request: Request):
        identity = await owner(request)
        body = await read_json(request)
        return await run(lambda: api.commit_latest(identity, lesson_id, body))

    @app.delete("/v1/lessons/{lesson_id}/draft")
    async def discard_draft(lesson_id: str, request: Request):
        identity = await owner(request)

        def handler():
            query = _single_query(request, {"draft_generation", "edit_id", "request_key", "impact_ref"})
            generation = query.get("draft_generation", "")
            if not generation.isascii() or not generation.isdecimal():
                raise AppError("INVALID_REQUEST", "삭제 기준을 확인해 주세요.")
            body = {**query, "draft_generation": int(generation)}
            return api.discard_draft(identity, lesson_id, body)
        return await run(handler)

    @app.get("/v1/commands/{kind}")
    async def command_result(kind: str, request: Request):
        identity = await owner(request)

        def handler():
            query = _single_query(request, {"request_key"})
            if "request_key" not in query:
                raise AppError("INVALID_REQUEST", "명령 키를 확인해 주세요.")
            return api.command_result(identity, kind, query["request_key"])
        return await run(handler)


def register_auth_routes(app, auth, *, owner, read_json):
    """W03: one POST for OPEN, FINISH, REFRESH, CLOSE and STATUS (STATUS is stored-only, no I/O)."""
    @app.post("/v1/access-contexts/authentication")
    async def authenticate(request: Request):
        identity = await owner(request)
        body = await read_json(request)
        try:
            payload, status = await run_in_threadpool(lambda: auth.authenticate(identity, body))
        except AppError as exc:
            return _problem(exc)
        return JSONResponse(payload, status_code=status)

    @app.post("/v2/access-contexts/{access_id}/retentions")
    async def retain_auth_state(access_id: str, request: Request):
        identity = await owner(request)
        body = await read_json(request)
        try:
            payload, status = await run_in_threadpool(lambda: auth.retain_auth_state(identity, access_id, body))
        except AppError as exc:
            return _problem(exc)
        return JSONResponse(payload, status_code=status)

    @app.get("/v2/access-contexts/{access_id}/retentions")
    async def retained_auth_status(access_id: str, request: Request):
        identity = await owner(request)
        query = _single_query(request, {"generation"})
        raw_generation = query.get("generation", "")
        if not raw_generation.isascii() or not raw_generation.isdecimal():
            return _problem(AppError("INVALID_REQUEST", "인증 세대를 확인해 주세요."))
        try:
            payload = await run_in_threadpool(lambda: auth.retained_auth_status(
                identity, access_id, int(raw_generation)))
        except AppError as exc:
            return _problem(exc)
        return JSONResponse(payload)

    @app.delete("/v2/access-contexts/{access_id}/retentions")
    async def revoke_retained_auth_state(access_id: str, request: Request):
        identity = await owner(request)
        query = _single_query(request, {"generation"})
        raw_generation = query.get("generation", "")
        if not raw_generation.isascii() or not raw_generation.isdecimal():
            return _problem(AppError("INVALID_REQUEST", "인증 세대를 확인해 주세요."))
        try:
            revoked = await run_in_threadpool(lambda: auth.revoke_retained_auth_state(
                identity, access_id, int(raw_generation)))
        except AppError as exc:
            return _problem(exc)
        return JSONResponse({"access_id": access_id, "generation": int(raw_generation),
                             "revoked": bool(revoked)})


def register_result_routes(app, result, *, owner):
    """A17 work summary, A18 applied values, A25 work history. Stored data only, no external calls."""
    async def run(handler):
        try:
            body = await run_in_threadpool(handler)
        except AppError as exc:
            return _problem(exc)
        return JSONResponse(body, status_code=200)

    def numbers(query, *names):
        for name in names:
            if name in query:
                if not query[name].isascii() or not query[name].isdecimal():
                    raise AppError("INVALID_REQUEST", "목록 개수를 확인해 주세요.")
                query[name] = int(query[name])
        return query

    @app.get("/v1/lessons/{lesson_id}/work-summary")
    async def work_summary(lesson_id: str, request: Request):
        identity = await owner(request)
        return await run(lambda: result.work_summary(
            identity, lesson_id, numbers(_single_query(request, {"limit", "cursor"}), "limit")))

    @app.get("/v1/lessons/{lesson_id}/applied")
    async def applied(lesson_id: str, request: Request):
        identity = await owner(request)

        def handler():
            query = _single_query(request, {"include_evidence"})
            if query.get("include_evidence", "false") not in ("true", "false"):
                raise AppError("INVALID_REQUEST", "요청 형식을 확인해 주세요.")
            return result.applied(identity, lesson_id, {k: v == "true" for k, v in query.items()})
        return await run(handler)

    @app.get("/v1/works/{work_id}/history")
    async def history(work_id: str, request: Request):
        identity = await owner(request)
        return await run(lambda: result.history(identity, work_id, numbers(
            _single_query(request, {"limit", "cursor", "goal_id", "effect_id"}), "limit")))


def register_retire_routes(app, retire, *, owner, read_json):
    """A26 impact, A27 lesson retirement, A30 access revocation."""
    async def run(handler):
        try:
            body, status = await run_in_threadpool(handler)
        except AppError as exc:
            return _problem(exc)
        return JSONResponse(body, status_code=status)

    @app.get("/v1/lessons/{lesson_id}/deletion-impact")
    async def deletion_impact(lesson_id: str, request: Request):
        identity = await owner(request)

        def handler():
            _single_query(request, set())
            return retire.deletion_impact(identity, lesson_id), 200
        return await run(handler)

    @app.post("/v1/lessons/{lesson_id}/retirement")
    async def retirement(lesson_id: str, request: Request):
        identity = await owner(request)
        body = await read_json(request)
        return await run(lambda: retire.retire(identity, lesson_id, body))

    @app.post("/v1/access-contexts/{access_id}/revocations")
    async def revocation(access_id: str, request: Request):
        identity = await owner(request)
        body = await read_json(request)
        return await run(lambda: retire.revoke(identity, access_id, body))


def register_catalog_routes(app, catalog, *, owner):
    """A16: GET /v1/platforms[?platform_id=PLxx]. The body is a list of CapabilityView."""
    @app.get("/v1/platforms")
    async def platforms(request: Request):
        identity = await owner(request)
        try:
            query = _single_query(request, {"platform_id"})
            body = await run_in_threadpool(lambda: catalog.capabilities(identity, query))
        except AppError as exc:
            return _problem(exc)
        return JSONResponse(body, status_code=200)


def register_work_routes(app, works, *, owner, read_json):
    """W01, W02, W05, W06 (preparation only)."""
    async def run(handler):
        try:
            body, status = await run_in_threadpool(handler)
        except AppError as exc:
            return _problem(exc)
        return JSONResponse(body, status_code=status)

    @app.post("/v1/works")
    async def create_work(request: Request):
        identity = await owner(request)
        body = await read_json(request)
        return await run(lambda: works.create_work(identity, body))

    @app.patch("/v1/works/{work_id}")
    async def edit_work(work_id: str, request: Request):
        identity = await owner(request)
        body = await read_json(request)
        return await run(lambda: works.edit_work(identity, work_id, body))

    @app.post("/v1/works/{work_id}/acceptance")
    async def accept_work(work_id: str, request: Request):
        identity = await owner(request)
        body = await read_json(request)
        return await run(lambda: works.accept_work(identity, work_id, body))

    @app.get("/v1/works/{work_id}")
    async def get_work(work_id: str, request: Request):
        identity = await owner(request)

        def handler():
            query = _single_query(request, {"goal_id"})
            return works.get_work(identity, work_id, query.get("goal_id")), 200
        return await run(handler)

    @app.get("/v1/works")
    async def list_works(request: Request):
        identity = await owner(request)

        def handler():
            query = _single_query(request, {"limit", "cursor", "lesson_id", "phase"})
            if "limit" in query:
                if not query["limit"].isascii() or not query["limit"].isdecimal():
                    raise AppError("INVALID_REQUEST", "목록 개수를 확인해 주세요.")
                query["limit"] = int(query["limit"])
            return works.list_works(identity, query), 200
        return await run(handler)
