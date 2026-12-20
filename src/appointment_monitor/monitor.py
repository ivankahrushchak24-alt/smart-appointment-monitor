"""Core availability monitoring logic."""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any


@dataclass(frozen=True, slots=True)
class AppointmentSlot:
    """A normalized appointment slot returned by an authorized API."""

    id: str
    date: str
    time: str
    available: bool

    @classmethod
    def from_dict(cls, payload: dict[str, Any]) -> AppointmentSlot:
        required = ("id", "date", "time", "available")
        missing = [key for key in required if key not in payload]
        if missing:
            raise ValueError(f"Missing required slot fields: {', '.join(missing)}")
        if not isinstance(payload["available"], bool):
            raise TypeError("'available' must be a boolean")
        return cls(
            id=str(payload["id"]),
            date=str(payload["date"]),
            time=str(payload["time"]),
            available=payload["available"],
        )


def parse_slots(payload: dict[str, Any]) -> list[AppointmentSlot]:
    """Parse the documented API response format."""
    raw_slots = payload.get("slots")
    if not isinstance(raw_slots, list):
        raise TypeError("API response must contain a 'slots' list")
    if not all(isinstance(item, dict) for item in raw_slots):
        raise TypeError("Each slot must be a JSON object")
    return [AppointmentSlot.from_dict(item) for item in raw_slots]


def find_newly_available(
    current_slots: list[AppointmentSlot],
    previously_seen: set[str],
) -> list[AppointmentSlot]:
    """Return available slot IDs that have not already been reported."""
    return [
        slot
        for slot in current_slots
        if slot.available and slot.id not in previously_seen
    ]


def load_state(path: Path) -> set[str]:
    """Load previously seen slot IDs. A missing file means an empty state."""
    if not path.exists():
        return set()
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, list) or not all(isinstance(item, str) for item in data):
        raise ValueError("State file must contain a JSON list of slot IDs")
    return set(data)


def save_state(path: Path, slot_ids: set[str]) -> None:
    """Persist previously seen slot IDs."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(sorted(slot_ids), indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )


def slot_to_dict(slot: AppointmentSlot) -> dict[str, Any]:
    """Convert a slot to a JSON-serializable dictionary."""
    return asdict(slot)
