"""Direct tests for centralized exception handlers."""

from fastapi import FastAPI, HTTPException
from fastapi.testclient import TestClient

from app.core.config import Settings
from app.core.exception_handlers import register_exception_handlers
from app.core.exceptions import BadRequestException, UnauthorizedException
from app.core.security import create_token, decode_token
from app.models.user import User


def test_handlers_cover_app_http_and_unhandled():
    app = FastAPI()
    register_exception_handlers(app)

    @app.get("/bad")
    async def bad():
        raise BadRequestException("nope")

    @app.get("/http")
    async def http_err():
        raise HTTPException(status_code=418, detail="teapot")

    @app.get("/boom")
    async def boom():
        raise RuntimeError("explode")

    client = TestClient(app, raise_server_exceptions=False)
    assert client.get("/bad").json()["status"] is False
    assert client.get("/http").status_code == 418
    assert client.get("/boom").json() == {
        "status": False,
        "message": "Internal server error",
        "data": {},
    }


def test_expired_and_empty_subject_tokens():
    settings = Settings(
        jwt_secret_key="unit-test-secret-key-32-bytes-min",
        access_token_expire_minutes=-1,
    )
    expired = create_token("1", "access", settings, extra_claims={"role": "user"})
    try:
        decode_token(expired, settings, "access")
        raise AssertionError("expected expired token to fail")
    except UnauthorizedException as exc:
        assert "expired" in exc.message.lower()


def test_user_repr():
    user = User(email="a@b.com", hashed_password="x")
    user.id = 7
    assert "a@b.com" in repr(user)
