"""Write outcome shared by every effect-capable port (R03/R05 agreement 2026-12-21).

- COMMITTED: durable effect confirmed.
- NOT_COMMITTED: absence of effect is *proven* (e.g. rollback confirmed, request rejected before send).
- UNKNOWN: anything else. Callers must reread before any further mutation and never blindly retry.
"""

from dataclasses import dataclass
from enum import Enum
from typing import Generic, TypeVar

T = TypeVar("T")


class CommitOutcome(Enum):
    COMMITTED = "committed"
    NOT_COMMITTED = "not_committed"
    UNKNOWN = "unknown"


@dataclass(frozen=True)
class WriteResult(Generic[T]):
    outcome: CommitOutcome
    value: T | None = None

    def __post_init__(self) -> None:
        if self.outcome is not CommitOutcome.COMMITTED and self.value is not None:
            raise ValueError("only a committed result may carry a value")

    @property
    def is_committed(self) -> bool:
        return self.outcome is CommitOutcome.COMMITTED

    @classmethod
    def committed(cls, value: T | None) -> "WriteResult[T]":
        return cls(CommitOutcome.COMMITTED, value)

    @classmethod
    def not_committed(cls) -> "WriteResult[T]":
        return cls(CommitOutcome.NOT_COMMITTED)

    @classmethod
    def unknown(cls) -> "WriteResult[T]":
        return cls(CommitOutcome.UNKNOWN)
