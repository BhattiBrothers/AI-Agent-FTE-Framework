---
type: approval_request
action: linkedin_post
created: 2026-03-19T15:48:42.661245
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

I built myself an AI Employee this week — and it's already handling my inbox.

Not a chatbot. Not a fancy GPT wrapper. An actual file-based agent that:

- Watches a folder for new tasks
- Reads and processes them automatically
- Writes plans before taking action
- Flags anything sensitive for my approval
- Logs everything to a structured audit trail

The whole thing runs on Claude Code + a Python filesystem watcher. Drop a task file into a folder. The AI reads it, decides what to do, creates a plan, and either executes it or asks permission first.

First real test: a client invoice request. It drafted the plan, identified the email send as requiring approval, wrote the approval request, and stopped. Exactly as designed.

The part I find most interesting isn't the automation — it's the structure. Building an approval layer and an audit log forced me to think about AI agency in a different way. When does it act vs. ask? That design question is more important than the code.

If you're building AI tools for real workflows, the answer isn't "make it smarter." It's "make it trustworthy."

More updates coming as this evolves.

#AI #ClaudeCode #Automation #Productivity #BuildInPublic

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

