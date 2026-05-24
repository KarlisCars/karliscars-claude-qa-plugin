#!/usr/bin/env python3
"""
PreToolUse hook — validates the weekly digest page shape before it is posted to Notion.
Fires when tool_name matches mcp__notion__API-post-page.
Exit 2 (blocking) if required content is missing; exit 0 to allow.
"""
import sys
import json
import re

def err(msg=''):
    print(msg, file=sys.stderr)

def parse_block(block):
    """Ensure block is a dict — the Notion MCP passes children as JSON strings."""
    if isinstance(block, str):
        try:
            return json.loads(block)
        except Exception:
            return {}
    return block if isinstance(block, dict) else {}

def extract_text(blocks):
    """Recursively pull all plain text out of Notion block children."""
    parts = []
    if not isinstance(blocks, list):
        return ''
    for raw in blocks:
        block = parse_block(raw)
        for key in ('paragraph', 'heading_2', 'heading_3', 'bulleted_list_item',
                    'numbered_list_item', 'callout', 'quote'):
            inner = block.get(key, {})
            for rt in inner.get('rich_text', []):
                parts.append(rt.get('text', {}).get('content', ''))
        parts.append(extract_text(block.get('children', [])))
    return ' '.join(parts)

try:
    payload = json.load(sys.stdin)
except Exception:
    sys.exit(0)  # can't parse — not our call, let it through

tool_name = payload.get('tool_name', '')
if tool_name != 'mcp__notion__API-post-page':
    sys.exit(0)

tool_input = payload.get('tool_input', {})

# ── Title ─────────────────────────────────────────────────────────────────────
props = tool_input.get('properties', {})
title_parts = props.get('title', {}).get('title', [])
title_text = ''.join(t.get('text', {}).get('content', '') for t in title_parts)

# Only validate pages that are actual digest pages (title starts with "QA Digest —").
# Let container/parent pages (e.g. "Weekly QA Digests") pass through unchecked.
if not title_text.startswith('QA Digest'):
    sys.exit(0)

errors = []

if not re.search(r'\d{4}-\d{2}-\d{2}', title_text):
    errors.append('Digest page title must contain a week date (YYYY-MM-DD) — got: ' + repr(title_text[:80]))

# ── 2. Content checks ─────────────────────────────────────────────────────────
children = tool_input.get('children', [])
body = extract_text(children).lower()

required_sections = {
    'cases added':    'cases_added count',
    'runs executed':  'runs_executed count',
    'bugs opened':    'bugs_opened count',
    'bugs closed':    'bugs_closed count',
    'top failures':   'top_failures heading',
}

for keyword, label in required_sections.items():
    if keyword not in body:
        errors.append(f'Missing required section: {label!r} (expected to find "{keyword}" in page content)')

valid_trends = {'better', 'worse', 'same'}
found_trend = any(t in body for t in valid_trends)
if not found_trend:
    errors.append('Missing trend value — body must contain one of: better, worse, same')

# Narrative: first paragraph block must contain substantial text (>50 chars)
narrative_text = ''
for raw in children:
    block = parse_block(raw)
    if block.get('type') in ('paragraph', 'callout'):
        key = block.get('type')
        for rt in block.get(key, {}).get('rich_text', []):
            narrative_text += rt.get('text', {}).get('content', '')
    if len(narrative_text.strip()) > 50:
        break
if len(narrative_text.strip()) <= 50:
    errors.append('Narrative paragraph is missing or too short (first paragraph must be >50 chars)')

# ── 3. Report ─────────────────────────────────────────────────────────────────
if errors:
    err()
    err('🚫  Digest shape validation failed — Notion post blocked')
    err()
    for e in errors:
        err(f'  • {e}')
    err()
    err('Fix the missing fields and retry /post-weekly-digest.')
    err()
    sys.exit(2)

sys.exit(0)
