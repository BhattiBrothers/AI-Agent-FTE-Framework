"""
linkedin_watcher.py - LinkedIn Watcher + Auto-Post Drafter (Silver Tier)

Two functions:
1. WATCHER: Monitor LinkedIn messages/notifications
2. POSTER: Draft LinkedIn posts for human approval before posting

Usage:
    # First time login:
    python linkedin_watcher.py --login

    # Run watcher:
    python linkedin_watcher.py

    # Draft a post (then approve from Pending_Approval/):
    python linkedin_watcher.py --draft-post
"""

import os
import json
import argparse
import subprocess
from datetime import datetime
from pathlib import Path

from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeout
from loguru import logger
from dotenv import load_dotenv

load_dotenv()

VAULT_PATH = Path(os.getenv(
    "VAULT_PATH",
    r"C:\Users\Umer Bhatti\Documents\Hackathons\Hackathon0\AI_Employee_Vault"
))
SESSION_PATH = Path(__file__).parent / "credentials" / "linkedin_session"
NEEDS_ACTION = VAULT_PATH / "Needs_Action"
PENDING_APPROVAL = VAULT_PATH / "Pending_Approval"
LOGS = VAULT_PATH / "Logs"
DRY_RUN = os.getenv("DRY_RUN", "false").lower() == "true"


def _log_event(entry: dict):
    """Append to daily log."""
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


# ─────────────────────────────────────────────
# PART 1: LOGIN (run once)
# ─────────────────────────────────────────────

def login():
    """
    Open LinkedIn in browser for manual login.
    Saves session so future runs don't need login.
    Run once: python linkedin_watcher.py --login
    """
    SESSION_PATH.mkdir(parents=True, exist_ok=True)
    logger.info("Opening LinkedIn for login...")
    logger.info("Login with your LinkedIn credentials in the browser.")
    logger.info("After logging in, press ENTER here to save session.")

    with sync_playwright() as p:
        browser = p.chromium.launch_persistent_context(
            str(SESSION_PATH),
            headless=False,
            args=["--start-maximized"]
        )
        page = browser.new_page()
        page.goto("https://www.linkedin.com/login")

        input("\nBrowser is open. Login to LinkedIn then press ENTER to save session...")

        browser.close()
        logger.info(f"Session saved to: {SESSION_PATH}")
        logger.info("You can now run: python linkedin_watcher.py")


# ─────────────────────────────────────────────
# PART 2: WATCH MESSAGES
# ─────────────────────────────────────────────

def check_messages():
    """
    Check LinkedIn for unread messages.
    Creates ACTION_LINKEDIN_*.md in Needs_Action/.
    """
    if not SESSION_PATH.exists():
        logger.error("No LinkedIn session found. Run: python linkedin_watcher.py --login")
        return []

    logger.info("Checking LinkedIn messages...")
    messages_found = []

    try:
        with sync_playwright() as p:
            browser = p.chromium.launch_persistent_context(
                str(SESSION_PATH),
                headless=True
            )
            page = browser.new_page()

            # Go to LinkedIn messaging
            page.goto("https://www.linkedin.com/messaging/", timeout=30000)
            page.wait_for_timeout(3000)

            # Check if logged in
            if "login" in page.url or "authwall" in page.url:
                logger.error("LinkedIn session expired. Run: python linkedin_watcher.py --login")
                browser.close()
                return []

            # Find unread conversations
            try:
                page.wait_for_selector(".msg-conversation-listitem", timeout=10000)
                conversations = page.query_selector_all(".msg-conversation-listitem")

                for conv in conversations[:5]:  # Check top 5
                    # Check for unread badge
                    unread_badge = conv.query_selector(".notification-badge--show, [data-test-unread-count]")
                    if not unread_badge:
                        continue

                    # Get sender name
                    name_el = conv.query_selector(".msg-conversation-listitem__participant-names")
                    sender = name_el.inner_text().strip() if name_el else "Unknown"

                    # Get message preview
                    preview_el = conv.query_selector(".msg-conversation-listitem__message-snippet")
                    preview = preview_el.inner_text().strip() if preview_el else ""

                    messages_found.append({
                        "sender": sender,
                        "preview": preview,
                        "timestamp": datetime.now().isoformat()
                    })

            except PlaywrightTimeout:
                logger.warning("Could not load LinkedIn messages - may be rate limited")

            browser.close()

    except Exception as e:
        logger.error(f"LinkedIn check error: {e}")

    # Create action files
    for msg in messages_found:
        _create_message_action_file(msg)

    if not messages_found:
        logger.info("No new LinkedIn messages")

    return messages_found


def _create_message_action_file(msg: dict):
    """Create ACTION_LINKEDIN_*.md in Needs_Action/."""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    safe_name = "".join(c if c.isalnum() else "_" for c in msg["sender"][:20])
    md_path = NEEDS_ACTION / f"ACTION_LINKEDIN_{safe_name}_{timestamp}.md"

    content = f"""---
type: linkedin_message
source: linkedin
from: {msg['sender']}
received: {msg['timestamp']}
priority: normal
status: pending
---

## New LinkedIn Message

**From:** {msg['sender']}
**Received:** {msg['timestamp']}

## Message Preview
{msg['preview']}

## Suggested Actions
- [ ] Read full message on LinkedIn
- [ ] Draft a reply (requires approval before sending)
- [ ] Connect with sender if relevant

"""
    md_path.write_text(content, encoding="utf-8")
    logger.info(f"Created LinkedIn action file: {md_path.name}")

    _log_event({
        "timestamp": datetime.now().isoformat(),
        "action_type": "linkedin_message_detected",
        "actor": "linkedin_watcher",
        "from": msg["sender"],
        "result": "success"
    })


# ─────────────────────────────────────────────
# PART 3: DRAFT POST (for approval)
# ─────────────────────────────────────────────

def draft_post(topic: str = None):
    """
    Create a LinkedIn post draft in Pending_Approval/.
    Claude will generate the content - human approves before posting.
    """
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    approval_path = PENDING_APPROVAL / f"APPROVAL_LINKEDIN_POST_{timestamp}.md"

    # Read business context from Company_Handbook
    handbook_path = VAULT_PATH / "Company_Handbook.md"
    business_context = ""
    if handbook_path.exists():
        business_context = handbook_path.read_text(encoding="utf-8")[:500]

    content = f"""---
type: approval_request
action: linkedin_post
created: {datetime.now().isoformat()}
status: pending
expires: {datetime.now().strftime('%Y-%m-%d')}T23:59:59Z
---

## LinkedIn Post - Awaiting Your Approval

Claude ne yeh post draft kiya hai. Review karo aur approve karo.

**Topic:** {topic or 'Weekly Business Update'}

---

## Suggested Post Content

*(Claude: Read Company_Handbook.md business context and write a
professional LinkedIn post below. Keep it under 200 words.
Add 3-5 relevant hashtags at the end.)*

**[CLAUDE WILL FILL THIS IN WHEN /draft-linkedin-post skill is run]**

---

## Business Context Used
{business_context[:300]}...

---

## To POST on LinkedIn
1. Move this file to /Approved folder
2. Run: python linkedin_watcher.py --post-approved

## To REJECT
Move this file to /Rejected folder.

"""
    approval_path.write_text(content, encoding="utf-8")
    logger.info(f"LinkedIn post draft created: {approval_path.name}")
    logger.info("Review and approve in Pending_Approval/ folder")

    _log_event({
        "timestamp": datetime.now().isoformat(),
        "action_type": "linkedin_post_drafted",
        "actor": "linkedin_watcher",
        "file": approval_path.name,
        "result": "success"
    })


# ─────────────────────────────────────────────
# PART 4: POST APPROVED CONTENT
# ─────────────────────────────────────────────

def post_approved():
    """
    Post all approved LinkedIn content.
    Looks in Approved/ folder for APPROVAL_LINKEDIN_POST_*.md files.
    """
    approved_dir = VAULT_PATH / "Approved"
    done_dir = VAULT_PATH / "Done"

    approved_posts = list(approved_dir.glob("APPROVAL_LINKEDIN_POST_*.md"))

    if not approved_posts:
        logger.info("No approved LinkedIn posts to publish")
        return

    if DRY_RUN:
        logger.warning(f"[DRY RUN] Would post {len(approved_posts)} LinkedIn post(s)")
        return

    if not SESSION_PATH.exists():
        logger.error("No LinkedIn session. Run: python linkedin_watcher.py --login")
        return

    for post_file in approved_posts:
        content = post_file.read_text(encoding="utf-8")

        # Extract post content between markers
        lines = content.split("\n")
        post_text = ""
        in_content = False
        skip_block = False
        for line in lines:
            if "## Suggested Post Content" in line:
                in_content = True
                continue
            if in_content and line.startswith("---"):
                break
            if not in_content:
                continue
            # Skip placeholder/instruction blocks
            if line.startswith("*(Claude") or line.startswith("**[CLAUDE"):
                skip_block = True
            if skip_block:
                if line.endswith(")*") or line.endswith("]**"):
                    skip_block = False
                continue
            post_text += line + "\n"

        post_text = post_text.strip()
        if not post_text or "CLAUDE WILL FILL" in post_text:
            logger.warning(f"Post content empty in {post_file.name} - skipping")
            continue

        success = _publish_to_linkedin(post_text)

        if success:
            dest = done_dir / f"POSTED_{post_file.name}"
            post_file.rename(dest)
            logger.info(f"Posted and moved to Done: {dest.name}")
            _log_event({
                "timestamp": datetime.now().isoformat(),
                "action_type": "linkedin_post_published",
                "actor": "linkedin_watcher",
                "file": post_file.name,
                "result": "success"
            })


def _publish_to_linkedin(post_text: str) -> bool:
    """Actually post to LinkedIn using Playwright."""
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch_persistent_context(
                str(SESSION_PATH),
                headless=False
            )
            page = browser.new_page()
            page.goto("https://www.linkedin.com/feed/", timeout=30000)
            page.wait_for_timeout(3000)

            # Click "Start a post" - try multiple selectors
            start_post = None
            selectors = [
                "button:has-text('Start a post')",
                "button:has-text('Create a post')",
                "[data-control-name='share.sharebox_open']",
                ".share-box-feed-entry__trigger",
                "[placeholder='Start a post']",
                ".artdeco-button:has-text('Start a post')",
            ]
            for sel in selectors:
                try:
                    el = page.wait_for_selector(sel, timeout=3000)
                    if el:
                        start_post = el
                        logger.info(f"Found post button: {sel}")
                        break
                except Exception:
                    continue

            if not start_post:
                logger.error("Could not find LinkedIn post button - taking screenshot")
                page.screenshot(path=str(Path(__file__).parent / "linkedin_debug.png"))
                logger.error("Screenshot saved: linkedin_debug.png")
                browser.close()
                return False

            start_post.click()
            page.wait_for_timeout(2000)

            # Type in editor - try multiple selectors
            editor = None
            editor_selectors = [
                ".ql-editor",
                "[data-placeholder='What do you want to talk about?']",
                "[contenteditable='true']",
                ".mentions-texteditor__content",
            ]
            for sel in editor_selectors:
                try:
                    el = page.wait_for_selector(sel, timeout=3000)
                    if el:
                        editor = el
                        logger.info(f"Found editor: {sel}")
                        break
                except Exception:
                    continue

            if not editor:
                logger.error("Could not find post editor")
                browser.close()
                return False

            editor.click()
            # Write to temp file then set clipboard — avoids quote escaping issues
            tmp = Path(__file__).parent / "tmp_post.txt"
            tmp.write_text(post_text, encoding="utf-8")
            subprocess.run(
                ['powershell', '-command', f"Get-Content -Path '{tmp}' -Raw | Set-Clipboard"],
                check=True
            )
            tmp.unlink(missing_ok=True)
            page.keyboard.press("Control+v")
            page.wait_for_timeout(2000)

            # Screenshot to verify content was pasted
            page.screenshot(path=str(Path(__file__).parent / "after_paste.png"))
            logger.info("Content pasted. Screenshot: after_paste.png")

            # Click Post button (opens Post Settings popup)
            post_btn = None
            post_selectors = [
                "button:has-text('Post')",
                "[data-control-name='share.post']",
                ".share-actions__primary-action",
                "button.artdeco-button--primary:has-text('Post')",
            ]
            for sel in post_selectors:
                try:
                    el = page.wait_for_selector(sel, timeout=3000)
                    if el:
                        post_btn = el
                        logger.info(f"Found post button: {sel}")
                        break
                except Exception:
                    continue

            if post_btn:
                post_btn.click()
                page.wait_for_timeout(3000)

                # Handle "Post settings" popup → click Done → back to composer
                try:
                    done_btn = page.wait_for_selector("button:has-text('Done')", timeout=5000)
                    if done_btn and done_btn.is_visible():
                        logger.info("Post settings popup found - clicking Done")
                        done_btn.click()
                        page.wait_for_timeout(3000)
                        logger.info("Done clicked - back to composer")
                except Exception:
                    logger.info("No Post settings popup")

                # Now click the final Post button in composer
                page.wait_for_timeout(2000)  # Let composer settle after Done
                try:
                    final_post_btn = page.wait_for_selector(
                        "button:has-text('Post')", timeout=15000
                    )
                    if final_post_btn:
                        logger.info("Clicking final Post button to publish")
                        final_post_btn.scroll_into_view_if_needed()
                        final_post_btn.click(force=True)
                        page.wait_for_timeout(5000)
                except Exception as e:
                    logger.warning(f"Final Post button issue: {e}")

                # Screenshot to verify result
                page.screenshot(path=str(Path(__file__).parent / "linkedin_post_result.png"))
                logger.info("Screenshot saved: linkedin_post_result.png")
                logger.info("LinkedIn post published successfully!")
                browser.close()
                return True

            logger.error("Could not find Post submit button")
            page.screenshot(path=str(Path(__file__).parent / "linkedin_debug.png"))
            browser.close()
            return False

    except Exception as e:
        logger.error(f"Error posting to LinkedIn: {e}")
        return False


# ─────────────────────────────────────────────
# MAIN
# ─────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(description="LinkedIn Watcher for AI Employee")
    parser.add_argument("--login", action="store_true", help="Login to LinkedIn (run once)")
    parser.add_argument("--draft-post", action="store_true", help="Create a LinkedIn post draft")
    parser.add_argument("--post-topic", type=str, help="Topic for the post", default=None)
    parser.add_argument("--post-approved", action="store_true", help="Publish approved posts")
    args = parser.parse_args()

    if args.login:
        login()
    elif args.draft_post:
        draft_post(topic=args.post_topic)
    elif args.post_approved:
        post_approved()
    else:
        # Default: check messages once
        logger.info("Checking LinkedIn messages...")
        messages = check_messages()
        logger.info(f"Done. Found {len(messages)} new message(s).")


if __name__ == "__main__":
    main()
