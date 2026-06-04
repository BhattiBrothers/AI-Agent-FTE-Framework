# Check Approvals Skill

Pending_Approval/ folder scan karo aur status report banao.

## Steps

1. **Pending_Approval/ scan karo** — saari `APPROVAL_*.md` files list karo
2. **Har file parho** — type, action, created time, aur expiry check karo
3. **Expiry check karo** — 24 ghante se zyada purani files "EXPIRED" mark karo
4. **Summary banao** — Dashboard.md mein pending approvals section update karo
5. **Report print karo** — user ko clear summary do

## Output Format

```
## Pending Approvals Report
Generated: [timestamp]

### Action Required
| File | Type | Created | Age | Status |
|------|------|---------|-----|--------|
| APPROVAL_EMAIL_*.md | email_reply | 2026-03-19 | 2h | PENDING |
| APPROVAL_LINKEDIN_*.md | linkedin_post | 2026-03-18 | 26h | EXPIRED |

### Summary
- Total Pending: X
- Expired (>24h): X
- Action Needed: X

### Expired Items
These files are older than 24 hours and should be moved to /Rejected:
- [list expired files]
```

## Rules
- Files jo 24 ghante se zyada purani hain — unhe Rejected/ mein move karo
- Dashboard.md mein `Pending_Approval` count update karo
- Agar koi urgent action hai to clearly highlight karo
