import pytest

from app.core.config import CAPACITOR_ORIGINS, Settings


def test_settings_cors_origins_always_include_capacitor():
    settings = Settings(CORS_ORIGINS=["https://web.example"])

    assert settings.cors_origins == ["https://web.example", *CAPACITOR_ORIGINS]


@pytest.mark.parametrize("origin", CAPACITOR_ORIGINS)
def test_cors_preflight_allows_capacitor_origin(client, origin):
    response = client.options(
        "/api/auth/login",
        headers={
            "Origin": origin,
            "Access-Control-Request-Method": "POST",
            "Access-Control-Request-Headers": "content-type, authorization",
        },
    )

    assert response.status_code == 200
    assert response.headers["access-control-allow-origin"] == origin
    assert response.headers["access-control-allow-credentials"] == "true"


def test_cors_simple_request_allows_capacitor_origin(client):
    response = client.get("/api/health", headers={"Origin": "https://localhost"})

    assert response.status_code == 200
    assert response.headers["access-control-allow-origin"] == "https://localhost"
    assert response.headers["access-control-allow-credentials"] == "true"


def test_cors_rejects_unknown_origin(client):
    response = client.options(
        "/api/auth/login",
        headers={
            "Origin": "https://evil.example",
            "Access-Control-Request-Method": "POST",
        },
    )

    assert response.status_code == 400
    assert "access-control-allow-origin" not in response.headers
