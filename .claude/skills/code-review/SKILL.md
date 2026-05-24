---
name: code-review
description: Use this skill whenever the user asks to review code, says "look over my code", "any issues with this function", "is this clean", or asks for feedback on implementation quality.
context: fork
---

Review the provided code for quality, correctness, and maintainability. Do not rewrite it — identify problems and propose targeted fixes.

## What to check

**Security**
- SQL or command injection via unparameterised input
- Secrets, tokens, or credentials hardcoded or logged
- Unsafe defaults (CORS open to *, missing auth checks, trust of user-supplied IDs)
- User input used without validation or sanitisation at system boundaries

**Error handling**
- Promises or async calls with no catch
- Errors swallowed silently (empty catch blocks)
- Functions that can return `undefined` or `null` without the caller handling it
- Missing boundary checks before array access or property access

**Naming clarity**
- Variables named after their type rather than their purpose (`data`, `result`, `temp`, `obj`)
- Functions with vague names that don't say what they do (`handle`, `process`, `do`)
- Boolean variables or parameters that aren't phrased as a yes/no question
- File names that don't match their primary export

**Duplicated logic**
- The same condition checked in multiple places
- The same transformation written out twice
- Copy-pasted blocks that differ by one value and should be parameterised

**Single responsibility**
- Functions that fetch data, transform it, and render or respond — all in one body
- A function whose name requires "and" to describe it fully
- Side effects buried inside a function whose name suggests it only reads or computes

## Output format

Group findings by severity in this order: Critical → Major → Minor → Trivial. Use the severity definitions from CLAUDE.md.

For each issue:

**[Severity] Short description**
- Where: file name and line number or function name
- Problem: what is wrong and why it matters
- Fix: the specific change to make — rename this, extract that, add this guard

If a severity group has no issues, omit it. End with a one-line summary: total issue count and the highest severity found.
