"""HTTP client for an authorized appointment JSON endpoint."""

from __future__ import annotations

import httpx

from appointment_monitor.monitor import AppointmentSlot, parse_slots


class AppointmentAPIClient:
    def __init__(self, endpoint: str, timeout: float = 15.0) -> None:
        if not endpoint.startswith(("https://", "http://")):
            raise ValueError("Endpoint must be an HTTP(S) URL")
        self.endpoint = endpoint
        self.timeout = timeout

    def fetch_slots(self) -> list[AppointmentSlot]:
        response = httpx.get(self.endpoint, timeout=self.timeout)
        response.raise_for_status()
        payload = response.json()
        if not isinstance(payload, dict):
            raise ValueError("API response must be a JSON object")
        return parse_slots(payload)
