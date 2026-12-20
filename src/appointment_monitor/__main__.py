"""Command-line entry point."""

from __future__ import annotations

import os
import time

from appointment_monitor.client import AppointmentAPIClient
from appointment_monitor.monitor import find_newly_available, load_state, save_state
from appointment_monitor.notifier import TelegramNotifier


def main() -> None:
    endpoint = os.getenv("APPOINTMENT_API_URL", "").strip()
    if not endpoint:
        raise SystemExit("Set APPOINTMENT_API_URL to an authorized JSON endpoint.")

    interval = max(60, int(os.getenv("POLL_INTERVAL_SECONDS", "300")))
    state_path = __import__("pathlib").Path(
        os.getenv("STATE_FILE", "data/seen_slots.json")
    )
    token = os.getenv("TELEGRAM_BOT_TOKEN", "").strip()
    chat_id = os.getenv("TELEGRAM_CHAT_ID", "").strip()
    notifier = TelegramNotifier(token, chat_id) if token and chat_id else None
    client = AppointmentAPIClient(endpoint)

    print(f"Monitoring configured endpoint every {interval} seconds.")
    while True:
        try:
            slots = client.fetch_slots()
            seen = load_state(state_path)
            new_slots = find_newly_available(slots, seen)
            if new_slots:
                print(f"Found {len(new_slots)} newly available slot(s).")
                if notifier:
                    notifier.send_new_slots(new_slots)
            seen.update(slot.id for slot in slots if slot.available)
            save_state(state_path, seen)
        except Exception as exc:  # Keep the monitor alive after transient errors.
            print(f"Monitoring error: {exc}")
        time.sleep(interval)


if __name__ == "__main__":
    main()
