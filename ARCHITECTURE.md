# Digital FTE — System Architecture

> Personal AI Employee built on Claude Code, Obsidian, and Python automation.

---

## High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────────┐
│                        PERCEPTION LAYER                             │
│                     (Python Watchers)                               │
│                                                                     │
│  gmail_watcher.py    linkedin_watcher.py    facebook_watcher.py    │
│  (every 2 min)       (every 30 min)         (every 30 min)         │
│                                                                     │
│  twitter_watcher.py  health_monitor.py      scheduler.py           │
│  (every 30 min)      (every 60 min)         (master loop)          │
└────────────────────────────┬────────────────────────────────────────┘
                             │ writes files to
                             ▼
┌─────────────────────────────────────────────────────────────────────┐
│                     MEMORY / VAULT LAYER                            │
│                  (Obsidian + Markdown Files)                        │
│                                                                     │
│  Inbox/          Needs_Action/    Pending_Approval/   Approved/    │
│  Done/           Rejected/        Plans/              Logs/        │
│  Briefings/      Dashboard.md     Company_Handbook.md              │
└────────────────────────────┬────────────────────────────────────────┘
                             │ Claude reads & writes
                             ▼
┌─────────────────────────────────────────────────────────────────────┐
│                      REASONING LAYER                                │
│                  (Claude Code + Agent Skills)                       │
│                                                                     │
│  /status              /ceo-briefing        /health-check           │
│  /process-inbox       /reply-email         /send-email             │
│  /draft-linkedin-post /draft-twitter-post  /draft-facebook-post    │
│  /accounting-audit    /create-invoice      /weekly-audit           │
│  /ralph-loop          /check-approvals     /generate-briefing      │
│                                                                     │
│  Hooks:                                                             │
│  ├── PostToolUse → post_write_hook.py  (auto-log every file write) │
│  └── Stop → stop_hook.py              (Ralph Wiggum Loop)          │
└────────────────────────────┬────────────────────────────────────────┘
                             │ calls
                             ▼
┌─────────────────────────────────────────────────────────────────────┐
│                       ACTION LAYER                                  │
│                     (MCP Servers)                                   │
│                                                                     │
│  email-mcp/server.py          odoo-mcp/server.py                  │
│  ├── draft_email()            ├── odoo_status()                    │
│  ├── send_approved_email()    ├── list_customers()                 │
│  └── list_drafts()            ├── list_invoices()                  │
│                               ├── list_products()                  │
│                               ├── list_sales_orders()              │
│                               ├── accounting_summary()             │
│                               ├── create_invoice()                 │
│                               └── search_customer()               │
└────────────────────────────┬────────────────────────────────────────┘
                             │ connects to
                             ▼
┌─────────────────────────────────────────────────────────────────────┐
│                     EXTERNAL SERVICES                               │
│                                                                     │
│  Gmail API          LinkedIn (Playwright)   Facebook (Playwright)  │
│  Twitter (Playwright)  Odoo 17 (Docker)     PostgreSQL (Docker)    │
└─────────────────────────────────────────────────────────────────────┘
```

---

## Component Details

### Perception Layer — Watchers

| File | Schedule | Function |
|------|----------|----------|
| `watcher/gmail_watcher.py` | Every 2 min | Polls Gmail inbox, creates Needs_Action files |
| `watcher/linkedin_watcher.py` | Every 30 min | Checks Approved/ for LinkedIn posts, publishes via Playwright |
| `watcher/facebook_watcher.py` | Every 30 min | Checks Approved/ for Facebook/Instagram posts, publishes via Playwright |
| `watcher/twitter_watcher.py` | Every 30 min | Checks Approved/ for Twitter posts, publishes via Playwright (supports threads) |
| `watcher/health_monitor.py` | Every 60 min | Checks all services, creates alerts if anything is down |
| `watcher/scheduler.py` | Always running | Master loop — runs all watchers on schedule |
| `watcher/ralph_wiggum.py` | On demand | CLI to start/stop/status Ralph Wiggum loops |

**Scheduler is registered as Windows Task Scheduler task** (`AIEmployee_Scheduler`) — auto-starts on boot.

---

### Memory Layer — Vault

Obsidian vault at `AI_Employee_Vault/`. All files are plain Markdown.

```
AI_Employee_Vault/
├── .claude/
│   ├── settings.json          ← Claude Code hooks config
│   ├── hooks/
│   │   ├── post_write_hook.py ← Auto-log every file write
│   │   └── stop_hook.py       ← Ralph Wiggum Loop stop hook
│   └── commands/              ← Agent skills (slash commands)
│       ├── status.md
│       ├── ceo-briefing.md
│       ├── health-check.md
│       ├── accounting-audit.md
│       ├── create-invoice.md
│       ├── send-email.md
│       ├── draft-linkedin-post.md
│       ├── draft-twitter-post.md
│       ├── draft-facebook-post.md
│       ├── reply-email.md
│       ├── check-approvals.md
│       ├── weekly-audit.md
│       ├── ralph-loop.md
│       ├── process-inbox.md
│       ├── generate-briefing.md
│       └── update-dashboard.md
├── .mcp.json                  ← MCP server registration
├── CLAUDE.md                  ← Claude's operating instructions
├── Dashboard.md               ← Live status dashboard
├── Company_Handbook.md        ← Rules and policies
├── Inbox/                     ← Raw inputs from watchers
├── Needs_Action/              ← Processed items waiting for Claude
├── Pending_Approval/          ← Claude's drafts awaiting human approval
├── Approved/                  ← Human approved — watchers execute these
├── Rejected/                  ← Rejected items archive
├── Done/                      ← Completed items archive
├── Plans/                     ← Claude's task plans
├── Logs/                      ← Activity + health logs
└── Briefings/                 ← CEO briefings + audit reports
```

---

### Reasoning Layer — Claude Code

Claude Code is the AI brain. It:
1. Reads files from Needs_Action/
2. Reasons about what to do (using Company_Handbook.md rules)
3. Takes action via MCP tools or file writes
4. Requests approval via Pending_Approval/ for sensitive actions
5. Logs everything to Logs/

**Agent Skills** (slash commands in `.claude/commands/`):

| Skill | Purpose |
|-------|---------|
| `/status` | Quick system overview |
| `/ceo-briefing` | Daily CEO briefing (email + social + Odoo) |
| `/health-check` | Full system diagnostic |
| `/accounting-audit` | Odoo financial audit |
| `/create-invoice` | Create Odoo draft invoice |
| `/send-email` | Compose + HITL email send |
| `/draft-linkedin-post` | Draft + publish LinkedIn post |
| `/draft-twitter-post` | Draft + publish tweet/thread |
| `/draft-facebook-post` | Draft + publish Facebook/Instagram post |
| `/reply-email` | Draft email reply |
| `/check-approvals` | Check + expire pending approvals |
| `/weekly-audit` | Weekly business audit |
| `/ralph-loop` | Start autonomous multi-step task loop |
| `/process-inbox` | Process Needs_Action/ items |
| `/generate-briefing` | Create summary briefing |
| `/update-dashboard` | Refresh Dashboard.md |

**Hooks:**

| Hook | File | Trigger |
|------|------|---------|
| PostToolUse | `post_write_hook.py` | After every Write/Edit — logs to Logs/ |
| Stop | `stop_hook.py` | When Claude tries to stop — checks active_task.json |

---

### Action Layer — MCP Servers

**Email MCP** (`mcp-servers/email-mcp/server.py`):
- Creates Gmail drafts via Google API
- Sends approved drafts
- Lists current drafts

**Odoo MCP** (`mcp-servers/odoo-mcp/server.py`):
- Connects to Odoo via JSON-RPC
- 8 tools: customers, invoices, products, sales orders, accounting summary, create invoice, search customer, status check

---

### External Services

| Service | Access Method | Auth |
|---------|--------------|------|
| Gmail | Google API (OAuth 2.0) | `credentials/token.json` |
| LinkedIn | Playwright browser | Session cookies |
| Facebook | Playwright browser | Email/password |
| Twitter/X | Playwright browser | Email/password |
| Odoo 17 | JSON-RPC (Docker) | Username/password |
| PostgreSQL | Via Odoo/Docker | Docker internal |

---

## Key Design Patterns

### HITL (Human-in-the-Loop)

```
Claude drafts → Pending_Approval/DRAFT_*.md
Human moves → Approved/DRAFT_*.md
Watcher detects → Executes + moves to Done/
```

### Ralph Wiggum Loop

```
User starts task → ralph_wiggum.py creates active_task.json
Claude works → tries to stop
stop_hook.py checks → task in Done/? No → re-inject prompt (exit 2)
Claude continues → repeats until Done/ or max iterations
```

### Event-Driven File Flow

```
External Event → Watcher → Needs_Action file
Claude reads → Plans/ + acts
Sensitive action → Pending_Approval
Human approves → Approved
Watcher executes → Done
Everything logged → Logs/
```

---

## Tier Summary

| Tier | Features |
|------|---------|
| Bronze | Vault structure, Gmail watcher, CLAUDE.md, basic skills, PostToolUse hook |
| Silver | LinkedIn publisher, Email MCP, Task Scheduler, enhanced HITL, reply-email, weekly-audit |
| Gold | Ralph Wiggum Loop, Facebook/Instagram, Twitter/X, Odoo ERP + MCP, CEO Briefing, Accounting Audit, Health Monitor, 16 agent skills |
