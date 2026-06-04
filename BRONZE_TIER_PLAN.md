# Bronze Tier Implementation Plan
## Hackathon 0 - Personal AI Employee (Digital FTE)

---

## Target: Bronze Tier (Foundation - Minimum Viable Deliverable)
**Estimated Time:** 8-12 hours
**Status:** ✅ Complete

---

## Requirements Checklist

- [x] Obsidian vault with Dashboard.md and Company_Handbook.md ✅
- [x] One working Watcher script (Filesystem chosen over Gmail - no API setup needed) ✅
- [x] Claude Code successfully reading from and writing to the vault ✅
- [x] Basic folder structure: /Inbox, /Needs_Action, /Done ✅
- [x] All AI functionality implemented as Agent Skills ✅

---

## Folder Structure

```
Hackathon0/
├── AI_Employee_Vault/              ← Obsidian Vault
│   ├── Dashboard.md                ← Real-time AI Employee status
│   ├── Company_Handbook.md         ← Rules of Engagement for AI
│   ├── CLAUDE.md                   ← Instructions for Claude Code
│   ├── Inbox/                      ← Drop files here to trigger AI
│   ├── Needs_Action/               ← Auto-generated action files
│   ├── Done/                       ← Completed tasks archive
│   ├── Plans/                      ← Claude-generated plan files
│   ├── Logs/                       ← Audit log files (JSON)
│   ├── Pending_Approval/           ← Awaiting human approval
│   ├── Approved/                   ← Human approved - ready to execute
│   ├── Rejected/                   ← Human rejected
│   └── Briefings/                  ← Generated briefing reports
│
└── watcher/                        ← Python UV Project
    ├── pyproject.toml              ← UV project config + dependencies
    ├── .env.example                ← Environment variables template
    ├── .env                        ← Actual secrets (gitignored)
    ├── base_watcher.py             ← Abstract BaseWatcher class
    ├── filesystem_watcher.py       ← File drop watcher (Bronze)
    └── orchestrator.py             ← Master process manager
```

---

## Phase 1: Vault Setup
**Files to create:**

### 1.1 Folder Structure
Create all required directories inside AI_Employee_Vault:
- Inbox/
- Needs_Action/
- Done/
- Plans/
- Logs/
- Pending_Approval/
- Approved/
- Rejected/
- Briefings/
- .claude/skills/

### 1.2 Dashboard.md
Real-time status dashboard showing:
- AI Employee status (Active/Idle)
- Pending items count
- Recent activity log
- Last updated timestamp

### 1.3 Company_Handbook.md
Rules of Engagement for AI:
- Communication style rules
- What requires human approval
- What can be auto-processed
- Business context (placeholder)

### 1.4 CLAUDE.md
Instructions for Claude Code when working in this vault:
- Vault structure explanation
- How to read Needs_Action
- How to write Plans
- How to update Dashboard
- Skills available

---

## Phase 2: Agent Skills
**Location:** AI_Employee_Vault/.claude/skills/

### Skill 1: process-inbox
- Read all files in /Needs_Action
- Analyze each file
- Create a Plan.md in /Plans
- Update Dashboard.md
- Move processed file to /Done

### Skill 2: update-dashboard
- Scan all folders
- Count pending items
- Update Dashboard.md with current status
- Timestamp the update

### Skill 3: generate-briefing
- Read Dashboard.md
- Read recent /Done files
- Read /Plans
- Generate summary briefing in /Briefings

---

## Phase 3: Python UV Project (Filesystem Watcher)

### Why Filesystem (not Gmail)?
- Gmail requires Google Cloud Console + OAuth setup (2-3 hours extra)
- Filesystem watcher: zero credentials, works immediately
- Both demonstrate the same Watcher pattern
- Gmail can be added in Silver tier

### 3.1 pyproject.toml
UV project with dependencies:
- watchdog (filesystem monitoring)
- python-dotenv (env vars)
- loguru (logging)

### 3.2 base_watcher.py
Abstract base class (from document):
- __init__ with vault_path, check_interval
- abstract check_for_updates()
- abstract create_action_file()
- run() loop with error handling

### 3.3 filesystem_watcher.py
Concrete implementation:
- Watches /Inbox folder for new files
- On file creation → copies to /Needs_Action
- Creates .md metadata file with frontmatter
- DRY_RUN mode by default (safe)

### 3.4 orchestrator.py
Master process:
- Starts filesystem watcher
- Monitors /Approved folder
- Basic process management

---

## Phase 4: Integration Test

End-to-end test flow:
1. Drop any file into AI_Employee_Vault/Inbox/
2. Verify Needs_Action/ gets a .md file automatically
3. Run Claude Code with /process-inbox skill
4. Verify Plans/ gets a new plan file
5. Verify Dashboard.md is updated
6. Verify original item moved to Done/

---

## Phase 5: CLAUDE.md Hooks (Optional but Good)

Add to CLAUDE.md:
- PreToolUse hook: log all file operations
- PostToolUse hook: update dashboard after writes

---

## Files To Create (Total)

| File | Phase | Priority |
|------|-------|----------|
| AI_Employee_Vault/Dashboard.md | 1 | MUST |
| AI_Employee_Vault/Company_Handbook.md | 1 | MUST |
| AI_Employee_Vault/CLAUDE.md | 1 | MUST |
| AI_Employee_Vault/.claude/skills/process-inbox.md | 2 | MUST |
| AI_Employee_Vault/.claude/skills/update-dashboard.md | 2 | MUST |
| AI_Employee_Vault/.claude/skills/generate-briefing.md | 2 | MUST |
| watcher/pyproject.toml | 3 | MUST |
| watcher/base_watcher.py | 3 | MUST |
| watcher/filesystem_watcher.py | 3 | MUST |
| watcher/.env.example | 3 | MUST |
| watcher/orchestrator.py | 3 | SHOULD |

---

## Decision Log

| Decision | Reason |
|----------|--------|
| Filesystem Watcher (not Gmail) | No API credentials needed, faster setup, same pattern |
| Python UV project | Document requirement, modern Python tooling |
| DRY_RUN=true default | Safety during development |
| Skills in .claude/skills/ | Document requirement - Agent Skills |

---

## Next Step
User approves this plan → Start Phase 1 (Vault Setup)
