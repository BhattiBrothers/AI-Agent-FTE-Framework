# Ralph Wiggum Loop Skill

Ek autonomous multi-step task start karo jo automatically loop kare jab tak kaam mukammal na ho.

## How It Works

1. Tum ek task file `Needs_Action/` mein create karo with detailed instructions
2. Ralph Wiggum loop start hota hai — `active_task.json` create hoti hai
3. Claude kaam karta hai
4. Jab Claude stop karna chahta hai, Stop hook check karta hai: kya task `Done/` mein hai?
5. **Nahi** → prompt re-inject hota hai, Claude phir kaam karta hai
6. **Haan** → loop khatam, Claude rukta hai
7. Max 10 iterations ke baad automatically stop (manual review)

## Usage

```
/ralph-loop [task description]
```

Example:
```
/ralph-loop Draft a weekly email newsletter, get approval, and send it
```

## Steps To Follow

1. **Task file banao** — `Needs_Action/ACTION_RALPH_[timestamp].md` mein:
   - Task ka full description
   - Kya karna hai step by step
   - Completion criteria kya hai
   - Done/ mein kaise jaega

2. **Ralph loop start karo** (`watcher/ralph_wiggum.py` se):
   ```
   python ralph_wiggum.py start "task name" "Needs_Action/ACTION_RALPH_*.md" "continuation prompt"
   ```

3. **Kaam shuru karo** — task file parho aur execute karo

4. **Jab mukammal ho** — task file ko `Done/` mein move karo

5. **Claude stop karne ki koshish karega** → Stop hook dekhega Done/ mein file → loop khatam

## Important Rules

- Har iteration mein progress log karo `Logs/` mein
- Agar koi step approval chahta hai → `Pending_Approval/` mein likhkhe RUKO mat, continue karo baqi steps
- Task file ka naam unique rakho (timestamp use karo)
- Completion criteria clearly define karo task file mein
- Max 10 iterations — agar time limit hit ho to manually review karo

## Completion Signal

**Task complete = task file Done/ mein move karna.**

Jab Done/ mein file milti hai, loop automatically stop hota hai.

## Example Task File Format

```markdown
---
type: ralph_loop_task
task_name: Weekly Newsletter
started: YYYY-MM-DDTHH:MM:SSZ
status: in_progress
---

## Objective
Draft, approve, and send weekly business newsletter

## Steps
- [ ] Read last week's Briefings/ for content
- [ ] Draft newsletter to subscribers
- [ ] Save draft to Pending_Approval/
- [ ] Wait for approval (check Approved/)
- [ ] Send via Email MCP when approved

## Completion Criteria
Email sent successfully → move this file to Done/
```
