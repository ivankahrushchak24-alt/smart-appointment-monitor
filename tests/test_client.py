import httpx
import pytest

from appointment_monitor.client import AppointmentAPIClient
from appointment_monitor.monitor import AppointmentSlot


def test_client_rejects_non_http_endpoint():
    with pytest.raises(ValueError, match="HTTP"):
        AppointmentAPIClient("ftp://example.com/slots")


def test_client_fetches_and_parses_slots(monkeypatch):
    class FakeResponse:
        def raise_for_status(self):
            return None

        def json(self):
            return {
                "slots": [
                    {
                        "id": "slot-1",
                        "date": "2027-01-15",
                        "time": "09:30",
                        "available": True,
                    }
                ]
            }

    def fake_get(url, timeout):
        assert url == "https://example.test/api/slots"
        assert timeout == 5
        return FakeResponse()

    monkeypatch.setattr(httpx, "get", fake_get)
    client = AppointmentAPIClient("https://example.test/api/slots", timeout=5)

    assert client.fetch_slots() == [
        AppointmentSlot("slot-1", "2027-01-15", "09:30", True)
    ]


def test_client_rejects_non_object_json(monkeypatch):
    class FakeResponse:
        def raise_for_status(self):
            return None

        def json(self):
            return ["not", "an", "object"]

    monkeypatch.setattr(httpx, "get", lambda *args, **kwargs: FakeResponse())
    client = AppointmentAPIClient("https://example.test/api/slots")

    with pytest.raises(TypeError, match="JSON object"):
        client.fetch_slots()
