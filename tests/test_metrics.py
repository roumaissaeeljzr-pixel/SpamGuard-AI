from fastapi.testclient import TestClient
from app.main import create_app


def test_prometheus_metrics(monkeypatch):
    monkeypatch.setenv("PROMETHEUS_METRICS_PORT", "0")

    app = create_app()

    with TestClient(app) as client:
        assert client.get("/").status_code == 200
        assert client.get("/health").status_code == 200
        assert client.post("/predict", json={"text": ""}).status_code == 422

        response = client.post(
            "/predict",
            json={"text": "Congratulations! You won a free prize!"}
        )
        assert response.status_code == 200

        registry = app.state.metrics_registry

        assert registry.get_sample_value(
            "spamguard_http_requests_total",
            {"method": "POST", "route": "/predict", "status": "422"}
        ) == 1

        assert registry.get_sample_value(
            "spamguard_http_request_duration_seconds_count",
            {"method": "POST", "route": "/predict"}
        ) == 2
