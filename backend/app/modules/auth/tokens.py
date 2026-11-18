"""Access and refresh tokens (spec 10 §10.3 mục 2, 03 §3.3, P-J HM-SEC-505, HM-SEC-510).

Access tokens are JWT signed with ES256 (P-256) and a ``kid`` header. Claims are exactly ``sub``,
``sid``, ``scope``, ``aud``, ``exp`` and ``age_band`` (03 §3.3: no role, no other personal data);
they live ``auth.access_token.ttl_minutes``. Expiry is checked against the injected Clock. A token
whose ``kid`` is no longer known (after a key rotation, ``sec.jwt.key_rotation_days``) answers
``AUTH_TOKEN_EXPIRED`` so the app refreshes instead of signing the user out.

Refresh tokens are 256-bit random strings; only their SHA-256 is stored (10 §10.3 mục 2).
"""

from __future__ import annotations

import hashlib
import logging
import secrets
from collections.abc import Mapping
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from typing import Any
from uuid import UUID

import jwt
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import ec

from app.core.clock import Clock
from app.core.errors import AppError, CoreError
from app.core.settings import Settings

_log = logging.getLogger("hangmu.auth.tokens")

AUDIENCE = "hangmu.app"  # staff tokens use the admin audience of 19_ADM
OWNER_CHECK = "pending.owner_check"  # AUTH-13 not answered yet: only GET /me, the answer, logout
SCOPES = frozenset(
    {"pending", "user", "limited.suspended", "limited.deletion", "guardian", OWNER_CHECK}
)
AGE_BANDS = frozenset({"unknown", "under_13", "13_15", "16_17", "18_plus"})  # 22.2, DEC-060
_CLAIMS = ["sub", "sid", "scope", "aud", "exp", "age_band"]


@dataclass(frozen=True, slots=True)
class AccessClaims:
    user_id: UUID
    session_id: UUID
    scope: str
    age_band: str
    expires_at: datetime


@dataclass(frozen=True, slots=True)
class SigningKeys:
    kid: str
    private_key: ec.EllipticCurvePrivateKey
    public_keys: Mapping[str, ec.EllipticCurvePublicKey]  # the current key and older ones


def signing_keys(settings: Settings) -> SigningKeys:
    """Key of ``AUTH_SIGNING_KEY_FILE`` (PEM, P-256) and ``AUTH_SIGNING_KEY_ID``.

    Local and ci fall back to a random key.
    """
    if settings.auth_signing_key_file is not None and settings.auth_signing_key_id:
        loaded = serialization.load_pem_private_key(
            settings.auth_signing_key_file.read_bytes(), password=None
        )
        if not isinstance(loaded, ec.EllipticCurvePrivateKey) or loaded.curve.name != "secp256r1":
            raise RuntimeError("AUTH_SIGNING_KEY_FILE must hold a P-256 (ES256) private key")
        kid, key = settings.auth_signing_key_id, loaded
    elif settings.app_env in ("local", "ci"):
        _log.warning("AUTH_SIGNING_KEY_FILE is not set: access tokens die with the process")
        kid, key = "ephemeral", ec.generate_private_key(ec.SECP256R1())
    else:
        raise RuntimeError("AUTH_SIGNING_KEY_FILE and AUTH_SIGNING_KEY_ID are required")
    return SigningKeys(kid, key, {kid: key.public_key()})


class TokenSigner:
    def __init__(self, keys: SigningKeys, clock: Clock, ttl: timedelta) -> None:
        self._keys = keys
        self._clock = clock
        self._ttl = ttl

    def issue(
        self, user_id: UUID, session_id: UUID, scope: str, age_band: str
    ) -> tuple[str, datetime]:
        """Sign an access token; returns it with its expiry (whole seconds)."""
        if scope not in SCOPES or age_band not in AGE_BANDS:
            raise ValueError(f"unknown scope or age band: {scope}, {age_band}")
        expires_at = (self._clock.now() + self._ttl).replace(microsecond=0)
        claims = {
            "sub": str(user_id),
            "sid": str(session_id),
            "scope": scope,
            "aud": AUDIENCE,
            "exp": int(expires_at.timestamp()),
            "age_band": age_band,
        }
        token = jwt.encode(
            claims, self._keys.private_key, algorithm="ES256", headers={"kid": self._keys.kid}
        )
        return token, expires_at

    def verify(self, token: str) -> AccessClaims:
        """Claims of a valid token; AUTH_TOKEN_EXPIRED or AUTH_REQUIRED otherwise."""
        try:
            header = jwt.get_unverified_header(token)
            kid = header.get("kid")
            if header.get("alg") != "ES256" or not isinstance(kid, str):
                raise ValueError("not one of our tokens")
            key = self._keys.public_keys.get(kid)
            if key is None:  # a well-formed token of a retired key
                raise _expired()
            claims: dict[str, Any] = jwt.decode(
                token,
                key,
                algorithms=["ES256"],
                audience=AUDIENCE,
                options={"verify_exp": False, "require": _CLAIMS},
            )
            parsed = AccessClaims(
                user_id=UUID(claims["sub"]),
                session_id=UUID(claims["sid"]),
                scope=str(claims["scope"]),
                age_band=str(claims["age_band"]),
                expires_at=datetime.fromtimestamp(int(claims["exp"]), UTC),
            )
        except jwt.PyJWTError, ValueError, TypeError:
            raise AppError(CoreError.AUTH_REQUIRED, "access token is not valid") from None
        if parsed.scope not in SCOPES or parsed.age_band not in AGE_BANDS:
            raise AppError(CoreError.AUTH_REQUIRED, "access token is not valid")
        if parsed.expires_at <= self._clock.now():
            raise _expired()
        return parsed


def _expired() -> AppError:
    return AppError(CoreError.AUTH_TOKEN_EXPIRED, "access token expired")


def new_refresh_token() -> tuple[str, str]:
    """A refresh token for the client and the hash the server keeps."""
    token = secrets.token_urlsafe(32)
    return token, refresh_token_hash(token)


def refresh_token_hash(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()
