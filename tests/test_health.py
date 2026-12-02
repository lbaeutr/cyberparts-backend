from sqlalchemy.exc import OperationalError


def test_root_points_to_docs_and_health(client):
    response = client.get("/")

    assert response.status_code == 200
    assert response.json() == {
        "service": "CyberParts API",
        "docs": "/docs",
        "health": "/api/health",
    }


def test_health(client):
    response = client.get("/api/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok", "service": "CyberParts API"}


def test_health_live(client):
    response = client.get("/api/health/live")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_health_ready(client):
    response = client.get("/api/health/ready")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_health_ready_returns_503_when_database_fails(client, monkeypatch):
    class BrokenEngine:
        def connect(self):
            raise OperationalError("SELECT 1", {}, Exception("database down"))

    monkeypatch.setattr("app.main.engine", BrokenEngine())

    response = client.get("/api/health/ready")

    assert response.status_code == 503
    assert response.json() == {"detail": "Base de datos no disponible"}


def test_request_id_header_is_generated(client):
    response = client.get("/api/health/live")

    assert response.headers["X-Request-ID"]


def test_request_id_header_is_propagated(client):
    response = client.get("/api/health/live", headers={"X-Request-ID": "test-request-123"})

    assert response.headers["X-Request-ID"] == "test-request-123"
