"""Access and refresh tokens (spec 10 §10.3 mục 2, 03 §3.3, HM-AUTH-011, AC-AUTH-04)."""

from datetime import UTC, datetime, timedelta
from pathlib import Path
from uuid import uuid7

import jwt
import pytest
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import ec

from app.core.clock import FrozenClock
from app.core.errors import AppError, CoreError
from app.core.settings import Settings
from app.modules.auth.tokens import (
    AUDIENCE,
    TokenSigner,
    new_refresh_token,
    refresh_token_hash,
    signing_keys,
)

T0 = datetime(2026, 11, 12, 11, 0, 0, tzinfo=UTC)
TTL = timedelta(minutes=15)
USER, SESSION = uuid7(), uuid7()


def signer(clock: FrozenClock | None = None) -> tuple[TokenSigner, FrozenClock]:
    clock = clock or FrozenClock(T0)
    return TokenSigner(signing_keys(Settings(app_env="ci")), clock, TTL), clock


def code_of(call: object) -> CoreError:
    with pytest.raises(AppError) as failed:
        call()  # type: ignore[operator]
    return failed.value.code


def test_tokens_carry_exactly_the_claims_of_03_3_3() -> None:
    tokens, _ = signer()
    token, expires_at = tokens.issue(USER, SESSION, "user", "18_plus")
    assert expires_at == T0 + TTL
    assert jwt.get_unverified_header(token)["alg"] == "ES256"
    claims = jwt.decode(token, options={"verify_signature": False})
    assert set(claims) == {"sub", "sid", "scope", "aud", "exp", "age_band"}
    assert claims["aud"] == AUDIENCE
    verified = tokens.verify(token)
    assert (verified.user_id, verified.session_id, verified.scope, verified.age_band) == (
        USER,
        SESSION,
        "user",
        "18_plus",
    )


def test_expiry_follows_the_clock() -> None:
    tokens, clock = signer()
    token, _ = tokens.issue(USER, SESSION, "pending", "unknown")
    clock.advance(TTL - timedelta(seconds=1))
    assert tokens.verify(token).scope == "pending"
    clock.advance(timedelta(seconds=1))
    assert code_of(lambda: tokens.verify(token)) == CoreError.AUTH_TOKEN_EXPIRED


def test_tokens_of_a_rotated_key_ask_for_a_refresh() -> None:
    old, clock = signer()
    token, _ = old.issue(USER, SESSION, "user", "16_17")
    new, _ = signer(clock)  # another random key, also named "ephemeral"
    assert code_of(lambda: new.verify(token)) == CoreError.AUTH_REQUIRED  # same kid, bad signature
    rotated = jwt.encode(
        jwt.decode(token, options={"verify_signature": False}),
        ec.generate_private_key(ec.SECP256R1()),
        algorithm="ES256",
        headers={"kid": "retired-2026-08"},
    )
    assert code_of(lambda: old.verify(rotated)) == CoreError.AUTH_TOKEN_EXPIRED


def test_forged_or_foreign_tokens_are_refused() -> None:
    tokens, _ = signer()
    token, _ = tokens.issue(USER, SESSION, "user", "18_plus")
    claims = jwt.decode(token, options={"verify_signature": False})
    header, payload, signature = token.split(".")
    flipped = signature[:-2] + ("A" if signature[-2] != "A" else "B") + signature[-1]
    forged = [
        f"{header}.{payload}.{flipped}",
        jwt.encode(claims, "x" * 32, algorithm="HS256", headers={"kid": "ephemeral"}),
        jwt.encode({**claims, "aud": "hangmu.admin"}, "x" * 32, algorithm="HS256"),
        "not-a-token",
    ]
    for candidate in forged:
        assert code_of(lambda c=candidate: tokens.verify(c)) == CoreError.AUTH_REQUIRED
    with pytest.raises(ValueError, match="unknown scope"):
        tokens.issue(USER, SESSION, "admin", "18_plus")
    with pytest.raises(ValueError, match="unknown scope or age band"):
        tokens.issue(USER, SESSION, "user", "adult")


def test_signing_keys_come_from_a_p256_pem_outside_local_and_ci(tmp_path: Path) -> None:
    with pytest.raises(RuntimeError, match="AUTH_SIGNING_KEY_FILE"):
        signing_keys(Settings(app_env="staging"))
    pem = tmp_path / "es256.pem"
    pem.write_bytes(
        ec.generate_private_key(ec.SECP256R1()).private_bytes(
            serialization.Encoding.PEM,
            serialization.PrivateFormat.PKCS8,
            serialization.NoEncryption(),
        )
    )
    keys = signing_keys(
        Settings(app_env="staging", auth_signing_key_file=pem, auth_signing_key_id="2026-11")
    )
    assert keys.kid == "2026-11" and list(keys.public_keys) == ["2026-11"]
    pem.write_bytes(
        ec.generate_private_key(ec.SECP384R1()).private_bytes(
            serialization.Encoding.PEM,
            serialization.PrivateFormat.PKCS8,
            serialization.NoEncryption(),
        )
    )
    with pytest.raises(RuntimeError, match="P-256"):
        signing_keys(
            Settings(app_env="staging", auth_signing_key_file=pem, auth_signing_key_id="2026-11")
        )


def test_refresh_tokens_are_random_and_kept_as_hashes() -> None:
    (first, first_hash), (second, _) = new_refresh_token(), new_refresh_token()
    assert first != second and len(first) >= 43  # 256 bits
    assert first_hash == refresh_token_hash(first) and len(first_hash) == 64
    assert first not in first_hash
