# Digital FTE — Personal AI Employee
### Hackathon 0 | Panaversity | Built by Muhammad Umer Bhatti

A fully autonomous AI Employee that manages business workflows using **Claude Code** as the reasoning engine and **Obsidian** as the GUI/memory system.

---

## What Is This?

A "Digital FTE" (Full-Time Equivalent) — an AI agent that works like a real employee:

- Watches your inbox, Gmail, LinkedIn, Twitter, and Facebook for tasks
- Reads and understands them using Claude AI
- Creates plans with human approval gates
- Takes safe actions autonomously
- Asks for human approval before anything irreversible
- Manages your Odoo ERP — invoices, customers, sales orders
- Sends daily CEO briefings and weekly accounting audits
- Logs everything for full auditability

| Tier | Features |
|------|---------|
| **Bronze** | Filesystem watcher + Claude reasoning + HITL approval workflow |
| **Silver** | Gmail + LinkedIn, Email MCP, Task Scheduler, 7 Agent Skills |
| **Gold** | Twitter, Facebook, Odoo ERP, Ralph Wiggum Loop, CEO Briefing, Accounting Audit, Health Monitor, 16 Skills |

---

## Architecture

```
┌─────────────────────────────────────────────────────────────────────┐
│                        PERCEPTION LAYER                             │
│  gmail_watcher.py    linkedin_watcher.py    facebook_watcher.py    │
│  twitter_watcher.py  health_monitor.py      scheduler.py           │
│  (Gmail: 2min)       (Social: 30min)        (Health: 60min)        │
└────────────────────────────┬────────────────────────────────────────┘
                             │ writes files to
                             ▼
┌─────────────────────────────────────────────────────────────────────┐
│                       AI_EMPLOYEE_VAULT/                            │
│  Inbox/  Needs_Action/  Pending_Approval/  Approved/  Done/        │
│  Plans/  Logs/          Briefings/         Rejected/               │
└────────────────────────────┬────────────────────────────────────────┘
                             │ Claude reads & writes
                             ▼
┌─────────────────────────────────────────────────────────────────────┐
│                      REASONING ENGINE                               │
│              Claude Code (claude-sonnet-4-6)                        │
│                                                                     │
│  16 Agent Skills  |  Stop Hook (Ralph Wiggum)  |  PostToolUse Hook │
└────────────────────────────┬────────────────────────────────────────┘
                             │ MCP tools
                             ▼
┌─────────────────────────────────────────────────────────────────────┐
│                       ACTION LAYER                                  │
│   Email MCP (Gmail API)        Odoo MCP (JSON-RPC)                 │
│   LinkedIn (Playwright)        Facebook (Playwright)                │
│   Twitter (Playwright)         Odoo 17 (Docker)                    │
└─────────────────────────────────────────────────────────────────────┘
```

---

## Project Structure

```
Hackathon0/
├── README.md                    ← You are here
├── ARCHITECTURE.md              ← Detailed system architecture
├── SECURITY.md                  ← Security notes and guidelines
├── GOLD_TIER_PLAN.md            ← Gold implementation plan
├── docker-compose.yml           ← Odoo 17 + PostgreSQL
│
├── AI_Employee_Vault/           ← Obsidian vault (GUI + Memory)
│   ├── Dashboard.md             ← Live status dashboard
│   ├── Company_Handbook.md      ← AI rules of engagement
│   ├── CLAUDE.md                ← Claude Code operating instructions
│   ├── .mcp.json                ← MCP server config (email + odoo)
│   ├── .claude/
│   │   ├── settings.json        ← Hooks config
│   │   ├── hooks/
│   │   │   ├── post_write_hook.py   ← Auto-logs every file write
│   │   │   └── stop_hook.py         ← Ralph Wiggum Loop
│   │   └── commands/            ← 16 Agent Skills
│   │       ├── status.md
│   │       ├── ceo-briefing.md
│   │       ├── health-check.md
│   │       ├── accounting-audit.md
│   │       ├── create-invoice.md
│   │       ├── send-email.md
│   │       ├── draft-linkedin-post.md
│   │       ├── draft-twitter-post.md
│   │       ├── draft-facebook-post.md
│   │       ├── reply-email.md
│   │       ├── check-approvals.md
│   │       ├── weekly-audit.md
│   │       ├── ralph-loop.md
│   │       ├── process-inbox.md
│   │       ├── generate-briefing.md
│   │       └── update-dashboard.md
│   ├── Inbox/
│   ├── Needs_Action/
│   ├── Plans/
│   ├── Pending_Approval/
│   ├── Approved/
│   ├── Rejected/
│   ├── Done/
│   ├── Briefings/
│   └── Logs/
│
├── watcher/                     ← Python perception layer
│   ├── scheduler.py             ← Master scheduler (all watchers)
│   ├── gmail_watcher.py         ← Gmail inbox monitor
│   ├── linkedin_watcher.py      ← LinkedIn auto-publisher
│   ├── facebook_watcher.py      ← Facebook/Instagram auto-publisher
│   ├── twitter_watcher.py       ← Twitter/X auto-publisher (threads)
│   ├── health_monitor.py        ← System health checker
│   ├── ralph_wiggum.py          ← Task loop state manager
│   ├── filesystem_watcher.py    ← Inbox folder watcher
│   ├── gmail_auth.py            ← One-time Gmail OAuth setup
│   ├── setup_scheduler.ps1      ← Windows Task Scheduler setup
│   ├── pyproject.toml
│   └── credentials/             ← OAuth tokens (gitignored)
│
└── mcp-servers/
    ├── email-mcp/               ← Gmail MCP Server
    │   ├── server.py
    │   └── pyproject.toml
    └── odoo-mcp/                ← Odoo ERP MCP Server
        ├── server.py
        └── pyproject.toml
```

---

## Quick Start

### Prerequisites
- Python 3.11+
- Claude Code CLI (`npm install -g @anthropic-ai/claude-code`)
- Docker Desktop (for Odoo)
- UV package manager (`pip install uv`)
- Obsidian (optional but recommended for vault GUI)

### 1. Install Dependencies

```powershell
cd watcher
uv sync
uv add playwright
uv run playwright install chromium
```

### 2. Start Odoo (Gold)

```powershell
cd "C:\Users\Umer Bhatti\Documents\Hackathons\Hackathon0"
docker compose up -d
# Open http://localhost:8069 → create database → install modules
```

### 3. Gmail Setup

```powershell
cd watcher
uv run python gmail_auth.py    # One-time OAuth — browser opens
```

### 4. Social Media Credentials

```powershell
# Facebook
copy credentials\facebook_credentials.json.example credentials\facebook_credentials.json
# Edit the file with your email + password

# Twitter
copy credentials\twitter_credentials.json.example credentials\twitter_credentials.json
# Edit the file with your email + username + password

# LinkedIn — login via browser (one-time)
uv run python linkedin_watcher.py --login
```

### 5. Start Watchers

```powershell
cd watcher
uv run python scheduler.py
# Gmail: every 2min | LinkedIn/FB/Twitter: every 30min | Health: every 60min
```

### 6. Windows Task Scheduler (Auto-start on boot)

```powershell
# Run as Administrator
cd watcher
.\setup_scheduler.ps1
```

### 7. Open Vault in Claude Code

```powershell
cd AI_Employee_Vault
claude
```

---

## How It Works

### Email Flow (Gmail)
```
New email arrives
→ gmail_watcher.py detects (every 2 min)
→ Creates Needs_Action/ACTION_EMAIL_*.md
→ Run /reply-email in Claude Code
→ Claude drafts reply → Pending_Approval/
→ Move to Approved/ → Email MCP sends it
```

### Social Media Flow (LinkedIn / Twitter / Facebook)
```
Run /draft-linkedin-post (or twitter/facebook)
→ Claude reads context → writes post
→ Saved to Pending_Approval/LINKEDIN_POST_*.md
→ Move to Approved/
→ Watcher detects → Playwright publishes post
```

### Autonomous Task Flow (Ralph Wiggum Loop)
```
Run /ralph-loop "task description"
→ Task file created in Needs_Action/
→ Claude starts working
→ Claude tries to stop → Stop hook checks Done/
→ Task not in Done/ → re-inject prompt → Claude continues
→ Task moved to Done/ → loop ends
```

### CEO Morning Briefing (Daily 8 AM)
```
Scheduler creates ACTION_BRIEFING file
→ Claude runs /ceo-briefing
→ Pulls Gmail, Logs, Odoo data
→ Saves to Briefings/CEO_BRIEFING_YYYYMMDD.md
```

### Health Monitoring (Every Hour)
```
health_monitor.py runs (11 checks)
→ Saves Logs/HEALTH_*.md
→ If any service DOWN → creates Needs_Action/ACTION_HEALTH_ALERT_*.md
```

---

## Agent Skills (16 Slash Commands)

### Daily Operations
| Skill | What It Does |
|-------|-------------|
| `/status` | Quick system overview — vault counts, active tasks, health |
| `/ceo-briefing` | Full morning briefing: email + social + Odoo |
| `/process-inbox` | Scan Needs_Action, analyze, execute or request approval |
| `/check-approvals` | Review pending approvals, expire old ones |
| `/update-dashboard` | Refresh Dashboard.md |
| `/generate-briefing` | Summary briefing to Briefings/ |

### Communication
| Skill | What It Does |
|-------|-------------|
| `/reply-email` | Draft reply to email in Needs_Action/ |
| `/send-email` | Compose and send new email (with HITL) |

### Social Media
| Skill | What It Does |
|-------|-------------|
| `/draft-linkedin-post` | Draft + HITL publish to LinkedIn |
| `/draft-twitter-post` | Draft + HITL publish tweet or thread |
| `/draft-facebook-post` | Draft + HITL publish to Facebook/Instagram |

### Business / Odoo ERP
| Skill | What It Does |
|-------|-------------|
| `/create-invoice` | Create Odoo draft invoice via MCP |
| `/accounting-audit` | Full Odoo financial audit report |
| `/weekly-audit` | Weekly business review + accounting |

### Automation
| Skill | What It Does |
|-------|-------------|
| `/ralph-loop` | Start autonomous multi-step task loop |
| `/health-check` | Full system diagnostic (11 checks) |

---

## MCP Servers

### Email MCP (`mcp-servers/email-mcp/`)
```
draft_email(to, subject, body)    → Creates Gmail draft + approval file
send_approved_email(draft_id)     → Sends approved draft
list_drafts()                     → Lists current drafts
```

### Odoo MCP (`mcp-servers/odoo-mcp/`)
```
odoo_status()             → Connection check
list_customers(limit)     → Customer list
list_invoices(state)      → Invoices (filter: draft/posted/all)
list_products(limit)      → Products and services
list_sales_orders(state)  → Sales orders
accounting_summary()      → Revenue, receivables, totals
create_invoice(...)       → Create draft invoice
search_customer(name)     → Search customer by name
```

---

## Human-in-the-Loop (HITL)

**Nothing irreversible happens without your approval.**

| Action | Approval Method |
|--------|----------------|
| Send email | Move `Pending_Approval/EMAIL_*.md` → `Approved/` |
| Publish LinkedIn post | Move `Pending_Approval/LINKEDIN_POST_*.md` → `Approved/` |
| Publish Twitter post | Move `Pending_Approval/TWITTER_POST_*.md` → `Approved/` |
| Publish Facebook post | Move `Pending_Approval/FACEBOOK_POST_*.md` → `Approved/` |

```
Pending_Approval/  →  move to Approved/   →  AI/watcher executes
                   →  move to Rejected/   →  AI logs and skips
```

Approvals expire after 24 hours (auto-rejected by `/check-approvals`).

---

## Hooks

| Hook | File | What It Does |
|------|------|-------------|
| PostToolUse | `post_write_hook.py` | Auto-logs every Claude file write to Logs/ |
| Stop | `stop_hook.py` | Ralph Wiggum Loop — re-injects prompt until task is in Done/ |

---

## Scheduler

| Task | Frequency |
|------|-----------|
| Gmail check | Every 2 minutes |
| LinkedIn approved posts | Every 30 minutes |
| Facebook/Instagram posts | Every 30 minutes |
| Twitter/X posts | Every 30 minutes |
| Health monitor | Every 60 minutes |
| Dashboard refresh | Every 15 minutes |
| CEO Briefing task | Daily 8:00 AM |
| Weekly Audit task | Sunday 9:00 PM |

---

## Built With

- **Claude Code** — AI reasoning engine (claude-sonnet-4-6)
- **Python + UV** — Watcher scripts and MCP servers
- **Playwright** — LinkedIn, Facebook, Twitter browser automation
- **Gmail API** — Email monitoring and sending (OAuth 2.0)
- **MCP (Model Context Protocol)** — Email + Odoo action layer
- **Odoo 17 Community** — ERP (Docker)
- **PostgreSQL 15** — Odoo database (Docker)
- **Obsidian** — Vault GUI and long-term memory
- **Windows Task Scheduler** — Auto-start on boot

---

*Built for Hackathon 0 — Panaversity | March 2026*
