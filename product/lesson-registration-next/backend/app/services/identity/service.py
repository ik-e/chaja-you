"""Identity module: A01–A05 (AUTH-DETAILED, SESSION-LIFECYCLE, Operations V03, transaction policy v0.1).

External I/O (Google proof) happens before any transaction. Each mutation and its Operations records commit
together; unknown commits are reread by existing fields (request_id, google_sub) under the same locks.
"""
import logging
from dataclasses import dataclass
from enum import Enum

from app.observability.service_metrics import domain
from app.config import Settings
from app.ports.google_proof import ProofStatus
from app.ports.types import AccountRow, OperationType
from app.ports.uow import UnitOfWork
from app.services.container import Services
from app.services.errors import AccountRetired, AuthRequired, MutationUnknown, ServiceError, ServiceUnavailable
from app.services.incident import IncidentClass, notify
from app.services.identity.ai_consent import public_settings
from app.services.identity.session import SessionClaims, SessionCodec
from app.services.operations.outcomes import Outcome
from app.services.operations.conflicts import ensure_no_active_effect
from app.services.operations.writer import OperationWriter
from app.services.transaction import Lock, run_read, run_transaction

logger = logging.getLogger(__name__)


class LoginError(Enum):
    BAD_REQUEST = "BAD_REQUEST"
    LOGIN_CSRF_INVALID = "LOGIN_CSRF_INVALID"
    INVALID_GOOGLE_PROOF = "INVALID_GOOGLE_PROOF"
    ACCOUNT_RETIRED = "ACCOUNT_RETIRED"
    UNAVAILABLE = "UNAVAILABLE"
    INTERNAL_ERROR = "INTERNAL_ERROR"


class LoginRejected(Exception):
    def __init__(self, code: LoginError):
        super().__init__(code.value)
        self.code = code


@dataclass(frozen=True)
class AuthContext:
    account: AccountRow
    claims: SessionClaims


class IdentityService:
    def __init__(self, services: Services, settings: Settings):
        if not settings.identity_configured:
            raise ServiceUnavailable()
        self._s = services
        self._settings = settings
        self.codec = SessionCodec(settings.session_secret, settings.session_issuer, settings.session_audience)

    # ---------- A01 ----------
    @domain("identity", "login")
    def login(self, request_id: str, credential: str) -> int:
        """Returns the active account id to issue a session for; raises LoginRejected otherwise."""
        try:
            proof = self._s.google_verifier.verify(credential, self._settings.google_client_id)
        except Exception as exc:  # adapter failure must fail closed
            logger.warning("google proof verifier failed: %s", type(exc).__name__)
            raise LoginRejected(LoginError.UNAVAILABLE) from None
        if proof.status is ProofStatus.INVALID:
            raise LoginRejected(LoginError.INVALID_GOOGLE_PROOF)
        if proof.status is not ProofStatus.VALID or proof.sub is None:
            raise LoginRejected(LoginError.UNAVAILABLE)
        sub = proof.sub

        def work(uow: UnitOfWork) -> tuple[int, bool]:
            account, created = uow.accounts.get_by_google_sub(sub), False
            if account is None:
                account = uow.accounts.create(sub)
                created = account is not None
                if account is None:  # concurrent creation: reread the committed row
                    account = uow.accounts.get_by_google_sub(sub)
                if account is None:
                    raise ServiceUnavailable()
            writer = OperationWriter(uow.operations)
            req = writer.request(account.id, "A01", {"request_id": request_id})
            if account.retired_at is not None:
                writer.response(req, {"http_status": 303, "error": {"code": "ACCOUNT_RETIRED"}})
                return account.id, False
            writer.response(req, {"http_status": 303,
                                  "result": {"account_id": account.id, "created": created, "login": "issued"}})
            return account.id, True

        def reconcile(uow: UnitOfWork) -> tuple[int, bool] | None:
            account = uow.accounts.get_by_google_sub(sub)
            if account is None or not uow.operations.find_requests(account.id, "A01", {"request_id": request_id}):
                return None
            return account.id, account.retired_at is None

        try:
            account_id, active = run_transaction(self._s.uow_factory, work, reconcile=reconcile)
        except (ServiceUnavailable, MutationUnknown):
            raise LoginRejected(LoginError.UNAVAILABLE) from None
        except ServiceError:
            raise LoginRejected(LoginError.INTERNAL_ERROR) from None
        if not active:
            raise LoginRejected(LoginError.ACCOUNT_RETIRED)
        return account_id

    # ---------- session gate ----------
    @domain("identity", "authenticate")
    def authenticate(self, token: str | None) -> AuthContext:
        claims = self.codec.verify(token, self._s.clock()) if token else None
        if claims is None:
            raise AuthRequired()
        account = run_read(self._s.uow_factory, lambda uow: uow.accounts.get(claims.account_id))
        if account is None:
            raise AuthRequired()
        if account.retired_at is not None:
            raise AccountRetired()
        return AuthContext(account=account, claims=claims)

    # ---------- A05 ----------
    @domain("identity", "settings_view")
    def settings_view(self, ctx: AuthContext) -> dict:
        return run_read(self._s.uow_factory, lambda uow: self._public_settings(uow, self._active(uow, ctx.account.id)))

    def _public_settings(self, uow: UnitOfWork, account: AccountRow, *, explicit_choice: bool = False) -> dict:
        result = public_settings(account, self._settings.ai_transfer_policy_version)
        # True proves a choice. The default False does not. A committed A05 request
        # and its 200 response prove an explicit decision, including declining
        # when the unchanged stored value was already false. No DB migration.
        if not result["background_access"]:
            answered = explicit_choice or any(
                type(req.data.get("input", {}).get("background_access")) is bool
                and any(r.data.get("http_status") == 200 and
                        r.data.get("result", {}).get("settings", {}).get("background_access")
                        is req.data["input"]["background_access"]
                        for r in uow.operations.find_by_first_ref(req.id, OperationType.RESPONSE))
                for req in uow.operations.find_requests(account.id, "A05", {})
            )
            if answered:
                result["background_access_decided"] = True
        return result

    @domain("identity", "update_settings")
    def update_settings(self, ctx: AuthContext, request_id: str, background_access: bool | None,
                        ai_data_transfer: dict | None = None) -> dict:
        account_id = ctx.account.id
        now = self._s.clock()
        if ai_data_transfer is not None and ai_data_transfer["allowed"] is True and (
            not self._settings.ai_transfer_policy_version or
            ai_data_transfer["policy_version"] != self._settings.ai_transfer_policy_version
        ):
            raise ServiceUnavailable()

        def work(uow: UnitOfWork) -> dict:
            account = self._active(uow, account_id)
            writer = OperationWriter(uow.operations)
            changes = {}
            if background_access is not None:
                changes["background_access"] = background_access
            if ai_data_transfer is not None:
                changes["ai_data_transfer"] = ai_data_transfer
            req = writer.request(account_id, "A05", {"request_id": request_id, "input": changes})
            background_changed = background_access is not None and account.settings.get("background_access") != background_access
            ai_changed = ai_data_transfer is not None and account.settings.get("ai_data_transfer") != ai_data_transfer
            if background_changed or ai_changed:
                if background_changed and self._settings.consent_policy_version is None:
                    raise ServiceUnavailable()
                updated = uow.accounts.update_settings(account_id, {**account.settings, **changes}, account.version)
                if updated is None:
                    raise ServiceUnavailable()
                if background_changed:
                    consent = writer.task(account_id, "RECORD_CONSENT", (req,), {
                        "background_access": background_access,
                        "policy_version": self._settings.consent_policy_version,
                        "effective_at": now.isoformat(),
                    })
                    writer.end(consent, Outcome.SUCCESS, result={"background_access": background_access})
                    if not background_access:
                        writer.task(account_id, "CLEANUP_RESOURCES", (req,), {
                            "account_id": account_id, "resource": "retained_profiles", "reason": "consent_withdrawn"})
                if ai_changed:
                    consent = writer.task(account_id, "RECORD_CONSENT", (req,), {
                        "ai_data_transfer": ai_data_transfer, "effective_at": now.isoformat(),
                    })
                    writer.end(consent, Outcome.SUCCESS, result={"ai_data_transfer": ai_data_transfer})
                account = updated
            result = self._public_settings(uow, account, explicit_choice=background_access is not None)
            writer.response(req, {"http_status": 200, "result": {"settings": result}})
            return result

        def reconcile(uow: UnitOfWork) -> dict | None:
            if not uow.operations.find_requests(account_id, "A05", {"request_id": request_id}):
                return None
            account = uow.accounts.get(account_id)
            return None if account is None else self._public_settings(uow, account)

        stored = run_transaction(self._s.uow_factory, work, locks=[Lock.account(account_id)], reconcile=reconcile)
        if background_access is False:
            self._purge_profiles(account_id)
        return stored

    # ---------- A03 ----------
    @domain("identity", "retire")
    def retire(self, ctx: AuthContext, request_id: str) -> None:
        account_id = ctx.account.id

        def work(uow: UnitOfWork) -> bool:
            account = self._active(uow, account_id)
            ensure_no_active_effect(uow, account_id)
            lesson_ids = sorted(str(lesson.id) for lesson in uow.lessons.list_active(account_id))
            writer = OperationWriter(uow.operations)
            req = writer.request(account_id, "A03", {"request_id": request_id})
            ai_consent = account.settings.get("ai_data_transfer")
            if account.settings.get("background_access") is not False or (isinstance(ai_consent, dict) and ai_consent.get("allowed") is True):
                retired_settings = {**account.settings, "background_access": False}
                if isinstance(ai_consent, dict):
                    retired_settings["ai_data_transfer"] = {**ai_consent, "allowed": False}
                account = uow.accounts.update_settings(account_id, retired_settings, account.version)
                if account is None:
                    raise ServiceUnavailable()
            if uow.accounts.retire(account_id, account.version) is None:
                raise ServiceUnavailable()
            uow.lessons.retire_all_for_account(account_id)
            cleanup = writer.task(account_id, "CLEANUP_RESOURCES", (req,), {
                "account_id": account_id, "resource": "account_resources", "reason": "account_retired"})
            writer.response(req, {"http_status": 200, "result": {
                "retired": True, "lesson_ids": lesson_ids, "cleanup_task_ref": cleanup}}, extra_refs=(cleanup,))
            return True

        def reconcile(uow: UnitOfWork) -> bool | None:
            account = uow.accounts.get(account_id)
            return True if account is not None and account.retired_at is not None else None

        run_transaction(self._s.uow_factory, work, locks=[Lock.account(account_id)], reconcile=reconcile)
        self._close_viewers(account_id)
        self._purge_profiles(account_id)

    # ---------- A04 ----------
    @domain("identity", "record_logout")
    def record_logout(self, account_id: int, request_id: str) -> None:
        """Best effort: revoke account viewers and record logout even if one dependency fails."""
        self._close_viewers(account_id)

        def work(uow: UnitOfWork) -> None:
            writer = OperationWriter(uow.operations)
            req = writer.request(account_id, "A04", {"request_id": request_id})
            writer.response(req, {"http_status": 200, "result": {"logout": "response_issued"}})

        try:
            run_transaction(self._s.uow_factory, work)
        except Exception as exc:
            logger.warning("logout record not stored: %s", type(exc).__name__)

    def _purge_profiles(self, account_id: int) -> None:
        """S03 purge is asynchronous to the committed obligation; first attempt right away, sweep retries."""
        from app.services.profile_purge import purge_obsolete_profiles

        purge_obsolete_profiles(self._s, account_id)

    def _close_viewers(self, account_id: int) -> None:
        self._s.live_work.cancel_interactions(account_id)
        viewer = self._s.external_viewer
        if viewer is not None:
            try:
                viewer.revoke(account_id)
            except Exception:
                notify(self._s, IncidentClass.VIEWER_RELEASE_UNKNOWN)

    # ---------- helpers ----------
    @staticmethod
    def _active(uow: UnitOfWork, account_id: int) -> AccountRow:
        account = uow.accounts.get(account_id)
        if account is None:
            raise AuthRequired()
        if account.retired_at is not None:
            raise AccountRetired()
        return account
