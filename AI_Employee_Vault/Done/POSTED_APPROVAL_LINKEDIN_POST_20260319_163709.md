---
type: approval_request
action: linkedin_post
created: 2026-03-19T16:37:09.990328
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

Built something I've been thinking about for a while — a personal AI Employee that actually runs my business workflows.

Not a chatbot. Not just a prompt. A full system:

→ Files drop into an inbox
→ AI reads and processes them automatically
→ Creates plans with approval gates for sensitive actions
→ Logs everything to an audit trail
→ Sends me briefings summarizing what it did

The idea was simple: what if Claude Code had a dedicated workspace — a vault it could read, write, and act within autonomously?

Built it over a weekend using Claude Code + a Python filesystem watcher + Obsidian as the interface. The AI handles routine tasks (parsing requests, drafting emails, generating reports) and pauses for human approval on anything irreversible.

First real test: it processed a client invoice request, wrote a plan, drafted an approval request, and waited for me to move a file before taking any action.

No rogue actions. Full audit trail. Genuinely useful.

If you're building with AI agents, the biggest thing I've learned: structured file I/O beats complex API calls for personal automation. Easier to debug, easier to inspect, and humans stay in the loop naturally.

Still early, but it's already saving me mental overhead on repetitive tasks. More updates as I stress-test it.

#AI #Automation #ClaudeCode #SoftwareDevelopment #BuildingInPublic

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

