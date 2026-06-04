"""
base_watcher.py - Abstract base class for all AI Employee Watchers
All watchers (Gmail, Filesystem, WhatsApp etc.) extend this class.
"""

import time
import os
from pathlib import Path
from abc import ABC, abstractmethod
from loguru import logger
from dotenv import load_dotenv

load_dotenv()

DRY_RUN = os.getenv("DRY_RUN", "true").lower() == "true"


class BaseWatcher(ABC):
    """
    Abstract base class for all watchers.
    Subclasses must implement check_for_updates() and create_action_file().
    """

    def __init__(self, vault_path: str, check_interval: int = 60):
        self.vault_path = Path(vault_path)
        self.inbox = self.vault_path / "Inbox"
        self.needs_action = self.vault_path / "Needs_Action"
        self.done = self.vault_path / "Done"
        self.logs = self.vault_path / "Logs"
        self.check_interval = check_interval
        self.dry_run = DRY_RUN

        # Ensure required folders exist
        for folder in [self.inbox, self.needs_action, self.done, self.logs]:
            folder.mkdir(parents=True, exist_ok=True)

        logger.info(f"{self.__class__.__name__} initialized")
        logger.info(f"Vault: {self.vault_path}")
        logger.info(f"DRY_RUN: {self.dry_run}")

    @abstractmethod
    def check_for_updates(self) -> list:
        """
        Check for new items to process.
        Returns a list of items (format depends on watcher type).
        """
        pass

    @abstractmethod
    def create_action_file(self, item) -> Path:
        """
        Create a .md action file in Needs_Action folder.
        Returns the path to the created file.
        """
        pass

    def run(self):
        """
        Main loop - runs forever until interrupted.
        Calls check_for_updates() every check_interval seconds.
        """
        logger.info(f"Starting {self.__class__.__name__} (interval: {self.check_interval}s)")

        if self.dry_run:
            logger.warning("DRY_RUN=true - No real actions will be taken")

        while True:
            try:
                items = self.check_for_updates()

                if items:
                    logger.info(f"Found {len(items)} new item(s) to process")
                    for item in items:
                        action_file = self.create_action_file(item)
                        if action_file:
                            logger.info(f"Created action file: {action_file.name}")
                else:
                    logger.debug("No new items found")

            except KeyboardInterrupt:
                logger.info("Watcher stopped by user")
                break
            except Exception as e:
                logger.error(f"Error in watcher loop: {e}")

            time.sleep(self.check_interval)
