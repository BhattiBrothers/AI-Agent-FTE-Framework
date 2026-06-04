# Weekly Audit Skill

Is hafte ki poori business activity ka audit karo aur report banao.

## Steps

1. **Logs/ folder parho** — is hafte ke saare JSON logs collect karo
2. **Done/ folder scan karo** — completed tasks count aur categorize karo
3. **Patterns identify karo** — kya kaam zyada hua, kya pending raha
4. **Metrics calculate karo**:
   - Total tasks processed
   - Emails handled
   - LinkedIn/Twitter/Facebook posts published
   - Approvals given / rejected
   - Average response time
5. **Accounting Audit karo** — `/accounting-audit` skill run karo for Odoo financials
6. **Insights likho** — kya improve ho sakta hai
7. **Report save karo** — `Briefings/WEEKLY_AUDIT_[date].md` mein

## Report Format

```markdown
# Weekly Audit Report
**Period:** [start date] to [end date]
**Generated:** [timestamp]

## Executive Summary
[2-3 sentence summary of the week]

## Activity Metrics
| Category | Count |
|----------|-------|
| Tasks Processed | X |
| Emails Handled | X |
| LinkedIn Posts | X |
| Twitter Posts | X |
| Facebook Posts | X |
| Approvals Given | X |
| Items Rejected | X |

## Financial Summary (Odoo)
[Paste key numbers from /accounting-audit]

## Completed Tasks
[list key completed items from Done/]

## Patterns & Insights
- [pattern 1]
- [pattern 2]

## Recommendations
- [what to improve next week]

## Pending Items
[anything still in Needs_Action or Pending_Approval]
```

## Rules
- Sirf is hafte ka data analyze karo (last 7 days)
- Numbers accurate rakho — actual files count karo
- Actionable recommendations do
- Report ko `Briefings/` mein save karo
