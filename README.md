# Smart Appointment Monitor

An open-source Python starter for monitoring appointment availability from authorized public APIs, detecting newly available slots, and sending optional Telegram notifications.

**Status:** early development. This project does not book appointments automatically.

## Responsible use
Use only official APIs or endpoints you are authorized to access. Respect service terms, rate limits, privacy, and access controls. Do not bypass logins, CAPTCHAs, queues, or anti-bot protections. Never commit credentials or personal appointment data.

## Quick start
Requires Python 3.10+.

```bash
git clone https://github.com/ivankahrushchak24-alt/smart-appointment-monitor.git
cd smart-appointment-monitor
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -e ".[dev]"
```

Set `APPOINTMENT_API_URL` to an authorized JSON endpoint, then run `python -m appointment_monitor`.

Expected JSON: `{"slots":[{"id":"slot-1","date":"2027-01-15","time":"09:30","available":true}]}`

Optional Telegram settings: `TELEGRAM_BOT_TOKEN` and `TELEGRAM_CHAT_ID`. Keep real values private.

## Configuration
- `APPOINTMENT_API_URL`: required authorized HTTP(S) JSON endpoint.
- `POLL_INTERVAL_SECONDS`: polling interval (default 300; minimum 60).
- `STATE_FILE`: local state path (default `data/seen_slots.json`).
- `TELEGRAM_BOT_TOKEN`, `TELEGRAM_CHAT_ID`: optional notifications.

## Tests
Run `pytest`. CI runs tests and Ruff linting on Python 3.10–3.12.

## Roadmap
- [x] JSON endpoint client and slot normalization
- [x] New-slot detection and local state
- [x] Optional Telegram notifications
- [x] Unit tests and GitHub Actions CI
- [ ] More documented authorized API adapters
- [ ] Structured logging and retry/backoff

## Contributing
See [CONTRIBUTING.md](CONTRIBUTING.md). Issues and pull requests are welcome; include tests for behavior changes.

## License
MIT. See [LICENSE](LICENSE).
