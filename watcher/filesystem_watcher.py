"""
filesystem_watcher.py - Filesystem Watcher for AI Employee (Bronze Tier)

Watches the /Inbox folder in the Obsidian vault.
When any file is dropped into /Inbox, it:
  1. Copies the file to /Needs_Action
  2. Creates a .md action file with metadata
  3. Logs the event

Usage:
    python filesystem_watcher.py

    Or with UV:
    uv run python filesystem_watcher.py
"""

import os
import shutil
import json
from datetime import datetime
from pathlib import Path

from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
from loguru import logger
from dotenv import load_dotenv

from base_watcher import BaseWatcher

load_dotenv()


class InboxEventHandler(FileSystemEventHandler):
    """
    Handles filesystem events in the /Inbox folder.
    Triggered by watchdog when files are created.
    """

    def __init__(self, needs_action: Path, logs: Path, dry_run: bool):
        self.needs_action = needs_action
        self.logs = logs
        self.dry_run = dry_run
        self.processed = set()  # Track already processed files

    def on_created(self, event):
        """Called when a file or directory is created in /Inbox."""
        if event.is_directory:
            return

        source = Path(event.src_path)

        # Skip hidden files, temp files, already processed
        if source.name.startswith(".") or source.name.startswith("~"):
            return
        if source.suffix in [".tmp", ".crdownload"]:
            return
        if str(source) in self.processed:
            return

        # Mark as processed immediately to prevent duplicate events
        self.processed.add(str(source))
        logger.info(f"New file detected in Inbox: {source.name}")

        if self.dry_run:
            logger.warning(f"[DRY RUN] Would process: {source.name}")
            return

        self._process_file(source)

    def _process_file(self, source: Path):
        """Copy file to Needs_Action and create metadata .md file."""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        safe_name = source.stem.replace(" ", "_")

        # Copy the original file
        dest = self.needs_action / f"FILE_{safe_name}_{timestamp}{source.suffix}"
        shutil.copy2(source, dest)
        logger.info(f"Copied to Needs_Action: {dest.name}")

        # Create .md action file
        md_path = self.needs_action / f"ACTION_{safe_name}_{timestamp}.md"
        self._create_md_file(source, dest, md_path, timestamp)

        # Log the event
        self._log_event(source.name, dest.name, md_path.name, timestamp)

    def _create_md_file(self, source: Path, dest: Path, md_path: Path, timestamp: str):
        """Create a markdown action file with frontmatter."""
        file_size = source.stat().st_size if source.exists() else 0
        received_iso = datetime.now().isoformat()

        content = f"""---
type: file_drop
source: filesystem
original_name: {source.name}
original_size: {file_size} bytes
received: {received_iso}
priority: normal
status: pending
copied_to: {dest.name}
---

## New File Dropped for Processing

A file was dropped into the Inbox and is ready for processing.

**File:** `{source.name}`
**Size:** {file_size} bytes
**Received:** {received_iso}

## Suggested Actions
- [ ] Review the file content
- [ ] Determine what action is needed
- [ ] Create a plan if required
- [ ] Move to Done when complete

"""
        md_path.write_text(content, encoding="utf-8")
        logger.info(f"Created action file: {md_path.name}")

    def _log_event(self, original: str, copied: str, action_file: str, timestamp: str):
        """Append event to daily log file."""
        log_entry = {
            "timestamp": datetime.now().isoformat(),
            "action_type": "file_drop_detected",
            "actor": "filesystem_watcher",
            "original_file": original,
            "copied_to": copied,
            "action_file": action_file,
            "result": "success"
        }

        log_file = self.logs / f"{datetime.now().strftime('%Y-%m-%d')}.json"

        # Read existing logs or start fresh
        existing = []
        if log_file.exists():
            try:
                existing = json.loads(log_file.read_text(encoding="utf-8"))
                if not isinstance(existing, list):
                    existing = [existing]
            except json.JSONDecodeError:
                existing = []

        existing.append(log_entry)
        log_file.write_text(json.dumps(existing, indent=2), encoding="utf-8")


class FilesystemWatcher(BaseWatcher):
    """
    Concrete watcher that monitors the /Inbox folder.
    Uses watchdog library for real-time filesystem events.
    """

    def __init__(self, vault_path: str):
        super().__init__(vault_path, check_interval=30)
        self.observer = None

    def check_for_updates(self) -> list:
        """Not used directly - watchdog handles events via callbacks."""
        return []

    def create_action_file(self, item) -> Path:
        """Not used directly - InboxEventHandler handles this."""
        pass

    def run(self):
        """Start the watchdog observer on the /Inbox folder."""
        logger.info(f"Watching Inbox: {self.inbox}")

        if self.dry_run:
            logger.warning("DRY_RUN=true - Files will be detected but NOT copied")
            logger.warning("Set DRY_RUN=false in .env to enable real processing")

        event_handler = InboxEventHandler(
            needs_action=self.needs_action,
            logs=self.logs,
            dry_run=self.dry_run
        )

        self.observer = Observer()
        self.observer.schedule(event_handler, str(self.inbox), recursive=False)
        self.observer.start()

        logger.info("Filesystem Watcher is RUNNING. Press Ctrl+C to stop.")

        try:
            while self.observer.is_alive():
                self.observer.join(timeout=1)
        except KeyboardInterrupt:
            logger.info("Stopping watcher...")
            self.observer.stop()

        self.observer.join()
        logger.info("Filesystem Watcher stopped.")


def main():
    vault_path = os.getenv(
        "VAULT_PATH",
        r"C:\Users\Umer Bhatti\Documents\Hackathons\Hackathon0\AI_Employee_Vault"
    )

    if not Path(vault_path).exists():
        logger.error(f"Vault path not found: {vault_path}")
        logger.error("Check VAULT_PATH in your .env file")
        return

    watcher = FilesystemWatcher(vault_path)
    watcher.run()


if __name__ == "__main__":
    main()
