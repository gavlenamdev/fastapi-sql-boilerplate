"""Health and readiness endpoint tests."""

from unittest.mock import AsyncMock


async def test_health(client):
    response = await client.get("/health")
    assert response.status_code == 200
    body = response.json()
    assert body == {"status": True, "message": "OK", "data": {"status": "ok"}}
    assert "x-request-id" in response.headers


async def test_health_propagates_request_id(client):
    response = await client.get("/health", headers={"X-Request-ID": "req-123"})
    assert response.headers["x-request-id"] == "req-123"


async def test_ready(client):
    response = await client.get("/ready")
    assert response.status_code == 200
    body = response.json()
    assert body["status"] is True
    assert body["data"]["database"] == "ok"


async def test_ready_when_database_is_down(client, app):
    app.container.db().ping = AsyncMock(side_effect=RuntimeError("down"))
    response = await client.get("/ready")
    assert response.status_code == 503
    assert response.json()["status"] is False
