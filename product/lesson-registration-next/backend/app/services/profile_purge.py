"""S03 purge of retained browser profiles after consent withdrawal or account retirement.

A retained profile's generation is the work record that created it (R05 adapter). A purge obligation
(CLEANUP_RESOURCES, reason consent_withdrawn / account_retired) applies only to generations created before
it, so a profile authorized after a withdrawal is never deleted (N07); retirement covers every generation. Each attempt is recorded under the
obligation; unconfirmed attempts alert and are retried by the recovery sweep.
"""

import logging
from threading import Lock as ThreadLock
from threading import Thread

from app.ports.external import Tri
from app.ports.types import OperationRow, OperationType
from app.ports.uow import UnitOfWork
from app.services.container import Services
from app.services.external import adapter_failure
from app.services.incident import IncidentClass, notify
from app.services.operations.outcomes import Outcome
from app.services.operations.writer import OperationWriter
from app.services.read_work import work_rows
from app.services.transaction import Lock, run_read, run_transaction

logger = logging.getLogger(__name__)

_REASONS = ("consent_withdrawn", "account_retired")
_OUTCOMES = {Tri.YES: Outcome.SUCCESS, Tri.NO: Outcome.FAILED, Tri.UNKNOWN: Outcome.UNKNOWN}
_UNCONFIRMED = {
    "code": "CLEANUP_UNCONFIRMED",
    "message": "보관된 브라우저 프로필 삭제를 확인하지 못했습니다.",
}


_starting = ThreadLock()


def start_profile_purge(services: Services, account_id: int) -> None:
    """First attempt right after A05/A03, off the request: a profile in use can hold a purge for a minute.
    One thread per account: a request made meanwhile adds one more run, so its obligation is closed too.
    The recovery sweep retries profiles left by a refused or abandoned (shutdown) attempt. Never raises."""
    if services.external_profiles is None:
        return
    with _starting:
        if account_id in services.purging_accounts:
            services.purging_accounts[account_id] = True
            return
        services.purging_accounts[account_id] = False

    def run() -> None:
        while True:
            purge_obsolete_profiles(services, account_id)
            with _starting:
                if not services.purging_accounts[account_id]:
                    del services.purging_accounts[account_id]
                    return
                services.purging_accounts[account_id] = False

    try:
        Thread(target=run, name=f"profile-purge-{account_id}", daemon=True).start()
    except RuntimeError as exc:
        with _starting:
            services.purging_accounts.pop(account_id, None)
        logger.warning("Profile purge left to the recovery sweep (%s)", type(exc).__name__)


def purge_obsolete_profiles(
    services: Services, account_id: int | None = None, *, reported: set | None = None
) -> None:
    """Best effort; never raises. account_id limits the run to one account (start_profile_purge).
    `reported` (kept by the periodic sweeper) makes a profile that keeps failing alert once, not every tick."""
    profiles = services.external_profiles
    if profiles is None:
        return
    try:
        retained = list(profiles.list_retained(account_id))
        accounts = sorted(
            {account for account, _, _ in retained} | ({account_id} if account_id else set())
        )
    except Exception as exc:
        adapter_failure(exc)
        notify(services, IncidentClass.PROFILE_PURGE_UNCONFIRMED)
        return
    for account in accounts:
        key = ("purge_account", account)
        try:
            _purge_account(
                services, account, [row for row in retained if row[0] == account], reported
            )
        except Exception as exc:
            adapter_failure(exc)
            if reported is None or key not in reported:
                notify(services, IncidentClass.PROFILE_PURGE_UNCONFIRMED)
                if reported is not None:
                    reported.add(key)
        else:
            if reported is not None:
                reported.discard(key)


def _obligations(uow: UnitOfWork, account_id: int) -> list[OperationRow]:
    found, after = [], None
    while True:
        page = uow.operations.list_for_account(
            account_id, OperationType.TASK, "CLEANUP_RESOURCES", after_id=after
        )
        found += [
            row
            for row in page
            if row.data.get("reason") in _REASONS
            and "resource" in row.data
            and row.data["resource"] != "retained_profile"
        ]
        if len(page) < 100:
            return sorted(found, key=lambda row: row.id)
        after = page[-1].id


def _applies(obligation: OperationRow, generation: int | None) -> bool:
    # A retired account can never authorize a newer generation, so retirement covers every profile.
    return (
        obligation.data["reason"] == "account_retired"
        or generation is None
        or generation < obligation.id
    )


def _purge_account(
    services: Services,
    account_id: int,
    retained: list[tuple[int, int, int | None]],
    reported: set | None,
) -> None:
    obligations = run_read(services.uow_factory, lambda uow: _obligations(uow, account_id))
    if not obligations:
        return
    remaining = []
    for _, anchor, generation in retained:
        obligation = next((o for o in obligations if _applies(o, generation)), None)
        if obligation is None:
            continue
        try:
            result = services.external_profiles.purge(account_id, anchor, generation)
        except Exception as exc:
            adapter_failure(exc)
            result = Tri.UNKNOWN
        record_id = _record_attempt(services, obligation, anchor, generation, result)
        key = ("profile", account_id, anchor, generation)
        if result is not Tri.YES:
            remaining.append(generation)
            if reported is None or key not in reported:
                notify(services, IncidentClass.PROFILE_PURGE_UNCONFIRMED, record_id=record_id)
                if reported is not None:
                    reported.add(key)
        elif reported is not None:
            reported.discard(key)
    _close_withdrawals(services, account_id, obligations, remaining)


def _record_attempt(
    services: Services, obligation: OperationRow, anchor: int, generation: int | None, result: Tri
) -> int | None:
    def store(uow: UnitOfWork) -> int:
        writer = OperationWriter(uow.operations)
        task = writer.task(
            obligation.account_id,
            "CLEANUP_RESOURCES",
            (obligation.id,),
            {
                "account_id": obligation.account_id,
                "resource": "retained_profile",
                "reason": obligation.data["reason"],
                "platform_anchor": anchor,
                "creation_task_id": generation,
            },
        )
        outcome = _OUTCOMES[result]
        writer.end(
            task,
            outcome,
            {"released": result.value},
            None if outcome is Outcome.SUCCESS else [_UNCONFIRMED],
        )
        return task

    try:
        return run_transaction(
            services.uow_factory, store, locks=[Lock.account(obligation.account_id)]
        )
    except Exception as exc:
        logger.warning("Profile purge attempt not recorded (%s)", type(exc).__name__)
        return None


def _close_withdrawals(
    services: Services,
    account_id: int,
    obligations: list[OperationRow],
    remaining: list[int | None],
) -> None:
    """A withdrawal obligation ends once no profile generation it covers is left."""
    open_withdrawals = [
        o
        for o in obligations
        if o.data["reason"] == "consent_withdrawn"
        and not any(_applies(o, generation) for generation in remaining)
    ]
    if not open_withdrawals:
        return

    def store(uow: UnitOfWork) -> None:
        writer = OperationWriter(uow.operations)
        for obligation in open_withdrawals:
            if not work_rows(uow, obligation, OperationType.END):
                writer.end(obligation.id, Outcome.SUCCESS, {"released": Tri.YES.value})

    try:
        run_transaction(services.uow_factory, store, locks=[Lock.account(account_id)])
    except Exception as exc:
        logger.warning("Profile purge obligation not closed (%s)", type(exc).__name__)
