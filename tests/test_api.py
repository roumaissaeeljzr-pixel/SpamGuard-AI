from fastapi.testclient import TestClient
from app.main import app


def test_health():
    with TestClient(app) as client:
        response = client.get("/health")
        assert response.status_code == 200
        assert response.json()["status"] == "ok"


def test_prediction_and_model_card():
    with TestClient(app) as client:
        result = client.post("/predict", json={"text": "Congratulations! You won a free prize!"})
        assert result.status_code == 200
        prediction = result.json()
        assert prediction["prediction"] == "spam"
        assert client.post("/predict", json={"text": "Hey, are we still meeting for lunch tomorrow?"}).json()["prediction"] == "ham"
        assert 0 <= prediction["confidence"] <= 1
        assert client.get("/model-card").json()["model_version"] == prediction["model_version"]


def test_invalid_and_recovery():
    with TestClient(app) as client:
        for invalid in [{"text": ""}, {"text": "   "}, {"text": 44}, {}, {"text": "x" * 2001}]:
            response = client.post("/predict", json=invalid)
            assert response.status_code == 422
            assert response.json()["detail"]
        assert client.post("/predict", json={"text": "See you tomorrow!"}).status_code == 200


def test_page():
    with TestClient(app) as client:
        response = client.get("/")
        assert response.status_code == 200
        assert "SpamGuard AI" in response.text
