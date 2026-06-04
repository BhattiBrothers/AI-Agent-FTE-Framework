---
type: approval_request
action: linkedin_post
created: 2026-03-19T16:10:26.452238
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

I built myself a personal AI employee — and it's been running my inbox for 3 days straight.

Here's what it actually does:

Every time a file drops into a watched folder, it triggers Claude Code to read, classify, and act on it automatically. Invoice request? It drafts the email and waits for my approval. Empty test file? Auto-resolved and archived. No input from me needed.

The whole thing runs on a simple vault structure: Inbox → Needs_Action → Plans → Pending_Approval → Done. Claude writes structured plan files, logs every action to JSON, and updates a live dashboard — all without touching anything irreversible unless I explicitly approve it.

What surprised me most wasn't the automation. It was how much clarity it forced on my own workflows. You can't automate a messy process — you have to define it first.

This is still early (v0.1), but the core loop is solid: detect → plan → act → log → report.

If you're building something similar or experimenting with agentic workflows, I'd love to compare notes.

#AI #Automation #ClaudeCode #ProductivityTools #SoftwareDevelopment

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

