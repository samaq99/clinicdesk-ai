import psycopg
import pytest
from conftest import TEST_DB_URL


@pytest.fixture
def patient(client):
    body = {"full_name": "Ali Khan", "phone": "03001234567", "password": "secret123"}
    patient_id = client.post("/register", json=body).json()["patient_id"]
    login = client.post("/login", json={"phone": body["phone"], "password": body["password"]})
    headers = {"Authorization": f"Bearer {login.json()['access_token']}"}
    return {"id": patient_id, "headers": headers}


def test_book_needs_token(client):
    response = client.post("/book", json={"slot_id": "mon-09"})

    assert response.status_code == 401


def test_book_takes_the_slot(client, patient):
    response = client.post("/book", json={"slot_id": "mon-09"}, headers=patient["headers"])

    assert response.status_code == 201
    assert "mon-09" not in client.get("/slots").json()["slots"]


def test_book_refuses_taken_slot(client, patient):
    client.post("/book", json={"slot_id": "mon-09"}, headers=patient["headers"])
    response = client.post("/book", json={"slot_id": "mon-09"}, headers=patient["headers"])

    assert response.status_code == 409
    assert "not free" in response.json()["detail"]


def test_book_uses_patient_from_token_not_from_body(client, patient):
    body = {"slot_id": "mon-09", "patient_id": 999999}
    response = client.post("/book", json=body, headers=patient["headers"])

    assert response.status_code == 201
    with psycopg.connect(TEST_DB_URL) as conn:
        row = conn.execute("select patient_id from bookings").fetchone()
    assert row[0] == patient["id"]
