"""Own service session (AUTH-DETAILED 공통): HS256 JWT, 24h fixed expiry, CSRF hash binding."""

from datetime import UTC, datetime, timedelta

import jwt
import pytest

from app.services.identity.session import SessionCodec, csrf_matches

SECRET = "s" * 32
T0 = datetime(2026, 12, 21, 9, 0, tzinfo=UTC)


def codec(secret=SECRET):
    return SessionCodec(secret=secret, issuer="chajayou", audience="chajayou-web")


def test_issue_and_verify_roundtrip():
    token, csrf = codec().issue(42, T0)
    claims = codec().verify(token, T0 + timedelta(hours=23))
    assert claims.account_id == 42
    assert csrf_matches(claims, csrf, csrf)


def test_expiry_is_exactly_24_hours_without_extension():
    token, _ = codec().issue(1, T0)
    payload = jwt.decode(
        token,
        SECRET,
        algorithms=["HS256"],
        audience="chajayou-web",
        options={"verify_iat": False, "verify_exp": False},
    )
    assert payload["exp"] - payload["iat"] == 86400
    assert codec().verify(token, T0 + timedelta(seconds=86399)) is not None
    assert codec().verify(token, T0 + timedelta(seconds=86400)) is None


def test_wrong_secret_issuer_or_audience_is_rejected():
    token, _ = codec().issue(1, T0)
    assert codec(secret="x" * 32).verify(token, T0) is None
    assert (
        SessionCodec(secret=SECRET, issuer="other", audience="chajayou-web").verify(token, T0)
        is None
    )
    assert (
        SessionCodec(secret=SECRET, issuer="chajayou", audience="other").verify(token, T0) is None
    )


def test_unsigned_or_other_algorithm_token_is_rejected():
    now = int(T0.timestamp())
    claims = {
        "sub": "1",
        "iss": "chajayou",
        "aud": "chajayou-web",
        "iat": now,
        "exp": now + 100,
        "csrf_hash": "a",
    }
    assert codec().verify(jwt.encode(claims, None, algorithm="none"), T0) is None
    assert codec().verify(jwt.encode(claims, SECRET * 2, algorithm="HS512"), T0) is None


@pytest.mark.parametrize("sub", ["abc", "0", "-1", "1.5", "9007199254740992"])
def test_non_account_subject_is_rejected(sub):
    now = int(T0.timestamp())
    claims = {
        "sub": sub,
        "iss": "chajayou",
        "aud": "chajayou-web",
        "iat": now,
        "exp": now + 100,
        "csrf_hash": "a",
    }
    assert codec().verify(jwt.encode(claims, SECRET, algorithm="HS256"), T0) is None


def test_missing_csrf_hash_is_rejected():
    now = int(T0.timestamp())
    claims = {"sub": "1", "iss": "chajayou", "aud": "chajayou-web", "iat": now, "exp": now + 100}
    assert codec().verify(jwt.encode(claims, SECRET, algorithm="HS256"), T0) is None


def test_garbage_token_is_rejected():
    assert codec().verify("not-a-jwt", T0) is None


def test_csrf_requires_cookie_header_equal_and_bound_to_session():
    token, csrf = codec().issue(1, T0)
    claims = codec().verify(token, T0)
    _, other = codec().issue(1, T0)
    assert not csrf_matches(claims, csrf, other)
    assert not csrf_matches(claims, other, other)  # equal pair but not bound to this session
    assert not csrf_matches(claims, None, csrf)
    assert not csrf_matches(claims, csrf, None)


def test_short_secret_is_refused():
    with pytest.raises(ValueError):
        codec(secret="short")


def test_each_issue_uses_a_fresh_csrf_token():
    assert codec().issue(1, T0)[1] != codec().issue(1, T0)[1]
