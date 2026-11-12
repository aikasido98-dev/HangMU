"""Field encryption and keyed hashes (spec 10 §10.7, §10.10; P-J HM-SEC-514; DEC-060)."""

import os
from pathlib import Path

import pytest
from pydantic import SecretStr

from app.core.crypto import FieldCipher, FieldCipherError, KeyedHash, key_material, parse_key_ring
from app.core.settings import Settings

NAME = "Trần Thị Hư Cấu"  # fictional legal name
ROW = "users.full_name:0193a5f0-7c1e-7d2a-9b8f-2f6c1e9a4b10"
ROOT = Path(__file__).resolve().parents[3]


def cipher(*kids: str) -> tuple[FieldCipher, dict[str, bytes]]:
    keys = {kid: os.urandom(32) for kid in kids}
    return FieldCipher(keys), keys


def test_values_round_trip_and_never_repeat() -> None:
    fields, _ = cipher("k1")
    first, second = fields.encrypt(NAME, context=ROW), fields.encrypt(NAME, context=ROW)
    assert first != second and first.startswith("v1.k1.")
    assert NAME not in first
    assert fields.decrypt(first, context=ROW) == NAME


def test_a_value_moved_to_another_row_or_column_does_not_decrypt() -> None:
    fields, _ = cipher("k1")
    token = fields.encrypt(NAME, context=ROW)
    for context in (ROW.replace("4b10", "4b11"), ROW.replace("full_name", "birth_date")):
        with pytest.raises(FieldCipherError, match=r"users\.(full_name|birth_date)"):
            fields.decrypt(token, context=context)


def test_damaged_or_foreign_values_are_refused() -> None:
    fields, _ = cipher("k1")
    token = fields.encrypt(NAME, context=ROW)
    other, _ = cipher("k1")  # same kid, different key
    damaged = token[:-2] + ("A" if token[-2] != "A" else "B") + token[-1]
    for bad in (damaged, "v2" + token[2:], "v1.k9." + token[6:], "garbage", "v1.k1."):
        with pytest.raises(FieldCipherError):
            fields.decrypt(bad, context=ROW)
    with pytest.raises(FieldCipherError):
        other.decrypt(token, context=ROW)


def test_keys_rotate_without_rewriting_rows() -> None:
    old, keys = cipher("k1")
    token = old.encrypt(NAME, context=ROW)
    rotated = FieldCipher({"k2": os.urandom(32), **keys})
    assert rotated.decrypt(token, context=ROW) == NAME
    assert rotated.needs_rotation(token)
    assert not rotated.needs_rotation(rotated.encrypt(NAME, context=ROW))


def test_key_ring_rules() -> None:
    with pytest.raises(ValueError, match="32 bytes"):
        FieldCipher({"k1": os.urandom(31)})
    with pytest.raises(ValueError, match="kid"):
        parse_key_ring("a.b:QUJD", "field encryption")
    with pytest.raises(ValueError, match="not base64"):
        parse_key_ring("k1:***", "field encryption")
    with pytest.raises(ValueError, match="at least one"):
        parse_key_ring(" , ", "field encryption")
    standard, url_safe = "k1:+/+/+/+/", "k1:-_-_-_-_"  # both alphabets decode to the same key
    assert parse_key_ring(standard, "cursor") == parse_key_ring(url_safe, "cursor")


def test_keyed_hashes_separate_purposes_and_need_long_keys() -> None:
    hashes = KeyedHash(b"k" * 32)
    phone = "+84900000001"  # fictional
    assert hashes.digest("phone", phone) == hashes.digest("phone", phone)
    assert hashes.digest("phone", phone) != hashes.digest("ip", phone)
    assert phone not in hashes.digest("phone", phone)
    assert hashes.matches("phone", phone, hashes.digest("phone", phone))
    assert not KeyedHash(b"x" * 32).matches("phone", phone, hashes.digest("phone", phone))
    with pytest.raises(ValueError, match="32 bytes"):
        KeyedHash(b"short")


def test_local_and_ci_fall_back_to_random_keys_but_staging_needs_them() -> None:
    material = key_material(Settings(app_env="ci"))
    token = material.fields.encrypt(NAME, context=ROW)
    assert material.fields.decrypt(token, context=ROW) == NAME
    with pytest.raises(RuntimeError, match="FIELD_ENCRYPTION_KEYS"):
        key_material(Settings(app_env="staging"))


def test_env_example_keys_are_valid_and_stable() -> None:
    lines = (ROOT / ".env.example").read_text(encoding="utf-8").splitlines()
    env = dict(line.split("=", 1) for line in lines if "=" in line and not line.startswith("#"))
    settings = Settings(
        app_env="local",
        field_encryption_keys=SecretStr(env["FIELD_ENCRYPTION_KEYS"]),
        phone_hmac_key=SecretStr(env["PHONE_HMAC_KEY"]),
        otp_hash_pepper=SecretStr(env["OTP_HASH_PEPPER"]),
    )
    first, second = key_material(settings), key_material(settings)
    token = first.fields.encrypt(NAME, context=ROW)
    assert second.fields.decrypt(token, context=ROW) == NAME  # survives a restart
    assert first.phone.digest("phone", "+84900000001") == second.phone.digest(
        "phone", "+84900000001"
    )
