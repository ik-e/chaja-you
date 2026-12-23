"""Shared value types crossing the R03/R05 port boundary. No credentials, presigned URLs or raw browser data."""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Union
from uuid import UUID

JsonObject = dict[str, Any]


# --- external targets: closed union, never an arbitrary URL (INTERNAL-CONTRACT-RESOLUTION §2) ---


@dataclass(frozen=True)
class PlatformList:
    platform_id: int


@dataclass(frozen=True)
class LinkedDetail:
    """URL taken from the lesson's applied entry (L2), never from the client."""

    platform_id: int
    lesson_id: UUID
    url: str


@dataclass(frozen=True)
class ExternalDetail:
    """URL taken from a confirmed, owned W02 READ result."""

    platform_id: int
    url: str


@dataclass(frozen=True)
class CreateTarget:
    platform_id: int
    lesson_id: UUID


Target = Union[PlatformList, LinkedDetail, ExternalDetail, CreateTarget]


class Purpose(Enum):
    CREATE = "CREATE"
    READ = "READ"
    UPDATE = "UPDATE"
    DELETE = "DELETE"
    IMPORT = "IMPORT"


# --- DB rows (mirror db-v12-schema-corrected.sql; jsonb stays JsonObject at the port) ---


@dataclass(frozen=True)
class AccountRow:
    id: int
    version: int
    settings: JsonObject
    google_sub: str
    created_at: datetime
    updated_at: datetime
    retired_at: datetime | None


@dataclass(frozen=True)
class LessonRow:
    id: UUID
    version: int
    account_id: int
    draft: JsonObject | None
    latest: JsonObject | None
    applied: list[JsonObject] | None  # items {platform_id, url, record_id, content}
    materials: list[JsonObject]  # items {url, targets}
    created_at: datetime
    updated_at: datetime
    retired_at: datetime | None


@dataclass(frozen=True)
class PlatformRow:
    id: int
    version: int
    name: str
    is_supported: bool
    homepage_url: str
    reference: JsonObject | None
    created_at: datetime
    updated_at: datetime


class OperationType(Enum):
    REQUEST = "REQUEST"
    RESPONSE = "RESPONSE"
    TASK = "TASK"
    END = "END"


@dataclass(frozen=True)
class NewOperation:
    """Append-only event. Registry/action/scope validity is checked by the R03 writer before append."""

    account_id: int | None
    version: int
    type: OperationType
    action: str | None
    record_refs: tuple[int, ...] = ()
    data: JsonObject = field(default_factory=dict)


@dataclass(frozen=True)
class OperationRow:
    id: int
    account_id: int | None
    version: int
    type: OperationType
    action: str | None
    record_refs: tuple[int, ...]
    data: JsonObject
    created_at: datetime
