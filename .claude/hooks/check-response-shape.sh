#!/usr/bin/env bash
# PostToolUse hook — warns when a res.json() call in server/routes/*.js
# appears to be missing the {success, data, error} envelope from CLAUDE.md.
# Non-blocking: always exits 0.

INPUT=$(cat)

TOOL_NAME=$(printf '%s' "$INPUT" | python3 -c "
import sys, json
try:
    print(json.load(sys.stdin).get('tool_name', ''))
except Exception:
    print('')
" 2>/dev/null)

FILE_PATH=$(printf '%s' "$INPUT" | python3 -c "
import sys, json
try:
    d = json.load(sys.stdin)
    print(d.get('tool_input', {}).get('file_path', ''))
except Exception:
    print('')
" 2>/dev/null)

# Only run for Write/Edit on server/routes/*.js
[[ "$TOOL_NAME" =~ ^(Write|Edit)$ ]] || exit 0
[[ "$FILE_PATH" =~ /server/routes/[^/]+\.js$ ]] || exit 0
[[ -f "$FILE_PATH" ]] || exit 0

python3 - "$FILE_PATH" << 'PYEOF'
import sys, re

path = sys.argv[1]
try:
    with open(path) as f:
        lines = f.readlines()
except Exception:
    sys.exit(0)

# Matches: res.json(  or  res.status(NNN).json(
JSON_CALL = re.compile(r'\bres(?:\.status\s*\([^)]*\))?\s*\.\s*json\s*\(')

violations = []
for i, line in enumerate(lines):
    if not JSON_CALL.search(line):
        continue
    # Collect up to 5 lines of context — covers both single-line and
    # multi-line response objects (which span at most 4 lines in this codebase).
    window = ''.join(lines[i : min(i + 5, len(lines))])
    has_success = bool(re.search(r'\bsuccess\b', window))
    has_data    = bool(re.search(r'\bdata\b',    window))
    has_error   = bool(re.search(r'\berror\b',   window))
    if not (has_success and has_data and has_error):
        missing = [k for k, ok in [('success', has_success), ('data', has_data), ('error', has_error)] if not ok]
        violations.append((i + 1, line.rstrip(), missing))

if violations:
    import sys as _sys
    def err(s=""): print(s, file=_sys.stderr)
    err()
    err(f"⚠️  Response envelope warning: {path}")
    err("These res.json() calls appear to be missing envelope keys:\n")
    for lineno, text, missing in violations:
        err(f"  line {lineno:>4}: {text.lstrip()}")
        err(f"          missing: {', '.join(missing)}")
    err()
    err("Required shape: { success: bool, data: payload|null, error: message|null }")
    err("See CLAUDE.md → API response shape.")
    err()
PYEOF

exit 0
