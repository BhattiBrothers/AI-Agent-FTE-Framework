"""
gmail_watcher.py - Gmail Watcher for AI Employee (Silver Tier)

Monitors Gmail inbox for important/unread emails.
Creates ACTION_EMAIL_*.md files in Needs_Action/ for Claude to process.

Usage:
    python gmail_watcher.py

    Or with UV:
    uv run python gmail_watcher.py
"""

import os
import base64
import json
from datetime import datetime
from pathlib import Path

from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request
from googleapiclient.discovery import build
from loguru import logger
from dotenv import load_dotenv

from base_watcher import BaseWatcher

load_dotenv()

SCOPES = [
    "https://www.googleapis.com/auth/gmail.readonly",
    "https://www.googleapis.com/auth/gmail.modify",
]

CREDENTIALS_PATH = Path(__file__).parent / "credentials" / "credentials.json"
TOKEN_PATH = Path(__file__).parent / "credentials" / "token.json"


class GmailWatcher(BaseWatcher):
    """
    Watches Gmail inbox for unread important emails.
    Creates action files in Needs_Action/ for each new email.
    """

    def __init__(self, vault_path: str):
        super().__init__(vault_path, check_interval=120)  # check every 2 minutes
        self.service = None
        self.processed_ids = self._load_processed_ids()
        self._init_gmail_service()
        self._baseline_snapshot()  # mark existing emails as seen on startup

    def _baseline_snapshot(self):
        """
        On first run: mark ALL current unread emails as already seen.
        Only emails arriving AFTER watcher starts will create action files.
        """
        if not self.service:
            return

        cache_file = Path(__file__).parent / "credentials" / "processed_emails.json"
        if cache_file.exists() and len(self.processed_ids) > 0:
            logger.info(f"Resuming - {len(self.processed_ids)} emails already tracked")
            return

        logger.info("First run - taking baseline snapshot of existing emails...")
        try:
            results = self.service.users().messages().list(
                userId="me",
                q="is:unread in:inbox",
                maxResults=500
            ).execute()
            existing = results.get("messages", [])
            for msg in existing:
                self.processed_ids.add(msg["id"])
            self._save_processed_ids()
            logger.info(f"Baseline done - {len(existing)} existing emails marked as seen")
            logger.info("Watcher will only alert for NEW emails from now on")
        except Exception as e:
            logger.error(f"Baseline snapshot error: {e}")

    def _load_processed_ids(self) -> set:
        """Load previously processed email IDs to avoid duplicates."""
        cache_file = Path(__file__).parent / "credentials" / "processed_emails.json"
        if cache_file.exists():
            try:
                return set(json.loads(cache_file.read_text()))
            except Exception:
                return set()
        return set()

    def _save_processed_ids(self):
        """Save processed email IDs to disk."""
        cache_file = Path(__file__).parent / "credentials" / "processed_emails.json"
        # Keep only last 500 IDs to prevent file growing too large
        ids_list = list(self.processed_ids)[-500:]
        cache_file.write_text(json.dumps(ids_list))

    def _init_gmail_service(self):
        """Initialize Gmail API service using saved token."""
        if not TOKEN_PATH.exists():
            logger.error("token.json not found!")
            logger.error("Run python gmail_auth.py first to authenticate.")
            return

        try:
            creds = Credentials.from_authorized_user_file(str(TOKEN_PATH), SCOPES)

            # Refresh if expired
            if creds.expired and creds.refresh_token:
                logger.info("Refreshing Gmail token...")
                creds.refresh(Request())
                TOKEN_PATH.write_text(creds.to_json())

            self.service = build("gmail", "v1", credentials=creds)
            logger.info("Gmail service initialized successfully")

        except Exception as e:
            logger.error(f"Failed to initialize Gmail: {e}")
            logger.error("Run python gmail_auth.py to re-authenticate.")

    def check_for_updates(self) -> list:
        """Check Gmail for new unread important emails."""
        if not self.service:
            logger.warning("Gmail service not initialized - skipping check")
            return []

        try:
            # Search for unread emails in inbox
            # Only fetch emails from last 1 day to avoid old unread emails
            from datetime import datetime, timedelta
            since = (datetime.now() - timedelta(days=1)).strftime("%Y/%m/%d")
            results = self.service.users().messages().list(
                userId="me",
                q=f"is:unread in:inbox after:{since} -from:noreply -from:no-reply -from:donotreply -from:notifications",
                maxResults=10
            ).execute()

            messages = results.get("messages", [])
            new_messages = [
                m for m in messages
                if m["id"] not in self.processed_ids
            ]

            if new_messages:
                logger.info(f"Found {len(new_messages)} new email(s)")

            return new_messages

        except Exception as e:
            logger.error(f"Error checking Gmail: {e}")
            return []

    def create_action_file(self, message) -> Path:
        """Fetch email details and create action file in Needs_Action/."""
        try:
            msg = self.service.users().messages().get(
                userId="me",
                id=message["id"],
                format="full"
            ).execute()

            # Extract headers
            headers = {}
            for h in msg.get("payload", {}).get("headers", []):
                headers[h["name"]] = h["value"]

            sender = headers.get("From", "Unknown")
            subject = headers.get("Subject", "No Subject")
            date = headers.get("Date", datetime.now().isoformat())
            snippet = msg.get("snippet", "")

            # Determine priority based on keywords
            priority = self._determine_priority(subject, snippet, sender)

            # Create action file
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            safe_subject = "".join(c if c.isalnum() else "_" for c in subject[:30])
            md_path = self.needs_action / f"ACTION_EMAIL_{safe_subject}_{timestamp}.md"

            content = f"""---
type: email
source: gmail
message_id: {message['id']}
from: {sender}
subject: {subject}
received: {datetime.now().isoformat()}
priority: {priority}
status: pending
---

## New Email Received

**From:** {sender}
**Subject:** {subject}
**Received:** {date}
**Priority:** {priority.upper()}

## Email Preview
{snippet}

## Suggested Actions
- [ ] Read full email and understand context
- [ ] Draft a reply (requires approval before sending)
- [ ] Forward to relevant party if needed
- [ ] Archive after processing

"""
            if self.dry_run:
                logger.warning(f"[DRY RUN] Would create: {md_path.name}")
                self.processed_ids.add(message["id"])
                self._save_processed_ids()
                return None

            md_path.write_text(content, encoding="utf-8")
            logger.info(f"Created email action file: {md_path.name}")

            # Mark email as processed
            self.processed_ids.add(message["id"])
            self._save_processed_ids()

            # Log the event
            self._log_email_event(sender, subject, md_path.name)

            return md_path

        except Exception as e:
            logger.error(f"Error creating action file for email {message['id']}: {e}")
            return None

    def _determine_priority(self, subject: str, snippet: str, sender: str) -> str:
        """Determine email priority based on content keywords."""
        text = f"{subject} {snippet}".lower()

        urgent_keywords = ["urgent", "asap", "immediately", "critical", "emergency", "فوری"]
        high_keywords = ["invoice", "payment", "deadline", "important", "meeting", "proposal"]

        if any(kw in text for kw in urgent_keywords):
            return "urgent"
        elif any(kw in text for kw in high_keywords):
            return "high"
        else:
            return "normal"

    def _log_email_event(self, sender: str, subject: str, action_file: str):
        """Log email detection to daily log."""
        import json
        log_entry = {
            "timestamp": datetime.now().isoformat(),
            "action_type": "email_detected",
            "actor": "gmail_watcher",
            "from": sender,
            "subject": subject,
            "action_file": action_file,
            "result": "success"
        }

        log_file = self.logs / f"{datetime.now().strftime('%Y-%m-%d')}.json"
        existing = []
        if log_file.exists():
            try:
                existing = json.loads(log_file.read_text(encoding="utf-8"))
                if not isinstance(existing, list):
                    existing = [existing]
            except Exception:
                existing = []

        existing.append(log_entry)
        log_file.write_text(json.dumps(existing, indent=2), encoding="utf-8")


def main():
    vault_path = os.getenv(
        "VAULT_PATH",
        r"C:\Users\Umer Bhatti\Documents\Hackathons\Hackathon0\AI_Employee_Vault"
    )

    if not TOKEN_PATH.exists():
        print("\nERROR: Not authenticated with Gmail yet!")
        print("Run this first: python gmail_auth.py\n")
        return

    watcher = GmailWatcher(vault_path)
    watcher.run()


if __name__ == "__main__":
    main()
