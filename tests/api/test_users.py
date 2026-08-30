"""User CRUD endpoint tests."""

from tests.conftest import auth_header, login_user, register_user


async def test_list_and_get_users(client):
    await register_user(client, email="admin@example.com")
    await register_user(client, email="member@example.com", full_name="Member")
    tokens = await login_user(client, email="admin@example.com")

    listed = await client.get(
        "/api/v1/users?page=1&page_size=10",
        headers=auth_header(tokens["access_token"]),
    )
    assert listed.status_code == 200
    data = listed.json()["data"]
    assert data["total"] == 2
    assert data["page"] == 1
    assert len(data["items"]) == 2

    user_id = data["items"][0]["id"]
    fetched = await client.get(
        f"/api/v1/users/{user_id}",
        headers=auth_header(tokens["access_token"]),
    )
    assert fetched.status_code == 200
    assert fetched.json()["data"]["id"] == user_id


async def test_update_password_and_email(client):
    user = await register_user(client, email="owner@example.com")
    tokens = await login_user(client, email="owner@example.com")
    response = await client.patch(
        f"/api/v1/users/{user['id']}",
        headers=auth_header(tokens["access_token"]),
        json={"email": "renamed@example.com", "password": "newpassword1"},
    )
    assert response.status_code == 200
    assert response.json()["data"]["email"] == "renamed@example.com"

    relogin = await login_user(client, email="renamed@example.com", password="newpassword1")
    assert relogin["access_token"]


async def test_update_self(client):
    user = await register_user(client)
    tokens = await login_user(client)
    response = await client.patch(
        f"/api/v1/users/{user['id']}",
        headers=auth_header(tokens["access_token"]),
        json={"full_name": "Updated Name"},
    )
    assert response.status_code == 200
    assert response.json()["data"]["full_name"] == "Updated Name"


async def test_member_cannot_update_other_user(client):
    admin = await register_user(client, email="admin@example.com")
    await register_user(client, email="member@example.com")
    member_tokens = await login_user(client, email="member@example.com")

    response = await client.patch(
        f"/api/v1/users/{admin['id']}",
        headers=auth_header(member_tokens["access_token"]),
        json={"full_name": "Nope"},
    )
    assert response.status_code == 403
    assert response.json()["status"] is False


async def test_superuser_can_update_and_deactivate(client):
    await register_user(client, email="admin@example.com")
    member = await register_user(client, email="member@example.com")
    admin_tokens = await login_user(client, email="admin@example.com")

    response = await client.patch(
        f"/api/v1/users/{member['id']}",
        headers=auth_header(admin_tokens["access_token"]),
        json={"full_name": "By Admin", "is_active": False},
    )
    assert response.status_code == 200
    assert response.json()["data"]["is_active"] is False

    login = await client.post(
        "/api/v1/auth/login",
        json={"email": "member@example.com", "password": "password123"},
    )
    assert login.status_code == 401


async def test_member_cannot_change_active_flag(client):
    await register_user(client, email="admin@example.com")
    member = await register_user(client, email="solo@example.com")
    tokens = await login_user(client, email="solo@example.com")
    response = await client.patch(
        f"/api/v1/users/{member['id']}",
        headers=auth_header(tokens["access_token"]),
        json={"is_active": False},
    )
    assert response.status_code == 403


async def test_update_email_conflict(client):
    await register_user(client, email="one@example.com")
    two = await register_user(client, email="two@example.com")
    tokens = await login_user(client, email="two@example.com")
    response = await client.patch(
        f"/api/v1/users/{two['id']}",
        headers=auth_header(tokens["access_token"]),
        json={"email": "one@example.com"},
    )
    assert response.status_code == 409


async def test_delete_user(client):
    user = await register_user(client)
    tokens = await login_user(client)
    response = await client.delete(
        f"/api/v1/users/{user['id']}",
        headers=auth_header(tokens["access_token"]),
    )
    assert response.status_code == 200
    assert response.json()["message"] == "User deleted"

    missing = await client.get(
        f"/api/v1/users/{user['id']}",
        headers=auth_header(tokens["access_token"]),
    )
    assert missing.status_code in {401, 404}


async def test_get_missing_user(client):
    await register_user(client)
    tokens = await login_user(client)
    response = await client.get("/api/v1/users/9999", headers=auth_header(tokens["access_token"]))
    assert response.status_code == 404
    assert response.json()["status"] is False
