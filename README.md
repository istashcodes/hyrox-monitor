# HYROX Monitor

Monitors the [HYROX Melbourne event page](https://hyrox.com/event/hyrox-melbourne/) for any content changes and instantly alerts you via a Twilio voice call. Built to catch the moment registration opens.

## How it works

Every 5 minutes (via cron), the script:
1. Fetches the page using a headless Chromium browser (Playwright) so JS-rendered content is included
2. Compares a SHA-256 hash of the visible text against the last saved state
3. On a change — calls all configured phone numbers via Twilio and logs a unified diff of exactly what changed

## Setup

**1. Clone and install dependencies**

```bash
git clone https://github.com/istashcodes/hyrox-monitor.git
cd hyrox-monitor
python3 -m venv venv
./venv/bin/pip install -r requirements.txt
./venv/bin/playwright install chromium
./venv/bin/playwright install-deps chromium   # requires sudo
```

**2. Configure credentials**

```bash
cp .env.example .env
```

Edit `.env` with your values:

```
TWILIO_ACCOUNT_SID=ACxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
TWILIO_AUTH_TOKEN=xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
TWILIO_PHONE_NUMBER=+1xxxxxxxxxx
RECIPIENT_NUMBERS=+1xxxxxxxxxx,+1xxxxxxxxxx
```

**3. Run once to save a baseline**

```bash
export $(grep -v '^#' .env | xargs) && ./venv/bin/python monitor.py
```

**4. Schedule with cron**

```bash
crontab -e
```

Add:

```
*/5 * * * * export $(grep -v '^#' /path/to/hyrox-monitor/.env | xargs) && /path/to/hyrox-monitor/venv/bin/python /path/to/hyrox-monitor/monitor.py
```

## Logs

All activity is written to `monitor.log`. When a change is detected, the log includes a unified diff showing exactly what text was added or removed:

```
2026-05-23 09:11:42: Change detected! Triggering alerts.
2026-05-23 09:11:42: --- Detected changes (unified diff) ---
2026-05-23 09:11:42: --- previous
2026-05-23 09:11:42: +++ current
2026-05-23 09:11:42: @@ -12,6 +12,7 @@
2026-05-23 09:11:42: +Register Now
2026-05-23 09:11:42: --- End of changes ---
2026-05-23 09:11:42: Call triggered successfully to +91xxxxxxxxxx: CAxxxxx
```

## Requirements

- Python 3.11+
- [Twilio](https://twilio.com) account with a phone number
