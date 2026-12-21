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


class ServiceInternalError(ServiceError):
    """R03 logic produced data a storage rule rejected (a bug, not user input). 500 INTERNAL_ERROR."""
