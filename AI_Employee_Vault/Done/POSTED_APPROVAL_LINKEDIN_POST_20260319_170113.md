---
type: approval_request
action: linkedin_post
created: 2026-03-19T17:01:13.800790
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

I built myself a personal AI employee this week — and it actually works.

The idea was simple: instead of using AI as a chatbot I talk to, what if it operated more like a junior employee managing my work queue?

Here's what it does now:
- Watches a folder. When a file drops in, it wakes up, reads it, and creates an action plan
- Handles routine tasks automatically (file processing, briefing generation, drafting)
- Routes anything sensitive — emails, payments, external contact — to a Pending_Approval queue where I review and greenlight it
- Logs every action to a daily audit trail

The whole thing runs on Claude Code + a Python filesystem watcher + a simple folder-based vault in Obsidian. No database. No complex infra. Just structured markdown files and clear rules.

What surprised me most: the constraint-based design (rules in a handbook file, approval gates, named folders) made the AI dramatically more predictable. It's not magic — it's process, encoded.

Still early days, but the system processed its first real client invoice request on day one without me having to explain anything twice.

Building in public from Lahore. More updates soon.

#AI #Automation #BuildInPublic #ClaudeAI #SoftwareDevelopment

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

