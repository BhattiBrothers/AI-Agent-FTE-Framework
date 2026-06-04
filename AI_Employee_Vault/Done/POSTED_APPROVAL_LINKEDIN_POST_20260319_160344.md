---
type: approval_request
action: linkedin_post
created: 2026-03-19T16:03:44.587216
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

I built myself an AI employee — and it's already handling my inbox.

Over the past week I put together a personal automation system I'm calling the AI Employee Vault. The idea: drop a file into a folder, and an AI agent reads it, makes a plan, executes what it can, and flags anything sensitive for my approval before touching it.

The core loop is surprisingly simple — filesystem watcher detects a new file, Claude Code processes it, writes a structured plan, and either acts or parks it in a Pending Approval queue. Everything gets logged. Nothing irreversible happens without a human sign-off.

What I didn't expect: how quickly it surfaces the real bottlenecks. By day one, the system had already caught that I was the slowest part of my own workflow — an invoice approval sat pending for hours because I hadn't checked the folder.

It's not magic. It's just clear structure + the right tools. Claude Code for the agent layer, Obsidian as the vault, and a Python watcher stitching it together.

Still early, but the foundation is solid. Next step: connecting it to email and WhatsApp so it can actually reach out on my behalf (with approval, of course).

If you're building something similar or just curious about agentic workflows, let's talk.

#AIAutomation #ClaudeCode #PersonalProductivity #AgenticAI #BuildInPublic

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

