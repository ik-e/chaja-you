"""Model provider adapter (R05). Proposals only; guardrails, quotas and validation stay in app.ai (R03)."""
from dataclasses import dataclass
from enum import Enum
from typing import Protocol, runtime_checkable

from app.ports.types import JsonObject


class ModelStatus(Enum):
    OK = "ok"
    REFUSED = "refused"
    TIMEOUT = "timeout"
    UNAVAILABLE = "unavailable"
    INVALID_OUTPUT = "invalid_output"  # not parseable against the requested schema


@dataclass(frozen=True)
class ModelRequest:
    agent: str                  # one of the three specialised agents (AI-RUNTIME-CONTRACTS-V01)
    instructions: str
    input: JsonObject
    output_schema: JsonObject
    max_output_tokens: int
    timeout_seconds: float


@dataclass(frozen=True)
class ModelResult:
    status: ModelStatus
    output: JsonObject | None = None
    input_tokens: int | None = None     # None = provider did not report usage (unknown, not zero)
    output_tokens: int | None = None


@runtime_checkable
class ModelProvider(Protocol):
    def generate(self, request: ModelRequest) -> ModelResult:
        """No tools, no network beyond the provider. Raw prompts/outputs are not logged by the adapter."""
