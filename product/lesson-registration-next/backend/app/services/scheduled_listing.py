"""S06 daily linked-listing admission and W02-compatible read dispatch."""
from contextlib import contextmanager
from datetime import UTC, date, datetime, timedelta
from threading import Event, Thread
from zoneinfo import ZoneInfo
from uuid import UUID

from app.ports.types import OperationType, Purpose
from app.services.container import Services
from app.services.read_work import ReadWorkService
from app.services.reference.service import ReferenceService, group_platforms
from app.services.transaction import run_read
from app.services.work_status import work_status

_KST = ZoneInfo("Asia/Seoul")
_RUN_HOUR = 4


def _eligible_targets(services: Services, account_id: int, platform_anchor: int, generation_id: int | None):
    if (type(generation_id) is not int or generation_id < 1 or services.external_profiles is None
            or services.external_profiles.exists(account_id, platform_anchor) is not True):
        return None

    def inspect(uow):
        account = uow.accounts.get(account_id)
        generation = uow.operations.get(generation_id)
        if (account is None or account.retired_at is not None or account.settings.get("background_access") is not True
                or generation is None or generation.account_id != account_id):
            return None
        groups = group_platforms(uow.platforms.list_all())
        group = next((g for g in groups if g.anchor_id == platform_anchor), None)
        if group is None or group.current is None:
            return None
        policy = (group.current.reference or {}).get("session_policy")
        if (not isinstance(policy, dict) or policy.get("automation_permission") != "allowed"
                or not isinstance(policy.get("evidence"), list) or not policy["evidence"]
                or any(not isinstance(item, str) or not item.strip() for item in policy["evidence"])):
            return None
        anchors = {row.id: g.anchor_id for g in groups for row in g.rows}
        targets: list[tuple[int, UUID | None]] = []
        for lesson in uow.lessons.list_active(account_id):
            if any(anchors.get(item.get("platform_id")) == platform_anchor for item in lesson.applied or []):
                targets.append((platform_anchor, lesson.id))
        return group, targets

    inspected = run_read(services.uow_factory, inspect)
    if inspected is None:
        return None
    group, targets = inspected
    if not targets:
        return None
    _, support = ReferenceService(services.uow_factory, services.support_policy).snapshot(platform_anchor, Purpose.READ)
    return targets if support.availability == "supported" else None


def run_scheduled_day(services: Services, external_enabled: bool, local_date: str) -> list[dict]:
    """Run the S06 occurrence for each retained profile with current consent/policy and linked lessons.

    Date is a Korea-local ISO date selected by the scheduler. Read work is durably admitted under the
    existing local_date/platform occurrence key before any external observation is dispatched.
    """
    if not external_enabled or services.external_profiles is None:
        return []
    try:
        date.fromisoformat(local_date)
        retained = list(services.external_profiles.list_retained())
    except Exception:
        return [{"status": "unknown"}]
    if not retained:
        return []
    # The account-level profile (internal anchor zero) may contain multiple
    # independent platform logins. Only linked, supported, consented platforms
    # pass the existing eligibility gate; D8 still checks actual authentication.
    shared_accounts = {a for a, p, _ in retained if p == 0}
    if shared_accounts:
        anchors = run_read(services.uow_factory, lambda uow: [g.anchor_id for g in group_platforms(uow.platforms.list_all())])
        retained = [(a, p, gen) for a, p, gen in retained if a not in shared_accounts] + [
            (a, anchor, gen) for a, p, gen in retained if p == 0 for anchor in anchors
        ]
    worker = ReadWorkService(services, external_enabled=True, action="S06")
    results = []
    seen = set()
    for item in retained:
        if not isinstance(item, (tuple, list)) or len(item) != 3:
            continue
        account_id, platform_anchor, generation_id = item
        key = (account_id, platform_anchor)
        if (type(account_id) is not int or type(platform_anchor) is not int or key in seen):
            continue
        seen.add(key)
        try:
            targets = _eligible_targets(services, account_id, platform_anchor, generation_id)
            if not targets:
                continue
            work_id, dispatch = worker.accept_scheduled(account_id, local_date, platform_anchor, targets)
            if dispatch:
                worker.run(account_id, work_id)
            status = work_status(services, account_id, work_id).get("status", "unknown")
            results.append({"account_id": account_id, "platform_id": platform_anchor,
                            "status": status if dispatch else "existing"})
        except Exception:
            results.append({"account_id": account_id, "platform_id": platform_anchor, "status": "unknown"})
    return results


def next_s06_tick(now: datetime) -> datetime:
    """Next daily 04:00 Asia/Seoul tick, returned in UTC for stable waits."""
    if now.tzinfo is None or now.utcoffset() is None:
        raise ValueError("scheduler time must be timezone-aware")
    local = now.astimezone(_KST)
    tick = local.replace(hour=_RUN_HOUR, minute=0, second=0, microsecond=0)
    if tick <= local:
        tick += timedelta(days=1)
    return tick.astimezone(UTC)


@contextmanager
def scheduled_listing_sweeper(services: Services, external_enabled: bool):
    """Run S06 once per Korea-local day only behind the existing external execution gate."""
    if (not external_enabled or services.external_profiles is None or services.external_access is None
            or services.external_commands is None):
        yield
        return
    stop = Event()

    def loop() -> None:
        while not stop.is_set():
            now = datetime.now(UTC)
            local = now.astimezone(_KST)
            tick = local.replace(hour=_RUN_HOUR, minute=0, second=0, microsecond=0)
            if local >= tick:
                results = run_scheduled_day(services, external_enabled, local.date().isoformat())
                if any(row.get("status") == "unknown" for row in results):
                    if stop.wait(60):
                        return
                    continue
            delay = max(1.0, (next_s06_tick(now) - now).total_seconds())
            if stop.wait(delay):
                return

    thread = Thread(target=loop, name="scheduled-linked-listing", daemon=True)
    thread.start()
    try:
        yield
    finally:
        stop.set()
        thread.join(timeout=10)
