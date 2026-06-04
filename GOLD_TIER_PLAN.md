# Gold Tier Implementation Plan
## Hackathon 0 - Personal AI Employee (Digital FTE)

---

## Target: Gold Tier (Autonomous Employee)
**Estimated Time:** 40+ hours
**Bronze Status:** ✅ Complete
**Silver Status:** ✅ Complete
**Gold Status:** ✅ Complete

---

## Gold Requirements Checklist

- [x] All Silver requirements ✅ (already done)
- [x] Full cross-domain integration (Personal + Business) ✅
- [x] Odoo Community (self-hosted, local) + MCP server via JSON-RPC APIs ✅
- [x] Facebook + Instagram integration (post messages + generate summary) ✅
- [x] Twitter/X integration (post messages + generate summary + threads) ✅
- [x] Multiple MCP servers for different action types ✅ (email-mcp + odoo-mcp)
- [x] Weekly Business + Accounting Audit with CEO Briefing generation ✅
- [x] Error recovery and graceful degradation ✅
- [x] Comprehensive audit logging ✅
- [x] Ralph Wiggum loop (Stop hook for autonomous multi-step tasks) ✅
- [x] Architecture documentation + lessons learned ✅ (ARCHITECTURE.md + SECURITY.md)
- [x] All AI functionality as Agent Skills ✅ (16 skills)

---

## What's Already Done (From Silver)

| Component | Status |
|-----------|--------|
| Filesystem Watcher | ✅ Working |
| Gmail Watcher | ✅ Working |
| LinkedIn Auto-Post | ✅ Working |
| Email MCP Server | ✅ Working |
| Windows Task Scheduler | ✅ Working |
| 7 Agent Skills | ✅ Working |
| Basic Audit Logging | ✅ Working |
| HITL Approval Workflow | ✅ Working |

---

## New Work Required - 7 Phases

---

## Phase 1: Ralph Wiggum Loop (Stop Hook)
**Estimated:** 3-4 hours
**Priority:** HIGH — enables autonomous multi-step task completion

### What It Does
Claude Code runs in interactive mode — after completing a task, it stops.
Ralph Wiggum loop uses a **Stop hook** that intercepts Claude's exit and re-injects
the prompt automatically until the task is truly complete.

### How It Works
1. Orchestrator creates a task state file with prompt
2. Claude works on the task
3. Claude tries to exit
4. Stop hook checks: Is task file in /Done?
5. NO → Block exit, re-inject prompt, Claude continues
6. YES → Allow exit (complete)
7. Repeat until complete or max iterations (10)

### Files To Create
```
AI_Employee_Vault/.claude/
└── hooks/
    └── stop_hook.py           ← Ralph Wiggum Stop hook

watcher/
└── ralph_wiggum.py            ← Task state manager
```

### Agent Skills To Create
```
AI_Employee_Vault/.claude/commands/
└── ralph-loop.md              ← Start an autonomous loop
```

### Settings Update
```json
// AI_Employee_Vault/.claude/settings.json
{
  "hooks": {
    "Stop": [{"type": "command", "command": "python stop_hook.py"}]
  }
}
```

---

## Phase 2: Facebook + Instagram Integration
**Estimated:** 6-8 hours
**Approach:** Playwright browser automation (Meta Business Suite)

### What It Does
**Facebook:**
- Post business updates to Facebook page
- Check comments/messages for business inquiries
- Creates ACTION_FACEBOOK_*.md for Claude

**Instagram:**
- Post business content (text + image caption)
- Monitor mentions and DMs
- Creates ACTION_INSTAGRAM_*.md for Claude

### Files To Create
```
watcher/
├── facebook_watcher.py        ← Facebook + Instagram watcher
└── facebook_auth.py           ← One-time login session

AI_Employee_Vault/.claude/commands/
└── draft-social-post.md       ← Draft posts for all platforms
```

### Manual Steps Required
1. Login to Facebook in browser (Playwright saves session)
2. Login to Instagram in browser (Playwright saves session)
3. Have a Facebook Page set up for business

### Note on Automation
- Playwright browser automation (same approach as LinkedIn)
- Posts go to Pending_Approval/ first — human approves before publishing
- Session cookies stored locally, never in vault

---

## Phase 3: Twitter/X Integration
**Estimated:** 4-5 hours
**Approach:** Playwright browser automation (Twitter Web)

### What It Does
- Post tweets about business
- Monitor mentions and DMs
- Creates ACTION_TWITTER_*.md for Claude
- Generate weekly Twitter engagement summary

### Files To Create
```
watcher/
├── twitter_watcher.py         ← Twitter/X watcher
└── twitter_auth.py            ← One-time login session

AI_Employee_Vault/.claude/commands/
└── draft-tweet.md             ← Draft tweets for approval
```

### Manual Steps Required
1. Login to Twitter in browser (Playwright saves session)

---

## Phase 4: Odoo Community + MCP Server
**Estimated:** 10-12 hours
**Approach:** Odoo 19 Community (local) + Python MCP server via JSON-RPC API

### What It Does
- **Odoo:** Self-hosted accounting/ERP system (local, free)
- **MCP Server:** Claude can read/write Odoo data
- **Features:**
  - Create invoices in Odoo
  - Read transactions and revenue
  - Track projects and tasks
  - All write actions require HITL approval

### Manual Steps Required
1. Install Odoo 19 Community (Docker recommended)
2. Configure company, chart of accounts
3. Create API user in Odoo

### Files To Create
```
mcp-servers/
└── odoo-mcp/
    ├── server.py              ← Odoo MCP server (JSON-RPC)
    └── pyproject.toml

AI_Employee_Vault/
└── .mcp.json                  ← Add odoo server config
```

### MCP Tools Exposed
- `get_revenue(period)` — monthly/weekly revenue from Odoo
- `list_invoices(status)` — pending/paid invoices
- `create_invoice_draft(client, amount, description)` — draft only
- `get_expenses(period)` — business expenses
- `list_projects()` — active projects and status

### Docker Install (Recommended)
```powershell
# Install Docker Desktop first, then:
docker run -d -p 8069:8069 --name odoo19 odoo:19
```

---

## Phase 5: CEO Briefing + Weekly Accounting Audit
**Estimated:** 4-5 hours
**Dependency:** Phase 4 (Odoo) must be complete

### What It Does
Every Sunday at 9 PM, creates a "Monday Morning CEO Briefing":
- Revenue this week (from Odoo)
- Pending invoices
- Business task completion rate
- Bottlenecks identified
- Proactive suggestions (e.g., "Software X unused for 30 days")
- Next week priorities

### Files To Create
```
AI_Employee_Vault/
└── Business_Goals.md          ← Revenue targets + KPIs

AI_Employee_Vault/.claude/commands/
└── ceo-briefing.md            ← Generate CEO briefing skill
```

### Briefing Output
```
AI_Employee_Vault/Briefings/
└── MONDAY_BRIEFING_YYYY-MM-DD.md
```

---

## Phase 6: Error Recovery + Graceful Degradation
**Estimated:** 3-4 hours

### What It Does
System keeps running even when components fail:

| Component Failure | Recovery |
|-------------------|----------|
| Gmail API down | Queue locally, process when restored |
| LinkedIn auth expired | Alert in Dashboard, skip gracefully |
| Odoo unreachable | Cache last known data, alert human |
| Watcher crash | Auto-restart via Task Scheduler |
| Claude unavailable | Queue builds up, process when available |

### Files To Create
```
watcher/
├── health_monitor.py          ← Check all components every 5 min
└── error_recovery.py          ← Recovery strategies
```

### Dashboard Integration
- `Dashboard.md` gets a **System Health** section
- Red/Yellow/Green status per component
- Last error logged with timestamp

---

## Phase 7: Enhanced Agent Skills + Final Docs
**Estimated:** 2-3 hours

### New Agent Skills
```
AI_Employee_Vault/.claude/commands/
├── ceo-briefing.md            ← Generate Monday CEO briefing
├── draft-social-post.md       ← Draft for ALL platforms (LinkedIn/FB/IG/Twitter)
├── draft-tweet.md             ← Twitter-specific post draft
├── odoo-audit.md              ← Query Odoo for business metrics
└── system-health.md           ← Check all watcher statuses
```

### Documentation
```
Hackathon0/
├── README.md                  ← Update with Gold features
├── ARCHITECTURE.md            ← Detailed architecture + lessons learned
└── SECURITY.md                ← Credential handling disclosure
```

---

## Phase Order & Dependencies

```
Phase 1 (Ralph Wiggum Loop)    ← independent, do first
    ↓
Phase 2 (Facebook/Instagram)   ← independent
    ↓
Phase 3 (Twitter/X)            ← independent
    ↓
Phase 4 (Odoo + MCP)           ← needs Docker/Odoo setup
    ↓
Phase 5 (CEO Briefing)         ← needs Odoo data
    ↓
Phase 6 (Error Recovery)       ← needs all components ready
    ↓
Phase 7 (Skills + Docs)        ← final polish
```

---

## Folder Structure After Gold

```
Hackathon0/
├── README.md                  ← Updated
├── ARCHITECTURE.md            ← NEW
├── SECURITY.md                ← NEW
├── BRONZE_TIER_PLAN.md
├── SILVER_TIER_PLAN.md
├── GOLD_TIER_PLAN.md          ← This file
│
├── AI_Employee_Vault/
│   ├── Dashboard.md           ← Includes System Health section
│   ├── Company_Handbook.md
│   ├── Business_Goals.md      ← NEW (revenue targets + KPIs)
│   ├── CLAUDE.md
│   ├── .claude/
│   │   ├── commands/          ← 12 Agent Skills (was 7)
│   │   ├── hooks/
│   │   │   ├── post_write_hook.py  ← existing
│   │   │   └── stop_hook.py        ← NEW (Ralph Wiggum)
│   │   └── settings.json      ← Stop hook added
│   └── .mcp.json              ← email + odoo servers
│
├── watcher/
│   ├── base_watcher.py        ✅ exists
│   ├── filesystem_watcher.py  ✅ exists
│   ├── gmail_watcher.py       ✅ exists
│   ├── linkedin_watcher.py    ✅ exists
│   ├── facebook_watcher.py    ← NEW
│   ├── twitter_watcher.py     ← NEW
│   ├── scheduler.py           ✅ exists (will be enhanced)
│   ├── ralph_wiggum.py        ← NEW
│   ├── health_monitor.py      ← NEW
│   └── error_recovery.py      ← NEW
│
└── mcp-servers/
    ├── email-mcp/             ✅ exists
    └── odoo-mcp/              ← NEW
        ├── server.py
        └── pyproject.toml
```

---

## Key Decisions

| Decision | Reason |
|----------|--------|
| Playwright for FB/IG/Twitter | No free API access for posting |
| Odoo 19 Community via Docker | Free, local, JSON-RPC API available |
| Ralph Wiggum via Stop hook | Claude Code native mechanism |
| Error recovery via health monitor | Keeps system alive without manual intervention |
| Draft-first for all social posts | Safety — never auto-post without approval |

---

## User Manual Steps Required (Gold)

### For Facebook/Instagram:
1. [ ] Facebook Business Page hona chahiye
2. [ ] `python facebook_watcher.py --login` run karo (browser khulega)
3. [ ] Manually login karo, session save ho jaega

### For Twitter/X:
1. [ ] Twitter account hona chahiye
2. [ ] `python twitter_watcher.py --login` run karo
3. [ ] Manually login karo

### For Odoo:
1. [ ] Docker Desktop install karo
2. [ ] `docker run -d -p 8069:8069 --name odoo19 odoo:19` run karo
3. [ ] Browser mein `http://localhost:8069` kholo
4. [ ] Company setup karo aur database create karo
5. [ ] API user create karo settings mein

---

## Next Step
User approves this plan → Start Phase 1 (Ralph Wiggum Loop)
