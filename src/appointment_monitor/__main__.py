"""Command-line entry point."""

from __future__ import annotations

import logging
import os
import time
from pathlib import Path

import httpx

from appointment_monitor.client import AppointmentAPIClient
from appointment_monitor.monitor import find_newly_available, load_state, save_state
from appointment_monitor.notifier import TelegramNotifier

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logger = logging.getLogger(__name__)


def main() -> None:
    endpoint = os.getenv("APPOINTMENT_API_URL", "").strip()
    if not endpoint:
        raise SystemExit("Set APPOINTMENT_API_URL to an authorized JSON endpoint.")

    interval = max(60, int(os.getenv("POLL_INTERVAL_SECONDS", "300")))
    state_path = Path(os.getenv("STATE_FILE", "data/seen_slots.json"))
    token = os.getenv("TELEGRAM_BOT_TOKEN", "").strip()
    chat_id = os.getenv("TELEGRAM_CHAT_ID", "").strip()
    notifier = TelegramNotifier(token, chat_id) if token and chat_id else None
    client = AppointmentAPIClient(endpoint)

    logger.info("Monitoring configured endpoint every %s seconds.", interval)
    while True:
        try:
            slots = client.fetch_slots()
            seen = load_state(state_path)
            new_slots = find_newly_available(slots, seen)
            if new_slots:
                logger.info("Found %s newly available slot(s).", len(new_slots))
                if notifier:
                    notifier.send_new_slots(new_slots)
            seen.update(slot.id for slot in slots if slot.available)
            save_state(state_path, seen)
        except (httpx.HTTPError, ValueError, OSError, RuntimeError) as exc:
            logger.warning("Monitoring error: %s", exc)
        time.sleep(interval)


if __name__ == "__main__":
    main()
