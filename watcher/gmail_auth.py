"""
gmail_auth.py - One-time Gmail OAuth2 Authentication Setup

Run this ONCE to generate token.json.
After that, gmail_watcher.py uses token.json automatically.

Usage:
    python gmail_auth.py

    Or with UV:
    uv run python gmail_auth.py
"""

import os
from pathlib import Path
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request

# Gmail read-only scope (safe - cannot send or delete)
SCOPES = [
    "https://www.googleapis.com/auth/gmail.readonly",
    "https://www.googleapis.com/auth/gmail.modify",  # needed to mark as read
]

CREDENTIALS_PATH = Path(__file__).parent / "credentials" / "credentials.json"
TOKEN_PATH = Path(__file__).parent / "credentials" / "token.json"


def authenticate():
    creds = None

    # Check if token already exists
    if TOKEN_PATH.exists():
        creds = Credentials.from_authorized_user_file(str(TOKEN_PATH), SCOPES)

    # If no valid token, do OAuth flow
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            print("Refreshing expired token...")
            creds.refresh(Request())
        else:
            if not CREDENTIALS_PATH.exists():
                print(f"\nERROR: credentials.json not found!")
                print(f"Expected at: {CREDENTIALS_PATH}")
                print("\nSteps to fix:")
                print("1. Go to console.cloud.google.com")
                print("2. APIs & Services → Credentials")
                print("3. Download your OAuth2 credentials")
                print(f"4. Save as: {CREDENTIALS_PATH}")
                return None

            print("\nOpening browser for Google login...")
            print("Login with the Gmail account you want to monitor.\n")

            flow = InstalledAppFlow.from_client_secrets_file(
                str(CREDENTIALS_PATH), SCOPES
            )
            creds = flow.run_local_server(port=0)

        # Save token for future use
        TOKEN_PATH.write_text(creds.to_json())
        print(f"\nToken saved to: {TOKEN_PATH}")

    print("\nAuthentication successful!")
    print("You can now run: python gmail_watcher.py")
    return creds


if __name__ == "__main__":
    authenticate()
