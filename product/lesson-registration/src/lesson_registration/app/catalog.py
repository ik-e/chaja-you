"""A16: the platform and goal catalog the screen offers (stored rule registry, no provider call).

Support, allowance and permission are separate facts. In this MOCK environment every goal is registry-supported but
actual execution is HOLD: the registry says nothing about a real platform, so function evidence stays UNVERIFIED and
no per-goal permission is claimed. The registry port supplies the goals through ``list_goals()``.
"""
from .errors import AppError

_PLATFORMS = {f"PL0{i}" for i in range(1, 8)}


class CapabilityCatalog:
    def __init__(self, store, registry):
        self.store, self.registry = store, registry

    def capabilities(self, owner, query):
        if not isinstance(query, dict) or set(query) - {"platform_id"}:
            raise AppError("INVALID_REQUEST", "요청 형식을 확인해 주세요.")
        platform = query.get("platform_id")
        if platform is not None and platform not in _PLATFORMS:
            raise AppError("INVALID_REQUEST", "플랫폼을 확인해 주세요.")
        with self.store.transaction() as conn:
            self.store.require_owner(conn, owner)
        views = []
        for goal in self.registry.list_goals():
            if platform is not None and goal["platform_id"] != platform:
                continue
            views.append({
                "platform_id": goal["platform_id"], "goal_key": goal["goal_key"],
                "support": "SUPPORTED", "allowance": "HOLD", "permission": "HOLD",
                "operation": goal["operation"], "goal_description": goal["goal_description"],
                "rule_ref": goal["rule_ref"], "function_evidence": "UNVERIFIED",
                "prerequisites": list(goal["prerequisites"]),
                "unverified_scope": ["실제 플랫폼의 동작과 권한"],
                "reason_code": "ACTUAL_EXECUTION_HOLD"})
        return sorted(views, key=lambda v: (v["platform_id"], v["goal_key"]))
