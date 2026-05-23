# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this is

A single-file Python polling monitor that detects changes to the [HYROX Melbourne event page](https://hyrox.com/event/hyrox-melbourne/) and triggers phone call alerts via Twilio when the page content changes.

## Commands

```bash
# Install dependencies (first time)
./venv/bin/pip install -r requirements.txt
./venv/bin/playwright install chromium
./venv/bin/playwright install-deps chromium   # requires sudo; installs system libs

# Run the monitor once manually
./venv/bin/python monitor.py

# View recent log output
tail -f monitor.log
```

## How it works

Each run of `monitor.py`:
1. Launches a headless Chromium browser via Playwright and fetches the target URL (waits for `networkidle` so JS-rendered content is included)
2. Extracts visible body text via `page.inner_text("body")` and hashes it with SHA-256
3. Compares against the saved hash in `last_state.txt`
4. If the hash changed, logs a unified diff of the old vs new page text, triggers Twilio calls, and updates both state files
5. On first run (no `last_state.txt`), saves baseline state and exits without alerting

The script is invoked by cron every 5 minutes:
```
*/5 * * * * /home/istashmails/hyrox-monitor/venv/bin/python /home/istashmails/hyrox-monitor/monitor.py
```

## Key details

- **State files**: `last_state.txt` stores the SHA-256 hash; `last_content.txt` stores the full page text for diffing. Delete both to reset the baseline (next run saves a new baseline without alerting).
- **Change logging**: when a change is detected, a unified diff (capped at 150 lines) is written to `monitor.log` showing exactly what text was added/removed.
- **Twilio credentials and recipient numbers** are hardcoded at the top of `monitor.py` — update them there directly.
- Switching fetch methods (e.g. requests → Playwright) changes the extracted text and will trigger a one-time false alert as the baseline resets.
