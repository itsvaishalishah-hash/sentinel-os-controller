"""
Language: Python 3.14.5
Key Libraries: watchdog, shutil, json, time, os
Purpose: Headless background daemon to automate file routing based on UI configurations.
Book: Build a DevOps Monitoring Dashboard with Python and Streamlit
"""

import time
import os
import json
import shutil
from pathlib import Path
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler

CONFIG_FILE = "config.json"
STATUS_FILE = "status.json"


def write_status(action, filename, destination):
    # Execute an atomic write to prevent UI read collisions
    status_data = {
        "last_event": action,
        "filename": filename,
        "destination": destination,
        "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
    }
    temp_file = STATUS_FILE + ".tmp"
    with open(temp_file, "w") as f:
        json.dump(status_data, f, indent=4)

    os.replace(temp_file, STATUS_FILE)


class FileRouterHandler(FileSystemEventHandler):
    def __init__(self, archive_dir):
        self.archive_dir = Path(archive_dir)

    def on_created(self, event):
        if event.is_directory:
            return

        file_path = Path(event.src_path)

        # Stability Check: Wait for the browser to finish downloading the file
        historical_size = -1
        while True:
            try:
                current_size = os.path.getsize(file_path)
                if current_size == historical_size and current_size > 0:
                    break
                historical_size = current_size
                time.sleep(1)
            except OSError:
                return  # File locked or deleted, abort cleanly

        # Dissect the file and determine its category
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

        # Collision Handling: Prevent overwriting existing files
        if destination_path.exists():
            timestamp = time.strftime("%Y%m%d%H%M%S")
            destination_path = (
                target_dir / f"{file_path.stem}_{timestamp}{file_path.suffix}"
            )

        try:
            shutil.move(str(file_path), str(destination_path))
            write_status("Routed", file_path.name, str(destination_path))
        except Exception as e:
            write_status("Error", file_path.name, str(e))


def main():
    if not os.path.exists(CONFIG_FILE):
        return

    with open(CONFIG_FILE, "r") as f:
        config = json.load(f)

    modules = config.get("modules", {})
    if not modules.get("router", False):
        # Daemon respects the UI toggle; exit if disabled
        return

    routing = config.get("routing", {})
    source_dir = routing.get("source", "")
    archive_dir = routing.get("archive", "")

    if not source_dir or not archive_dir or not os.path.exists(source_dir):
        return

    # Attach the custom handler to the observer
    event_handler = FileRouterHandler(archive_dir)
    observer = Observer()

    # Strictly scope the listener non-recursively
    observer.schedule(event_handler, source_dir, recursive=False)
    print(f"Sentinel Daemon is actively watching: {source_dir}")
    print(f"Routing files to: {archive_dir}")
    observer.start()

    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        observer.stop()
    observer.join()


if __name__ == "__main__":
    main()
