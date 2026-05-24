#!/usr/bin/env bash
# PostToolUse hook — warns when a JS/TS/JSX/TSX file contains wrong severity words.
# Valid severities: Critical, Major, Minor, Trivial (see CLAUDE.md).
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

[[ "$TOOL_NAME" =~ ^(Write|Edit)$ ]] || exit 0
[[ "$FILE_PATH" =~ \.(js|ts|jsx|tsx)$ ]] || exit 0
[[ -f "$FILE_PATH" ]] || exit 0

python3 - "$FILE_PATH" << 'PYEOF'
import sys, re

path = sys.argv[1]
try:
    with open(path) as f:
        lines = f.readlines()
except Exception:
    sys.exit(0)

WRONG = re.compile(r'\b(high|medium|low|blocker|cosmetic)\b', re.IGNORECASE)

violations = []
for i, line in enumerate(lines):
    m = WRONG.search(line)
    if m:
        violations.append((i + 1, line.rstrip(), m.group(0)))

if violations:
    import sys as _sys
    def err(s=""): print(s, file=_sys.stderr)
    err()
    err(f"⚠️  Severity enum warning: {path}")
    err("These lines contain non-standard severity words:\n")
    for lineno, text, word in violations:
        err(f"  line {lineno:>4}: {text.lstrip()}")
        err(f"          found: '{word}'")
    err()
    err("Valid severities: Critical | Major | Minor | Trivial")
    err("See CLAUDE.md → Severity levels.")
    err()
PYEOF

exit 0
