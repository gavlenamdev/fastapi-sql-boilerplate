"""Unit tests for JWT and password helpers."""

from datetime import UTC, datetime, timedelta

import jwt
import pytest

from app.core.config import Settings
from app.core.exceptions import UnauthorizedException
from app.core.security import create_token, decode_token, hash_password, verify_password


def test_password_hash_roundtrip():
    hashed = hash_password("s3cret-pass")
    assert hashed != "s3cret-pass"
    assert verify_password("s3cret-pass", hashed) is True
    assert verify_password("wrong", hashed) is False


def test_create_and_decode_tokens():
    settings = Settings(jwt_secret_key="unit-test-secret-key-32-bytes-min")
    access = create_token("1", "access", settings)
    refresh = create_token("1", "refresh", settings)

    access_payload = decode_token(access, settings, "access")
    refresh_payload = decode_token(refresh, settings, "refresh")
    assert access_payload["sub"] == "1"
    assert refresh_payload["type"] == "refresh"

    with pytest.raises(UnauthorizedException):
        decode_token(access, settings, "refresh")

    with pytest.raises(UnauthorizedException):
        decode_token("not-a-jwt", settings, "access")

    empty_sub = jwt.encode(
        {
            "sub": "",
            "type": "access",
            "exp": datetime.now(UTC) + timedelta(minutes=5),
        },
        settings.jwt_secret_key,
        algorithm=settings.jwt_algorithm,
    )
    with pytest.raises(UnauthorizedException, match="subject"):
        decode_token(empty_sub, settings, "access")
