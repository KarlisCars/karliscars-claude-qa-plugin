---
name: test-generator
description: Use this skill whenever the user asks for test cases, ISTQB tests, test coverage, or wants to test a feature, field, or endpoint.
---

Apply ISTQB boundary-value analysis and equivalence partitioning to every feature under test. Always produce the full set of cases below before stopping.

## Required coverage

**Happy path** — valid input, expected success outcome.

**Boundary values** — for every numeric or length-constrained field:
- minimum valid value
- maximum valid value
- minimum − 1 (just below the lower boundary)
- maximum + 1 (just above the upper boundary)
- empty input
- whitespace-only input
- very long input (beyond any reasonable maximum)

**Equivalence partitions** — one representative case per class of valid and invalid input.

**Negative cases:**
- wrong data type (e.g. string where number expected)
- missing required field
- duplicate entry where uniqueness is enforced

## Output format

Every test case must use the exact fields from CLAUDE.md:

**Title:** Short name for the test (5–8 words)

**Preconditions:** State the app must be in before step 1

**Steps:**
1. First action
2. Second action

**Expected result:** What correct behaviour looks like

**Severity:** Critical / Major / Minor / Trivial

**Status:** draft

## Rules

- No magic numbers. Assign every numeric value to a named variable that explains its meaning.
- Write in clear, direct English. One idea per sentence. No filler.
- Set Status to `draft` on all generated cases.
- Assign Severity using the definitions in CLAUDE.md: Critical for broken core features, Major for broken features with workarounds, Minor for cosmetic or slight misbehaviour, Trivial for typos and inconsistencies.
