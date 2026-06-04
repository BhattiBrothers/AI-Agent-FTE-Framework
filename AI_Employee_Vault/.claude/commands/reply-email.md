# Reply Email Skill

Needs_Action/ mein email action files dhundo aur professional reply draft karo.

## Steps

1. **Needs_Action/ scan karo** — `ACTION_EMAIL_*.md` files dhundo
2. **Email content parho** — sender, subject, preview dekho
3. **Company_Handbook.md parho** — business context aur communication style samjho
4. **Reply draft karo** — professional, concise, aur context-aware
5. **Approval file banao** — `Pending_Approval/APPROVAL_EMAIL_REPLY_*.md` mein save karo
6. **Log karo** — activity log mein entry karo

## Approval File Format

```markdown
---
type: approval_request
action: send_email_reply
original_email: [original file name]
to: [sender email]
subject: Re: [original subject]
created: [timestamp]
status: pending
---

## Email Reply Draft - Awaiting Approval

**To:** [email]
**Subject:** Re: [subject]
**Original From:** [sender]

## Draft Reply

[reply content here]

---

## To SEND
1. Move to /Approved folder
2. Run MCP tool: send_approved_email("[draft_id]")

## To REJECT
Move to /Rejected folder.
```

## Rules
- Kabhi directly email mat bhejo — hamesha approval lo
- Professional tone rakho
- Short aur to-the-point rakho (3-5 sentences max unless detailed response needed)
- Agar context unclear ho to approval file mein note karo
