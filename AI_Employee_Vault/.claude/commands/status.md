# Status Skill

Ek command mein poore AI Employee system ka quick status — kya chal raha hai, kya pending hai, kya attention chahiye.

## Usage

```
/status
```

## Steps To Follow

### Step 1: Vault Folders Count Karo

Har folder mein `.md` files count karo:
- `Needs_Action/` — kya process karna hai?
- `Pending_Approval/` — kya approve karna hai?
- `Approved/` — kya execute karna hai?
- `Inbox/` — naye items?
- `Done/` — aaj kya complete hua?

### Step 2: Active Task Check Karo

`.claude/active_task.json` check karo:
- Koi Ralph Wiggum loop chal raha hai?
- Iteration count?

### Step 3: Recent Activity Check Karo

`Logs/ACTIVITY_[today].md` parho:
- Aaj kya publish hua (LinkedIn/Twitter/Facebook)?
- Emails sent?
- Invoices created?

### Step 4: Latest Health Report

`Logs/HEALTH_*.md` mein latest file parho:
- Koi DOWN services?
- Warnings?

### Step 5: Status Report Print Karo

```markdown
## AI Employee Status — [Date Time]

### Vault
| Folder | Files | Action |
|--------|-------|--------|
| Needs_Action | X | [process these] |
| Pending_Approval | X | [awaiting your approval] |
| Approved | X | [ready to execute] |
| Inbox | X | [new items] |

### Active Tasks
- Ralph Wiggum Loop: [Active (iter X/10) / None]

### Today's Activity
- LinkedIn: [X posts published / none]
- Twitter: [X tweets / none]
- Facebook: [X posts / none]
- Emails: [X sent / none]
- Invoices: [X created / none]

### System Health
- Overall: ✅/⚠️/🔴
- [Any warnings or issues]

### Next Scheduled
- Morning Briefing: 8:00 AM
- Health Check: every hour
- Weekly Audit: Sunday 9 PM

### Recommended Actions
1. [Most urgent thing]
2. [Second priority]
```

## Notes

- Yeh skill `Dashboard.md` update nahi karta — fast snapshot ke liye hai
- `/ceo-briefing` zyada detailed briefing deta hai (Odoo data bhi)
- `/health-check` full diagnostic deta hai
- `/check-approvals` pending approvals expire check karta hai
