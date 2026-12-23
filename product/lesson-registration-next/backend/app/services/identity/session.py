"""Own stateless service session (AUTH-DETAILED 공통).

HS256 JWT: sub = account id string, iss/aud from settings, iat/exp NumericDate, exp = iat + 86400 (no extension),
csrf_hash = SHA-256 of a random CSRF token bound to the session. Time checks use the injected clock.
Tokens are never logged.
"""

import hashlib
import hmac
import re
import secrets
from dataclasses import dataclass
from datetime import datetime

import jwt

SESSION_TTL_SECONDS = 86400
_MAX_SAFE_INT = 9007199254740991
_SUB = re.compile(r"^[1-9][0-9]*$")
_REQUIRED = ["sub", "iss", "aud", "iat", "exp", "csrf_hash"]


@dataclass(frozen=True)
class SessionClaims:
    account_id: int
    csrf_hash: str
    issued_at: int
    expires_at: int


def _sha256(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


class SessionCodec:
    def __init__(self, secret: str, issuer: str, audience: str):
        if len(secret.encode("utf-8")) < 32:
            raise ValueError("session secret must be at least 32 bytes")
        self._secret = secret
        self._issuer = issuer
        self._audience = audience

    def issue(self, account_id: int, now: datetime) -> tuple[str, str]:
        csrf = secrets.token_urlsafe(32)
        iat = int(now.timestamp())
        payload = {
            "sub": str(account_id),
            "iss": self._issuer,
            "aud": self._audience,
            "iat": iat,
            "exp": iat + SESSION_TTL_SECONDS,
            "csrf_hash": _sha256(csrf),
        }
        return jwt.encode(payload, self._secret, algorithm="HS256"), csrf

    def verify(self, token: str, now: datetime) -> SessionClaims | None:
        try:
            payload = jwt.decode(
                token,
                self._secret,
                algorithms=["HS256"],
                audience=self._audience,
                issuer=self._issuer,
                options={
                    "require": _REQUIRED,
                    "verify_exp": False,
                    "verify_iat": False,
                    "verify_nbf": False,
                },
            )
        except jwt.PyJWTError:
            return None
        sub, iat, exp, csrf_hash = (
            payload["sub"],
            payload["iat"],
            payload["exp"],
            payload["csrf_hash"],
        )
        if not (isinstance(sub, str) and _SUB.match(sub) and int(sub) <= _MAX_SAFE_INT):
            return None
        if not (
            isinstance(iat, int) and isinstance(exp, int) and 0 < exp - iat <= SESSION_TTL_SECONDS
        ):
            return None
        if not (isinstance(csrf_hash, str) and csrf_hash):
            return None
        ts = now.timestamp()
        if not (iat <= ts + 60 and ts < exp):  # 60s tolerance for issuer clock skew only
            return None
        return SessionClaims(
            account_id=int(sub), csrf_hash=csrf_hash, issued_at=iat, expires_at=exp
        )


def csrf_matches(claims: SessionClaims, cookie: str | None, header: str | None) -> bool:
    if not (isinstance(cookie, str) and cookie and isinstance(header, str) and header):
        return False
    if not hmac.compare_digest(cookie.encode("utf-8"), header.encode("utf-8")):
        return False
    return hmac.compare_digest(_sha256(cookie), claims.csrf_hash)
