"""
post_write_hook.py - Runs after Claude writes any file to the vault.

Triggered by: PostToolUse hook (Write, Edit tools)
Purpose:
  - Log every file write to daily audit log
  - Update Dashboard.md counts automatically

Usage: Called automatically by Claude Code hooks system.
Input: JSON via stdin with tool_name and tool_input
"""

import sys
import json
import os
from datetime import datetime
from pathlib import Path

VAULT_PATH = Path(__file__).parent.parent.parent  # AI_Employee_Vault/


def count_files(folder: Path) -> int:
    """Count non-hidden files in a folder."""
    if not folder.exists():
        return 0
    return len([f for f in folder.iterdir() if f.is_file() and not f.name.startswith(".")])


def append_log(entry: dict):
    """Append entry to today's log file."""
    log_dir = VAULT_PATH / "Logs"
    log_dir.mkdir(exist_ok=True)
    log_file = log_dir / f"{datetime.now().strftime('%Y-%m-%d')}.json"

    existing = []
    if log_file.exists():
        try:
            existing = json.loads(log_file.read_text(encoding="utf-8"))
            if not isinstance(existing, list):
                existing = [existing]
        except (json.JSONDecodeError, Exception):
            existing = []

    existing.append(entry)
    log_file.write_text(json.dumps(existing, indent=2), encoding="utf-8")


def update_dashboard_counts():
    """Refresh inbox summary counts in Dashboard.md."""
    dashboard = VAULT_PATH / "Dashboard.md"
    if not dashboard.exists():
        return

    needs_action = count_files(VAULT_PATH / "Needs_Action")
    pending_approval = count_files(VAULT_PATH / "Pending_Approval")
    plans = count_files(VAULT_PATH / "Plans")
    done = count_files(VAULT_PATH / "Done")

    content = dashboard.read_text(encoding="utf-8")

    # Replace the counts table
    import re
    new_table = (
        "## Inbox Summary\n"
        "| Folder | Count |\n"
        "|--------|-------|\n"
        f"| Needs_Action | {needs_action} |\n"
        f"| Pending_Approval | {pending_approval} |\n"
        f"| Plans (Active) | {plans} |\n"
        f"| Done (Total) | {done} |\n"
    )

    content = re.sub(
        r"## Inbox Summary.*?(?=\n---|\n##)",
        new_table,
        content,
        flags=re.DOTALL
    )

    # Update timestamp
    now = datetime.now().strftime("%Y-%m-%d %H:%M PKT")
    content = re.sub(
        r"last_updated:.*",
        f"last_updated: {now}",
        content
    )

    dashboard.write_text(content, encoding="utf-8")


def main():
    try:
        # Read hook input from stdin
        hook_input = json.loads(sys.stdin.read())
        tool_name = hook_input.get("tool_name", "unknown")
        tool_input = hook_input.get("tool_input", {})
        file_path = tool_input.get("file_path", tool_input.get("path", "unknown"))

        # Only act on vault files
        if str(VAULT_PATH) not in str(file_path):
            return

        # Skip if writing to Dashboard or Logs (avoid infinite loop)
        if "Dashboard.md" in str(file_path) or "/Logs/" in str(file_path):
            return

        # Log the write
        append_log({
            "timestamp": datetime.now().isoformat(),
            "action_type": f"tool_{tool_name.lower()}",
            "actor": "claude_code",
            "file": str(file_path),
            "result": "success"
        })

        # Update dashboard counts
        update_dashboard_counts()

    except Exception as e:
        # Hooks must never crash Claude Code
        sys.stderr.write(f"Hook error (non-fatal): {e}\n")


if __name__ == "__main__":
    main()
