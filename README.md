# karliscars-claude-qa-plugin

A Claude Code plugin that brings structured QA workflows into your development environment. Generate ISTQB-aligned test cases, catch bugs before they ship, write consistent bug reports, and post weekly quality digests to Notion — all from the command line.

## What this plugin does

**Test generation** — `/new-test` and the `test-generator` skill apply ISTQB boundary-value analysis and equivalence partitioning to any feature. They produce the full set: happy path, boundary values (min, max, min−1, max+1, empty, whitespace, overflow), equivalence partitions, and negative cases. Every test case is saved to `tests/cases/YYYY-MM-DD-<slug>.md`.

**QA review** — `/qa-review` and the `qa-review` skill inspect code for bugs, accessibility gaps, and missing edge-case handling. It delegates to the `qa-reviewer` sub-agent and reports findings with severity ratings using the four-level scale (Critical / Major / Minor / Trivial).

**Bug reports** — `/bug-report` scaffolds a structured bug report in the format required by CLAUDE.md: title, steps to reproduce, expected, actual, severity, and status.

**Standup** — `/standup` generates a concise QA standup summary from recent test runs, open bugs, and activity in the current session.

**Weekly digest** — `/post-weekly-digest` computes a narrative summary of the week's QA activity and posts it as a formatted Notion page under "Weekly QA Digests".

**Passive hooks** — two `PostToolUse` hooks run silently after every file write: one validates that API routes return the `{success, data, error}` envelope, the other checks that severity values are one of the four valid levels. A `Stop` hook extracts QA insights at the end of each session and appends them to `KNOWLEDGE.md`.

## Install

1. Clone this repository anywhere on your machine:
   ```sh
   git clone <repo-url> ~/karliscars-claude-qa-plugin
   ```

2. Copy the `.claude/` directory into your project root:
   ```sh
   cp -r ~/karliscars-claude-qa-plugin/.claude /path/to/your/project/
   ```

3. Make the hook scripts executable:
   ```sh
   chmod +x /path/to/your/project/.claude/hooks/*.sh
   ```

4. Merge the hook configuration from `.claude/settings.json` into your project's `.claude/settings.json`. If you have no existing settings file, copy it directly:
   ```sh
   cp ~/karliscars-claude-qa-plugin/.claude/settings.json /path/to/your/project/.claude/
   ```

5. For the Notion digest integration, set `NOTION_TOKEN` in your environment (e.g. in `~/.zshrc`):
   ```sh
   export NOTION_TOKEN=your_notion_integration_token
   ```
   Then add the Notion MCP server to `.mcp.json` in your project root (see the Notion MCP documentation for the exact configuration).

## Examples

See the [`examples/`](examples/) directory for worked walkthroughs:

- [`generate-test-cases.md`](examples/generate-test-cases.md) — generating a full boundary-value test suite for a password reset flow
- [`qa-review-feature.md`](examples/qa-review-feature.md) — running a QA review on a pytest test generator and acting on the findings

## What's inside

```
.claude/
  commands/
    new-test.md            # /new-test — generate and save a test case
    bug-report.md          # /bug-report — scaffold a bug report
    standup.md             # /standup — QA standup summary
    post-weekly-digest.md  # /post-weekly-digest — post digest to Notion
  skills/
    test-generator/
      SKILL.md             # ISTQB boundary-value test generation skill
    qa-review/
      SKILL.md             # Feature QA review skill
    code-review/
      SKILL.md             # Code-focused review skill
    weekly-narrative/
      skill.md             # Weekly digest narrative skill
  agents/
    test-writer.md         # Sub-agent: write test cases for a feature
    qa-reviewer.md         # Sub-agent: QA review with severity ratings
    dead-code-finder.md    # Sub-agent: find unused code
    readme-writer.md       # Sub-agent: generate project README
  hooks/
    check-response-shape.sh    # PostToolUse: enforce API envelope shape
    check-severity-enum.sh     # PostToolUse: enforce severity enum values
    validate-digest-shape.py   # PreToolUse: validate Notion digest payload
    knowledge-keeper.py        # Stop: persist session insights to KNOWLEDGE.md
  settings.json            # Hook wiring (uses relative paths)
.claude-plugin/
  plugin.json              # Plugin manifest
examples/
  generate-test-cases.md
  qa-review-feature.md
LICENSE
README.md
```
