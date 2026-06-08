import pytest

from app.core.security import (
    create_access_token,
    decode_access_token,
    hash_password,
    verify_password,
)


def test_hash_and_verify_password():
    plain = "my-secure-password"
    hashed = hash_password(plain)
    assert hashed != plain
    assert verify_password(plain, hashed)
    assert not verify_password("wrong-password", hashed)


def test_create_and_decode_token():
    token = create_access_token(subject=42)
    result = decode_access_token(token)
    assert result == "42"


def test_decode_invalid_token():
    result = decode_access_token("not.a.real.token")
    assert result is None


def test_decode_tampered_token():
    token = create_access_token(subject=1)
    tampered = token[:-5] + "XXXXX"
    result = decode_access_token(tampered)
    assert result is None
