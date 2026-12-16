"""NASA POWER retry and caching, without network access."""
from unittest.mock import AsyncMock, MagicMock, patch

import httpx
import pytest

from app.services import nasa_service


def _client(responses):
    client = AsyncMock()
    client.get.side_effect = responses
    client.__aenter__.return_value = client
    client.__aexit__.return_value = None
    return client


def _ok(raw):
    r = MagicMock()
    r.json.return_value = raw
    r.raise_for_status = MagicMock()
    return r


async def test_one_timeout_is_retried(mock_nasa_raw_json, monkeypatch):
    monkeypatch.setattr(nasa_service.asyncio, "sleep", AsyncMock())
    client = _client([httpx.ReadTimeout("slow"), _ok(mock_nasa_raw_json)])
    with patch("httpx.AsyncClient", return_value=client):
        result = await nasa_service.fetch_nasa_power_data(district="rangpur")
    assert client.get.call_count == 2 and result["total_days"] == 3


async def test_client_errors_are_not_retried(monkeypatch):
    monkeypatch.setattr(nasa_service.asyncio, "sleep", AsyncMock())
    bad = MagicMock()
    bad.raise_for_status.side_effect = httpx.HTTPStatusError(
        "422", request=httpx.Request("GET", "https://x"), response=httpx.Response(422))
    client = _client([bad, bad])
    with patch("httpx.AsyncClient", return_value=client), pytest.raises(httpx.HTTPStatusError):
        await nasa_service.fetch_nasa_power_data(district="dinajpur")
    assert client.get.call_count == 1


async def test_same_request_is_served_from_cache(mock_nasa_raw_json):
    client = _client([_ok(mock_nasa_raw_json), _ok(mock_nasa_raw_json)])
    with patch("httpx.AsyncClient", return_value=client):
        first = await nasa_service.fetch_nasa_power_data(district="sylhet")
        second = await nasa_service.fetch_nasa_power_data(district="sylhet")
        await nasa_service.fetch_nasa_power_data(district="rajshahi")
    assert client.get.call_count == 2
    assert first == second
