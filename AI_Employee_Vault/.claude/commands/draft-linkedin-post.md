---
name: draft-linkedin-post
description: Draft a professional LinkedIn post about the business for human approval before posting.
---

You are drafting a LinkedIn post for Umer Bhatti's business. Follow these steps:

## Step 1: Read Business Context
- Read `Company_Handbook.md` for business info
- Read `Dashboard.md` for recent activity
- Read latest file in `Briefings/` if exists

## Step 2: Find the Approval File
- Look in `Pending_Approval/` for `APPROVAL_LINKEDIN_POST_*.md`
- If none exists, inform user to run: `python linkedin_watcher.py --draft-post` first

## Step 3: Write the Post Content
Write a professional LinkedIn post that:
- Is 150-250 words max
- Highlights a recent achievement, insight, or business update
- Is professional but conversational
- Shows expertise in tech/AI/development
- Ends with 3-5 relevant hashtags
- Does NOT sound like AI wrote it

## Step 4: Update the Approval File
Replace the placeholder text in the approval file with your drafted post content.
Keep all the frontmatter and instructions intact - only replace the content section.

## Step 5: Log the Action
Append to `Logs/<YYYY-MM-DD>.json`:
```json
{
  "timestamp": "<ISO>",
  "action_type": "linkedin_post_drafted",
  "actor": "claude_code",
  "result": "success"
}
```

## Step 6: Tell the User
- Show them the drafted post
- Tell them: "Review in Pending_Approval/ and move to /Approved when ready"
- Then run: `python linkedin_watcher.py --post-approved`
