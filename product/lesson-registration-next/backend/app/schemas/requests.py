"""Typed request models. Bodies are validated against OpenAPI 17.5 first (app.api.contract_body);
these models only give services typed access. Top-level field parity is enforced by tests.
Lesson Content stays a JSON object here; its full shape is governed by the contract schema.
"""
from typing import Any, Literal
from uuid import UUID

from pydantic import StrictBool

from app.schemas.base import StrictModel

JsonObject = dict[str, Any]


class A01Form(StrictModel):
    credential: str
    g_csrf_token: str
    client_id: str | None = None


class AIDataTransferConsent(StrictModel):
    allowed: StrictBool
    policy_version: str


class A05Request(StrictModel):
    background_access: StrictBool | None = None
    ai_data_transfer: AIDataTransferConsent | None = None


class MaterialIn(StrictModel):
    url: str
    targets: list[str]
    original_filename: str | None = None
    purpose: Literal["cover_image", "detail_image", "intro_video", "curriculum_image"] | None = None


class L01Request(StrictModel):
    snapshot_type: Literal["draft", "latest"]
    content: JsonObject
    materials: list[MaterialIn]


class L04Request(StrictModel):
    content: JsonObject
    materials: list[MaterialIn]


class L05Request(L04Request):
    pass


class TargetIn(StrictModel):
    lesson_id: UUID | None
    platform_id: int


class PreparationTargetIn(TargetIn):
    supplement: dict[str, Any] | None = None
    omit_materials: StrictBool = False
    update_fields: list[Literal["KMONG-P08.3.1-F04"]] | None = None
    observation_work_id: int | None = None
    prompie_membership: dict[str, Any] | None = None
    soomgo_profile_source_lesson_id: UUID | None = None


class W01Request(StrictModel):
    operation: Literal["CREATE", "UPDATE", "DELETE"]
    targets: list[PreparationTargetIn]


class W02Target(StrictModel):
    platform_id: int
    lesson_id: UUID | None = None  # absent = platform listing; explicit null is rejected by the contract


class W02Request(StrictModel):
    targets: list[W02Target]
    allow_login: StrictBool = True  # false: observe only, never allocate a login viewer


class W03Request(StrictModel):
    preparation_id: int
    targets: list[TargetIn]


class I01Target(StrictModel):
    platform_id: int
    url: str
    lesson_id: UUID | None  # required; null = new applied-only lesson


class I01Request(StrictModel):
    work_id: int
    targets: list[I01Target]


class F01Request(StrictModel):
    size_bytes: int
    media_type: str
    sha256: str


REQUEST_MODELS: dict[str, type[StrictModel]] = {
    "A01": A01Form,
    "A05": A05Request,
    "L01": L01Request,
    "L04": L04Request,
    "L05": L05Request,
    "W01": W01Request,
    "W02": W02Request,
    "W03": W03Request,
    "I01": I01Request,
    "F01": F01Request,
}
