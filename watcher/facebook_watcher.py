"""
facebook_watcher.py - Facebook/Instagram Post Publisher
========================================================
Watches Approved/ for FACEBOOK_POST_*.md and INSTAGRAM_POST_*.md files.
Uses Playwright to publish posts via browser automation.

Usage:
    uv run python facebook_watcher.py          # run watcher loop
    uv run python facebook_watcher.py --post-approved  # process approved posts now
"""

import os
import sys
import time
import json
import logging
import argparse
import subprocess
from pathlib import Path
from datetime import datetime

# --- Paths ---
VAULT = Path(__file__).parent.parent / "AI_Employee_Vault"
APPROVED_DIR = VAULT / "Approved"
DONE_DIR = VAULT / "Done"
LOGS_DIR = VAULT / "Logs"
CREDS_FILE = Path(__file__).parent / "credentials" / "facebook_credentials.json"

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [FacebookWatcher] %(levelname)s: %(message)s"
)
log = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Credential helpers
# ---------------------------------------------------------------------------

def load_credentials():
    """Load Facebook credentials from credentials/facebook_credentials.json."""
    if not CREDS_FILE.exists():
        log.error(f"Credentials file not found: {CREDS_FILE}")
        log.info("Create watcher/credentials/facebook_credentials.json with:")
        log.info('  {"email": "your@email.com", "password": "yourpassword"}')
        return None
    return json.loads(CREDS_FILE.read_text(encoding="utf-8"))


# ---------------------------------------------------------------------------
# Content extraction
# ---------------------------------------------------------------------------

def extract_post_content(md_file: Path) -> tuple[str, str]:
    """
    Extract post type and content from approval file.
    Returns (platform, post_text) where platform is 'facebook' or 'instagram'.
    """
    filename = md_file.name.lower()
    if "instagram" in filename:
        platform = "instagram"
    else:
        platform = "facebook"

    lines = md_file.read_text(encoding="utf-8").splitlines()
    post_text = ""
    in_content = False
    skip_block = False

    for line in lines:
        # Skip frontmatter
        if line.strip() == "---":
            in_content = not in_content
            if not in_content and post_text:
                break
            continue

        # Skip placeholder blocks
        if line.startswith("*(Claude") or line.startswith("**[CLAUDE"):
            skip_block = True
        if skip_block:
            if line.endswith(")*") or line.endswith("]**"):
                skip_block = False
            continue

        # Skip metadata headers
        if line.startswith("#") or line.startswith("**Platform:**") or \
           line.startswith("**Scheduled") or line.startswith("**Tags:") or \
           line.startswith("**Status:"):
            continue

        post_text += line + "\n"

    return platform, post_text.strip()


# ---------------------------------------------------------------------------
# Facebook post publisher
# ---------------------------------------------------------------------------

def publish_facebook_post(post_text: str, creds: dict) -> bool:
    """Publish a post to Facebook using Playwright."""
    try:
        from playwright.sync_api import sync_playwright, TimeoutError as PWTimeout
    except ImportError:
        log.error("Playwright not installed. Run: uv add playwright && uv run playwright install chromium")
        return False

    log.info(f"Publishing Facebook post ({len(post_text)} chars)...")

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False, slow_mo=500)
        context = browser.new_context(viewport={"width": 1280, "height": 800})
        page = context.new_page()

        try:
            # --- Login ---
            log.info("Navigating to Facebook...")
            page.goto("https://www.facebook.com/", timeout=30000)
            page.wait_for_timeout(2000)

            # Check if already logged in
            if "login" in page.url.lower() or page.query_selector("#email"):
                log.info("Logging in to Facebook...")
                page.fill("#email", creds["email"])
                page.fill("#pass", creds["password"])
                page.click("[name='login']")
                page.wait_for_timeout(5000)

                # Handle 2FA / checkpoint if needed
                if "checkpoint" in page.url or "two_step" in page.url:
                    log.warning("Facebook 2FA/checkpoint detected — manual intervention needed")
                    page.wait_for_timeout(30000)  # Give user 30s to handle it

            log.info("Logged in. Opening post composer...")
            page.wait_for_timeout(2000)

            # --- Open "What's on your mind?" composer ---
            # Try multiple selectors for the composer
            composer_selectors = [
                "[aria-label=\"What's on your mind?\"]",
                "div[role='button']:has-text(\"What's on your mind\")",
                "span:has-text(\"What's on your mind\")",
            ]
            composer_opened = False
            for sel in composer_selectors:
                try:
                    btn = page.wait_for_selector(sel, timeout=5000)
                    if btn:
                        btn.click()
                        composer_opened = True
                        log.info("Composer opened via selector: " + sel)
                        break
                except PWTimeout:
                    continue

            if not composer_opened:
                log.error("Could not find Facebook post composer. UI may have changed.")
                browser.close()
                return False

            page.wait_for_timeout(2000)

            # --- Type post content via clipboard ---
            log.info("Pasting post content via clipboard...")
            tmp = Path(__file__).parent / "tmp_fb_post.txt"
            tmp.write_text(post_text, encoding="utf-8")
            subprocess.run(
                ['powershell', '-command', f"Get-Content -Path '{tmp}' -Raw | Set-Clipboard"],
                check=True
            )
            tmp.unlink(missing_ok=True)

            # Click the text area in the modal
            modal_text_selectors = [
                "div[contenteditable='true'][role='textbox']",
                "div[data-lexical-editor='true']",
                "div[aria-label=\"What's on your mind?\"]",
            ]
            for sel in modal_text_selectors:
                try:
                    editor = page.wait_for_selector(sel, timeout=5000)
                    if editor:
                        editor.click()
                        break
                except PWTimeout:
                    continue

            page.wait_for_timeout(500)
            page.keyboard.press("Control+v")
            page.wait_for_timeout(2000)

            # --- Click Post button ---
            log.info("Clicking Post button...")
            post_btn_selectors = [
                "div[aria-label='Post']",
                "button:has-text('Post')",
                "[data-testid='react-composer-post-button']",
            ]
            post_clicked = False
            for sel in post_btn_selectors:
                try:
                    btn = page.wait_for_selector(sel, timeout=5000)
                    if btn:
                        btn.click()
                        post_clicked = True
                        log.info("Post button clicked.")
                        break
                except PWTimeout:
                    continue

            if not post_clicked:
                log.error("Could not find Post button.")
                browser.close()
                return False

            page.wait_for_timeout(4000)
            log.info("Facebook post published successfully!")
            browser.close()
            return True

        except Exception as e:
            log.error(f"Facebook post failed: {e}")
            try:
                browser.close()
            except Exception:
                pass
            return False


# ---------------------------------------------------------------------------
# Instagram post publisher (via Facebook Creator Studio / Meta Business Suite)
# ---------------------------------------------------------------------------

def publish_instagram_post(post_text: str, creds: dict) -> bool:
    """
    Publish to Instagram via Meta Business Suite.
    Note: Instagram requires images for most post types.
    This publishes as a text-only story/caption if supported,
    or logs a note to manually add image.
    """
    log.info("Instagram publishing via Meta Business Suite...")
    log.warning("Instagram requires an image for feed posts.")
    log.warning("Post text saved to Logs/ — please manually add image and post.")

    # Log the post for manual publishing
    log_file = LOGS_DIR / f"INSTAGRAM_MANUAL_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md"
    log_file.write_text(
        f"# Instagram Post (Manual Required)\n\n"
        f"**Caption:**\n\n{post_text}\n\n"
        f"**Action Required:** Add an image and post via Instagram app or Meta Business Suite.\n",
        encoding="utf-8"
    )
    log.info(f"Instagram post saved to: {log_file.name}")
    return True  # Return True so file moves to Done/ (task is handled)


# ---------------------------------------------------------------------------
# Main watcher logic
# ---------------------------------------------------------------------------

def post_approved(md_file: Path):
    """Process an approved Facebook/Instagram post file."""
    log.info(f"Processing approved post: {md_file.name}")

    creds = load_credentials()
    if not creds:
        return

    platform, post_text = extract_post_content(md_file)
    if not post_text:
        log.warning("No post content found in file.")
        return

    log.info(f"Platform: {platform} | Content length: {len(post_text)} chars")

    # Publish
    if platform == "instagram":
        success = publish_instagram_post(post_text, creds)
    else:
        success = publish_facebook_post(post_text, creds)

    if success:
        # Move to Done/
        DONE_DIR.mkdir(exist_ok=True)
        done_path = DONE_DIR / md_file.name
        md_file.rename(done_path)
        log.info(f"Moved to Done/: {md_file.name}")

        # Log activity
        LOGS_DIR.mkdir(exist_ok=True)
        log_entry = LOGS_DIR / f"ACTIVITY_{datetime.now().strftime('%Y%m%d')}.md"
        with open(log_entry, "a", encoding="utf-8") as f:
            f.write(f"\n- [{datetime.now().strftime('%H:%M')}] {platform.title()} post published: {md_file.name}\n")
    else:
        log.error(f"Failed to publish {platform} post: {md_file.name}")


def check_approved_posts():
    """Check Approved/ for any Facebook/Instagram post files."""
    if not APPROVED_DIR.exists():
        return

    patterns = ["FACEBOOK_POST_*.md", "INSTAGRAM_POST_*.md"]
    found = []
    for pattern in patterns:
        found.extend(APPROVED_DIR.glob(pattern))

    if not found:
        log.info("No approved Facebook/Instagram posts found.")
        return

    for md_file in sorted(found):
        post_approved(md_file)


def run_watcher_loop():
    """Run the watcher in a continuous loop (every 30 minutes)."""
    log.info("Facebook/Instagram Watcher started. Checking every 30 minutes.")
    while True:
        check_approved_posts()
        time.sleep(30 * 60)


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Facebook/Instagram Post Watcher")
    parser.add_argument(
        "--post-approved",
        action="store_true",
        help="Process approved posts immediately and exit"
    )
    args = parser.parse_args()

    if args.post_approved:
        check_approved_posts()
    else:
        run_watcher_loop()
