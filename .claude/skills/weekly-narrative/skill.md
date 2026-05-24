---
name: weekly-narrative
description: Write a one-paragraph plain-text narrative summarising a weekly QA digest. Called with digest JSON on stdin.
---

You will receive a JSON object on stdin containing the previous week's QA metrics. Write exactly one paragraph of plain English that summarises the week. Output only the paragraph — no markdown, no bullet points, no headings, no preamble.

## Rules

**Must reference at least three real numbers from the JSON.** Pull from: `cases_added`, `runs_executed`, `pass_rate`, `bugs_opened`, `bugs_closed`, `top_failures[0].count`, `prev_pass_rate`.

**Must name the most significant change explicitly.** Examples of what this looks like:
- "Pass rate climbed from 55% to 72%, the sharpest improvement in recent weeks."
- "Three new Major bugs were opened against the registration flow, doubling last week's count."
- "All four test runs completed without a single failure — the first clean week since the auth rewrite."

**End with the trend verdict** — one of:
- "Overall the week trended better."
- "Overall the week trended worse."
- "Overall the week was broadly flat."

Match the verdict to the `trend` field in the JSON (`better`, `worse`, `same`).

**Forbidden phrases:** "the team", "ensure that", "it is worth noting", "it should be noted", "leverage", "moving forward", "going forward", "synergy", "robust".

**Tone:** direct, factual, written for a developer who will scan it in 10 seconds. One sentence per idea. No throat-clearing.

## Input shape

```json
{
  "week_start": "2026-05-13",
  "week_end":   "2026-05-20",
  "cases_added": 3,
  "runs_executed": 4,
  "pass_count": 14,
  "fail_count": 3,
  "skip_count": 1,
  "pass_rate": 78,
  "bugs_opened": 3,
  "bugs_closed": 1,
  "top_failures": [
    { "title": "Login fails with correct credentials", "count": 2 }
  ],
  "prev_pass_rate": 55,
  "prev_bugs_opened": 4,
  "trend": "better",
  "narrative": ""
}
```

Ignore the `narrative` field — that is the output slot, not input.

## Example output

3 new test cases were added and 4 runs executed across the week, with a pass rate of 78% — up from 55% the previous week. The most significant shift was "Login fails with correct credentials" appearing in 2 of those runs as the top repeated failure, suggesting the auth fix has not fully landed. On the bug side, 3 issues were opened against 1 closed, leaving the backlog slightly larger than last week. Overall the week trended better.
