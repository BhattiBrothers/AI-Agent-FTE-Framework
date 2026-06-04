# Security Notes

## Credentials Storage

All credentials are stored **locally only** — never in Git, never in the vault.

| Credential | Location | Format |
|-----------|----------|--------|
| Gmail OAuth token | `watcher/credentials/token.json` | Google OAuth 2.0 |
| Gmail OAuth client | `watcher/credentials/credentials.json` | Google Cloud project |
| Facebook login | `watcher/credentials/facebook_credentials.json` | Plain JSON |
| Twitter login | `watcher/credentials/twitter_credentials.json` | Plain JSON |
| Odoo password | `.mcp.json` env vars | Plain text (local only) |

### .gitignore Rules

The following are already in `.gitignore` (or should be):
```
watcher/credentials/
*.json
!*.example
docker-compose.override.yml
```

**Never commit credentials to Git.**

---

## Human-in-the-Loop (HITL)

Claude **cannot** take the following actions without human approval:

| Action | Approval Method |
|--------|----------------|
| Send email | Move `Pending_Approval/EMAIL_*.md` → `Approved/` |
| Publish LinkedIn post | Move `Pending_Approval/LINKEDIN_POST_*.md` → `Approved/` |
| Publish Twitter post | Move `Pending_Approval/TWITTER_POST_*.md` → `Approved/` |
| Publish Facebook post | Move `Pending_Approval/FACEBOOK_POST_*.md` → `Approved/` |

All other actions (reading emails, drafting content, generating reports) happen automatically.

---

## Ralph Wiggum Loop Safety

- Max **10 iterations** by default (prevents infinite loops)
- Loop stops immediately when task file reaches `Done/`
- `ralph_wiggum.py clear` manually aborts any active loop
- Active task state stored in `.claude/active_task.json` (local only)

---

## Browser Automation

- Playwright runs in **non-headless mode** (visible browser) so user can intervene
- 30-second manual window for 2FA/verification on Facebook and Twitter
- LinkedIn uses session cookies (less fragile than password login)

---

## Odoo

- Odoo runs in **Docker locally** — not exposed to internet by default
- Default credentials (`admin`/`admin`) should be changed after first login
- JSON-RPC communicates on `localhost:8069` only

---

## What Claude Cannot Do

By design:
- Cannot delete files (only move to `Done/` or `Rejected/`)
- Cannot send emails without human approval
- Cannot publish social posts without human approval
- Cannot modify `Company_Handbook.md` or `CLAUDE.md` autonomously
- Cannot access external URLs unless explicitly instructed

---

## Recommendations

1. Change Odoo default password after first setup
2. Use a dedicated Gmail account (not personal) for the AI Employee
3. Use a dedicated social media account for testing before production
4. Review `Logs/` weekly to audit all Claude activity
5. Keep `watcher/credentials/` out of any cloud sync (Dropbox, OneDrive)
