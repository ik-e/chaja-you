"""Trusted Operations writer (O1). Validates envelope, references, ownership and payload before append.

Mirrors DB V12 CHECKs so violations fail in R03 code with a clear reason instead of at the database, and adds
semantic rules the DB cannot express (ref existence/owner/role, request_id, registry membership).
Runs inside the caller's UnitOfWork; durability is decided by UnitOfWork.commit().
"""

from collections.abc import Sequence
from typing import Any

from app.ports.repositories import OperationRepository
from app.ports.types import NewOperation, OperationRow, OperationType
from app.services.operations.outcomes import Outcome, end_payload
from app.services.operations.registry import (
    API_ACTIONS,
    EFFECT_TASK_ACTIONS,
    REQUEST_POLICIES,
    TASK_ACTIONS,
    Policy,
)
from app.services.operations.safety import assert_safe_payload

RECORD_VERSION = 3  # Operations sequence contract V03 record format (open: confirm with R01)
_MAX_SAFE_INT = 9007199254740991


class OperationContractError(ValueError):
    """Record would violate the Operations contract; nothing was appended."""


class DuplicateRecord(Exception):
    """A unique guard rejected the append (END per TASK, RESPONSE per REQUEST, claim per goal). Caller rereads."""


def _is_int(value: Any) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


class OperationWriter:
    def __init__(self, repo: OperationRepository, record_version: int = RECORD_VERSION):
        self._repo = repo
        self._version = record_version

    # --- public API ---
    def request(self, account_id: int | None, action: str, data: dict[str, Any]) -> int:
        policy = REQUEST_POLICIES.get(action)
        if policy is None or policy is Policy.TELEMETRY_ONLY:
            raise OperationContractError(f"{action} is not a recordable REQUEST action")
        if action in API_ACTIONS and not (
            isinstance(data.get("request_id"), str) and data["request_id"]
        ):
            raise OperationContractError("API REQUEST requires nonempty request_id")
        return self._append(account_id, OperationType.REQUEST, action, (), data)

    def response(
        self, request_record_id: int, data: dict[str, Any], extra_refs: Sequence[int] = ()
    ) -> int:
        request = self._require(request_record_id, OperationType.REQUEST)
        if not any(k in data for k in ("result", "error", "result_ref")):
            raise OperationContractError("RESPONSE requires result, error or result_ref")
        if "http_status" in data and not (
            _is_int(data["http_status"]) and 100 <= data["http_status"] <= 599
        ):
            raise OperationContractError("http_status must be an integer 100..599")
        refs = (request.id, *extra_refs)
        if "result_ref" in data and data["result_ref"] not in extra_refs:
            raise OperationContractError("result_ref must be listed in record_refs")
        return self._append(request.account_id, OperationType.RESPONSE, None, refs, data)

    def task(
        self, account_id: int | None, action: str, refs: Sequence[int], data: dict[str, Any]
    ) -> int:
        if action not in TASK_ACTIONS:
            raise OperationContractError(f"{action} is not a TASK action")
        if "execution_claim" in data:
            self._check_claim(account_id, action, refs, data)
        return self._append(account_id, OperationType.TASK, action, tuple(refs), data)

    def end(
        self,
        task_record_id: int,
        outcome: Outcome,
        result: dict[str, Any] | None = None,
        errors: list[dict[str, Any]] | None = None,
        extra_refs: Sequence[int] = (),
    ) -> int:
        task = self._require(task_record_id, OperationType.TASK)
        payload = end_payload(outcome, result, errors)
        return self._append(
            task.account_id, OperationType.END, None, (task.id, *extra_refs), payload
        )

    # --- rules ---
    @staticmethod
    def _check_claim(
        account_id: int | None, action: str, refs: Sequence[int], data: dict[str, Any]
    ) -> None:
        if action not in EFFECT_TASK_ACTIONS or not isinstance(data["execution_claim"], bool):
            raise OperationContractError(
                "execution_claim is only a boolean on CREATE/UPDATE/DELETE_EXTERNAL"
            )
        if data["execution_claim"] is not True:
            return
        if account_id is None or not refs:
            raise OperationContractError("execution claim requires owner and accepted request ref")
        goal = data.get("goal_index")
        if not (_is_int(goal) and goal >= 0):
            raise OperationContractError("execution claim requires integer goal_index >= 0")
        if not (isinstance(data.get("scope_key"), str) and data["scope_key"]):
            raise OperationContractError("execution claim requires nonempty scope_key")
        version = data.get("platforms_version")
        if not (_is_int(version) and version >= 1):
            raise OperationContractError("execution claim requires integer platforms_version >= 1")

    def _require(self, record_id: int, expected: OperationType) -> OperationRow:
        row = self._repo.get(record_id)
        if row is None or row.type is not expected:
            raise OperationContractError(f"first ref must be an existing {expected.value}")
        if row.version != self._version:
            raise OperationContractError("first ref has a different record version")
        return row

    def _check_refs(self, account_id: int | None, refs: Sequence[int]) -> None:
        if len(set(refs)) != len(refs):
            raise OperationContractError("record_refs must be distinct")
        for ref in refs:
            if not (_is_int(ref) and 1 <= ref <= _MAX_SAFE_INT):
                raise OperationContractError("record_refs must be positive safe integers")
            row = self._repo.get(ref)
            if row is None:
                raise OperationContractError("referenced record does not exist")
            if row.account_id != account_id:
                raise OperationContractError("referenced record belongs to another owner")

    def _append(
        self,
        account_id: int | None,
        type: OperationType,
        action: str | None,
        refs: Sequence[int],
        data: dict[str, Any],
    ) -> int:
        self._check_refs(account_id, refs)
        assert_safe_payload(data)
        new_id = self._repo.append(
            NewOperation(
                account_id=account_id,
                version=self._version,
                type=type,
                action=action,
                record_refs=tuple(refs),
                data=dict(data),
            )
        )
        if new_id is None:
            raise DuplicateRecord(type.value)
        return new_id
