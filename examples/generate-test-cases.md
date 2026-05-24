# Example: Generate test cases for a password reset flow

This example shows what `/new-test` and the `test-generator` skill produce for a bounded input field.

## Prompt

```
/new-test password reset — the new password field accepts 8–64 characters
```

## What Claude does

The `test-generator` skill activates automatically. It applies ISTQB boundary-value analysis to the password field constraints (minimum 8, maximum 64) and equivalence partitioning across valid and invalid input classes. It produces the full required set before stopping.

## Output

---

**Title:** Valid password length resets account successfully

**Preconditions:** User has received a valid password reset link and opened it in the browser.

**Steps:**
1. Enter a password of exactly `MIN_PASSWORD_LENGTH` (8) characters in the "New password" field.
2. Enter the same value in the "Confirm password" field.
3. Click "Reset password".

**Expected result:** The account password is updated. The user is redirected to the login page with a success message.

**Severity:** Critical

**Status:** draft

---

**Title:** Password one character below minimum is rejected

**Preconditions:** User has opened a valid password reset link.

**Steps:**
1. Enter a password of `MIN_PASSWORD_LENGTH - 1` (7) characters in the "New password" field.
2. Enter the same value in the "Confirm password" field.
3. Click "Reset password".

**Expected result:** The form displays a validation error: "Password must be at least 8 characters." The password is not changed.

**Severity:** Critical

**Status:** draft

---

**Title:** Password at maximum length resets account

**Preconditions:** User has opened a valid password reset link.

**Steps:**
1. Enter a password of exactly `MAX_PASSWORD_LENGTH` (64) characters.
2. Enter the same value in the confirm field.
3. Click "Reset password".

**Expected result:** The reset succeeds and the user is redirected to login.

**Severity:** Major

**Status:** draft

---

**Title:** Password one character above maximum is rejected

**Preconditions:** User has opened a valid password reset link.

**Steps:**
1. Enter a password of `MAX_PASSWORD_LENGTH + 1` (65) characters.
2. Enter the same value in the confirm field.
3. Click "Reset password".

**Expected result:** Validation error: "Password must be no longer than 64 characters." Password is not changed.

**Severity:** Major

**Status:** draft

---

**Title:** Empty password field shows required error

**Preconditions:** User has opened a valid password reset link.

**Steps:**
1. Leave the "New password" field empty.
2. Click "Reset password".

**Expected result:** Validation error: "Password is required." No API call is made.

**Severity:** Critical

**Status:** draft

---

**Title:** Whitespace-only password is rejected

**Preconditions:** User has opened a valid password reset link.

**Steps:**
1. Enter eight space characters in the "New password" field.
2. Enter the same value in the confirm field.
3. Click "Reset password".

**Expected result:** Validation error is shown. Whitespace-only passwords are not accepted.

**Severity:** Major

**Status:** draft

---

**Title:** Mismatched confirm password shows error

**Preconditions:** User has opened a valid password reset link.

**Steps:**
1. Enter a valid password of 10 characters in "New password".
2. Enter a different value in "Confirm password".
3. Click "Reset password".

**Expected result:** Validation error: "Passwords do not match." The reset is not submitted.

**Severity:** Major

**Status:** draft

---

**Title:** Expired reset link shows appropriate error

**Preconditions:** User has a password reset link that is more than 1 hour old.

**Steps:**
1. Open the expired reset link.
2. Enter a valid new password.
3. Click "Reset password".

**Expected result:** The page shows an error: "This reset link has expired. Please request a new one." No password change occurs.

**Severity:** Critical

**Status:** draft

---

## Saved file

Claude saves each case to `tests/cases/` with a date-stamped, slugged filename:

```
tests/cases/2026-05-24-valid-password-length-resets-account-successfully.md
tests/cases/2026-05-24-password-one-character-below-minimum-is-rejected.md
...
```

Each file has YAML front matter (`date`, `severity`, `status`) so the cases are machine-readable.
