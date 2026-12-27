"""Separate, versioned AI transfer consent. Browser retention never grants model access."""
from app.ports.types import AccountRow
from app.services.transaction import run_read


def transfer_allowed(account: AccountRow | None, policy_version: str | None) -> bool:
    if account is None or account.retired_at is not None or not policy_version:
        return False
    consent = account.settings.get("ai_data_transfer")
    return (isinstance(consent, dict) and consent.get("allowed") is True
            and consent.get("policy_version") == policy_version)


def public_settings(account: AccountRow, policy_version: str | None) -> dict:
    result = {"background_access": account.settings.get("background_access") is True}
    stored = account.settings.get("ai_data_transfer")
    current = policy_version or (stored.get("policy_version") if isinstance(stored, dict) else None)
    if current:
        result["ai_data_transfer"] = {"allowed": transfer_allowed(account, policy_version), "policy_version": current}
    return result


def account_transfer_gate(uow_factory, policy_version: str | None):
    """Read the current owner's persisted consent before each model request. No owner means deny."""
    def check(invocation):
        if type(invocation.account_id) is not int or not policy_version:
            return False
        return run_read(uow_factory, lambda uow: transfer_allowed(uow.accounts.get(invocation.account_id), policy_version))
    return check
