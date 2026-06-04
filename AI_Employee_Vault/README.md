# AI Employee Vault — Bronze Tier
### Hackathon 0 | Panaversity | Built by Muhammad Umer Bhatti

This is the **AI Employee Vault** — the brain and memory of your Digital FTE (Full-Time Equivalent). It runs entirely on your local machine using Claude Code as the reasoning engine.

---

## What Is This?

A structured folder system that acts as an AI employee's workspace:

- **Inbox** — Drop tasks here
- **Claude** reads them, makes plans, and acts
- **Approval gates** stop anything irreversible
- **Logs** record everything for auditability

---

## Vault Structure

```
AI_Employee_Vault/
├── Dashboard.md          ← Live status — check this first
├── Company_Handbook.md   ← Rules and business context for AI
├── CLAUDE.md             ← Instructions for Claude Code
│
├── .claude/
│   ├── commands/         ← Agent Skills (slash commands)
│   │   ├── process-inbox.md
│   │   ├── update-dashboard.md
│   │   └── generate-briefing.md
│   ├── hooks/
│   │   └── post_write_hook.py  ← Auto-logs every Claude action
│   └── settings.json     ← Hook configuration
│
├── Inbox/                ← Drop files here to create tasks
├── Needs_Action/         ← AI reads these (ACTION_*.md files)
├── Plans/                ← AI writes plans here
├── Pending_Approval/     ← Waits for your approval
├── Approved/             ← Move here to approve
├── Rejected/             ← Move here to reject
├── Done/                 ← Completed tasks
├── Briefings/            ← Daily summaries
└── Logs/                 ← Full audit trail (JSON)
```

---

## How To Use

### Step 1 — Open Vault in Claude Code

```powershell
cd AI_Employee_Vault
claude
```

### Step 2 — Start the Filesystem Watcher

In a separate terminal:

```powershell
cd ..\watcher
uv run python filesystem_watcher.py
```

### Step 3 — Drop a Task

Create any file in `Inbox/` — e.g. `client_invoice.pdf`, `task.txt`, `meeting_notes.md`

The watcher instantly creates `ACTION_*.md` in `Needs_Action/`.

### Step 4 — Run Agent Skills in Claude Code

```
/process-inbox       ← Process all pending tasks
/update-dashboard    ← Refresh counts and status
/generate-briefing   ← Write daily summary
```

### Step 5 — Handle Approvals

If Claude needs to do something sensitive, it creates a file in `Pending_Approval/`.

- **Approve** → Move file to `Approved/`
- **Reject** → Move file to `Rejected/`

---

## Agent Skills

| Skill | What It Does |
|-------|-------------|
| `/process-inbox` | Scan Needs_Action/, analyze tasks, execute safe actions or request approval |
| `/update-dashboard` | Count all folders, update Dashboard.md with current status |
| `/generate-briefing` | Read all vault data, write briefing to Briefings/ |

---

## Human-in-the-Loop Rules

**Claude never takes these actions without your approval:**
- Sending emails or messages
- Financial decisions
- Client communications
- Deleting or modifying important files

**Claude can do these automatically:**
- Reading and analyzing tasks
- Writing plans and summaries
- Creating draft files
- Updating the dashboard

---

## Audit Trail

Every Claude action is automatically logged to `Logs/YYYY-MM-DD.json`:

```json
{
  "timestamp": "2026-03-19T10:30:00",
  "action_type": "file_written",
  "actor": "claude_code",
  "file": "Plans/PLAN_invoice_20260319.md",
  "result": "success"
}
```

The `post_write_hook.py` runs automatically after every Claude file write.

---

## Dashboard

Open `Dashboard.md` to see live status:

```
| Folder           | Count |
|------------------|-------|
| Needs Action     | 3     |
| Pending Approval | 1     |
| Plans            | 5     |
| Done             | 40    |
```

Run `/update-dashboard` to refresh counts.

---

## File Naming Conventions

| Prefix | Location | Created By |
|--------|----------|-----------|
| `ACTION_*.md` | Needs_Action/ | Watcher scripts |
| `PLAN_*.md` | Plans/ | Claude |
| `APPROVAL_*.md` | Pending_Approval/ | Claude |
| `BRIEFING_*.md` | Briefings/ | Claude |

---

*Part of Digital FTE — Hackathon 0 | March 2026*
