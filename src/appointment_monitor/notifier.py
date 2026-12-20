"""Optional Telegram notification integration."""

from __future__ import annotations

import httpx

from appointment_monitor.monitor import AppointmentSlot


class TelegramNotifier:
    def __init__(self, token: str, chat_id: str, timeout: float = 15.0) -> None:
        if not token or not chat_id:
            raise ValueError("Both Telegram bot token and chat ID are required")
        self.token = token
        self.chat_id = chat_id
        self.timeout = timeout

    def send_new_slots(self, slots: list[AppointmentSlot]) -> None:
        if not slots:
            return
        lines = ["New appointment availability detected:"]
        lines.extend(f"• {slot.date} at {slot.time} (ID: {slot.id})" for slot in slots)
        url = f"https://api.telegram.org/bot{self.token}/sendMessage"
        response = httpx.post(
            url,
            json={"chat_id": self.chat_id, "text": "\n".join(lines)},
            timeout=self.timeout,
        )
        response.raise_for_status()
        result = response.json()
        if not result.get("ok", False):
            raise RuntimeError("Telegram API did not accept the notification")
