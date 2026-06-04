"""
Email MCP Server - Silver Tier
Exposes Gmail tools to Claude Code via MCP protocol.

Tools:
  - draft_email(to, subject, body) → creates Gmail draft, saves to Pending_Approval/
  - send_approved_email(draft_id)  → sends a draft that was approved
  - list_drafts()                  → lists current Gmail drafts
"""

import os
import json
import base64
from pathlib import Path
from datetime import datetime
from email.mime.text import MIMEText

from dotenv import load_dotenv
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request
from googleapiclient.discovery import build
from mcp.server.fastmcp import FastMCP

load_dotenv()

# Paths
CREDENTIALS_DIR = Path(os.getenv(
    "CREDENTIALS_DIR",
    r"C:\Users\Umer Bhatti\Documents\Hackathons\Hackathon0\watcher\credentials"
))
VAULT_PATH = Path(os.getenv(
    "VAULT_PATH",
    r"C:\Users\Umer Bhatti\Documents\Hackathons\Hackathon0\AI_Employee_Vault"
))
PENDING_APPROVAL = VAULT_PATH / "Pending_Approval"
LOGS = VAULT_PATH / "Logs"

TOKEN_PATH = CREDENTIALS_DIR / "token.json"
CREDENTIALS_PATH = CREDENTIALS_DIR / "credentials.json"

SCOPES = [
    "https://www.googleapis.com/auth/gmail.readonly",
    "https://www.googleapis.com/auth/gmail.modify",
    "https://www.googleapis.com/auth/gmail.compose",
    "https://www.googleapis.com/auth/gmail.send",
]

mcp = FastMCP("email-mcp")


def _get_gmail_service():
    """Load credentials and return Gmail API service."""
    if not TOKEN_PATH.exists():
        raise RuntimeError(f"No token found at {TOKEN_PATH}. Run gmail_auth.py first.")

    creds = Credentials.from_authorized_user_file(str(TOKEN_PATH), SCOPES)

    if creds.expired and creds.refresh_token:
        creds.refresh(Request())
        TOKEN_PATH.write_text(creds.to_json(), encoding="utf-8")

    return build("gmail", "v1", credentials=creds)


def _log_event(entry: dict):
    """Append to daily log."""
    LOGS.mkdir(parents=True, exist_ok=True)
    log_file = LOGS / f"{datetime.now().strftime('%Y-%m-%d')}.json"
    existing = []
    if log_file.exists():
        try:
            existing = json.loads(log_file.read_text(encoding="utf-8"))
            if not isinstance(existing, list):
                existing = [existing]
        except Exception:
            existing = []
    existing.append(entry)
    log_file.write_text(json.dumps(existing, indent=2), encoding="utf-8")


@mcp.tool()
def draft_email(to: str, subject: str, body: str) -> str:
    """
    Create a Gmail draft AND save an approval request to Pending_Approval/.
    The email will NOT be sent until send_approved_email() is called.

    Args:
        to: Recipient email address
        subject: Email subject line
        body: Email body text

    Returns:
        Draft ID and path to approval file
    """
    service = _get_gmail_service()

    # Create Gmail draft
    message = MIMEText(body)
    message["to"] = to
    message["subject"] = subject
    raw = base64.urlsafe_b64encode(message.as_bytes()).decode()

    draft = service.users().drafts().create(
        userId="me",
        body={"message": {"raw": raw}}
    ).execute()

    draft_id = draft["id"]

    # Save approval request to vault
    PENDING_APPROVAL.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    safe_subject = "".join(c if c.isalnum() else "_" for c in subject[:30])
    approval_path = PENDING_APPROVAL / f"APPROVAL_EMAIL_{safe_subject}_{timestamp}.md"

    content = f"""---
type: approval_request
action: send_email
draft_id: {draft_id}
to: {to}
subject: {subject}
created: {datetime.now().isoformat()}
status: pending
---

## Email Draft - Awaiting Approval

**To:** {to}
**Subject:** {subject}
**Created:** {datetime.now().isoformat()}

## Email Body

{body}

---

## To SEND this email
1. Move this file to /Approved folder
2. Run the skill: `/send-approved-emails`
   OR call MCP tool: `send_approved_email("{draft_id}")`

## To REJECT
Move this file to /Rejected folder.

"""
    approval_path.write_text(content, encoding="utf-8")

    _log_event({
        "timestamp": datetime.now().isoformat(),
        "action_type": "email_draft_created",
        "actor": "email_mcp",
        "to": to,
        "subject": subject,
        "draft_id": draft_id,
        "approval_file": approval_path.name,
        "result": "success"
    })

    return f"Draft created (ID: {draft_id}). Approval request saved: {approval_path.name}"


@mcp.tool()
def send_approved_email(draft_id: str) -> str:
    """
    Send a Gmail draft that has been approved by the human.
    Only call this after the human has approved the email.

    Args:
        draft_id: The Gmail draft ID to send

    Returns:
        Success message with sent message ID
    """
    service = _get_gmail_service()

    result = service.users().drafts().send(
        userId="me",
        body={"id": draft_id}
    ).execute()

    message_id = result.get("id", "unknown")

    _log_event({
        "timestamp": datetime.now().isoformat(),
        "action_type": "email_sent",
        "actor": "email_mcp",
        "draft_id": draft_id,
        "message_id": message_id,
        "result": "success"
    })

    return f"Email sent successfully. Message ID: {message_id}"


@mcp.tool()
def list_drafts() -> str:
    """
    List current Gmail drafts.

    Returns:
        JSON list of drafts with id, subject, and snippet
    """
    service = _get_gmail_service()

    result = service.users().drafts().list(userId="me", maxResults=10).execute()
    drafts = result.get("drafts", [])

    if not drafts:
        return "No drafts found."

    draft_list = []
    for d in drafts:
        detail = service.users().drafts().get(
            userId="me", id=d["id"], format="metadata"
        ).execute()
        headers = detail.get("message", {}).get("payload", {}).get("headers", [])
        subject = next((h["value"] for h in headers if h["name"] == "Subject"), "(no subject)")
        draft_list.append({
            "id": d["id"],
            "subject": subject
        })

    return json.dumps(draft_list, indent=2)


if __name__ == "__main__":
    mcp.run()
