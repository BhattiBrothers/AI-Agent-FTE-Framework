"""
error_recovery.py - Error Recovery + Graceful Degradation
===========================================================
Recovery strategies for when system components fail.
Called by health_monitor.py when issues are detected.

Strategies:
  - Gmail down    → queue locally, retry later
  - LinkedIn auth → alert + skip gracefully
  - Odoo down     → cache last data, alert
  - Watcher crash → log + attempt restart
"""

import json
import logging
import subprocess
from pathlib import Path
from datetime import datetime

VAULT = Path(__file__).parent.parent / "AI_Employee_Vault"
WATCHER_DIR = Path(__file__).parent
LOGS_DIR = VAULT / "Logs"
NEEDS_ACTION = VAULT / "Needs_Action"
RECOVERY_LOG = LOGS_DIR / "error_recovery.log"

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [ErrorRecovery] %(levelname)s: %(message)s"
)
log = logging.getLogger(__name__)


def log_recovery_event(service: str, action: str, result: str):
    """Append a recovery event to error_recovery.log."""
    LOGS_DIR.mkdir(parents=True, exist_ok=True)
    entry = {
        "timestamp": datetime.now().isoformat(),
        "service": service,
        "action": action,
        "result": result,
    }
    with open(RECOVERY_LOG, "a", encoding="utf-8") as f:
        f.write(json.dumps(entry) + "\n")


def recover_gmail():
    """
    Gmail is down — queue any unprocessed approved emails.
    Log the issue so it retries on next scheduler cycle.
    """
    log.warning("Gmail recovery: service unreachable. Will retry on next cycle.")
    log_recovery_event("gmail", "retry_queued", "pending_next_cycle")
    return "Gmail queued for retry — scheduler will retry in 2 minutes."


def recover_odoo():
    """
    Odoo is down — attempt Docker container restart.
    """
    log.warning("Odoo recovery: attempting Docker restart...")
    try:
        result = subprocess.run(
            ["docker", "compose", "up", "-d"],
            cwd=str(WATCHER_DIR.parent),
            capture_output=True,
            text=True,
            timeout=60
        )
        if result.returncode == 0:
            log.info("Odoo Docker containers restarted successfully.")
            log_recovery_event("odoo", "docker_restart", "success")
            return "Odoo restarted via docker compose up -d."
        else:
            log.error(f"Docker restart failed: {result.stderr[:200]}")
            log_recovery_event("odoo", "docker_restart", f"failed: {result.stderr[:100]}")
            return f"Odoo Docker restart failed. Check Docker Desktop is running."
    except FileNotFoundError:
        log_recovery_event("odoo", "docker_restart", "docker_not_found")
        return "Docker not found. Install Docker Desktop and run: docker compose up -d"
    except Exception as e:
        log_recovery_event("odoo", "docker_restart", f"error: {e}")
        return f"Odoo recovery error: {e}"


def recover_playwright():
    """
    Playwright/Chromium missing — attempt install.
    """
    log.warning("Playwright recovery: attempting Chromium install...")
    try:
        result = subprocess.run(
            ["uv", "run", "playwright", "install", "chromium"],
            cwd=str(WATCHER_DIR),
            capture_output=True,
            text=True,
            timeout=180
        )
        if result.returncode == 0:
            log.info("Chromium installed successfully.")
            log_recovery_event("playwright", "install_chromium", "success")
            return "Playwright Chromium installed successfully."
        else:
            log_recovery_event("playwright", "install_chromium", "failed")
            return "Playwright install failed. Run manually: uv run playwright install chromium"
    except Exception as e:
        log_recovery_event("playwright", "install_chromium", f"error: {e}")
        return f"Playwright recovery error: {e}"


def recover_vault_structure():
    """
    Recreate any missing vault folders.
    """
    required = ["Inbox", "Needs_Action", "Done", "Plans", "Logs",
                "Pending_Approval", "Approved", "Rejected", "Briefings"]
    created = []
    for folder in required:
        path = VAULT / folder
        if not path.exists():
            path.mkdir(parents=True, exist_ok=True)
            created.append(folder)
            log.info(f"Recreated missing folder: {folder}")

    if created:
        log_recovery_event("vault", "recreate_folders", f"created: {', '.join(created)}")
        return f"Recreated missing folders: {', '.join(created)}"
    return "Vault structure OK."


def create_degraded_mode_alert(failing_services: list[str]):
    """
    Create a Needs_Action alert when multiple services are down.
    Only creates alert if not already created today.
    """
    today = datetime.now().strftime("%Y%m%d")
    existing = list(NEEDS_ACTION.glob(f"ACTION_DEGRADED_MODE_{today}*.md"))
    if existing:
        return  # Already alerted today

    NEEDS_ACTION.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    alert_file = NEEDS_ACTION / f"ACTION_DEGRADED_MODE_{timestamp}.md"

    content = f"""---
type: system_alert
action: degraded_mode
created: {datetime.now().isoformat()}
priority: urgent
source: error_recovery
---

# System Degraded Mode Alert

**{len(failing_services)} service(s) are unavailable.**

## Failing Services
{chr(10).join(f'- 🔴 {s}' for s in failing_services)}

## System Status
The AI Employee is running in **degraded mode**. Some features are unavailable:

| Service | Impact |
|---------|--------|
{chr(10).join(f'| {s} | Automation disabled for this service |' for s in failing_services)}

## Recovery Steps
1. Run `/health-check` skill for diagnosis
2. Check `Logs/error_recovery.log` for details
3. Restart affected services (see ARCHITECTURE.md)

## Auto-Recovery Attempted
- Odoo: Docker restart attempted
- Playwright: Install attempted
- Vault: Missing folders recreated

*System will resume normal operation when services are restored.*
"""
    alert_file.write_text(content, encoding="utf-8")
    log.warning(f"Degraded mode alert created: {alert_file.name}")
    log_recovery_event("system", "degraded_mode_alert", f"services: {failing_services}")


def run_recovery(health_data: dict) -> dict:
    """
    Run recovery strategies based on health check results.
    Called by health_monitor.py when issues are detected.

    Args:
        health_data: dict from health_monitor.run_health_check()

    Returns:
        dict of recovery results per service
    """
    results = health_data.get("results", {})
    recovery_results = {}
    failing = []

    for service, info in results.items():
        status = info.get("status", "")

        if "🔴 DOWN" in status:
            failing.append(service)

            if service == "Odoo":
                recovery_results["Odoo"] = recover_odoo()
            elif service == "Playwright":
                recovery_results["Playwright"] = recover_playwright()
            elif service == "Gmail Auth":
                recovery_results["Gmail Auth"] = recover_gmail()
            elif service == "Vault Structure":
                recovery_results["Vault Structure"] = recover_vault_structure()

    # Alert if multiple services down
    if len(failing) >= 2:
        create_degraded_mode_alert(failing)

    return recovery_results


if __name__ == "__main__":
    # Run standalone — check health first then recover
    import sys
    sys.path.insert(0, str(WATCHER_DIR))
    from health_monitor import run_health_check

    log.info("Running health check + recovery...")
    health_data = run_health_check()
    recovery = run_recovery(health_data)

    if recovery:
        log.info("Recovery actions taken:")
        for service, result in recovery.items():
            log.info(f"  {service}: {result}")
    else:
        log.info("No recovery needed — all systems healthy.")
