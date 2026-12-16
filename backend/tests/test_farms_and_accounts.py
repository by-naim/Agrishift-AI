"""Account rules and farm CRUD (create, list, read, update, delete, ownership)."""
from starlette.testclient import TestClient


def register(client, email="farmer@example.com", password="StrongPass123", name="Rahim Uddin"):
    return client.post("/api/auth/register", json={"name": name, "email": email, "password": password})


def token(client, email="farmer@example.com", password="StrongPass123"):
    r = client.post("/api/auth/login", json={"email": email, "password": password})
    assert r.status_code == 200, r.text
    return {"Authorization": f"Bearer {r.json()['access_token']}"}


def test_email_is_case_insensitive(client: TestClient):
    assert register(client, email="Rahim@Example.com").status_code == 201
    assert register(client, email="rahim@example.com").status_code == 400
    token(client, email="RAHIM@example.COM")


def test_registration_needs_a_name_and_a_real_password(client: TestClient):
    assert register(client, name="   ").status_code == 422
    assert register(client, password="1234567").status_code == 422
    assert register(client).status_code == 201


def test_password_longer_than_bcrypt_limit_is_rejected(client: TestClient):
    long_pw = "ক" * 30  # 90 bytes in UTF-8
    assert register(client, password=long_pw).status_code == 422


def test_inactive_user_cannot_log_in_or_use_a_token(client: TestClient, db_session):
    from app.models.user import User

    register(client)
    headers = token(client)
    user = db_session.query(User).filter(User.email == "farmer@example.com").one()
    user.is_active = False
    db_session.commit()
    assert client.get("/api/auth/me", headers=headers).status_code == 401
    r = client.post("/api/auth/login", json={"email": "farmer@example.com", "password": "StrongPass123"})
    assert r.status_code == 401


def test_token_expiry_is_in_the_future_in_utc():
    import time
    from jose import jwt
    from app.config import settings
    from app.services.auth_service import create_access_token

    claims = jwt.decode(create_access_token({"sub": "a@b.com"}), settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
    left = claims["exp"] - time.time()
    assert 0 < left <= settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60 + 5


def test_swagger_form_login(client: TestClient):
    register(client)
    r = client.post("/api/auth/token", data={"username": "farmer@example.com", "password": "StrongPass123"})
    assert r.status_code == 200 and r.json()["token_type"] == "bearer"


FARM = {"farm_name": "North Plot", "district": "Bogura", "latitude": 24.84651, "longitude": 89.37729, "area": 3, "soil_type": "Loam", "current_crop": "wheat"}


def test_farm_crud_round_trip(client: TestClient):
    register(client)
    h = token(client)
    created = client.post("/api/farms", json=FARM, headers=h)
    assert created.status_code == 201
    farm = created.json()
    assert (farm["latitude"], farm["longitude"]) == (24.8465, 89.3773)
    fid = farm["id"]
    assert [f["id"] for f in client.get("/api/farms", headers=h).json()] == [fid]
    assert client.get(f"/api/farms/{fid}", headers=h).json()["farm_name"] == "North Plot"
    updated = client.put(f"/api/farms/{fid}", json={"current_crop": " maize "}, headers=h).json()
    assert updated["current_crop"] == "maize" and updated["soil_type"] == "Loam"
    assert client.delete(f"/api/farms/{fid}", headers=h).status_code == 200
    assert client.get(f"/api/farms/{fid}", headers=h).status_code == 404


def test_farms_are_private_to_their_owner(client: TestClient):
    register(client, email="a@example.com")
    register(client, email="b@example.com")
    ha, hb = token(client, email="a@example.com"), token(client, email="b@example.com")
    fid = client.post("/api/farms", json=FARM, headers=ha).json()["id"]
    assert client.get(f"/api/farms/{fid}", headers=hb).status_code == 404
    assert client.put(f"/api/farms/{fid}", json={"farm_name": "Mine now"}, headers=hb).status_code == 404
    assert client.delete(f"/api/farms/{fid}", headers=hb).status_code == 404
    assert client.get("/api/farms", headers=hb).json() == []
    assert client.get("/api/farms").status_code == 401


def test_optional_farm_fields_can_be_cleared(client: TestClient):
    register(client)
    h = token(client)
    fid = client.post("/api/farms", json=FARM, headers=h).json()["id"]
    body = client.put(f"/api/farms/{fid}", json={"soil_type": None, "farm_name": None}, headers=h).json()
    assert body["soil_type"] is None
    assert body["farm_name"] == "North Plot"


def test_blank_farm_names_are_rejected(client: TestClient):
    register(client)
    h = token(client)
    assert client.post("/api/farms", json={**FARM, "farm_name": "   "}, headers=h).status_code == 422
    fid = client.post("/api/farms", json=FARM, headers=h).json()["id"]
    assert client.put(f"/api/farms/{fid}", json={"district": "  "}, headers=h).status_code == 422
