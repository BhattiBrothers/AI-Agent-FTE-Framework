"""
orchestrator.py - Master Process for AI Employee (Bronze Tier)

Starts and monitors the filesystem watcher.
Watches /Approved folder and logs approvals.

Usage:
    python orchestrator.py

    Or with UV:
    uv run python orchestrator.py
"""

import os
import time
import json
import threading
from datetime import datetime
from pathlib import Path

from loguru import logger
from dotenv import load_dotenv

from filesystem_watcher import FilesystemWatcher

load_dotenv()


class Orchestrator:
    """
    Master process that:
    - Starts the filesystem watcher
    - Monitors /Approved folder for human-approved actions
    - Logs all orchestrator-level events
    """

    def __init__(self, vault_path: str):
        self.vault_path = Path(vault_path)
        self.approved = self.vault_path / "Approved"
        self.done = self.vault_path / "Done"
        self.logs = self.vault_path / "Logs"
        self.dry_run = os.getenv("DRY_RUN", "true").lower() == "true"

        # Ensure folders exist
        for folder in [self.approved, self.done, self.logs]:
            folder.mkdir(parents=True, exist_ok=True)

        logger.info("Orchestrator initialized")
        logger.info(f"Vault: {self.vault_path}")
        logger.info(f"DRY_RUN: {self.dry_run}")

    def start_filesystem_watcher(self):
        """Start the filesystem watcher in a background thread."""
        logger.info("Starting Filesystem Watcher thread...")
        watcher = FilesystemWatcher(str(self.vault_path))
        thread = threading.Thread(target=watcher.run, daemon=True, name="FilesystemWatcher")
        thread.start()
        logger.info("Filesystem Watcher thread started")
        return thread

    def monitor_approved_folder(self):
        """
        Watch /Approved folder for files moved there by the human.
        When a file appears, log it and move to /Done.
        In Silver/Gold tier, this would trigger MCP actions.
        """
        processed = set()

        while True:
            try:
                for approval_file in self.approved.glob("*.md"):
                    if approval_file.name in processed:
                        continue

                    logger.info(f"Approval detected: {approval_file.name}")
                    processed.add(approval_file.name)

                    if self.dry_run:
                        logger.warning(f"[DRY RUN] Would execute approved action: {approval_file.name}")
                    else:
                        # Move to Done
                        dest = self.done / f"APPROVED_{approval_file.name}"
                        approval_file.rename(dest)
                        logger.info(f"Moved to Done: {dest.name}")

                        # Log the approval
                        self._log_event("approval_executed", approval_file.name)

            except Exception as e:
                logger.error(f"Error monitoring approved folder: {e}")

            time.sleep(10)

    def _log_event(self, action_type: str, file_name: str):
        """Append event to daily log file."""
        log_entry = {
            "timestamp": datetime.now().isoformat(),
            "action_type": action_type,
            "actor": "orchestrator",
            "file": file_name,
            "result": "success"
        }

        log_file = self.logs / f"{datetime.now().strftime('%Y-%m-%d')}.json"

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

    def run(self):
        """Start all components."""
        logger.info("=" * 50)
        logger.info("AI Employee Orchestrator - Bronze Tier")
        logger.info("=" * 50)

        if self.dry_run:
            logger.warning("Running in DRY_RUN mode - No real actions")

        # Start filesystem watcher in background thread
        watcher_thread = self.start_filesystem_watcher()

        logger.info("Orchestrator running. Monitoring /Approved folder...")
        logger.info("Press Ctrl+C to stop all processes.")

        try:
            # Monitor approved folder in main thread
            self.monitor_approved_folder()
        except KeyboardInterrupt:
            logger.info("Orchestrator stopped by user.")


def main():
    vault_path = os.getenv(
        "VAULT_PATH",
        r"C:\Users\Umer Bhatti\Documents\Hackathons\Hackathon0\AI_Employee_Vault"
    )

    if not Path(vault_path).exists():
        logger.error(f"Vault path not found: {vault_path}")
        logger.error("Check VAULT_PATH in your .env file")
        return

    orchestrator = Orchestrator(vault_path)
    orchestrator.run()


if __name__ == "__main__":
    main()
