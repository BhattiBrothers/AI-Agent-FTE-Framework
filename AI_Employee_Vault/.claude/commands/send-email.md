# Send Email Skill

Email compose karo aur Gmail ke zariye bhejo — with HITL approval.

## Usage

```
/send-email [to] [subject] [instructions]
```

Examples:
```
/send-email
/send-email client@example.com "Project Update" Write a professional project status update
/send-email team@company.com "Weekly Report" Send this week's highlights from Briefings/
```

## Steps To Follow

### Step 1: Context Gather Karo

- To, Subject, aur Body ke liye zaroorat ki info collect karo
- Agar topic diya hai → relevant context `Briefings/` ya `Logs/` se parho
- Tone samjho: formal, friendly, urgent?

### Step 2: Email Draft Karo

Professional email likhkho:
- Subject: clear aur specific
- Greeting: appropriate (Dear X, Hi X, etc.)
- Body: concise, 3-4 paragraphs max
- Closing: professional sign-off
- Signature: AI Employee (on behalf of [user])

### Step 3: Gmail Draft + Approval File Banao

`draft_email` MCP tool use karo:
```
draft_email(
    to="client@example.com",
    subject="Project Update — March 2026",
    body="Dear Ahmed,\n\n..."
)
```

Yeh tool automatically:
- Gmail mein draft save karta hai
- `Pending_Approval/EMAIL_DRAFT_*.md` banata hai

### Step 4: User Ko Batao

- Draft ready hai Gmail mein + Pending_Approval mein
- File ka naam batao
- "Is file ko Approved/ mein move karo email bhejne ke liye"
- Ya: "Gmail mein draft dekho aur manually send karo"

### Step 5: Approved File Process Karo

Jab `Approved/EMAIL_DRAFT_*.md` file milti hai:

`send_approved_email` MCP tool use karo:
```
send_approved_email(draft_id="[draft_id_from_file]")
```

### Step 6: Log Karo

```
Logs/ACTIVITY_[date].md:
- [HH:MM] Email sent: [subject] → [to]
```

## Notes

- Gmail OAuth credentials chahiye: `watcher/credentials/token.json`
- Draft Gmail mein save hoti hai — user directly Gmail se bhi bhej sakta hai
- Sensitive emails (contracts, legal) ke liye double approval recommend karo
- `/reply-email` skill use karo existing email ka reply karne ke liye
