"""S01 scheduled public Reference inspection; no account sessions, no writes, no AI on partial scope."""

from contextlib import contextmanager
from datetime import UTC, date, datetime, timedelta
from threading import Event, Thread
from zoneinfo import ZoneInfo

from app.services.reference.observation import inspect_public_scope, run_s01
from app.services.reference.service import ReferenceService, group_platforms
from app.services.transaction import run_read

_KST = ZoneInfo("Asia/Seoul")


def run_reference_day(services, settings, local_date: str):
    """One durable occurrence; only configured exact seed pages are eligible."""
    if (
        not settings.external_execution_enabled
        or not settings.reference_observation_enabled
        or not settings.reference_public_pages
        or services.reference_inspection is None
    ):
        return {"status": "disabled"}
    if date.fromisoformat(local_date).isoformat() != local_date:
        raise ValueError("invalid schedule date")
    approved = frozenset(settings.reference_public_pages)

    def snapshot(uow):
        groups = group_platforms(uow.platforms.list_all())
        return tuple(
            ReferenceService._snapshot_group(group)
            for group in groups
            if group.current is not None
            and any(
                page["page_url"] in approved for page in group.current.reference.get("pages", [])
            )
        )

    bases = run_read(services.uow_factory, snapshot)
    if not bases:
        return {"status": "no_scope"}
    return run_s01(
        services,
        "s01:" + local_date,
        "schedule",
        bases,
        lambda base: inspect_public_scope(services, base),
    )


def next_reference_tick(now: datetime) -> datetime:
    if now.tzinfo is None or now.utcoffset() is None:
        raise ValueError("scheduler time must be timezone-aware")
    tomorrow = now.astimezone(_KST).replace(hour=0, minute=0, second=0, microsecond=0)
    return (tomorrow + timedelta(days=1)).astimezone(UTC)


@contextmanager
def reference_observation_sweeper(services, settings):
    """Off by default; catch up once per KST day, never redispatch an admitted run."""
    if (
        not settings.external_execution_enabled
        or not settings.reference_observation_enabled
        or not settings.reference_public_pages
        or services.reference_inspection is None
    ):
        yield
        return
    stop = Event()

    def loop():
        while not stop.is_set():
            now = datetime.now(UTC)
            try:
                run_reference_day(services, settings, now.astimezone(_KST).date().isoformat())
            except Exception:
                # DB/transport ambiguity must not resume an already-admitted run.
                if stop.wait(60):
                    return
                continue
            if stop.wait(max(1.0, (next_reference_tick(now) - datetime.now(UTC)).total_seconds())):
                return

    thread = Thread(target=loop, name="scheduled-reference-observation", daemon=True)
    thread.start()
    try:
        yield
    finally:
        stop.set()
        thread.join(timeout=10)
