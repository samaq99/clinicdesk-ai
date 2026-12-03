def test_login_gives_token_that_works(client):
    patient = {"full_name": "Ali Khan", "phone": "03001234567", "password": "secret123"}
    patient_id = client.post("/register", json=patient).json()["patient_id"]

    response = client.post("/login", json={"phone": "03001234567", "password": "secret123"})

    assert response.status_code == 200
    assert response.json()["token_type"] == "bearer"
    token = response.json()["access_token"]
    me = client.get("/me", headers={"Authorization": f"Bearer {token}"})
    assert me.json() == {"patient_id": patient_id}


def test_login_refuses_wrong_password(client):
    patient = {"full_name": "Ali Khan", "phone": "03001234567", "password": "secret123"}
    client.post("/register", json=patient)

    response = client.post("/login", json={"phone": "03001234567", "password": "wrongpass1"})

    assert response.status_code == 401
    assert response.json()["detail"] == "Wrong phone or password"


def test_login_refuses_unknown_phone(client):
    response = client.post("/login", json={"phone": "03009999999", "password": "secret123"})

    assert response.status_code == 401
    assert response.json()["detail"] == "Wrong phone or password"
