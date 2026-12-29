"""R05 Google ID token verifier: signature, claims, key rotation and availability, with locally generated keys.

No network and no real Google token: a test RSA key plays Google's signing key. Skipped while the backend
environment lacks `cryptography` (PyJWT RS256 backend; dependency owned by R03).
"""

import time

import jwt
import pytest

pytest.importorskip("cryptography")
from cryptography.hazmat.primitives.asymmetric import rsa  # noqa: E402

from app.adapters.google import GoogleIdTokenVerifier  # noqa: E402
from app.ports.google_proof import GoogleProofVerifier, ProofStatus  # noqa: E402

CLIENT = "client-1.apps.googleusercontent.com"


def keypair():
    private = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    return private, private.public_key()


KEY_A, KEY_B = keypair(), keypair()


def jwk(public, kid):
    d = jwt.algorithms.RSAAlgorithm.to_jwk(public, as_dict=True)
    return {**d, "kid": kid, "alg": "RS256", "use": "sig"}


class Fetcher:
    def __init__(self, *keys, max_age=3600):
        self.keys, self.max_age, self.calls, self.fail = list(keys), max_age, 0, False

    def __call__(self):
        self.calls += 1
        if self.fail:
            raise OSError("network down")
        return {"keys": self.keys}, self.max_age


def token(private=KEY_A[0], kid="a", **overrides):
    now = int(time.time())
    claims = {
        "iss": "https://accounts.google.com",
        "aud": CLIENT,
        "sub": "1094567890",
        "iat": now,
        "exp": now + 600,
    }
    claims.update(overrides)
    claims = {k: v for k, v in claims.items() if v is not None}
    return jwt.encode(claims, private, algorithm="RS256", headers={"kid": kid})


@pytest.fixture
def fetcher():
    return Fetcher(jwk(KEY_A[1], "a"))


@pytest.fixture
def verifier(fetcher):
    return GoogleIdTokenVerifier((CLIENT,), fetcher)


def test_protocol(verifier):
    assert isinstance(verifier, GoogleProofVerifier)


def test_valid_token_returns_sub(verifier):
    r = verifier.verify(token(), CLIENT)
    assert r.status is ProofStatus.VALID and r.sub == "1094567890"


def test_both_google_issuer_forms_accepted(verifier):
    assert verifier.verify(token(iss="accounts.google.com"), CLIENT).status is ProofStatus.VALID


@pytest.mark.parametrize(
    "overrides",
    [
        {"aud": "someone-else"},
        {"iss": "https://evil.example"},
        {"exp": int(time.time()) - 120},
        {"sub": None},
        {"exp": None},
        {"sub": "has space"},
    ],
)
def test_claim_problems_are_invalid(verifier, overrides):
    assert verifier.verify(token(**overrides), CLIENT).status is ProofStatus.INVALID


def test_audience_must_be_configured_client(verifier):
    assert verifier.verify(token(aud="other"), "other").status is ProofStatus.INVALID


def test_wrong_signing_key_is_invalid(verifier):
    assert verifier.verify(token(private=KEY_B[0], kid="a"), CLIENT).status is ProofStatus.INVALID


def test_algorithm_confusion_rejected(verifier):
    now = int(time.time())
    hs = jwt.encode(
        {"iss": "accounts.google.com", "aud": CLIENT, "sub": "x", "iat": now, "exp": now + 60},
        "secret",
        algorithm="HS256",
        headers={"kid": "a"},
    )
    assert verifier.verify(hs, CLIENT).status is ProofStatus.INVALID
    assert verifier.verify("not-a-jwt", CLIENT).status is ProofStatus.INVALID


def test_nonce_checked_when_given(verifier):
    t = token(nonce="n-1")
    assert verifier.verify(t, CLIENT, nonce="n-1").status is ProofStatus.VALID
    assert verifier.verify(t, CLIENT, nonce="n-2").status is ProofStatus.INVALID
    assert verifier.verify(token(), CLIENT, nonce="n-1").status is ProofStatus.INVALID


def test_keys_cached_for_max_age(verifier, fetcher):
    for _ in range(3):
        verifier.verify(token(), CLIENT)
    assert fetcher.calls == 1


def test_key_rotation_refetches_once_for_unknown_kid(fetcher):
    clock = [1000.0]
    v = GoogleIdTokenVerifier((CLIENT,), fetcher, clock=lambda: clock[0], min_refetch_interval_s=60)
    assert v.verify(token(), CLIENT).status is ProofStatus.VALID
    fetcher.keys.append(jwk(KEY_B[1], "b"))  # Google publishes a new key
    clock[0] += 61
    assert v.verify(token(private=KEY_B[0], kid="b"), CLIENT).status is ProofStatus.VALID
    assert fetcher.calls == 2
    assert v.verify(token(private=KEY_B[0], kid="zzz"), CLIENT).status is ProofStatus.INVALID
    assert fetcher.calls == 2  # unknown kid refetch is rate-limited


def test_unavailable_only_without_usable_keys(fetcher):
    clock = [0.0]
    v = GoogleIdTokenVerifier((CLIENT,), fetcher, clock=lambda: clock[0])
    fetcher.fail = True
    assert v.verify(token(), CLIENT).status is ProofStatus.UNAVAILABLE  # no cache yet
    fetcher.fail = False
    assert v.verify(token(), CLIENT).status is ProofStatus.VALID
    fetcher.fail = True
    clock[0] += 10_000  # cache expired, refetch fails
    assert v.verify(token(), CLIENT).status is ProofStatus.VALID  # previous keys kept


def test_refuses_to_start_without_crypto(monkeypatch, fetcher):
    import app.adapters.google.proof as proof

    monkeypatch.setattr(proof, "has_crypto", False)
    with pytest.raises(RuntimeError):
        proof.GoogleIdTokenVerifier((CLIENT,), fetcher)
