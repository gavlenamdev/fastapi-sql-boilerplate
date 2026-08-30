"""Global error envelope tests."""


async def test_unknown_route_uses_envelope(client):
    response = await client.get("/does-not-exist")
    assert response.status_code == 404
    body = response.json()
    assert body["status"] is False
    assert body["message"]
    assert body["data"] == {}


async def test_invalid_bearer_token(client):
    response = await client.get(
        "/api/v1/users/me",
        headers={"Authorization": "Bearer not-a-token"},
    )
    assert response.status_code == 401
    assert response.json()["status"] is False
