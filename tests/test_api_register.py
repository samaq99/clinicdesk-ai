import psycopg
import pytest
from fastapi.testclient import TestClient

from app.config import Settings
from app.dependencies import get_patients_repo
from app.main import app
from app.repositories.postgres_patients import PostgresPatientsRepository

TEST_DB_URL = Settings(postgres_db="clinicdesk_test").database_url


@pytest.fixture
def client():
    with psycopg.connect(TEST_DB_URL) as conn:
        conn.execute("truncate patients, bookings")
    app.dependency_overrides[get_patients_repo] = lambda: PostgresPatientsRepository(TEST_DB_URL)
    yield TestClient(app)
    app.dependency_overrides.clear()


def test_register_gives_201_and_id(client):
    body = {"full_name": "Ali Khan", "phone": "03001234567", "password": "secret123"}
    response = client.post("/register", json=body)
    assert response.status_code == 201
    assert "patient_id" in response.json()


def test_register_refuses_duplicate_phone(client):
    body = {"full_name": "Ali Khan", "phone": "03001234567", "password": "secret123"}
    client.post("/register", json=body)
    response = client.post("/register", json=body)
    assert response.status_code == 400
    assert "already registered" in response.json()["detail"]


def test_register_refuses_short_password(client):
    body = {"full_name": "Ali Khan", "phone": "03001234567", "password": "short"}
    response = client.post("/register", json=body)
    assert response.status_code == 400
    assert response.json()["detail"] == "Password must be at least 8 characters"
