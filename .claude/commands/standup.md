You are collecting a daily standup note. Ask the user the following three questions one at a time, waiting for each answer before moving to the next:

1. "What did you get done since last time?"
2. "What are you planning to do today?"
3. "Any blockers or issues you're running into?"

Once you have all three answers:

1. Get today's date in YYYY-MM-DD format.
2. Build the filename: standups/YYYY-MM-DD.md
3. Write the file with this exact format:

# Standup — YYYY-MM-DD

## Done
<what the user got done>

## Plan
<what the user is planning to do>

## Blockers
<issues the user is facing, or "None" if they have none>

4. Confirm to the user: tell them the filename the standup was saved to.
