"""Google ID token verification (A01). Signature/aud/iss/exp checked by the adapter; tokens never logged."""

from dataclasses import dataclass
from enum import Enum
from typing import Protocol, runtime_checkable


class ProofStatus(Enum):
    VALID = "valid"
    INVALID = "invalid"  # bad signature/aud/iss/exp -> INVALID_GOOGLE_PROOF
    UNAVAILABLE = "unavailable"  # key fetch failed, no usable cache -> UNAVAILABLE


@dataclass(frozen=True)
class GoogleProofResult:
    status: ProofStatus
    sub: str | None = None  # present only when VALID

    def __post_init__(self) -> None:
        if (self.status is ProofStatus.VALID) != (self.sub is not None):
            raise ValueError("sub must be present exactly when proof is valid")


@runtime_checkable
class GoogleProofVerifier(Protocol):
    def verify(
        self, credential: str, audience: str, nonce: str | None = None
    ) -> GoogleProofResult: ...
