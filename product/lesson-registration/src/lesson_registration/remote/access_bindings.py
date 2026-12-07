"""Process-local binding of R03 access and attempt IDs to a scoped browser session."""

from dataclasses import dataclass, field
from threading import RLock


@dataclass
class _AccessBinding:
    registration_id: str
    owner_ref: str
    runtime_generation: int
    attempts: dict = field(default_factory=dict)


class RuntimeAccessBindings:
    def __init__(self, runtime, authorize):
        self._runtime = runtime
        self._authorize = authorize
        self._entries = {}
        self._lock = RLock()

    def bind(self, request, legacy):
        scope = request["scope"]
        registration_id, owner = legacy["registration_id"], legacy["owner_ref"]
        if registration_id != scope["goal_id"]:
            raise ValueError("runtime registration differs from the verified goal")
        binding = _AccessBinding(registration_id, owner, legacy["command"]["generation"])
        key = (request["access_id"], request["generation"])
        with self._lock:
            for old_key, old in list(self._entries.items()):
                if (old.owner_ref, old.registration_id) == (owner, registration_id):
                    del self._entries[old_key]
            self._entries[key] = binding

    def bind_attempt(self, access_id, generation, attempt_id, make_context):
        with self._lock:
            binding, session = self._resolve(access_id, generation, effect=True)
            if binding is None or attempt_id in binding.attempts:
                raise PermissionError("access or attempt cannot be bound")
            context = make_context(session.scoped_page)
            if context.page is not session.scoped_page:
                raise ValueError("context must use the authorized runtime page")
            binding.attempts[attempt_id] = context
            return context

    def bind_verified_attempt(self, access_id, generation, attempt_id, make_context):
        """Like bind_attempt, but also hands the session's verified target and connection.

        ``make_context(scoped_page, verified)`` receives only what the runtime verified at FINISH
        for this access: registration, owner, target identity (account, slot) and connection.
        """
        def with_facts(page):
            session = self._runtime.sessions.get(self._entries[(access_id, generation)].registration_id)
            if session.identity is None or session.connection_ref is None:
                raise PermissionError("session has no verified target")
            verified = {
                "registration_id": session.registration_id,
                "owner_ref": session.owner_ref,
                "target": dict(session.identity),
                "connection": {"connection_ref": session.connection_ref,
                               "verified_generation": session.generation,
                               "account_ref": session.identity["external_account_ref"]},
            }
            return make_context(page, verified)
        return self.bind_attempt(access_id, generation, attempt_id, with_facts)

    def observe_context(self, access_id, generation, attempt_id):
        with self._lock:
            binding, session = self._resolve(access_id, generation, effect=False)
            if binding is None:
                return None
            context = binding.attempts.get(attempt_id)
            return context if context is not None and context.page is session.scoped_page else None

    def _resolve(self, access_id, generation, *, effect):
        key = (access_id, generation)
        binding = self._entries.get(key)
        if binding is None:
            return None, None
        session = self._runtime.sessions.get(binding.registration_id)
        if (session is None or session.owner_ref != binding.owner_ref
                or session.generation != binding.runtime_generation or session.state != "verified"):
            del self._entries[key]
            return None, None
        self._authorize(binding.owner_ref, access_id, generation, effect=effect)
        return binding, session
