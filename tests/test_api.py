from fastapi.testclient import TestClient
from app.main import app
from app.services.token import make_token


client = TestClient(app)


def test_me_gives_patient_id():
    token = make_token(7)
    response = client.get("/me", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 200
    assert response.json() == {"patient_id": 7}


def test_me_refuses_bad_token():
    response = client.get("/me", headers={"Authorization": "Bearer junk"})
    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid or expired token"


def test_me_refuses_missing_token():
    response = client.get("/me")
    assert response.status_code == 401
    assert response.json()["detail"] == "No token"


def test_health_is_ok():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
