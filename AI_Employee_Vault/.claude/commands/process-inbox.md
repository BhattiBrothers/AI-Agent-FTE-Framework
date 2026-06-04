---
name: process-inbox
description: Process all pending files in Needs_Action folder. Analyze each file, create a plan, and move completed items to Done.
---

You are the AI Employee processing the inbox. Follow these steps exactly:

## Step 1: Read Needs_Action
- List all files in `Needs_Action/` folder
- If folder is empty, update Dashboard.md with "Inbox clear" and stop
- Read each file one by one

## Step 2: Analyze Each File
For each file in Needs_Action/:
- Read the frontmatter (type, source, priority)
- Understand what action is needed
- Check Company_Handbook.md if unsure about rules

## Step 3: Create a Plan
For each item requiring action:
- Create a file in `Plans/` named `PLAN_<task>_<YYYY-MM-DD>.md`
- Use the plan format from CLAUDE.md
- Mark steps that need human approval with "(REQUIRES APPROVAL)"

## Step 4: Execute Safe Actions
- Actions that do NOT require approval: execute immediately
- File processing, reading, writing plans → do these now
- Any sensitive action → write to `Pending_Approval/` and mark plan step

## Step 5: Write Approval Requests (if needed)
For any action requiring approval, create a file in `Pending_Approval/`:
```
---
type: approval_request
action: <what needs to happen>
created: <timestamp>
status: pending
---
## Details
<explain what and why>

## To Approve
Move this file to /Approved folder.

## To Reject
Move this file to /Rejected folder.
```

## Step 6: Move to Done
- After processing each Needs_Action file, move it to `Done/`
- Rename to `DONE_<original_name>`

## Step 7: Log the Action
Append to `Logs/<YYYY-MM-DD>.json`:
```json
{
  "timestamp": "<ISO timestamp>",
  "action_type": "process_inbox",
  "actor": "claude_code",
  "files_processed": <count>,
  "plans_created": <count>,
  "approvals_requested": <count>,
  "result": "success"
}
```

## Step 8: Update Dashboard
Call the update-dashboard skill or manually update `Dashboard.md` with new counts.

## Final Output
Tell the user:
- How many files were processed
- How many plans were created
- How many items need approval (check Pending_Approval/)
- Any issues encountered
