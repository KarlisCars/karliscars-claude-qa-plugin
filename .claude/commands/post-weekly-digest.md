# Post Weekly QA Digest to Notion

You will receive a JSON digest payload on stdin (or as context). Post it as a new Notion page under "Bootcamp Learnings".

## Steps

**Step 1 — Find or create the "Weekly QA Digests" parent page.**

Search for a page titled "Weekly QA Digests" that is a child of the "Bootcamp Learnings" page (ID: `3654207e-2d02-81b7-b0a1-ddc2d1ba9232`).

- If it exists, use its page ID as the parent.
- If it does not exist, create it now as a child of "Bootcamp Learnings" with title "Weekly QA Digests" and an empty body. Use its new ID as the parent.

**Step 2 — Create the digest page.**

Call `mcp__notion__API-post-page` with:

- **Parent:** `{ "page_id": "<weekly-qa-digests-page-id>" }`
- **Title:** `QA Digest — Week of <week_start from JSON>`
- **Children blocks in this exact order:**

1. **Callout block** containing the `narrative` field text. Use emoji "📋".

2. **Heading 2**: "At a glance"
   Followed by bulleted list items:
   - `Test cases added: <cases_added>`
   - `Runs executed: <runs_executed>  |  Pass rate: <pass_rate>%  (prev: <prev_pass_rate>%)`  — if pass_rate is null, write "no runs"
   - `Bugs opened: <bugs_opened>  |  Bugs closed: <bugs_closed>`
   - `Week-over-week trend: <trend>` — capitalise the value (Better / Worse / Same)

3. **Heading 2**: "Top failures this week"
   - If `top_failures` is empty: one paragraph block "No test failures recorded this week."
   - Otherwise: a numbered list, one item per failure: `"<title>" — <count> occurrence(s)`

4. **Divider block**

5. **Paragraph block** (small footer): `Generated <current ISO datetime> by Quala weekly digest.`

## Important

The PreToolUse hook will validate the page before it is sent. If it blocks, read the error message and fix the missing field before retrying.

Do not post more than one page per week. If a page titled "QA Digest — Week of <week_start>" already exists under "Weekly QA Digests", print a warning and stop without posting.
