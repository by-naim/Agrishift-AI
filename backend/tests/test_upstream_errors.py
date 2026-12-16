"""NASA POWER outages are reported as 502 Bad Gateway, not as our own 500."""
from unittest.mock import AsyncMock, patch

import httpx
from starlette.testclient import TestClient


def _down(*args, **kwargs):
    raise httpx.ConnectError("NASA POWER unreachable")


def test_risk_reports_upstream_failure_as_502(client: TestClient):
    with patch("app.services.climate_risk_service.fetch_nasa_power_data", new=AsyncMock(side_effect=_down)):
        r = client.get("/api/risk/climate?district=bogura")
    assert r.status_code == 502


def test_advisory_reports_upstream_failure_as_502(client: TestClient):
    with patch("app.services.advisory_service.fetch_nasa_power_data", new=AsyncMock(side_effect=_down)):
        r = client.get("/api/advisory?district=bogura")
    assert r.status_code == 502
