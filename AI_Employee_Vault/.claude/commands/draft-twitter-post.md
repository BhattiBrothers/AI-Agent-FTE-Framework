# Draft Twitter/X Post Skill

Twitter/X ke liye tweet ya thread draft karo, approval ke baad auto-publish hoti hai.

## Usage

```
/draft-twitter-post [topic or instructions]
```

Examples:
```
/draft-twitter-post Write a tweet about AI productivity tips
/draft-twitter-post Thread about 5 lessons learned from building AI products
```

## Steps To Follow

### Step 1: Format Decide Karo
- **Single tweet** — 280 chars max, punchy aur engaging
- **Thread** — Multiple tweets, har ek 280 chars max, connected idea

### Step 2: Content Draft Karo

**Single Tweet Rules:**
- Max 280 characters (count karo!)
- Hook first sentence mein
- 1-2 hashtags max (Twitter mein zyada hashtags engagement kill karte hain)
- Optional: emoji for visual break

**Thread Rules:**
- Tweet 1: Hook / bold claim
- Tweet 2-N: Supporting points (har ek self-contained)
- Last tweet: CTA or summary
- Tweets `---TWEET---` se separate karo

### Step 3: Approval File Banao

`Pending_Approval/TWITTER_POST_[YYYYMMDD_HHMMSS].md` mein save karo:

```markdown
---
type: twitter_post
platform: twitter
created: YYYY-MM-DDTHH:MM:SSZ
status: pending_approval
tweets: 1
---

**Platform:** Twitter/X
**Type:** Single Tweet / Thread (N tweets)

---

[TWEET CONTENT HERE]

---TWEET---

[SECOND TWEET IF THREAD]

---

*(Claude: Move this file to Approved/ to publish, or delete to cancel)*
```

### Step 4: User Ko Batao
- Draft ready hai `Pending_Approval/` mein
- Character count batao
- Thread hai to tweet count batao
- "File ko Approved/ mein move karo publish karne ke liye"

## Important Notes

- **280 chars strict limit** — count karo draft mein
- Thread tweets `---TWEET---` se separate karo
- Credentials chahiye: `watcher/credentials/twitter_credentials.json`
  ```json
  {"email": "your@email.com", "username": "@yourhandle", "password": "yourpassword"}
  ```
- Twitter 2FA ke liye 30 second manual window milta hai
- Thread ke liye Twitter ka "Add another tweet" button use hoga
