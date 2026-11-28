"""A software FIDO2 key for tests: P-256, user verification, a signature counter (spec 19 S2;
DEC-067 item 4). The end-to-end tests of the web use the virtual authenticator of the browser."""

from __future__ import annotations

import hashlib
import json
import os
import struct
from dataclasses import dataclass, field
from typing import Any

import cbor2
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import ec
from webauthn.helpers import bytes_to_base64url

RP_ID = "localhost"  # the relying party of local and ci (app.main)
ORIGIN = "http://localhost:3000"


def _private() -> ec.EllipticCurvePrivateKey:
    return ec.generate_private_key(ec.SECP256R1())


@dataclass
class SoftKey:
    raw_id: bytes = field(default_factory=lambda: os.urandom(16))
    private: ec.EllipticCurvePrivateKey = field(default_factory=_private)
    count: int = 0
    synced: bool = False  # a passkey kept in a cloud account: BE and BS set (refused by S2)

    @property
    def _backup(self) -> int:
        return 0x18 if self.synced else 0

    def cose(self) -> bytes:
        """The public key as COSE (EC2, ES256, P-256), as the server stores it."""
        point = self.private.public_key().public_numbers()
        x, y = point.x.to_bytes(32, "big"), point.y.to_bytes(32, "big")
        return cbor2.dumps({1: 2, 3: -7, -1: 1, -2: x, -3: y})

    def assertion(
        self, options: dict[str, Any], *, verified: bool = True, origin: str = ORIGIN
    ) -> dict[str, Any]:
        """What navigator.credentials.get returns for ``options`` (the server's public_key)."""
        self.count += 1
        flags = (0x05 if verified else 0x01) | self._backup  # UP | UV, or UP alone
        rp = hashlib.sha256(RP_ID.encode()).digest()
        authenticator = rp + bytes([flags]) + struct.pack(">I", self.count)
        client = json.dumps(
            {
                "type": "webauthn.get",
                "challenge": options["challenge"],
                "origin": origin,
                "crossOrigin": False,
            }
        ).encode()
        signed = authenticator + hashlib.sha256(client).digest()
        signature = self.private.sign(signed, ec.ECDSA(hashes.SHA256()))
        raw = bytes_to_base64url(self.raw_id)
        return {
            "id": raw,
            "rawId": raw,
            "type": "public-key",
            "clientExtensionResults": {},
            "response": {
                "authenticatorData": bytes_to_base64url(authenticator),
                "clientDataJSON": bytes_to_base64url(client),
                "signature": bytes_to_base64url(signature),
            },
        }

    def attestation(
        self, options: dict[str, Any], *, verified: bool = True, origin: str = ORIGIN
    ) -> dict[str, Any]:
        """What navigator.credentials.create returns for ``options``, attestation "none"."""
        flags = (0x45 if verified else 0x41) | self._backup  # UP | UV | AT, or without UV
        rp = hashlib.sha256(RP_ID.encode()).digest()
        attested = bytes(16) + struct.pack(">H", len(self.raw_id)) + self.raw_id + self.cose()
        authenticator = rp + bytes([flags]) + struct.pack(">I", 0) + attested
        statement = cbor2.dumps({"fmt": "none", "attStmt": {}, "authData": authenticator})
        client = json.dumps(
            {
                "type": "webauthn.create",
                "challenge": options["challenge"],
                "origin": origin,
                "crossOrigin": False,
            }
        ).encode()
        raw = bytes_to_base64url(self.raw_id)
        return {
            "id": raw,
            "rawId": raw,
            "type": "public-key",
            "authenticatorAttachment": "cross-platform",
            "clientExtensionResults": {},
            "response": {
                "clientDataJSON": bytes_to_base64url(client),
                "attestationObject": bytes_to_base64url(statement),
                "transports": ["usb"],
            },
        }
