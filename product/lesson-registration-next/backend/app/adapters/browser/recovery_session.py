"""Private Worker-owned recovery sessions, pinned to one authorized work and browser thread.

Registration is code-only, after a trusted recovery admission. The API may send
only a typed tool request to a session which already exists; it cannot create one
by supplying selectors, page URLs, or a claimed model proof. Lost sessions hold.
"""

from copy import deepcopy
from dataclasses import asdict, dataclass, replace
from datetime import datetime
from threading import RLock, get_ident
import re

from app.ai.work_recovery import ToolBroker
from app.ports.external import AttemptEvidence, WriteCommand
from app.services.operations.retry import NoEffectProof, command_digest, valid_proof


@dataclass(frozen=True)
class RecoveryKey:
    account_id: int
    platform_id: int
    work_id: int
    claim_id: int
    invocation_id: str


@dataclass(frozen=True)
class _Session:
    key: RecoveryKey
    broker: ToolBroker
    context: object
    thread_id: int


@dataclass(frozen=True)
class StagedRecovery:
    command: WriteCommand
    proof: NoEffectProof
    context: object
    thread_id: int
    deadline: datetime
    # Trusted native adapter owns both scope construction and business readback.
    build_broker: object
    verify_attempt: object
    native_execute: object | None = None
    generic_recovery_digest: str | None = None


class RecoverySessions:
    def __init__(self, viewer, clock):
        self.viewer, self.clock = viewer, clock
        self._sessions: dict[RecoveryKey, _Session] = {}
        self._lock = RLock()
        self._staged: dict[tuple[int, int, int, int], StagedRecovery] = {}
        self._finishers: dict[RecoveryKey, tuple[WriteCommand, object]] = {}
        self._native: dict[RecoveryKey, object] = {}

    def stage_on_owner_thread(
        self,
        command: WriteCommand,
        attempt: AttemptEvidence,
        proof: NoEffectProof,
        page,
        deadline: datetime,
        build_broker,
        verify_attempt,
        native_execute=None,
        generic_recovery_digest=None,
    ) -> None:
        """First attempt may retain a scope-bound recovery opportunity, not a write grant."""
        if not valid_proof(command, attempt, proof) or self.clock() >= deadline:
            raise ValueError("independent no-effect proof required")
        if generic_recovery_digest is not None and (not isinstance(generic_recovery_digest, str) or not re.fullmatch(r'[a-f0-9]{64}', generic_recovery_digest) or native_execute is None):
            raise ValueError('invalid generic recovery digest')
        k = (
            command.account_id,
            command.target.platform_id,
            command.work_record_id,
            command.claim_record_id,
        )
        with self._lock:
            self._staged = {key: s for key, s in self._staged.items() if self.clock() < s.deadline}
            self._sessions = {
                key: s for key, s in self._sessions.items() if self.clock() < s.broker.deadline
            }
            self._finishers = {
                key: v for key, v in self._finishers.items() if key in self._sessions
            }
            self._native = {key: v for key, v in self._native.items() if key in self._sessions}
            if any(key[0] == command.account_id for key in self._staged) or any(
                key.account_id == command.account_id for key in self._sessions
            ):
                raise ValueError("existing recovery opportunity")
            self._staged[k] = StagedRecovery(
                deepcopy(command),
                proof,
                page.context,
                get_ident(),
                deadline,
                build_broker,
                verify_attempt,
                native_execute,
                generic_recovery_digest,
            )

    def proof(self, account_id, platform_id, work_id, first_claim_id):
        with self._lock:
            staged = self._staged.get((account_id, platform_id, work_id, first_claim_id))
        return (
            asdict(staged.proof) if staged is not None and self.clock() < staged.deadline else None
        )

    def promote(self, key: RecoveryKey, first_claim_id: int):
        """Only private API after its durable second TASK may promote this exact opportunity.

        No new values, selectors or target can be supplied by the request. The
        opportunity is consumed atomically before exposing the broker; lost
        promotion never opens a new one. Independent verification remains Worker-owned.
        """
        staged_key = (key.account_id, key.platform_id, key.work_id, first_claim_id)
        if key.claim_id <= first_claim_id:
            return None
        with self._lock:
            staged = self._staged.get(staged_key)
        if staged is None or self.clock() >= staged.deadline:
            return None

        def on_owner(page):
            with self._lock:
                if self._staged.get(staged_key) is not staged or self.clock() >= staged.deadline:
                    return None
                if get_ident() != staged.thread_id or page.context is not staged.context:
                    return None
            if command_digest(staged.command) != staged.proof.command_digest:
                return None
            second = replace(deepcopy(staged.command), claim_record_id=key.claim_id)
            try:
                broker = staged.build_broker(second, key.invocation_id, staged.deadline)
            except Exception:
                broker = None
            with self._lock:
                if self._staged.get(staged_key) is not staged:
                    return None
                self._staged.pop(staged_key)
                if not isinstance(broker, ToolBroker) or broker.deadline > staged.deadline:
                    return None
                self.register_on_owner_thread(key, broker, page)
                self._finishers[key] = (second, staged.verify_attempt)
                if staged.native_execute is not None:
                    self._native[key] = staged.native_execute
            scope = broker.scope
            result = {
                "pages": sorted(scope.pages),
                "observation_scopes": {p: sorted(v) for p, v in scope.observation_scopes.items()},
                "actions": scope.actions,
                "fields": {
                    f: {
                        "page_ref": v.page_ref,
                        "approved_value_refs": sorted(v.approved_value_refs),
                        "approved_option_refs": sorted(v.approved_option_refs),
                    }
                    for f, v in scope.fields.items()
                },
                "deadline": broker.deadline.isoformat(),
                "max_calls": broker.max_calls,
                "current_page_ref": broker.current_page,
            }
            if staged.native_execute is not None:
                result["native_continuation"] = True
                if staged.generic_recovery_digest is not None:
                    result["generic_recovery_digest"] = staged.generic_recovery_digest
            return result

        handled, result = self.viewer.run_authorized_write(
            key.account_id, key.platform_id, key.work_id, on_owner
        )
        return result if handled and isinstance(result, dict) else None

    def finish(self, key: RecoveryKey):
        with self._lock:
            session = self._sessions.get(key)
            finisher = self._finishers.get(key)
        if session is None or finisher is None or self.clock() >= session.broker.deadline:
            return None

        def on_owner(page):
            if get_ident() != session.thread_id or page.context is not session.context:
                return None
            with self._lock:
                if (
                    self._sessions.get(key) is not session
                    or self._finishers.get(key) is not finisher
                ):
                    return None
                # Consume the readback authority and invalidate all further tool calls.
                self._sessions.pop(key)
                self._finishers.pop(key)
                self._native.pop(key, None)
            command, verify = finisher
            result = verify(command, session.broker)
            return (
                result
                if isinstance(result, AttemptEvidence) and result.claim_record_id == key.claim_id
                else None
            )

        handled, result = self.viewer.run_authorized_write(
            key.account_id, key.platform_id, key.work_id, on_owner
        )
        return result if handled and isinstance(result, AttemptEvidence) else None

    def execute_native(self, key: RecoveryKey):
        """Consume a read-only candidate once, then run the trusted native full plan.

        No model-supplied selector, values or desired result crosses this boundary.
        The native adapter must independently verify the exact runtime binding.
        """
        with self._lock:
            session = self._sessions.get(key)
            finisher = self._finishers.get(key)
            native = self._native.get(key)
        if session is None or finisher is None or native is None:
            return None

        def on_owner(page):
            if get_ident() != session.thread_id or page.context is not session.context:
                return None
            with self._lock:
                if (
                    self._sessions.get(key) is not session
                    or self._native.get(key) is not native
                    or self.clock() >= session.broker.deadline
                    or not session.broker.is_active()
                    or session.broker.unknown
                    or session.broker.partial_effect
                    or session.broker.consumed
                ):
                    return None
                # Atomically disable the tool/readback routes before one native dispatch.
                self._sessions.pop(key)
                self._finishers.pop(key)
                self._native.pop(key)
            command, _ = finisher
            result = native(command, session.broker)
            return (
                result
                if isinstance(result, AttemptEvidence) and result.claim_record_id == key.claim_id
                else None
            )

        handled, result = self.viewer.run_authorized_write(
            key.account_id, key.platform_id, key.work_id, on_owner
        )
        return result if handled and isinstance(result, AttemptEvidence) else None

    def register_on_owner_thread(self, key: RecoveryKey, broker: ToolBroker, page) -> None:
        if (
            not broker.is_active()
            or self.clock() >= broker.deadline
            or broker.invocation_id != key.invocation_id
        ):
            raise ValueError("recovery admission inactive")
        with self._lock:
            self._sessions = {
                k: v for k, v in self._sessions.items() if self.clock() < v.broker.deadline
            }
            self._finishers = {k: v for k, v in self._finishers.items() if k in self._sessions}
            self._native = {k: v for k, v in self._native.items() if k in self._sessions}
            # At most one recovery invocation for a user's currently owned work.
            if any(existing.account_id == key.account_id for existing in self._sessions):
                raise ValueError("existing recovery session")
            session = _Session(key, broker, page.context, get_ident())
            original_active = broker.active

            def still_active():
                with self._lock:
                    return self._sessions.get(key) is session and original_active() is True

            broker.active = still_active
            self._sessions[key] = session

    def step(self, key: RecoveryKey, request: dict):
        with self._lock:
            session = self._sessions.get(key)
        if session is None:
            return None
        if self.clock() >= session.broker.deadline:
            with self._lock:
                if self._sessions.get(key) is session:
                    self._sessions.pop(key)
                    self._finishers.pop(key, None)
                    self._native.pop(key, None)
            return None

        def on_owner(page):
            with self._lock:
                if self._sessions.get(key) is not session:
                    return None
            if get_ident() != session.thread_id or page.context is not session.context:
                return None
            return session.broker.handle(request)

        handled, result = self.viewer.run_authorized_write(
            key.account_id, key.platform_id, key.work_id, on_owner
        )
        return result if handled and isinstance(result, dict) else None

    def close_work(self, work_id: int, account_id: int | None = None):
        with self._lock:
            for key in list(self._sessions):
                if key.work_id == work_id and (account_id is None or key.account_id == account_id):
                    self._sessions.pop(key)
                    self._finishers.pop(key, None)
                    self._native.pop(key, None)
            for key in list(self._staged):
                if key[2] == work_id and (account_id is None or key[0] == account_id):
                    self._staged.pop(key)

    def close_account(self, account_id: int):
        with self._lock:
            for key in list(self._sessions):
                if key.account_id == account_id:
                    self._sessions.pop(key)
                    self._finishers.pop(key, None)
                    self._native.pop(key, None)
            for key in list(self._staged):
                if key[0] == account_id:
                    self._staged.pop(key)
