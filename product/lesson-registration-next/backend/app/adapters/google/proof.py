"""Google ID token verifier (A01, ports v0.2: GoogleProofVerifier).

Rules (Google Identity "Verify the Google ID token on your server side"):
- RS256 signature with Google's JWKS (https://www.googleapis.com/oauth2/v3/certs), refetched per Cache-Control max-age
- aud equals our client ID; iss is accounts.google.com or https://accounts.google.com; exp not passed
- sub is the stable account identifier (email is not used)
- nonce, when the caller supplies one, must match the token's nonce claim
Results: VALID(sub) | INVALID (any token problem) | UNAVAILABLE (keys could not be obtained and no usable cache).
Tokens, claims and keys are never logged or put in messages.

Requires PyJWT with the `cryptography` backend (RS256). Without it the verifier refuses to start rather than
silently accepting or rejecting every token.
"""

import json
import re
import threading
import time
import urllib.request
from collections.abc import Callable

import jwt
from jwt.algorithms import has_crypto

from app.ports.google_proof import GoogleProofResult, ProofStatus

GOOGLE_JWKS_URL = "https://www.googleapis.com/oauth2/v3/certs"
GOOGLE_ISSUERS = ("accounts.google.com", "https://accounts.google.com")
_MAX_AGE = re.compile(r"max-age=(\d+)")

KeyFetcher = Callable[[], tuple[dict, int]]  # -> (JWKS document, cache seconds)


def http_jwks_fetcher(url: str = GOOGLE_JWKS_URL, timeout_s: float = 3.0) -> KeyFetcher:
    """Fetch Google's JWKS over HTTPS. Network happens only when keys are needed (never at import)."""

    def fetch() -> tuple[dict, int]:
        with urllib.request.urlopen(url, timeout=timeout_s) as resp:  # noqa: S310 - fixed https URL
            match = _MAX_AGE.search(resp.headers.get("Cache-Control", ""))
            return json.loads(resp.read()), int(match.group(1)) if match else 300

    return fetch


class GoogleIdTokenVerifier:
    def __init__(
        self,
        client_ids: tuple[str, ...],
        fetch_keys: KeyFetcher | None = None,
        *,
        leeway_s: int = 30,
        min_refetch_interval_s: int = 60,
        clock: Callable[[], float] = time.time,
    ) -> None:
        if not has_crypto:
            raise RuntimeError(
                "RS256 verification needs PyJWT[crypto] (cryptography); refusing to start"
            )
        if not client_ids:
            raise ValueError("at least one Google client ID is required")
        self._client_ids = tuple(client_ids)
        self._fetch = fetch_keys or http_jwks_fetcher()
        self._leeway = leeway_s
        self._min_refetch = min_refetch_interval_s
        self._clock = clock
        self._lock = threading.Lock()
        self._keys: dict[str, object] = {}
        self._expires_at = 0.0
        self._last_fetch = float("-inf")

    # ------------------------------------------------------------ key cache
    def _refresh(self, force: bool) -> bool:
        """Refresh keys when expired (or forced by an unknown kid, rate-limited). True if usable keys exist."""
        now = self._clock()
        with self._lock:
            due = now >= self._expires_at or (force and now - self._last_fetch >= self._min_refetch)
            if due:
                self._last_fetch = now
                try:
                    doc, max_age = self._fetch()
                    keys = {
                        k["kid"]: jwt.PyJWK(k, algorithm="RS256").key
                        for k in doc.get("keys", [])
                        if k.get("kty") == "RSA" and k.get("kid")
                    }
                    if keys:
                        self._keys, self._expires_at = keys, now + max(0, int(max_age))
                except Exception:  # network, JSON or key-format failure: keep any previous keys
                    pass
            return bool(self._keys)

    def _key_for(self, kid: str) -> tuple[object | None, bool]:
        """(key, keys_available)."""
        if not self._refresh(force=False):
            return None, False
        key = self._keys.get(kid)
        if key is None:
            self._refresh(force=True)  # rotation: a new kid may have appeared
            key = self._keys.get(kid)
        return key, True

    # ------------------------------------------------------------ port
    def verify(self, credential: str, audience: str, nonce: str | None = None) -> GoogleProofResult:
        if audience not in self._client_ids:
            return GoogleProofResult(ProofStatus.INVALID)
        try:
            header = jwt.get_unverified_header(credential)
        except jwt.PyJWTError:
            return GoogleProofResult(ProofStatus.INVALID)
        if header.get("alg") != "RS256" or not header.get("kid"):
            return GoogleProofResult(ProofStatus.INVALID)
        key, available = self._key_for(header["kid"])
        if not available:
            return GoogleProofResult(ProofStatus.UNAVAILABLE)
        if key is None:
            return GoogleProofResult(ProofStatus.INVALID)
        try:
            claims = jwt.decode(
                credential,
                key=key,
                algorithms=["RS256"],
                audience=audience,
                issuer=GOOGLE_ISSUERS,
                leeway=self._leeway,
                options={"require": ["exp", "iat", "iss", "aud", "sub"]},
            )
        except jwt.PyJWTError:
            return GoogleProofResult(ProofStatus.INVALID)
        if nonce is not None and claims.get("nonce") != nonce:
            return GoogleProofResult(ProofStatus.INVALID)
        sub = claims.get("sub")
        if not isinstance(sub, str) or not re.fullmatch(
            r"[!-~]{1,255}", sub
        ):  # same shape as accounts.google_sub
            return GoogleProofResult(ProofStatus.INVALID)
        return GoogleProofResult(ProofStatus.VALID, sub=sub)
