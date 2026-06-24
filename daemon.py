"""
Language: Python 3.14.5
Key Libraries: watchdog, shutil, json, time, os, re, requests, dotenv
Purpose: Headless background daemon to automate file routing and parse security logs.
Book: Build a DevOps Monitoring Dashboard with Python and Streamlit
"""

import time
import os
import json
import shutil
import re
import requests
from pathlib import Path
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
from dotenv import load_dotenv

# Load secure tokens from physical disk
load_dotenv()

CONFIG_FILE = "config.json"
STATUS_FILE = "status.json"
WEBHOOK_URL = os.getenv("WEBHOOK_URL")

# In-memory dictionary for alert throttling
recent_alerts = {}


def write_status(module_name, payload):
    # Execute an atomic read-modify-write to prevent overwriting other module states
    current_state = {}
    if os.path.exists(STATUS_FILE):
        try:
            with open(STATUS_FILE, "r") as f:
                current_state = json.load(f)
        except Exception:
            pass

    current_state[module_name] = payload
    current_state["daemon_last_seen"] = time.strftime("%Y-%m-%d %H:%M:%S")

    temp_file = STATUS_FILE + ".tmp"
    with open(temp_file, "w") as f:
        json.dump(current_state, f, indent=4)
    os.replace(temp_file, STATUS_FILE)


def apply_redaction(message):
    # Scrub usernames
    message = re.sub(r"user \w+", "user [REDACTED]", message)
    # Scrub absolute directory paths
    message = re.sub(r"/[a-zA-Z0-9_/-]+/", "/[REDACTED_PATH]/", message)
    return message


def is_throttled(signature):
    current_time = time.time()
    if signature in recent_alerts:
        # 60-second cooldown block
        if current_time - recent_alerts[signature] < 60:
            return True
    recent_alerts[signature] = current_time
    return False


def push_webhook_alert(severity, raw_message):
    if not WEBHOOK_URL:
        return

    safe_message = apply_redaction(raw_message)

    if is_throttled(safe_message):
        return

    payload = {
        "content": f"🚨 **Sentinel OS Alert** 🚨\n**Severity:** {severity}\n**Event:** {safe_message}"
    }

    try:
        requests.post(WEBHOOK_URL, json=payload, timeout=5)
    except requests.exceptions.RequestException:
        pass  # Degrade gracefully if internet is offline

    # Update the UI bridge
    write_status(
        "security",
        {
            "severity": severity,
            "message": safe_message,
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
        },
    )


class FileRouterHandler(FileSystemEventHandler):
    def __init__(self, archive_dir):
        self.archive_dir = Path(archive_dir)

    def on_created(self, event):
        if event.is_directory:
            return

        file_path = Path(event.src_path)
        historical_size = -1

        while True:
            try:
                current_size = os.path.getsize(file_path)
                if current_size == historical_size and current_size > 0:
                    break
                historical_size = current_size
                time.sleep(1)
            except OSError:
                return

        extension = file_path.suffix.lower()
        if extension in [".pdf", ".docx", ".txt", ".csv"]:
            sub_folder = "Documents"
        elif extension in [".png", ".jpg", ".jpeg", ".gif", ".mp4"]:
            sub_folder = "Media"
        else:
            sub_folder = "Others"

        target_dir = self.archive_dir / sub_folder
        target_dir.mkdir(parents=True, exist_ok=True)
        destination_path = target_dir / file_path.name

        if destination_path.exists():
            timestamp = time.strftime("%Y%m%d%H%M%S")
            destination_path = (
                target_dir / f"{file_path.stem}_{timestamp}{file_path.suffix}"
            )

        try:
            shutil.move(str(file_path), str(destination_path))
            write_status(
                "router",
                {
                    "last_event": "Routed",
                    "filename": file_path.name,
                    "destination": str(destination_path),
                    "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
                },
            )
        except Exception as e:
            pass


def tail_log(logfile_path):
    if not os.path.exists(logfile_path):
        return

    with open(logfile_path, "r") as f:
        # Jump to the end of the file instantly
        f.seek(0, os.SEEK_END)
        while True:
            line = f.readline()
            if not line:
                # Surrender CPU cycles while waiting for new data
                time.sleep(1)
                continue

            if "Failed password" in line or "403 Forbidden" in line:
                push_webhook_alert("CRITICAL", line.strip())


def main():
    if not os.path.exists(CONFIG_FILE):
        return

    with open(CONFIG_FILE, "r") as f:
        config = json.load(f)

    modules = config.get("modules", {})

    # 1. Initialize File Router if enabled
    if modules.get("router", False):
        routing = config.get("routing", {})
        source_dir = routing.get("source", "")
        archive_dir = routing.get("archive", "")

        if source_dir and archive_dir and os.path.exists(source_dir):
            event_handler = FileRouterHandler(archive_dir)
            observer = Observer()
            observer.schedule(event_handler, source_dir, recursive=False)
            observer.start()

    # 2. Assume the main thread to run the continuous log tailing
    print("Sentinel Daemon is active. Monitoring hardware and logs...")
    try:
        # In a production environment, change this to /var/log/auth.log
        tail_log("security.log")
    except KeyboardInterrupt:
        # Graceful shutdown will intercept here
        pass


if __name__ == "__main__":
    main()
