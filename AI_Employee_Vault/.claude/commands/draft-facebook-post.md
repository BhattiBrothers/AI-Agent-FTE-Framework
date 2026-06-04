# Draft Facebook / Instagram Post Skill

Ek engaging social media post draft karo Facebook ya Instagram ke liye, approval ka intezar karo, phir auto-publish ho.

## Usage

```
/draft-facebook-post [topic or instructions]
```

Example:
```
/draft-facebook-post Write a motivational post about AI changing the future of work
/draft-facebook-post Instagram post about our new product launch with hashtags
```

## Steps To Follow

### Step 1: Context Gather Karo
- `Briefings/` folder mein recent notes parho for relevant context
- User ki instructions se topic samjho
- Platform decide karo: **Facebook** ya **Instagram**

### Step 2: Post Draft Karo
Platform ke mutabiq format karo:

**Facebook Post:**
- 150-300 words (engaging, conversational)
- 2-3 paragraphs
- Call to action
- 3-5 relevant hashtags at end

**Instagram Post:**
- 150-200 words (visual-friendly caption)
- Emojis use karo strategically
- Line breaks for readability
- 10-15 hashtags at end
- Note: Image upload manually required

### Step 3: Approval File Banao

**Facebook ke liye** → `Pending_Approval/FACEBOOK_POST_[YYYYMMDD_HHMMSS].md`
**Instagram ke liye** → `Pending_Approval/INSTAGRAM_POST_[YYYYMMDD_HHMMSS].md`

Format:
```markdown
---
type: facebook_post
platform: facebook
created: YYYY-MM-DDTHH:MM:SSZ
status: pending_approval
---

**Platform:** Facebook
**Scheduled:** ASAP

---

[POST CONTENT HERE]

---

*(Claude: Move this file to Approved/ to publish, or delete to cancel)*
```

### Step 4: User Ko Batao
- Bolo ke draft ready hai `Pending_Approval/` mein
- File ka naam batao
- Instructions: "Is file ko Approved/ folder mein move karo post publish karne ke liye"

## Important Notes

- Instagram posts ke liye **image manually add karni hogi** — watcher log save karega for manual upload
- Facebook automation LinkedIn jaisi hai — browser open hoga, post click hogi
- Credentials chahiye: `watcher/credentials/facebook_credentials.json`
  ```json
  {"email": "your@email.com", "password": "yourpassword"}
  ```
- Agar Facebook 2FA hai, 30 second milte hain manually verify karne ke liye
