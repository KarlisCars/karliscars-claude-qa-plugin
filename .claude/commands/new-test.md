Write a test case for the following feature or scenario: $ARGUMENTS

Use exactly this format:

**Title:** <short name for the test, 5–8 words>

**Preconditions:** <state the app must be in before step 1>

**Steps:**
1. <first action>
2. <second action>
...

**Expected result:** <what correct behaviour looks like>

**Severity:** <Critical / Major / Minor / Trivial>

**Status:** draft

Then save the test case to a file:

1. Derive a kebab-case slug from the title (e.g. "valid-credentials-log-user-in").
2. Get today's date in YYYY-MM-DD format.
3. Build the filename: tests/cases/YYYY-MM-DD-<slug>.md
4. Write the file with this exact format:

---
date: YYYY-MM-DD
severity: <severity>
status: draft
---

# <Title>

**Preconditions:** <preconditions>

**Steps:**
1. <step>
2. <step>
...

**Expected result:** <expected result>

**Severity:** <severity>

**Status:** draft

5. After saving, tell the user the filename the test case was saved to.
