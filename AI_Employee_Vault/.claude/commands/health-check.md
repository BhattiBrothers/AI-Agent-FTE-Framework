# Health Check Skill

Poore AI Employee system ka diagnostic check karo — services, credentials, hooks, aur vault structure.

## Usage

```
/health-check
```

## Steps To Follow

### Step 1: Health Monitor Run Karo

```
watcher/health_monitor.py
```

Ya bash se:
```bash
cd watcher && uv run python health_monitor.py
```

### Step 2: Report Parho

`Logs/HEALTH_*.md` mein latest report dekho.

### Step 3: Issues Fix Karo

Har issue ke liye:

**🔴 Odoo DOWN:**
```powershell
docker compose up -d
# Wait 30 seconds, then check http://localhost:8069
```

**🔴 Gmail Auth missing:**
- `watcher/credentials/credentials.json` check karo
- `uv run python gmail_watcher.py` run karo (OAuth flow complete karo)

**⚠️ LinkedIn Auth:**
- LinkedIn watcher first time manually run karo: `uv run python linkedin_watcher.py`
- Browser mein login karo

**🔴 Playwright DOWN:**
```powershell
uv add playwright
uv run playwright install chromium
```

**⚠️ Task Scheduler:**
```powershell
# Admin PowerShell mein:
cd "C:\Users\Umer Bhatti\Documents\Hackathons\Hackathon0\watcher"
.\setup_scheduler.ps1
```

**⚠️ Missing Vault Folders:**
- Health monitor automatically create kar deta hai

### Step 4: Summary Report Banao

```markdown
## Health Check Summary — [Date]

### Overall: ✅/⚠️/🔴

| Service | Status | Action |
|---------|--------|--------|
| Vault Structure | | |
| Gmail | | |
| LinkedIn | | |
| Facebook | | |
| Twitter | | |
| Playwright | | |
| Docker | | |
| Odoo | | |
| Task Scheduler | | |
| MCP Servers | | |
| Hooks | | |

### Issues Fixed
- [what you fixed]

### Issues Pending
- [what still needs attention]
```

### Step 5: User Ko Batao
- Overall status (✅ / ⚠️ / 🔴)
- Koi critical issue immediately highlight karo
- Quick fix steps batao

## Auto-Health Check

Health monitor **har ghante** scheduler ke zariye run hota hai.
Agar koi service DOWN ho to `Needs_Action/ACTION_HEALTH_ALERT_*.md` automatically create hoti hai.
