"""Single-process, sliding F01 issuance budget. Does not measure stored objects."""

from datetime import datetime
from heapq import heappop, heappush
from threading import Lock


class GrantBudget:
    def __init__(self):
        self._lock = Lock()
        self._entries: list[tuple[datetime, int, int]] = []
        self._used: dict[int, int] = {}

    def reserve(
        self, account: int, size: int, limit: int, now: datetime, expires: datetime
    ) -> bool:
        with self._lock:
            while self._entries and self._entries[0][0] <= now:
                _, owner, amount = heappop(self._entries)
                self._used[owner] -= amount
                if not self._used[owner]:
                    del self._used[owner]
            total = self._used.get(account, 0) + size
            if total > limit:
                return False
            heappush(self._entries, (expires, account, size))
            self._used[account] = total
            return True
