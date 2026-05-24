# Example: QA review a pytest test generator

This example shows what `/qa-review` produces when pointed at a utility that auto-generates pytest fixtures.

## Prompt

```
/qa-review the pytest test generator in tests/utils/generate_fixtures.py — focus on edge cases it might miss and any bugs in the generation logic
```

## What Claude does

The `qa-review` skill activates and delegates to the `qa-reviewer` sub-agent. The agent reads the file, looks for missing edge-case coverage, data-type assumptions, boundary handling, and logic bugs in the generator itself. It returns findings with severity ratings.

## Output

### QA Review — `tests/utils/generate_fixtures.py`

**3 issues found** (1 Major, 2 Minor)

---

**[Major] Integer fields silently accept float inputs**

`generate_fixture()` calls `int(value)` on numeric fields without catching `ValueError`. If a caller passes a float string like `"3.14"`, Python raises `ValueError: invalid literal for int() with base 10`. This would crash any test that uses a float as an ID or count.

Fix: use `int(float(value))` or validate the type before casting and raise a descriptive error.

---

**[Minor] Empty string and None are treated identically**

The generator maps both `""` and `None` to `null` in the output fixture. This means a test that should verify "field was explicitly set to empty string" is indistinguishable from "field was omitted entirely." Tests that rely on this distinction will produce false passes.

Fix: preserve `""` as a JSON empty string and only map `None` to `null`.

---

**[Minor] No coverage for unicode field names**

`generate_fixture()` uses `str.isidentifier()` to validate field names. This returns `True` for unicode identifiers like `café` or `naïve`, which are valid Python identifiers but will break if the fixtures are serialised to JSON keys and then parsed by a strict ASCII validator downstream.

Fix: add a test case with a unicode field name and document whether unicode keys are supported or rejected.

---

### Suggested test cases to add

1. Pass a float string (`"3.14"`) as an integer field — expect a `ValueError` with a descriptive message, not a silent truncation or crash.
2. Pass `""` (empty string) for a required field — verify the fixture contains `""` not `null`.
3. Pass `None` for a required field — verify the fixture contains `null`.
4. Pass a unicode field name (`"caféId"`) — verify it is either accepted and round-trips correctly, or rejected with a clear error.

## Acting on findings

After reviewing the output, you can ask Claude to write the suggested test cases directly:

```
Write the four test cases from the QA review as pytest functions in tests/utils/test_generate_fixtures.py
```

The `test-writer` agent will pick this up and produce properly structured pytest functions with named constants instead of magic numbers.
