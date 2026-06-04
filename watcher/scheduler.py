"""
Scheduler - Gold Tier
Master scheduler that runs all watchers on a schedule.

Schedule:
  - Gmail check:       every 2 minutes
  - LinkedIn check:    every 30 minutes
  - Facebook check:    every 30 minutes
  - Twitter check:     every 30 minutes
  - Health monitor:    every 60 minutes
  - Dashboard refresh: every 15 minutes
  - Morning briefing:  daily at 8:00 AM (creates briefing file for Claude)
  - Weekly audit:      Sunday at 9:00 PM (creates audit task for Claude)
"""

import sys
import time
import threading
import subprocess
from pathlib import Path
from datetime import datetime, time as dtime

from loguru import logger
from dotenv import load_dotenv

load_dotenv()

WATCHER_DIR = Path(__file__).parent
VAULT_PATH = WATCHER_DIR.parent / "AI_Employee_Vault"
NEEDS_ACTION = VAULT_PATH / "Needs_Action"
LOGS = VAULT_PATH / "Logs"

# Configure logging
logger.remove()
logger.add(sys.stderr, level="INFO", format="{time:HH:mm:ss} | {level} | {message}")
logger.add(
    LOGS / "scheduler_{time:YYYY-MM-DD}.log",
    rotation="1 day",
    retention="7 days",
    level="INFO"
)

# Track last run times
last_run = {
    "gmail": None,
    "linkedin": None,
    "facebook": None,
    "twitter": None,
    "health": None,
    "dashboard": None,
    "briefing": None,
    "audit": None,
}

# Intervals in seconds
INTERVALS = {
    "gmail": 2 * 60,        # 2 minutes
    "linkedin": 30 * 60,    # 30 minutes
    "facebook": 30 * 60,    # 30 minutes
    "twitter": 30 * 60,     # 30 minutes
    "health": 60 * 60,      # 60 minutes
    "dashboard": 15 * 60,   # 15 minutes
}


def run_gmail():
    """Run Gmail watcher once — import directly."""
    try:
        logger.info("Running Gmail watcher...")
        import sys as _sys
        if str(WATCHER_DIR) not in _sys.path:
            _sys.path.insert(0, str(WATCHER_DIR))
        from gmail_watcher import GmailWatcher
        watcher = GmailWatcher(vault_path=str(VAULT_PATH))
        watcher.check_for_updates()
        logger.info("Gmail check complete")
    except Exception as e:
        logger.error(f"Gmail watcher error: {e}")


def run_linkedin():
    """Check LinkedIn messages."""
    try:
        logger.info("Running LinkedIn check...")
        result = subprocess.run(
            ["uv", "run", "python", str(WATCHER_DIR / "linkedin_watcher.py")],
            cwd=str(WATCHER_DIR),
            capture_output=True,
            text=True,
            timeout=120
        )
        if result.returncode == 0:
            logger.info("LinkedIn check complete")
        else:
            logger.warning(f"LinkedIn watcher stderr: {result.stderr[:200]}")
    except subprocess.TimeoutExpired:
        logger.warning("LinkedIn watcher timed out")
    except Exception as e:
        logger.error(f"LinkedIn watcher error: {e}")


def run_health_check():
    """Run system health monitor."""
    try:
        logger.info("Running health monitor...")
        result = subprocess.run(
            ["uv", "run", "python", str(WATCHER_DIR / "health_monitor.py"), "--quiet"],
            cwd=str(WATCHER_DIR),
            capture_output=True,
            text=True,
            timeout=60
        )
        if result.returncode == 0:
            logger.info("Health check complete")
        else:
            logger.warning(f"Health monitor stderr: {result.stderr[:200]}")
        if result.stdout:
            logger.info(f"Health: {result.stdout.strip()[:200]}")
    except subprocess.TimeoutExpired:
        logger.warning("Health monitor timed out")
    except Exception as e:
        logger.error(f"Health monitor error: {e}")


def run_twitter():
    """Check for approved Twitter/X posts."""
    try:
        logger.info("Running Twitter/X check...")
        result = subprocess.run(
            ["uv", "run", "python", str(WATCHER_DIR / "twitter_watcher.py"), "--post-approved"],
            cwd=str(WATCHER_DIR),
            capture_output=True,
            text=True,
            timeout=120
        )
        if result.returncode == 0:
            logger.info("Twitter/X check complete")
        else:
            logger.warning(f"Twitter watcher stderr: {result.stderr[:200]}")
    except subprocess.TimeoutExpired:
        logger.warning("Twitter watcher timed out")
    except Exception as e:
        logger.error(f"Twitter watcher error: {e}")


def run_facebook():
    """Check for approved Facebook/Instagram posts."""
    try:
        logger.info("Running Facebook/Instagram check...")
        result = subprocess.run(
            ["uv", "run", "python", str(WATCHER_DIR / "facebook_watcher.py"), "--post-approved"],
            cwd=str(WATCHER_DIR),
            capture_output=True,
            text=True,
            timeout=120
        )
        if result.returncode == 0:
            logger.info("Facebook/Instagram check complete")
        else:
            logger.warning(f"Facebook watcher stderr: {result.stderr[:200]}")
    except subprocess.TimeoutExpired:
        logger.warning("Facebook watcher timed out")
    except Exception as e:
        logger.error(f"Facebook watcher error: {e}")


def refresh_dashboard():
    """Create a dashboard refresh task."""
    try:
        logger.info("Refreshing dashboard...")
        # Count files in each folder
        counts = {}
        for folder in ["Needs_Action", "Pending_Approval", "Plans", "Done"]:
            path = VAULT_PATH / folder
            if path.exists():
                counts[folder] = len(list(path.glob("*.md")))
            else:
                counts[folder] = 0

        dashboard_path = VAULT_PATH / "Dashboard.md"
        if dashboard_path.exists():
            content = dashboard_path.read_text(encoding="utf-8")
            # Update last refreshed timestamp
            now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            if "**Last Updated:**" in content:
                lines = content.split("\n")
                for i, line in enumerate(lines):
                    if "**Last Updated:**" in line:
                        lines[i] = f"**Last Updated:** {now} (auto-scheduler)"
                        break
                dashboard_path.write_text("\n".join(lines), encoding="utf-8")
        logger.info(f"Dashboard refreshed. Counts: {counts}")
    except Exception as e:
        logger.error(f"Dashboard refresh error: {e}")


def create_briefing_task():
    """Create a morning briefing task in Needs_Action for Claude."""
    try:
        NEEDS_ACTION.mkdir(parents=True, exist_ok=True)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        task_file = NEEDS_ACTION / f"ACTION_BRIEFING_{timestamp}.md"

        content = f"""---
type: scheduled_task
action: ceo_briefing
created: {datetime.now().isoformat()}
priority: normal
source: scheduler
---

## Morning CEO Briefing Request

**Time:** {datetime.now().strftime("%Y-%m-%d %H:%M")}

Yeh scheduled morning CEO briefing request hai.

### Instructions
1. `/ceo-briefing` skill run karo
2. Emails, social media, Odoo accounting sab check karo
3. Briefing `Briefings/CEO_BRIEFING_{datetime.now().strftime('%Y%m%d')}.md` mein save karo
4. Is file ko Done/ mein move karo jab complete ho

"""
        task_file.write_text(content, encoding="utf-8")
        logger.info(f"Morning briefing task created: {task_file.name}")
    except Exception as e:
        logger.error(f"Briefing task creation error: {e}")


def create_weekly_audit_task():
    """Create a weekly audit task in Needs_Action for Claude."""
    try:
        NEEDS_ACTION.mkdir(parents=True, exist_ok=True)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        task_file = NEEDS_ACTION / f"ACTION_WEEKLY_AUDIT_{timestamp}.md"

        content = f"""---
type: scheduled_task
action: weekly_audit
created: {datetime.now().isoformat()}
priority: normal
source: scheduler
---

## Weekly Audit Request

**Week Ending:** {datetime.now().strftime("%Y-%m-%d")}

Yeh scheduled weekly audit request hai.

### Instructions
1. Is hafte ki saari activity review karo (Logs/ folder)
2. Done/ folder mein completed tasks count karo
3. Koi patterns ya improvements identify karo
4. Summary report `Briefings/WEEKLY_AUDIT_{datetime.now().strftime('%Y-%m-%d')}.md` mein save karo

"""
        task_file.write_text(content, encoding="utf-8")
        logger.info(f"Weekly audit task created: {task_file.name}")
    except Exception as e:
        logger.error(f"Weekly audit task creation error: {e}")


def should_run(task: str, interval: int) -> bool:
    """Check if enough time has passed since last run."""
    if last_run[task] is None:
        return True
    elapsed = (datetime.now() - last_run[task]).total_seconds()
    return elapsed >= interval


def is_time(target: dtime) -> bool:
    """Check if current time matches target (within 1 minute window)."""
    now = datetime.now()
    current = dtime(now.hour, now.minute)
    target_end = dtime(target.hour, target.minute + 1) if target.minute < 59 else target
    return target <= current <= target_end


def main_loop():
    """Main scheduler loop."""
    logger.info("Scheduler started. Press Ctrl+C to stop.")
    logger.info(f"Gmail: every 2 min | LinkedIn/Facebook/Twitter: every 30 min | Dashboard: every 15 min")

    # Run everything once at startup
    run_gmail()
    last_run["gmail"] = datetime.now()

    run_health_check()
    last_run["health"] = datetime.now()

    refresh_dashboard()
    last_run["dashboard"] = datetime.now()

    briefing_done_today = False
    audit_done_this_week = False

    while True:
        try:
            now = datetime.now()

            # Reset daily/weekly flags
            if now.hour == 0 and now.minute == 0:
                briefing_done_today = False
            if now.weekday() == 0 and now.hour == 0:
                audit_done_this_week = False

            # Gmail — every 2 minutes
            if should_run("gmail", INTERVALS["gmail"]):
                threading.Thread(target=run_gmail, daemon=True).start()
                last_run["gmail"] = now

            # LinkedIn — every 30 minutes
            if should_run("linkedin", INTERVALS["linkedin"]):
                threading.Thread(target=run_linkedin, daemon=True).start()
                last_run["linkedin"] = now

            # Facebook/Instagram — every 30 minutes
            if should_run("facebook", INTERVALS["facebook"]):
                threading.Thread(target=run_facebook, daemon=True).start()
                last_run["facebook"] = now

            # Twitter/X — every 30 minutes
            if should_run("twitter", INTERVALS["twitter"]):
                threading.Thread(target=run_twitter, daemon=True).start()
                last_run["twitter"] = now

            # Health monitor — every 60 minutes
            if should_run("health", INTERVALS["health"]):
                threading.Thread(target=run_health_check, daemon=True).start()
                last_run["health"] = now

            # Dashboard — every 15 minutes
            if should_run("dashboard", INTERVALS["dashboard"]):
                refresh_dashboard()
                last_run["dashboard"] = now

            # Morning briefing — daily at 8:00 AM
            if is_time(dtime(8, 0)) and not briefing_done_today:
                create_briefing_task()
                briefing_done_today = True
                last_run["briefing"] = now

            # Weekly audit — Sunday at 9:00 PM
            if now.weekday() == 6 and is_time(dtime(21, 0)) and not audit_done_this_week:
                create_weekly_audit_task()
                audit_done_this_week = True
                last_run["audit"] = now

            time.sleep(60)  # Check every minute

        except KeyboardInterrupt:
            logger.info("Scheduler stopped by user.")
            break
        except Exception as e:
            logger.error(f"Scheduler loop error: {e}")
            time.sleep(60)


if __name__ == "__main__":
    main_loop()
