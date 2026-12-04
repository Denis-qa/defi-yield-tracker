
import requests
import src.client as client_module


class FakeResponse:
    def __init__(self, data):
        self._data = data

    def raise_for_status(self):
        pass

    def json(self):
        return self._data


def test_fetch_defi_pools_mocked(monkeypatch):
    def fake_get(*args, **kwargs):
        return FakeResponse({"data": [{"symbol": "ETH-USDC", "tvlUsd": 5_000_000}]})

    monkeypatch.setattr(client_module.requests, "get", fake_get)

    pools = client_module.fetch_defi_pools()

    assert len(pools) == 1
    assert pools[0]["symbol"] == "ETH-USDC"


class ErrorFakeResponse:
    def __init__(self, status_code):
        self.status_code = status_code

    def raise_for_status(self):
        raise requests.HTTPError(f"HTTP error: {self.status_code}")

    def json(self):
        return {}


def test_fetch_defi_pools_server_error(monkeypatch):
    def fake_get(*args, **kwargs):
        return ErrorFakeResponse(500)

    monkeypatch.setattr(client_module.requests, "get", fake_get)

    pools = client_module.fetch_defi_pools()
    assert pools == []


def test_fetch_defi_pools_empty_data(monkeypatch):
    def fake_get(*args,**kwargs):
        return FakeResponse({"data": []})

    monkeypatch.setattr(client_module.requests, "get", fake_get)

    pools = client_module.fetch_defi_pools()
    assert pools == []
