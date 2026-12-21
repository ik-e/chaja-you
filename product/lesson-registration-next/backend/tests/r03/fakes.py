"""R03 test doubles for ports. Mirrors the V12 unique guards that matter to R03 logic."""
from datetime import UTC, datetime

from app.ports.types import NewOperation, OperationRow, OperationType

EFFECT_ACTIONS = {"CREATE_EXTERNAL", "UPDATE_EXTERNAL", "DELETE_EXTERNAL"}


class InMemoryOperations:
    def __init__(self) -> None:
        self.rows: list[OperationRow] = []

    def append(self, op: NewOperation) -> int | None:
        first = op.record_refs[0] if op.record_refs else None
        for row in self.rows:
            same_first = row.record_refs[:1] == (first,) and first is not None
            if same_first and row.type == op.type and op.type in (OperationType.END, OperationType.RESPONSE):
                return None
            if (same_first and op.type == row.type == OperationType.TASK and op.data.get("execution_claim") is True
                    and row.data.get("execution_claim") is True and row.action in EFFECT_ACTIONS
                    and row.data.get("goal_index") == op.data.get("goal_index")):
                return None
        row = OperationRow(id=len(self.rows) + 1, account_id=op.account_id, version=op.version, type=op.type,
                           action=op.action, record_refs=tuple(op.record_refs), data=dict(op.data),
                           created_at=datetime.now(UTC))
        self.rows.append(row)
        return row.id

    def get(self, operation_id: int) -> OperationRow | None:
        return next((r for r in self.rows if r.id == operation_id), None)

    def find_by_first_ref(self, first_ref: int, type: OperationType, action: str | None = None):
        return [r for r in self.rows if r.record_refs[:1] == (first_ref,) and r.type == type
                and (action is None or r.action == action)]

    def find_requests(self, account_id, action, match):
        return [r for r in self.rows if r.type == OperationType.REQUEST and r.account_id == account_id
                and r.action == action and all(r.data.get(k) == v for k, v in match.items())]

    def list_for_account(self, account_id, type=None, action=None, after_id=None, limit=100):
        rows = [r for r in self.rows if r.account_id == account_id and (type is None or r.type == type)
                and (action is None or r.action == action) and (after_id is None or r.id > after_id)]
        return rows[:limit]

    def list_claims_by_scope(self, scope_key: str):
        return [r for r in self.rows if r.type == OperationType.TASK and r.data.get("scope_key") == scope_key
                and r.data.get("execution_claim") is True]
