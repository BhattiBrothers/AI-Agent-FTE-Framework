---
name: update-dashboard
description: Scan all vault folders and refresh Dashboard.md with current counts, status, and recent activity.
---

You are updating the AI Employee Dashboard. Follow these steps:

## Step 1: Count Items in Each Folder
Count files in each folder (exclude .gitkeep files):
- `Needs_Action/` → pending count
- `Pending_Approval/` → awaiting approval count
- `Plans/` → active plans count (files NOT in Done)
- `Done/` → total completed count
- `Approved/` → approved but not yet executed count
- `Rejected/` → rejected count

## Step 2: Check Watcher Status
- Check if `orchestrator.py` or `filesystem_watcher.py` is referenced anywhere
- Set watcher status: Active / Not Started / Error

## Step 3: Get Recent Activity
- Read the 5 most recently modified files in `Done/`
- Read the latest entry from `Logs/` if it exists
- Extract a one-line summary of each

## Step 4: Rewrite Dashboard.md
Update `Dashboard.md` with this exact structure:

```markdown
---
last_updated: <YYYY-MM-DD HH:MM PKT>
status: active
version: 0.1
---

# AI Employee Dashboard

## Status
| Component | Status |
|-----------|--------|
| AI Employee | 🟢 Active |
| Filesystem Watcher | <status> |
| Vault Read/Write | 🟢 Operational |

---

## Inbox Summary
| Folder | Count |
|--------|-------|
| Needs_Action | <count> |
| Pending_Approval | <count> |
| Plans (Active) | <count> |
| Done (Total) | <count> |

---

## Recent Activity
<list 5 most recent items with timestamps>

---

## Quick Links
- [[Company_Handbook]] - Rules of Engagement
- [[Plans/]] - Active plans
- [[Logs/]] - Audit logs

---

*AI Employee v0.1 | Bronze Tier | Last updated: <timestamp>*
```

## Step 5: Log the Update
Append to `Logs/<YYYY-MM-DD>.json`:
```json
{
  "timestamp": "<ISO timestamp>",
  "action_type": "update_dashboard",
  "actor": "claude_code",
  "result": "success"
}
```

## Final Output
Tell the user the current counts and confirm dashboard was updated.
