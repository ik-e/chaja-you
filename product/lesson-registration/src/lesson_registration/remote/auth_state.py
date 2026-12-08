"""Private storage port for explicitly retained synthetic authentication state.

The application stores only an opaque locator in its ordinary access record. A concrete local
implementation may use OS protection; this port does not define production key or retention policy.
"""
from typing import Protocol


class PrivateAuthStateStore(Protocol):
    def save(self, *, owner: str, platform: str, environment: str, account: str,
             consent_ref: str, state: dict, ttl_seconds: int, consented: bool) -> str: ...

    def restore(self, ref: str, *, owner: str, platform: str, environment: str, account: str) -> dict: ...

    def revoke(self, ref: str, *, owner: str) -> bool: ...
