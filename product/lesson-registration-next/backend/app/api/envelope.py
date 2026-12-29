from typing import Any


def success(data: Any, message: str, code: str = "SUCCESS") -> dict[str, Any]:
    return {"code": code, "message": message, "data": data}


def error_body(code: str, message: str) -> dict[str, Any]:
    return {"code": code, "message": message, "data": None}
