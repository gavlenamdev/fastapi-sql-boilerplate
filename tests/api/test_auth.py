"""Authentication endpoint tests."""

from tests.conftest import auth_header, login_user, register_user


async def test_register_and_login(client):
    user = await register_user(client)
    assert user["email"] == "owner@example.com"
    assert user["is_superuser"] is True
    assert "hashed_password" not in user

    tokens = await login_user(client)
    assert tokens["token_type"] == "bearer"
    assert tokens["access_token"]
    assert tokens["refresh_token"]

    me = await client.get("/api/v1/users/me", headers=auth_header(tokens["access_token"]))
    assert me.status_code == 200
    assert me.json()["data"]["email"] == "owner@example.com"


async def test_register_duplicate_email(client):
    await register_user(client)
    response = await client.post(
        "/api/v1/auth/register",
        json={"email": "owner@example.com", "password": "password123"},
    )
    assert response.status_code == 409
    body = response.json()
    assert body["status"] is False
    assert "already" in body["message"].lower()


async def test_login_invalid_password(client):
    await register_user(client)
    response = await client.post(
        "/api/v1/auth/login",
        json={"email": "owner@example.com", "password": "wrong-pass"},
    )
    assert response.status_code == 401
    assert response.json()["status"] is False


async def test_login_unknown_user(client):
    response = await client.post(
        "/api/v1/auth/login",
        json={"email": "missing@example.com", "password": "password123"},
    )
    assert response.status_code == 401


async def test_refresh_token(client):
    await register_user(client)
    tokens = await login_user(client)
    response = await client.post(
        "/api/v1/auth/refresh",
        json={"refresh_token": tokens["refresh_token"]},
    )
    assert response.status_code == 200
    body = response.json()
    assert body["status"] is True
    assert body["data"]["access_token"]


async def test_refresh_with_access_token_fails(client):
    await register_user(client)
    tokens = await login_user(client)
    response = await client.post(
        "/api/v1/auth/refresh",
        json={"refresh_token": tokens["access_token"]},
    )
    assert response.status_code == 401


async def test_me_requires_auth(client):
    response = await client.get("/api/v1/users/me")
    assert response.status_code == 401
    assert response.json() == {
        "status": False,
        "message": "Not authenticated",
        "data": {},
    }


async def test_inactive_user_rejected_on_me(client):
    await register_user(client, email="admin@example.com")
    member = await register_user(client, email="member@example.com")
    admin_tokens = await login_user(client, email="admin@example.com")
    member_tokens = await login_user(client, email="member@example.com")

    deactivate = await client.patch(
        f"/api/v1/users/{member['id']}",
        headers=auth_header(admin_tokens["access_token"]),
        json={"is_active": False},
    )
    assert deactivate.status_code == 200

    me = await client.get("/api/v1/users/me", headers=auth_header(member_tokens["access_token"]))
    assert me.status_code == 401

    refresh = await client.post(
        "/api/v1/auth/refresh",
        json={"refresh_token": member_tokens["refresh_token"]},
    )
    assert refresh.status_code == 401


async def test_register_validation_error(client):
    response = await client.post(
        "/api/v1/auth/register",
        json={"email": "not-an-email", "password": "short"},
    )
    assert response.status_code == 422
    body = response.json()
    assert body["status"] is False
    assert body["message"] == "Validation error"
    assert "errors" in body["data"]
