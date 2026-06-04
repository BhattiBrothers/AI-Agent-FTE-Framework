"""
twitter_watcher.py - Twitter/X Post Publisher
===============================================
Watches Approved/ for TWITTER_POST_*.md files.
Uses Playwright to publish tweets via browser automation.

Usage:
    uv run python twitter_watcher.py              # run watcher loop
    uv run python twitter_watcher.py --post-approved  # process approved posts now
"""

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
CREDS_FILE = Path(__file__).parent / "credentials" / "twitter_credentials.json"

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [TwitterWatcher] %(levelname)s: %(message)s"
)
log = logging.getLogger(__name__)

# Twitter character limit
TWITTER_CHAR_LIMIT = 280


def load_credentials():
    if not CREDS_FILE.exists():
        log.error(f"Credentials not found: {CREDS_FILE}")
        log.info("Create watcher/credentials/twitter_credentials.json with:")
        log.info('  {"username": "@yourhandle", "email": "your@email.com", "password": "yourpassword"}')
        return None
    return json.loads(CREDS_FILE.read_text(encoding="utf-8"))


def extract_tweet_content(md_file: Path) -> list[str]:
    """
    Extract tweet(s) from approval file.
    Returns list of tweet strings (supports threads — separated by '---TWEET---').
    Strips placeholder blocks and metadata.
    """
    lines = md_file.read_text(encoding="utf-8").splitlines()
    full_text = ""
    skip_block = False

    for line in lines:
        if line.startswith("*(Claude") or line.startswith("**[CLAUDE"):
            skip_block = True
        if skip_block:
            if line.endswith(")*") or line.endswith("]**"):
                skip_block = False
            continue
        if line.startswith("#") or line.startswith("**Platform:**") or \
           line.startswith("**Status:") or line.startswith("---"):
            continue
        full_text += line + "\n"

    full_text = full_text.strip()

    # Split into individual tweets if thread marker exists
    if "---TWEET---" in full_text:
        tweets = [t.strip() for t in full_text.split("---TWEET---") if t.strip()]
    else:
        tweets = [full_text]

    # Warn if any tweet exceeds limit
    for i, tweet in enumerate(tweets):
        if len(tweet) > TWITTER_CHAR_LIMIT:
            log.warning(f"Tweet {i+1} exceeds {TWITTER_CHAR_LIMIT} chars ({len(tweet)} chars). Will be truncated by Twitter.")

    return tweets


def publish_tweet(page, tweet_text: str, is_first: bool = True) -> bool:
    """Type and post a single tweet. If not first, replies to the previous one (thread)."""
    from playwright.sync_api import TimeoutError as PWTimeout

    log.info(f"Posting tweet ({len(tweet_text)} chars)...")

    # Write to clipboard via temp file
    tmp = Path(__file__).parent / "tmp_tweet.txt"
    tmp.write_text(tweet_text, encoding="utf-8")
    subprocess.run(
        ['powershell', '-command', f"Get-Content -Path '{tmp}' -Raw | Set-Clipboard"],
        check=True
    )
    tmp.unlink(missing_ok=True)

    # Find compose box
    compose_selectors = [
        "div[data-testid='tweetTextarea_0']",
        "div[role='textbox'][data-testid='tweetTextarea_0']",
        "div[contenteditable='true'][role='textbox']",
    ]
    editor = None
    for sel in compose_selectors:
        try:
            editor = page.wait_for_selector(sel, timeout=5000)
            if editor:
                break
        except PWTimeout:
            continue

    if not editor:
        log.error("Could not find tweet compose box.")
        return False

    editor.click()
    page.wait_for_timeout(500)
    page.keyboard.press("Control+v")
    page.wait_for_timeout(1500)

    # Click Post / Reply button
    post_btn_selectors = [
        "button[data-testid='tweetButtonInline']",
        "button[data-testid='tweetButton']",
    ]
    for sel in post_btn_selectors:
        try:
            btn = page.wait_for_selector(sel, timeout=5000)
            if btn:
                btn.click()
                log.info("Tweet posted successfully.")
                page.wait_for_timeout(3000)
                return True
        except PWTimeout:
            continue

    log.error("Could not find Post button.")
    return False


def publish_twitter_post(tweets: list[str], creds: dict) -> bool:
    """Publish one tweet or a thread to Twitter/X using Playwright."""
    try:
        from playwright.sync_api import sync_playwright, TimeoutError as PWTimeout
    except ImportError:
        log.error("Playwright not installed. Run: uv add playwright && uv run playwright install chromium")
        return False

    log.info(f"Publishing {len(tweets)} tweet(s) to Twitter/X...")

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False, slow_mo=500)
        context = browser.new_context(viewport={"width": 1280, "height": 800})
        page = context.new_page()

        try:
            # --- Navigate to Twitter ---
            log.info("Navigating to Twitter/X...")
            page.goto("https://x.com/home", timeout=30000)
            page.wait_for_timeout(3000)

            # --- Login if needed ---
            if "login" in page.url.lower() or page.query_selector("input[name='text']"):
                log.info("Logging in to Twitter/X...")

                # Enter username/email
                username_input = page.wait_for_selector("input[name='text']", timeout=10000)
                username_input.fill(creds.get("email", creds.get("username", "")))
                page.keyboard.press("Enter")
                page.wait_for_timeout(2000)

                # Sometimes Twitter asks for username separately
                try:
                    username_verify = page.wait_for_selector("input[data-testid='ocfEnterTextTextInput']", timeout=3000)
                    if username_verify:
                        username_verify.fill(creds.get("username", "").lstrip("@"))
                        page.keyboard.press("Enter")
                        page.wait_for_timeout(2000)
                except PWTimeout:
                    pass

                # Enter password
                password_input = page.wait_for_selector("input[name='password']", timeout=10000)
                password_input.fill(creds["password"])
                page.keyboard.press("Enter")
                page.wait_for_timeout(5000)

                # Handle verification prompts
                if "challenge" in page.url or "verify" in page.url:
                    log.warning("Twitter verification required — manual intervention needed (30s window)")
                    page.wait_for_timeout(30000)

            log.info("Logged in. Opening tweet composer...")
            page.wait_for_timeout(2000)

            # --- Open compose tweet ---
            compose_btn_selectors = [
                "a[data-testid='SideNav_NewTweet_Button']",
                "a[href='/compose/tweet']",
                "button[data-testid='tweetButton']",
            ]
            compose_opened = False
            for sel in compose_btn_selectors:
                try:
                    btn = page.wait_for_selector(sel, timeout=5000)
                    if btn:
                        btn.click()
                        compose_opened = True
                        log.info("Compose button clicked.")
                        break
                except PWTimeout:
                    continue

            if not compose_opened:
                log.error("Could not open tweet composer.")
                browser.close()
                return False

            page.wait_for_timeout(2000)

            # --- Post first tweet ---
            if not publish_tweet(page, tweets[0], is_first=True):
                browser.close()
                return False

            # --- Thread: add subsequent tweets ---
            for i, tweet in enumerate(tweets[1:], start=2):
                log.info(f"Adding thread tweet {i}/{len(tweets)}...")
                page.wait_for_timeout(2000)

                # For threads, click "Add another tweet"
                add_tweet_selectors = [
                    "div[data-testid='addButton']",
                    "span:has-text('Add another tweet')",
                ]
                added = False
                for sel in add_tweet_selectors:
                    try:
                        btn = page.wait_for_selector(sel, timeout=5000)
                        if btn:
                            btn.click()
                            added = True
                            break
                    except PWTimeout:
                        continue

                if not added:
                    log.warning(f"Could not add thread tweet {i} — stopping at tweet {i-1}")
                    break

                page.wait_for_timeout(1000)
                if not publish_tweet(page, tweet, is_first=False):
                    log.warning(f"Failed to post thread tweet {i}")
                    break

            log.info("Twitter post complete!")
            page.wait_for_timeout(2000)
            browser.close()
            return True

        except Exception as e:
            log.error(f"Twitter post failed: {e}")
            try:
                browser.close()
            except Exception:
                pass
            return False


def post_approved(md_file: Path):
    """Process an approved Twitter post file."""
    log.info(f"Processing: {md_file.name}")

    creds = load_credentials()
    if not creds:
        return

    tweets = extract_tweet_content(md_file)
    if not tweets or not tweets[0]:
        log.warning("No tweet content found.")
        return

    success = publish_twitter_post(tweets, creds)

    if success:
        DONE_DIR.mkdir(exist_ok=True)
        done_path = DONE_DIR / md_file.name
        md_file.rename(done_path)
        log.info(f"Moved to Done/: {md_file.name}")

        LOGS_DIR.mkdir(exist_ok=True)
        log_entry = LOGS_DIR / f"ACTIVITY_{datetime.now().strftime('%Y%m%d')}.md"
        with open(log_entry, "a", encoding="utf-8") as f:
            f.write(f"\n- [{datetime.now().strftime('%H:%M')}] Twitter post published ({len(tweets)} tweet(s)): {md_file.name}\n")
    else:
        log.error(f"Failed to publish tweet: {md_file.name}")


def check_approved_posts():
    """Check Approved/ for TWITTER_POST_*.md files."""
    if not APPROVED_DIR.exists():
        return

    found = list(APPROVED_DIR.glob("TWITTER_POST_*.md"))
    if not found:
        log.info("No approved Twitter posts found.")
        return

    for md_file in sorted(found):
        post_approved(md_file)


def run_watcher_loop():
    log.info("Twitter Watcher started. Checking every 30 minutes.")
    while True:
        check_approved_posts()
        time.sleep(30 * 60)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Twitter/X Post Watcher")
    parser.add_argument("--post-approved", action="store_true", help="Process approved posts and exit")
    args = parser.parse_args()

    if args.post_approved:
        check_approved_posts()
    else:
        run_watcher_loop()
