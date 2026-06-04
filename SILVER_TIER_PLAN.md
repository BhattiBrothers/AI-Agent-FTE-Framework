# Silver Tier Implementation Plan
## Hackathon 0 - Personal AI Employee (Digital FTE)

---

## Target: Silver Tier (Functional Assistant)
**Estimated Time:** 20-30 hours
**Bronze Status:** ✅ Complete
**Silver Status:** ✅ Complete

---

## Silver Requirements Checklist

- [x] All Bronze requirements ✅
- [x] Two or more Watcher scripts (Gmail + LinkedIn) ✅
- [x] Auto-post on LinkedIn about business to generate sales ✅
- [x] Claude reasoning loop that creates Plan.md files (enhanced) ✅
- [x] One working MCP server for external action (email sending) ✅
- [x] Human-in-the-loop approval workflow (enhanced) ✅
- [x] Basic scheduling via Windows Task Scheduler ✅
- [x] All AI functionality as Agent Skills ✅

---

## What's Already Done (From Bronze)

| Component | Status |
|-----------|--------|
| Filesystem Watcher | ✅ Working |
| Vault Structure | ✅ Complete |
| Basic HITL Approval | ✅ Working |
| Agent Skills (3) | ✅ Working |
| Dashboard + Handbook | ✅ Complete |
| Audit Logging | ✅ Working |

---

## New Work Required - 5 Phases

---

## Phase 1: Gmail Watcher
**Estimated:** 3-4 hours
**Dependency:** Google Cloud Console setup (manual step by user)

### What It Does
- Gmail inbox monitor karta hai every 2 minutes
- Important/unread emails detect karta hai
- ACTION_EMAIL_*.md file banata hai Needs_Action/ mein
- Claude phir email ka reply draft karta hai

### Files To Create
```
watcher/
├── gmail_watcher.py        ← Gmail API watcher
├── gmail_auth.py           ← One-time OAuth2 setup helper
└── credentials/
    └── .gitignore          ← credentials kabhi commit nahi
```

### Manual Steps Required From User
1. Google Cloud Console pe jaana: console.cloud.google.com
2. New project banana: "AI-Employee"
3. Gmail API enable karna
4. OAuth2 credentials download karna (credentials.json)
5. credentials/ folder mein rakhna

### Dependencies To Add
```
google-auth>=2.0.0
google-auth-oauthlib>=1.0.0
google-api-python-client>=2.0.0
```

---

## Phase 2: LinkedIn Watcher + Auto-Post
**Estimated:** 4-5 hours
**Approach:** Playwright browser automation (no official API needed)

### What It Does
**Watcher Part:**
- LinkedIn messages/notifications check karta hai
- Business-related messages detect karta hai
- ACTION_LINKEDIN_*.md banata hai

**Auto-Post Part:**
- Company_Handbook.md se business context padhta hai
- Weekly post draft karta hai Claude se
- Tumhari approval ke baad post karta hai LinkedIn pe
- Post schedule: har Monday morning

### Files To Create
```
watcher/
└── linkedin_watcher.py     ← Playwright-based LinkedIn watcher

AI_Employee_Vault/
└── .claude/commands/
    └── draft-linkedin-post.md  ← New Agent Skill
```

### Dependencies To Add
```
playwright>=1.40.0
```

### Note on LinkedIn Automation
- Playwright browser automation use karega
- LinkedIn ki ToS technically allow nahi karti automation
- Isliye: post DRAFT banayega, tumhari approval ke baad hi post hoga
- Session cookies local store hongi, never in vault

---

## Phase 3: Email MCP Server
**Estimated:** 4-5 hours
**Approach:** Python-based MCP server (Gmail API use karega)

### What It Does
- Claude Code ka "hand" for sending emails
- Claude plan banata hai → HITL approval → MCP server email bhejta hai
- Draft mode: pehle draft banata hai, approval ke baad send

### Files To Create
```
mcp-servers/
├── email-mcp/
│   ├── server.py           ← Python MCP server
│   ├── pyproject.toml
│   └── README.md
```

### Claude Code MCP Config
```json
// AI_Employee_Vault/.claude/settings.json mein add hoga
{
  "mcpServers": {
    "email": {
      "command": "python",
      "args": ["mcp-servers/email-mcp/server.py"],
      "env": {
        "GMAIL_CREDENTIALS": "path/to/credentials.json"
      }
    }
  }
}
```

### MCP Tools Exposed
- `send_email(to, subject, body)` - email bhejta hai
- `draft_email(to, subject, body)` - sirf draft banata hai
- `list_drafts()` - drafts list karta hai

---

## Phase 4: Windows Task Scheduler (Scheduling)
**Estimated:** 1-2 hours
**Approach:** Python schedule library + Windows Task Scheduler

### What It Does
Scheduled automated tasks:

| Task | Schedule | What Happens |
|------|----------|--------------|
| Morning Briefing | Daily 8:00 AM | Claude generates briefing |
| Gmail Check | Every 2 min | Gmail watcher runs |
| LinkedIn Check | Every 30 min | LinkedIn watcher runs |
| Weekly Audit | Sunday 9:00 PM | Full business audit |
| Dashboard Refresh | Every 15 min | Counts update |

### Files To Create
```
watcher/
└── scheduler.py            ← Master scheduler with all jobs
```

### Windows Task Scheduler Setup
Script banayega jo automatically Windows Task Scheduler mein entry add kare:
```powershell
# setup_scheduler.ps1
# Yeh script Task Scheduler mein orchestrator add karta hai
# Taake system start pe automatically chale
```

---

## Phase 5: Enhanced HITL + New Agent Skills
**Estimated:** 2-3 hours

### Enhanced HITL
Bronze mein: sirf file move karna tha
Silver mein:
- Approval expiry (24 hours ke baad auto-reject)
- Approval notifications (dashboard alert)
- Batch approvals (ek saath multiple approve)
- Rejection reason logging

### New Agent Skills (Commands)
```
AI_Employee_Vault/.claude/commands/
├── process-inbox.md          ✅ exists
├── update-dashboard.md       ✅ exists
├── generate-briefing.md      ✅ exists
├── draft-linkedin-post.md    ← NEW: LinkedIn post draft karo
├── reply-email.md            ← NEW: Email reply draft karo
├── weekly-audit.md           ← NEW: Weekly business audit
└── check-approvals.md        ← NEW: Pending approvals check karo
```

### Enhanced Reasoning Loop
Claude ko better instructions:
- Business context automatically read kare
- Priority based pe kaam kare (URGENT pehle)
- Related tasks group kare
- Proactive suggestions de

---

## Folder Structure After Silver

```
Hackathon0/
├── AI_Employee_Vault/
│   ├── Dashboard.md
│   ├── Company_Handbook.md
│   ├── CLAUDE.md
│   ├── .claude/
│   │   ├── commands/          ← 7 skills (was 3)
│   │   ├── hooks/
│   │   └── settings.json      ← MCP server config added
│   ├── Inbox/
│   ├── Needs_Action/
│   ├── Done/
│   ├── Plans/
│   ├── Logs/
│   ├── Pending_Approval/
│   ├── Approved/
│   ├── Rejected/
│   └── Briefings/
│
├── watcher/
│   ├── base_watcher.py        ✅ exists
│   ├── filesystem_watcher.py  ✅ exists
│   ├── orchestrator.py        ✅ exists (will be enhanced)
│   ├── gmail_watcher.py       ← NEW
│   ├── gmail_auth.py          ← NEW
│   ├── linkedin_watcher.py    ← NEW
│   ├── scheduler.py           ← NEW
│   └── credentials/           ← NEW (gitignored)
│
└── mcp-servers/
    └── email-mcp/             ← NEW
        ├── server.py
        └── pyproject.toml
```

---

## Phase Order & Dependencies

```
Phase 1 (Gmail Watcher)
    ↓ credentials needed
Phase 3 (Email MCP)        ← depends on Gmail credentials
    ↓
Phase 2 (LinkedIn)         ← independent, can do anytime
    ↓
Phase 4 (Scheduling)       ← depends on all watchers ready
    ↓
Phase 5 (Enhanced HITL + Skills)  ← final polish
```

---

## User Manual Steps Required

These cannot be automated - user must do them:

### For Gmail (Phase 1 & 3):
1. [ ] Google Cloud Console: console.cloud.google.com
2. [ ] Create project "AI-Employee"
3. [ ] Enable Gmail API
4. [ ] Create OAuth2 Desktop credentials
5. [ ] Download credentials.json → `watcher/credentials/credentials.json`
6. [ ] Run `python gmail_auth.py` once to get token

### For LinkedIn (Phase 2):
1. [ ] LinkedIn account pe logged in hona
2. [ ] First run mein browser khulega → manually login karo
3. [ ] Session save ho jaegi → next time automatic

---

## Key Decisions

| Decision | Reason |
|----------|--------|
| Gmail API (not IMAP) | More reliable, official, proper OAuth |
| Playwright for LinkedIn | No official API for automation |
| Python MCP (not Node.js) | Already Python environment setup hai |
| Windows Task Scheduler | Better than cron on Windows |
| Draft-first for all sends | Safety - never auto-send without approval |

---

## Next Step
User approves this plan → Start Phase 1 (Gmail Watcher)
**Note:** Phase 1 needs Google Cloud Console setup first.
