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
