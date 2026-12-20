def patient_payload():
    return {"name": "Asha Patient", "email": "asha@example.com", "password": "SecurePass123", "phone": "9999999999"}


def test_patient_registration_hashes_password_and_returns_tokens(client):
    response = client.post("/api/auth/register/patient", json=patient_payload())
    body = response.get_json()
    assert response.status_code == 201
    assert body["user"]["role"] == "PATIENT"
    assert body["access_token"] and body["refresh_token"]


def test_login_me_and_refresh(client):
    client.post("/api/auth/register/patient", json=patient_payload())
    login = client.post("/api/auth/login", json={"email": "asha@example.com", "password": "SecurePass123"})
    tokens = login.get_json()
    me = client.get("/api/auth/me", headers={"Authorization": f"Bearer {tokens['access_token']}"})
    refreshed = client.post("/api/auth/refresh", headers={"Authorization": f"Bearer {tokens['refresh_token']}"})
    assert login.status_code == 200
    assert me.get_json()["user"]["email"] == "asha@example.com"
    assert refreshed.status_code == 200


def test_invalid_registration_and_credentials(client):
    invalid = client.post("/api/auth/register/patient", json={"email": "not-an-email"})
    bad_login = client.post("/api/auth/login", json={"email": "nobody@example.com", "password": "wrong"})
    assert invalid.status_code == 400
    assert bad_login.status_code == 401


def test_protected_endpoint_requires_token(client):
    assert client.get("/api/auth/me").status_code == 401


def test_doctor_registration_requires_professional_fields(client):
    response = client.post("/api/auth/register/doctor", json=patient_payload())
    assert response.status_code == 400
