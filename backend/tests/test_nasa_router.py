"""Validation in /api/nasa that happens before NASA POWER is called."""
from starlette.testclient import TestClient


def test_unknown_district_is_400(client: TestClient):
    for path in ("/api/nasa/climate", "/api/nasa/climate/summary"):
        assert client.get(f"{path}?district=atlantis").status_code == 400


def test_half_a_coordinate_pair_is_400(client: TestClient):
    for path in ("/api/nasa/climate", "/api/nasa/climate/summary"):
        assert client.get(f"{path}?latitude=24.8").status_code == 400
        assert client.get(f"{path}?latitude=95&longitude=89").status_code == 400


def test_date_range_limits(client: TestClient):
    from datetime import date, timedelta
    future = (date.today() + timedelta(days=5)).isoformat()
    assert client.get(f"/api/nasa/climate?district=bogura&end={future}").status_code == 400
    assert client.get("/api/nasa/climate?district=bogura&start=2020-01-01&end=2023-01-01").status_code == 400
