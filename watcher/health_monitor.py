"""
health_monitor.py - System Health Monitor
==========================================
Checks all services and components of the AI Employee system.
Creates alerts in Needs_Action/ if something is down.

Usage:
    uv run python health_monitor.py          # full check + report
    uv run python health_monitor.py --quiet  # only log if issues found
"""

import sys
import json
import argparse
import subprocess
from pathlib import Path
from datetime import datetime

# --- Paths ---
BASE = Path(__file__).parent.parent
VAULT = BASE / "AI_Employee_Vault"
WATCHER_DIR = BASE / "watcher"
LOGS_DIR = VAULT / "Logs"
NEEDS_ACTION = VAULT / "Needs_Action"
CREDS_DIR = WATCHER_DIR / "credentials"

# --- Service check results ---
STATUS_OK = "✅ OK"
STATUS_WARN = "⚠️ WARN"
STATUS_DOWN = "🔴 DOWN"


def check_odoo() -> tuple[str, str]:
    """Check if Odoo is reachable at localhost:8069."""
    try:
        import httpx
        resp = httpx.get("http://localhost:8069/web/health", timeout=5)
        if resp.status_code == 200:
            return STATUS_OK, "Odoo running at localhost:8069"
        return STATUS_WARN, f"Odoo responded with status {resp.status_code}"
    except ImportError:
        # Try without httpx
        try:
            import urllib.request
            urllib.request.urlopen("http://localhost:8069", timeout=5)
            return STATUS_OK, "Odoo running at localhost:8069"
        except Exception as e:
            return STATUS_DOWN, f"Odoo not reachable: {e}"
    except Exception as e:
        return STATUS_DOWN, f"Odoo not reachable: {e}"


def check_docker() -> tuple[str, str]:
    """Check if Docker is running."""
    try:
        result = subprocess.run(
            ["docker", "ps", "--filter", "name=odoo", "--format", "{{.Names}}"],
            capture_output=True, text=True, timeout=10
        )
        if result.returncode == 0:
            containers = result.stdout.strip().splitlines()
            running = [c for c in containers if c]
            if running:
                return STATUS_OK, f"Docker containers running: {', '.join(running)}"
            return STATUS_WARN, "Docker running but no Odoo containers found. Run: docker compose up -d"
        return STATUS_DOWN, "Docker not running or not installed"
    except FileNotFoundError:
        return STATUS_WARN, "Docker not found in PATH"
    except Exception as e:
        return STATUS_DOWN, f"Docker check failed: {e}"


def check_gmail_credentials() -> tuple[str, str]:
    """Check if Gmail credentials exist and token is present."""
    token_file = CREDS_DIR / "token.json"
    creds_file = CREDS_DIR / "credentials.json"

    if not creds_file.exists():
        return STATUS_DOWN, "Gmail credentials.json missing — OAuth not configured"
    if not token_file.exists():
        return STATUS_WARN, "Gmail token.json missing — need to run gmail_watcher.py once to authenticate"

    try:
        token = json.loads(token_file.read_text(encoding="utf-8"))
        if token.get("token"):
            return STATUS_OK, "Gmail credentials valid"
        return STATUS_WARN, "Gmail token may be expired"
    except Exception as e:
        return STATUS_WARN, f"Gmail token unreadable: {e}"


def check_linkedin_credentials() -> tuple[str, str]:
    """Check if LinkedIn session cookies exist."""
    cookie_files = list(CREDS_DIR.glob("linkedin_*.json")) + list(CREDS_DIR.glob("linkedin_cookies*"))
    if not cookie_files:
        return STATUS_WARN, "No LinkedIn session cookies found — manual login may be required"
    return STATUS_OK, f"LinkedIn credentials found: {cookie_files[0].name}"


def check_facebook_credentials() -> tuple[str, str]:
    fb_creds = CREDS_DIR / "facebook_credentials.json"
    if not fb_creds.exists():
        return STATUS_WARN, "facebook_credentials.json not configured (optional)"
    return STATUS_OK, "Facebook credentials configured"


def check_twitter_credentials() -> tuple[str, str]:
    tw_creds = CREDS_DIR / "twitter_credentials.json"
    if not tw_creds.exists():
        return STATUS_WARN, "twitter_credentials.json not configured (optional)"
    return STATUS_OK, "Twitter credentials configured"


def check_playwright() -> tuple[str, str]:
    """Check if Playwright and Chromium are installed."""
    try:
        from playwright.sync_api import sync_playwright
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            browser.close()
        return STATUS_OK, "Playwright + Chromium installed"
    except ImportError:
        return STATUS_DOWN, "Playwright not installed. Run: uv add playwright && uv run playwright install chromium"
    except Exception as e:
        return STATUS_DOWN, f"Playwright/Chromium issue: {e}"


def check_vault_structure() -> tuple[str, str]:
    """Check all required vault folders exist."""
    required = ["Inbox", "Needs_Action", "Done", "Plans", "Logs",
                "Pending_Approval", "Approved", "Rejected", "Briefings"]
    missing = [f for f in required if not (VAULT / f).exists()]
    if missing:
        # Create missing folders
        for f in missing:
            (VAULT / f).mkdir(parents=True, exist_ok=True)
        return STATUS_WARN, f"Created missing folders: {', '.join(missing)}"
    return STATUS_OK, "All vault folders present"


def check_mcp_servers() -> tuple[str, str]:
    """Check MCP server files exist."""
    servers = {
        "email-mcp": BASE / "mcp-servers" / "email-mcp" / "server.py",
        "odoo-mcp": BASE / "mcp-servers" / "odoo-mcp" / "server.py",
    }
    missing = [name for name, path in servers.items() if not path.exists()]
    if missing:
        return STATUS_WARN, f"MCP server files missing: {', '.join(missing)}"
    return STATUS_OK, "Email MCP + Odoo MCP server files present"


def check_hooks() -> tuple[str, str]:
    """Check Claude Code hooks are configured."""
    settings = VAULT / ".claude" / "settings.json"
    if not settings.exists():
        return STATUS_WARN, "Claude Code settings.json missing"
    try:
        config = json.loads(settings.read_text(encoding="utf-8"))
        hooks = config.get("hooks", {})
        has_stop = "Stop" in hooks
        has_post = "PostToolUse" in hooks
        if has_stop and has_post:
            return STATUS_OK, "Stop hook + PostToolUse hook configured"
        missing = []
        if not has_stop:
            missing.append("Stop hook")
        if not has_post:
            missing.append("PostToolUse hook")
        return STATUS_WARN, f"Missing hooks: {', '.join(missing)}"
    except Exception as e:
        return STATUS_WARN, f"Could not read settings.json: {e}"


def check_scheduler_task() -> tuple[str, str]:
    """Check Windows Task Scheduler has the AI Employee task."""
    try:
        result = subprocess.run(
            ["schtasks", "/query", "/tn", "AIEmployee_Scheduler", "/fo", "LIST"],
            capture_output=True, text=True, timeout=10
        )
        if result.returncode == 0:
            if "Running" in result.stdout or "Ready" in result.stdout:
                return STATUS_OK, "Windows Task Scheduler: AIEmployee_Scheduler active"
            return STATUS_WARN, f"Task exists but status unclear"
        return STATUS_WARN, "AIEmployee_Scheduler not found in Task Scheduler"
    except Exception as e:
        return STATUS_WARN, f"Could not check Task Scheduler: {e}"


# ---------------------------------------------------------------------------
# Main health check
# ---------------------------------------------------------------------------

def run_health_check(quiet: bool = False) -> dict:
    """Run all checks and return results."""
    checks = [
        ("Vault Structure", check_vault_structure),
        ("Claude Hooks", check_hooks),
        ("MCP Servers", check_mcp_servers),
        ("Gmail Auth", check_gmail_credentials),
        ("LinkedIn Auth", check_linkedin_credentials),
        ("Facebook Auth", check_facebook_credentials),
        ("Twitter Auth", check_twitter_credentials),
        ("Playwright", check_playwright),
        ("Docker", check_docker),
        ("Odoo", check_odoo),
        ("Task Scheduler", check_scheduler_task),
    ]

    results = {}
    issues = []

    for name, check_fn in checks:
        try:
            status, message = check_fn()
        except Exception as e:
            status, message = STATUS_DOWN, f"Check crashed: {e}"

        results[name] = {"status": status, "message": message}

        if STATUS_DOWN in status:
            issues.append(f"🔴 {name}: {message}")
        elif STATUS_WARN in status:
            issues.append(f"⚠️ {name}: {message}")

    return {"results": results, "issues": issues}


def write_health_report(data: dict) -> Path:
    """Write health report to Logs/."""
    LOGS_DIR.mkdir(parents=True, exist_ok=True)
    now = datetime.now()
    report_path = LOGS_DIR / f"HEALTH_{now.strftime('%Y%m%d_%H%M%S')}.md"

    results = data["results"]
    issues = data["issues"]

    ok_count = sum(1 for r in results.values() if STATUS_OK in r["status"])
    warn_count = sum(1 for r in results.values() if STATUS_WARN in r["status"])
    down_count = sum(1 for r in results.values() if STATUS_DOWN in r["status"])

    overall = STATUS_OK if down_count == 0 and warn_count == 0 else \
              STATUS_WARN if down_count == 0 else STATUS_DOWN

    lines = [
        f"# System Health Report",
        f"**Generated:** {now.strftime('%Y-%m-%d %H:%M:%S')}",
        f"**Overall:** {overall}",
        f"",
        f"| Status | Count |",
        f"|--------|-------|",
        f"| ✅ OK | {ok_count} |",
        f"| ⚠️ Warning | {warn_count} |",
        f"| 🔴 Down | {down_count} |",
        f"",
        f"## Service Status",
        f"",
    ]

    for name, info in results.items():
        lines.append(f"**{name}:** {info['status']}")
        lines.append(f"- {info['message']}")
        lines.append("")

    if issues:
        lines.append("## Issues Requiring Attention")
        lines.append("")
        for issue in issues:
            lines.append(f"- {issue}")

    report_path.write_text("\n".join(lines), encoding="utf-8")
    return report_path


def create_alert_if_critical(data: dict):
    """Create Needs_Action file if critical services are down."""
    down_items = [
        (name, info["message"])
        for name, info in data["results"].items()
        if STATUS_DOWN in info["status"]
    ]

    if not down_items:
        return

    NEEDS_ACTION.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    alert_file = NEEDS_ACTION / f"ACTION_HEALTH_ALERT_{timestamp}.md"

    lines = [
        "---",
        "type: health_alert",
        f"created: {datetime.now().isoformat()}",
        "priority: urgent",
        "source: health_monitor",
        "---",
        "",
        "# System Health Alert",
        "",
        f"**{len(down_items)} critical service(s) are DOWN.**",
        "",
        "## Down Services",
        "",
    ]
    for name, msg in down_items:
        lines.append(f"- 🔴 **{name}:** {msg}")

    lines += [
        "",
        "## Recommended Actions",
        "",
        "1. Run `/health-check` skill for full diagnosis",
        "2. Check Docker: `docker compose up -d`",
        "3. Check logs in `Logs/HEALTH_*.md`",
    ]

    alert_file.write_text("\n".join(lines), encoding="utf-8")
    print(f"[HealthMonitor] Alert created: {alert_file.name}")


def main():
    parser = argparse.ArgumentParser(description="AI Employee Health Monitor")
    parser.add_argument("--quiet", action="store_true", help="Only output if issues found")
    parser.add_argument("--recover", action="store_true", help="Attempt auto-recovery for down services")
    args = parser.parse_args()

    print(f"[HealthMonitor] Running health check at {datetime.now().strftime('%H:%M:%S')}...")
    data = run_health_check(quiet=args.quiet)

    # Print to console
    results = data["results"]
    issues = data["issues"]

    if not args.quiet or issues:
        for name, info in results.items():
            print(f"  {info['status']} {name}: {info['message']}")

    # Write report
    report_path = write_health_report(data)
    print(f"[HealthMonitor] Report saved: {report_path.name}")

    # Create alert if critical
    create_alert_if_critical(data)

    # Auto-recovery if requested or if critical services are down
    down_count = sum(1 for r in results.values() if STATUS_DOWN in r["status"])
    if args.recover or down_count > 0:
        try:
            from error_recovery import run_recovery
            recovery_results = run_recovery(data)
            if recovery_results:
                print(f"\n[HealthMonitor] Recovery actions taken:")
                for service, result in recovery_results.items():
                    print(f"  {service}: {result}")
        except ImportError:
            pass  # error_recovery.py not available

    if issues:
        print(f"\n[HealthMonitor] {len(issues)} issue(s) found:")
        for issue in issues:
            print(f"  {issue}")
    else:
        print("[HealthMonitor] All systems healthy!")


if __name__ == "__main__":
    main()
