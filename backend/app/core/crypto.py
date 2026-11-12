"""Field encryption and keyed hashes (spec 10 §10.7, §10.10; 22.13; P-J HM-SEC-514; DEC-060).

``FieldCipher`` encrypts personal fields (legal name, birth date) with AES-256-GCM. The associated
data names the column and the row (``users.full_name:<id>``), so a ciphertext copied to another row
or column does not decrypt. Values read ``v1.<kid>.<base64url(nonce + ciphertext)>``: the first key
of the ring encrypts, every key decrypts, so keys rotate without rewriting every row at once.

``KeyedHash`` gives HMAC-SHA256 digests for lookups that must not reveal the value (``phone_hash``,
``ip_hash``) and for secrets kept at rest (OTP codes); every input carries a purpose label.

Keys come from the environment (``FIELD_ENCRYPTION_KEYS``, ``PHONE_HMAC_KEY``, ``OTP_HASH_PEPPER``),
filled from the cloud secrets manager outside local and CI. Local and CI get random keys when the
variable is missing: data encrypted with them does not survive a restart.
"""

from __future__ import annotations

import base64
import binascii
import hashlib
import hmac
import logging
import os
import re
from collections.abc import Mapping
from dataclasses import dataclass

from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from pydantic import SecretStr

from .settings import Settings

_log = logging.getLogger("hangmu.crypto")
_KID = re.compile(r"^[A-Za-z0-9_-]{1,32}$")
_NONCE_BYTES = 12
_MIN_HMAC_KEY_BYTES = 32


def _b64(raw: bytes) -> str:
    return base64.urlsafe_b64encode(raw).rstrip(b"=").decode()


def _unb64(text: str) -> bytes:
    """Strict base64 (url-safe or standard alphabet): a stray character is an error."""
    text = text.replace("+", "-").replace("/", "_").rstrip("=")
    return base64.b64decode(text + "=" * (-len(text) % 4), altchars=b"-_", validate=True)


def parse_key_ring(spec: str, what: str) -> dict[str, bytes]:
    """``"kid1:base64,kid0:base64"`` → keys in order; the first one is current."""
    keys: dict[str, bytes] = {}
    for part in filter(None, (p.strip() for p in spec.split(","))):
        kid, _, secret = part.partition(":")
        if not _KID.match(kid) or not secret:
            raise ValueError(f"{what} keys must read 'kid:base64secret' (kid: letters, digits, _-)")
        try:
            keys[kid] = _unb64(secret)
        except binascii.Error, ValueError:
            raise ValueError(f"{what} key {kid!r} is not base64") from None
    if not keys:
        raise ValueError(f"at least one {what} key is required")
    return keys


class FieldCipherError(Exception):
    """A field value could not be decrypted (wrong key, row, column or a damaged value)."""


class FieldCipher:
    def __init__(self, keys: Mapping[str, bytes]) -> None:
        if not keys:
            raise ValueError("at least one field encryption key is required")
        for kid, key in keys.items():
            if not _KID.match(kid) or len(key) != 32:
                raise ValueError(f"field key {kid!r} must be 32 bytes with a plain kid")
        self._aead = {kid: AESGCM(key) for kid, key in keys.items()}
        self._current = next(iter(keys))

    def encrypt(self, value: str, *, context: str) -> str:
        nonce = os.urandom(_NONCE_BYTES)
        sealed = self._aead[self._current].encrypt(nonce, value.encode(), context.encode())
        return f"v1.{self._current}.{_b64(nonce + sealed)}"

    def decrypt(self, token: str, *, context: str) -> str:
        try:
            version, kid, payload = token.split(".", 2)
            raw = _unb64(payload)
            if version != "v1" or len(raw) <= _NONCE_BYTES:
                raise ValueError(version)
            plain = self._aead[kid].decrypt(
                raw[:_NONCE_BYTES], raw[_NONCE_BYTES:], context.encode()
            )
        except ValueError, KeyError, InvalidTag, binascii.Error:
            raise FieldCipherError(
                f"cannot decrypt a value of {context.split(':', 1)[0]}"
            ) from None
        return plain.decode()

    def needs_rotation(self, token: str) -> bool:
        """True when the value was encrypted with an older key of the ring."""
        return token.split(".", 2)[1] != self._current


class KeyedHash:
    def __init__(self, key: bytes) -> None:
        if len(key) < _MIN_HMAC_KEY_BYTES:
            raise ValueError(f"HMAC keys need at least {_MIN_HMAC_KEY_BYTES} bytes")
        self._key = key

    def digest(self, purpose: str, value: str) -> str:
        return hmac.new(self._key, f"{purpose}\0{value}".encode(), hashlib.sha256).hexdigest()

    def matches(self, purpose: str, value: str, expected: str) -> bool:
        return hmac.compare_digest(self.digest(purpose, value), expected)


@dataclass(frozen=True, slots=True)
class KeyMaterial:
    fields: FieldCipher
    phone: KeyedHash  # long-lived: ban-evasion hashes are kept a year (18 HM-MODR-526)
    otp: KeyedHash


def key_material(settings: Settings) -> KeyMaterial:
    def secret(value: SecretStr | None, name: str) -> str | None:
        if value is not None:
            return value.get_secret_value()
        if settings.app_env in ("local", "ci"):
            _log.warning("%s is not set: using a random key until the process stops", name)
            return None
        raise RuntimeError(f"{name} is required outside local and ci")

    ring = secret(settings.field_encryption_keys, "FIELD_ENCRYPTION_KEYS")
    phone = secret(settings.phone_hmac_key, "PHONE_HMAC_KEY")
    pepper = secret(settings.otp_hash_pepper, "OTP_HASH_PEPPER")
    return KeyMaterial(
        fields=FieldCipher(
            parse_key_ring(ring, "field encryption") if ring else {"ephemeral": os.urandom(32)}
        ),
        phone=KeyedHash(phone.encode() if phone else os.urandom(32)),
        otp=KeyedHash(pepper.encode() if pepper else os.urandom(32)),
    )
