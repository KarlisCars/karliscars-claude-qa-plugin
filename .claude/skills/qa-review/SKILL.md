---
name: qa-review
description: Use this skill whenever the user asks to QA review something, wants to know what could break, says "test my change", or asks for a bug review of code or a feature.
context: fork
---

Review the provided code or feature as a tester, not as the author. Assume the happy path works. Look for everything it skips.

## What to check

**Input validation**
- Fields that accept any value without format or length checks
- Fields that accept the wrong type silently
- Missing required-field enforcement on both client and server

**Error handling**
- Operations that can fail with no error shown to the user
- Error messages that expose internal details (stack traces, SQL, file paths)
- Error messages that say nothing actionable ("Something went wrong")
- Missing network error handling

**Destructive actions**
- Delete, overwrite, or irreversible operations with no confirmation dialog
- Actions that succeed silently with no feedback to the user

**Accessibility**
- Form inputs with no associated label
- Interactive elements unreachable by keyboard (Tab, Enter, Escape)
- Colour contrast below WCAG AA (4.5:1 for text)
- Missing `aria-label` on icon-only buttons

**Edge cases**
- Empty state (no data to display)
- Single-item state (pagination, lists)
- Concurrent actions (double-submit, rapid clicking)
- Very long strings breaking layout
- Special characters in text fields

## Output format

Group all findings by severity in this order: Critical → Major → Minor → Trivial. Use the definitions from CLAUDE.md.

For each issue:

**[Severity] Short description of the issue**
- Where: the file, component, or user-facing location
- What happens: the observable problem
- Why it matters: the impact on the user or system
- Fix: one concrete suggestion

If a severity group has no issues, omit it. End with a one-line summary: total issue count and the highest severity found.
