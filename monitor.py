import hashlib
import os
import difflib
from datetime import datetime
from playwright.sync_api import sync_playwright
from twilio.rest import Client

# --- Configuration ---
URL = "https://hyrox.com/event/hyrox-melbourne/"
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
STATE_FILE = os.path.join(BASE_DIR, "last_state.txt")
CONTENT_FILE = os.path.join(BASE_DIR, "last_content.txt")
LOG_FILE = os.path.join(BASE_DIR, "monitor.log")

# Twilio Credentials — set these in a .env file or as environment variables
TWILIO_ACCOUNT_SID = os.environ["TWILIO_ACCOUNT_SID"]
TWILIO_AUTH_TOKEN = os.environ["TWILIO_AUTH_TOKEN"]
TWILIO_PHONE_NUMBER = os.environ["TWILIO_PHONE_NUMBER"]

# Comma-separated recipient numbers, e.g. "+1234567890,+0987654321"
RECIPIENT_NUMBERS = [n.strip() for n in os.environ["RECIPIENT_NUMBERS"].split(",") if n.strip()]


def log(message):
    with open(LOG_FILE, "a") as f:
        f.write(f"{datetime.now()}: {message}\n")


def get_page_text(url):
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            page = browser.new_page()
            page.goto(url, timeout=60000, wait_until="networkidle")
            text = page.inner_text("body")
            browser.close()
            return text
    except Exception as e:
        log(f"Error fetching page: {e}")
        return None


def log_diff(old_text, new_text):
    old_lines = old_text.splitlines(keepends=True)
    new_lines = new_text.splitlines(keepends=True)
    diff = list(difflib.unified_diff(old_lines, new_lines, fromfile="previous", tofile="current", lineterm=""))
    if not diff:
        log("Hash changed but unified diff found no line-level differences.")
        return
    log("--- Detected changes (unified diff) ---")
    for line in diff[:150]:
        log(line.rstrip())
    if len(diff) > 150:
        log(f"... ({len(diff) - 150} more diff lines truncated)")
    log("--- End of changes ---")


def trigger_calls():
    try:
        client = Client(TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN)
        for number in RECIPIENT_NUMBERS:
            if not number or "ADD_SECOND_NUMBER_HERE" in number:
                continue
            try:
                call = client.calls.create(
                    twiml='<Response><Say voice="alice">Alert! The HYROX Melbourne event page has been updated. Please check your browser.</Say></Response>',
                    to=number,
                    from_=TWILIO_PHONE_NUMBER
                )
                log(f"Call triggered successfully to {number}: {call.sid}")
            except Exception as call_error:
                log(f"Error triggering call to {number}: {call_error}")
    except Exception as e:
        log(f"Error initializing Twilio client: {e}")


def main():
    current_text = get_page_text(URL)
    if not current_text:
        return

    current_hash = hashlib.sha256(current_text.encode("utf-8")).hexdigest()

    if not os.path.exists(STATE_FILE):
        log("Initial run. Saving current state.")
        with open(STATE_FILE, "w") as f:
            f.write(current_hash)
        with open(CONTENT_FILE, "w") as f:
            f.write(current_text)
        return

    with open(STATE_FILE, "r") as f:
        last_hash = f.read().strip()

    if current_hash != last_hash:
        log("Change detected! Triggering alerts.")
        if os.path.exists(CONTENT_FILE):
            with open(CONTENT_FILE, "r") as f:
                old_text = f.read()
            log_diff(old_text, current_text)

        trigger_calls()

        with open(STATE_FILE, "w") as f:
            f.write(current_hash)
        with open(CONTENT_FILE, "w") as f:
            f.write(current_text)
    else:
        log("No changes detected.")


if __name__ == "__main__":
    main()
