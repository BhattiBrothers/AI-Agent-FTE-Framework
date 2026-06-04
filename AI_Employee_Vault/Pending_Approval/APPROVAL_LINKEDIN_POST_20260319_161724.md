---
type: approval_request
action: linkedin_post
created: 2026-03-19T16:17:24.823562
status: pending
expires: 2026-03-19T23:59:59Z
---

## LinkedIn Post - Awaiting Your Approval

Claude ne yeh post draft kiya hai. Review karo aur approve karo.

**Topic:** Weekly Business Update

---

## Suggested Post Content

*(Claude: Read Company_Handbook.md business context and write a
professional LinkedIn post below. Keep it under 200 words.
Add 3-5 relevant hashtags at the end.)*

I just shipped something I've been wanting to build for a while — a personal AI Employee that runs inside my own filesystem.

No SaaS dashboards. No external dependencies. Just a local vault where files drop in, Claude Code picks them up, plans the work, and executes — or flags anything that needs my sign-off before touching it.

Here's what it can do right now:
- Watches a folder for new files and triggers automatically
- Reads incoming tasks and writes a plan with checkboxes before acting
- Routes anything sensitive (emails, payments, external contact) to a Pending_Approval queue
- Logs every action to a structured JSON audit trail
- Updates a dashboard and generates weekly briefings

The part I'm most proud of? The approval workflow. Claude never sends an email or contacts anyone without writing a request first and waiting for me to move a file to /Approved. Full human-in-the-loop, no exceptions.

It's not perfect — it's v0.1. But it's live, it's mine, and it already saved me time this week processing a client invoice request end-to-end.

If you're building internal AI tooling, I'd love to hear what workflows you've automated.

#AIAutomation #BuildInPublic #ClaudeCode #ProductivityEngineering #SoftwareDevelopment

---

## Business Context Used
---
last_updated: 2026-03-16
version: 0.1
---

# Company Handbook
## Rules of Engagement for AI Employee

---

## 1. Communication Style
- Always be professional and concise
- Use clear, simple language
- When in doubt, ask for clarification rather than assume
- Flag anything unusual before acting

...

---

## To POST on LinkedIn
1. Move this file to /Approved folder
2. Run: python linkedin_watcher.py --post-approved

## To REJECT
Move this file to /Rejected folder.

