import json

import pytest

from appointment_monitor.monitor import (
    AppointmentSlot,
    find_newly_available,
    load_state,
    parse_slots,
    save_state,
)


def test_parse_slots():
    slots = parse_slots({
        "slots": [{"id": "a1", "date": "2027-01-15", "time": "09:30", "available": True}]
    })
    assert slots == [AppointmentSlot("a1", "2027-01-15", "09:30", True)]


def test_parse_slots_rejects_missing_fields():
    with pytest.raises(ValueError, match="Missing required"):
        parse_slots({"slots": [{"id": "a1"}]})


def test_parse_slots_requires_list():
    with pytest.raises(ValueError, match="slots"):
        parse_slots({"slots": "not-a-list"})


def test_find_newly_available_ignores_seen_and_unavailable():
    slots = [
        AppointmentSlot("new", "2027-01-15", "09:30", True),
        AppointmentSlot("old", "2027-01-15", "10:00", True),
        AppointmentSlot("closed", "2027-01-15", "11:00", False),
    ]
    assert find_newly_available(slots, {"old"}) == [slots[0]]


def test_state_round_trip(tmp_path):
    path = tmp_path / "nested" / "state.json"
    save_state(path, {"b", "a"})
    assert load_state(path) == {"a", "b"}
    assert json.loads(path.read_text(encoding="utf-8")) == ["a", "b"]


def test_missing_state_is_empty(tmp_path):
    assert load_state(tmp_path / "missing.json") == set()
