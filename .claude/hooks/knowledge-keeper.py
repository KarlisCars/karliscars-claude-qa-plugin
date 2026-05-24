#!/usr/bin/env python3
"""
Stop hook — heuristically saves worthy exchanges to .claude/KNOWLEDGE.md.
No external API calls. Runs silently after every session end.
"""

import json
import re
import sys
from pathlib import Path

KNOWLEDGE_FILE = Path(__file__).parent.parent / "KNOWLEDGE.md"
MIN_RESPONSE_CHARS = 300

# Maps keywords to headings. First match wins.
HEADING_RULES = [
    (r'\bhook\b',                   "Hooks"),
    (r'\bposttoolusse\b|\bpretoolusse\b|\bstop hook\b', "Hooks"),
    (r'\bmcp\b|\bmodel context protocol\b', "MCP Servers"),
    (r'\bapi\b|\bendpoint\b|\broute\b', "API / Routes"),
    (r'\bdatabase\b|\bsqlite\b|\bmigration\b|\bschema\b', "Database"),
    (r'\bgit\b|\bcommit\b|\bpush\b|\bbranch\b', "Git Workflow"),
    (r'\btest case\b|\btest run\b|\btest suite\b', "Testing"),
    (r'\bbug\b|\bfix\b|\berror\b|\bcrash\b|\bbroken\b', "Debugging"),
    (r'\bskill\b|\bslash command\b', "Skills"),
    (r'\bagent\b|\bsubagent\b',      "Subagents"),
    (r'\bclaude\.md\b',              "CLAUDE.md as a Rulebook"),
    (r'\benv\b|\b\.env\b|\bsecret\b|\btoken\b|\bapi key\b', "Environment / Secrets"),
    (r'\bcss\b|\bstyle\b|\blayout\b|\bui\b|\bcomponent\b', "Frontend / UI"),
]
DEFAULT_HEADING = "General Patterns"

# Signals that make an exchange worth saving
SAVE_SIGNALS = [
    r'\bthe (?:issue|problem|bug|reason|cause) was\b',
    r'\bfixed by\b|\bthe fix (?:is|was)\b',
    r'\binstead of\b.{0,60}\buse\b',
    r'\bthe (?:key|trick|important thing|gotcha) (?:is|here)\b',
    r'\bnote that\b|\bimportant:\b|\bwarning:\b',
    r'\bwhy\b.{0,40}:',
    r'\bbecause\b.{0,80}\b(?:the|this|it)\b',
    r'```',               # code block — structural change
    r'\broot cause\b',
    r'\bworkaround\b|\bwrap(?:per|around)\b',
    r'\balways\b.{0,60}\b(?:use|set|add|pass|include)\b',
    r'\bnever\b.{0,60}\b(?:use|set|add|pass|include)\b',
]
SAVE_RE = re.compile("|".join(SAVE_SIGNALS), re.IGNORECASE)

# Questions that suggest learning happened
LEARN_SIGNALS = re.compile(
    r'\b(?:why|how|what|explain|difference|when should|should i)\b',
    re.IGNORECASE,
)

# Short filler openings to skip when extracting entry text
FILLER_RE = re.compile(
    r'^(?:sure[,!.]?\s*|got it[,!.]?\s*|of course[,!.]?\s*|'
    r'i(?:\'ll| will) \w+(?: that)?\.\s*|let me \w+[^.]*\.\s*|'
    r'here(?:\'s| is) [^.]+\.\s*)',
    re.IGNORECASE,
)


def extract_text(content):
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        return "\n".join(
            b.get("text", "")
            for b in content
            if isinstance(b, dict) and b.get("type") == "text"
        )
    return ""


def load_transcript(data):
    if data.get("transcript"):
        return data["transcript"]
    transcript_path = data.get("transcript_path")
    if not transcript_path:
        return []
    messages = []
    try:
        with open(transcript_path, encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                try:
                    entry = json.loads(line)
                except json.JSONDecodeError:
                    continue
                if entry.get("type") not in ("user", "assistant"):
                    continue
                msg = entry.get("message", {})
                if isinstance(msg, dict) and msg.get("role"):
                    messages.append(msg)
    except Exception:
        pass
    return messages


def is_human_message(msg):
    """True if this is a real human turn, not a tool result injected as a user message."""
    content = msg.get("content", "")
    if isinstance(content, str):
        return True
    if isinstance(content, list):
        return any(b.get("type") == "text" for b in content)
    return False


def recent_exchanges(transcript, limit=10):
    """
    Return up to `limit` (user, assistant) pairs, most recent first.
    Only considers assistant messages that have actual text content, and
    skips user messages that are tool results (no text block).
    """
    pairs = []
    i = len(transcript) - 1
    while i >= 0 and len(pairs) < limit:
        msg = transcript[i]
        if msg.get("role") == "assistant":
            asst = extract_text(msg.get("content", ""))
            if not asst:          # skip thinking-only or tool_use-only entries
                i -= 1
                continue
            # Walk back to find the nearest real human message
            j = i - 1
            while j >= 0:
                if transcript[j].get("role") == "user" and is_human_message(transcript[j]):
                    break
                j -= 1
            if j >= 0:
                user = extract_text(transcript[j].get("content", ""))
                pairs.append((user, asst))
                i = j - 1
            else:
                break
        else:
            i -= 1
    return pairs


def is_worth_saving(user_msg, assistant_msg):
    if len(assistant_msg) < MIN_RESPONSE_CHARS:
        return False
    combined = user_msg + " " + assistant_msg
    if SAVE_RE.search(combined):
        return True
    if LEARN_SIGNALS.search(user_msg) and len(assistant_msg) > 600:
        return True
    return False


def pick_heading(user_msg, assistant_msg):
    combined = (user_msg + " " + assistant_msg).lower()
    for pattern, heading in HEADING_RULES:
        if re.search(pattern, combined, re.IGNORECASE):
            return heading
    return DEFAULT_HEADING


def extract_entry(user_msg, assistant_msg):
    """Pull 2-3 useful sentences from the assistant response."""
    # Strip code blocks — keep surrounding prose
    prose = re.sub(r'```[\s\S]*?```', '', assistant_msg).strip()
    # Drop filler openers
    prose = FILLER_RE.sub('', prose).strip()
    # Split into sentences
    sentences = re.split(r'(?<=[.!?])\s+', prose)
    # Prefer sentences with save signals; fall back to first sentences
    keepers = [s for s in sentences if SAVE_RE.search(s) and len(s) > 30]
    if not keepers:
        keepers = [s for s in sentences if len(s) > 40]
    entry_sentences = keepers[:3]
    if not entry_sentences:
        return None
    entry = " ".join(entry_sentences)
    # Prefix with the user question as context
    short_q = user_msg.strip().rstrip("?").strip()[:80]
    return f"Q: {short_q} — {entry}"


def entry_already_exists(entry, existing_content):
    # Avoid near-duplicate entries: check first 60 chars of entry body
    snippet = entry[:60].lower()
    return snippet in existing_content.lower()


def append_entry(heading, entry):
    content = KNOWLEDGE_FILE.read_text(encoding="utf-8") if KNOWLEDGE_FILE.exists() else ""
    if entry_already_exists(entry, content):
        return
    marker = f"## {heading}"
    if marker in content:
        lines = content.splitlines()
        in_section = False
        insert_at = len(lines)
        for i, line in enumerate(lines):
            if line.strip() == marker:
                in_section = True
            elif in_section and line.startswith("## "):
                insert_at = i
                break
        while insert_at > 0 and lines[insert_at - 1].strip() == "":
            insert_at -= 1
        lines.insert(insert_at, "")
        lines.insert(insert_at + 1, entry)
        content = "\n".join(lines) + "\n"
    else:
        content = content.rstrip("\n") + f"\n\n---\n\n{marker}\n\n{entry}\n"
    KNOWLEDGE_FILE.write_text(content, encoding="utf-8")


def main():
    try:
        raw = sys.stdin.read().strip()
        if not raw:
            return
        data = json.loads(raw)
        transcript = load_transcript(data)
        if not transcript:
            return
        # Find the most recent exchange that passes the heuristic threshold
        user_msg = assistant_msg = ""
        for u, a in recent_exchanges(transcript, limit=10):
            if is_worth_saving(u, a):
                user_msg, assistant_msg = u, a
                break
        if not user_msg or not assistant_msg:
            return
        if not is_worth_saving(user_msg, assistant_msg):
            return
        heading = pick_heading(user_msg, assistant_msg)
        entry = extract_entry(user_msg, assistant_msg)
        if entry:
            append_entry(heading, entry)
    except Exception:
        pass


if __name__ == "__main__":
    main()
