import httpx
import pytest

from appointment_monitor.monitor import AppointmentSlot
from appointment_monitor.notifier import TelegramNotifier


def test_notifier_requires_both_credentials():
    with pytest.raises(ValueError, match="token and chat ID"):
        TelegramNotifier("token", "")


def test_notifier_does_not_send_empty_slot_list(monkeypatch):
    def unexpected_post(*args, **kwargs):
        raise AssertionError("No request should be sent for an empty slot list")

    monkeypatch.setattr(httpx, "post", unexpected_post)
    TelegramNotifier("token", "chat-id").send_new_slots([])


def test_notifier_sends_new_slots(monkeypatch):
    captured = {}

    class FakeResponse:
        def raise_for_status(self):
            return None

        def json(self):
            return {"ok": True}

    def fake_post(url, *, json, timeout):
        captured.update(url=url, payload=json, timeout=timeout)
        return FakeResponse()

    monkeypatch.setattr(httpx, "post", fake_post)
    slot = AppointmentSlot("slot-1", "2027-01-15", "09:30", True)

    TelegramNotifier("test-token", "chat-123", timeout=7).send_new_slots([slot])

    assert captured["url"] == "https://api.telegram.org/bottest-token/sendMessage"
    assert captured["payload"]["chat_id"] == "chat-123"
    assert "2027-01-15 at 09:30" in captured["payload"]["text"]
    assert captured["timeout"] == 7


def test_notifier_raises_when_telegram_rejects_message(monkeypatch):
    class FakeResponse:
        def raise_for_status(self):
            return None

        def json(self):
            return {"ok": False}

    monkeypatch.setattr(httpx, "post", lambda *args, **kwargs: FakeResponse())
    slot = AppointmentSlot("slot-1", "2027-01-15", "09:30", True)

    with pytest.raises(RuntimeError, match="did not accept"):
        TelegramNotifier("token", "chat-id").send_new_slots([slot])
