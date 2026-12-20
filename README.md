# Smart Appointment Monitor

A small Python project that checks an **authorized appointment-availability JSON endpoint**, detects newly available slots, and can send Telegram notifications.

> **Project status:** learning / early development. The project currently provides a generic JSON API client; it is not connected to a particular clinic or booking provider and does not book appointments.

## What it does

- Fetches a JSON response from a configured HTTP(S) endpoint.
- Validates and normalizes appointment slots.
- Detects newly available slots without repeatedly alerting for the same slot.
- Stores seen slot IDs locally.
- Optionally sends Telegram notifications.
- Runs automated tests and lint checks in GitHub Actions for Python 3.10, 3.11, and 3.12.

## Example API response

The endpoint must return JSON in this format:

```json
{
  "slots": [
    {
      "id": "slot-2027-01-15-0930",
      "date": "2027-01-15",
      "time": "09:30",
      "available": true
    },
    {
      "id": "slot-2027-01-15-1000",
      "date": "2027-01-15",
      "time": "10:00",
      "available": false
    }
  ]
}
```

A reusable sample is available in [docs/sample-response.json](docs/sample-response.json).

## Quick start

Requires Python 3.10 or newer.

```bash
git clone https://github.com/ivankahrushchak24-alt/smart-appointment-monitor.git
cd smart-appointment-monitor
python -m venv .venv
```

Activate the virtual environment:

```bash
# Windows PowerShell
.venv\\Scripts\\Activate.ps1

# macOS / Linux
source .venv/bin/activate
```

Install the project and development tools:

```bash
python -m pip install --upgrade pip
pip install -e ".[dev]"
```

## Configuration

Copy `.env.example` to `.env` and set the values in your local environment. The application currently reads environment variables directly; it does not automatically load a `.env` file, so export the variables or use your preferred environment manager.

| Variable | Required | Default | Description |
|---|---:|---|---|
| `APPOINTMENT_API_URL` | Yes | — | Authorized HTTP(S) endpoint returning the JSON format above |
| `POLL_INTERVAL_SECONDS` | No | `300` | Polling interval; values below 60 are raised to 60 |
| `STATE_FILE` | No | `data/seen_slots.json` | Local file storing IDs of slots already reported |
| `TELEGRAM_BOT_TOKEN` | No | — | Telegram bot token |
| `TELEGRAM_CHAT_ID` | No | — | Destination chat ID |

Telegram notifications are enabled only when both Telegram variables are provided.

## Run

After setting the environment variables:

```bash
python -m appointment_monitor
```

The monitor continues polling until stopped with `Ctrl+C`. It reports errors to the console and continues with the next polling cycle.

## Run tests and lint

```bash
pytest
ruff check .
```

GitHub Actions runs the test suite and Ruff on Python 3.10–3.12 for pushes and pull requests to `main`.

## Responsible use and privacy

Use only official APIs or endpoints you are authorized to access. Follow the provider's terms, rate limits, and privacy requirements. Do not bypass authentication, CAPTCHAs, queues, or anti-bot protections. Do not use this project to collect or expose other people's personal information. Never commit API keys, bot tokens, chat IDs, or private appointment data.

## Current limitations

- No provider-specific adapter is included yet.
- The endpoint response must match the JSON schema shown above.
- State is stored locally in a JSON file.
- The project sends alerts only; it does not reserve, cancel, or modify appointments.
- A real service integration must be tested against that provider's documented and permitted API.

## Roadmap

- [x] Generic JSON endpoint client
- [x] Slot validation and newly-available detection
- [x] Local state persistence
- [x] Optional Telegram alerts
- [x] Unit tests and CI workflow
- [ ] Provider-specific adapters for documented APIs
- [ ] Retry and backoff policy for transient network errors
- [ ] More integration tests and usage examples

## Contributing

Contributions are welcome. Please read [CONTRIBUTING.md](CONTRIBUTING.md), open an issue for substantial changes, and include tests when changing behavior.

## License

MIT. See [LICENSE](LICENSE).
