"""Service-level failures independent of HTTP. app.api.errors maps them to the contract envelope."""


class ServiceError(Exception):
    pass


class ServiceUnavailable(ServiceError):
    """Nothing was stored (proven) because a dependency failed. 503 UNAVAILABLE; the user may retry."""


class MutationUnknown(ServiceError):
    """A mutation may or may not have been stored. 503 MUTATION_UNKNOWN; reread before any further change."""


class AuthRequired(ServiceError):
    """No valid own session. 401 AUTH_REQUIRED."""


class AccountRetired(ServiceError):
    """Session subject is a retired account. 403 ACCOUNT_RETIRED."""


class CsrfInvalid(ServiceError):
    """CSRF double-submit or trusted Origin check failed. 403 CSRF_INVALID."""


class NotFound(ServiceError):
    """Owned active target absent (foreign and missing are indistinguishable). 404 NOT_FOUND."""


class Conflict(ServiceError):
    """Business conflict with current state. 409 CONFLICT."""

    def __init__(self, message: str):
        super().__init__(message)
        self.message = message


class Unprocessable(ServiceError):
    """Well-formed request violating semantic constraints. 422 UNPROCESSABLE."""

    def __init__(self, message: str):
        super().__init__(message)
        self.message = message


class FileRejected(ServiceError):
    """FILE-01 upload/attachment rejection with its contract status and code (413/415/422/429)."""

    def __init__(self, status: int, code: str, message: str):
        super().__init__(code)
        self.status, self.code, self.message = status, code, message


class ServiceInternalError(ServiceError):
    """R03 logic produced data a storage rule rejected (a bug, not user input). 500 INTERNAL_ERROR."""
