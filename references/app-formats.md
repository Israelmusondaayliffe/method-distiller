# Skill format facts for Claude Code and Codex

Docs read: 17 December 2026. If that date is more than 60 days old when you use this file, say these facts may be out of date.

## Where skills live

| | Claude Code | Codex |
|---|---|---|
| Personal | `~/.claude/skills/<name>/SKILL.md` | `~/.agents/skills/<name>/SKILL.md` |
| Project | `<project>/.claude/skills/<name>/` | `<project>/.agents/skills/<name>/` |
| In a plugin | `<plugin>/skills/<name>/`, runs as `/<plugin>:<name>` | the plugin's `skills` folder |
| Start by hand | `/<name>` | `$<name>`, or pick it in `/skills` |

Ask the user once which place they want: their personal folder for the app they are in, or the current project. When they use both apps, the project's two folders can each hold a copy.

## Fields

- Claude Code needs no field but strongly uses `description`. Codex needs `name` and `description`.
- Keep made skills to `name`, `description`, and optionally `license` and `metadata`. Fields only one app reads (such as `allowed-tools`, `context`, `disable-model-invocation`) stay out of made skills, since how the other app treats them has not been checked.
- `agents/openai.yaml` (Codex only, ignored by Claude Code):

```yaml
interface:
  display_name: "Plain Name"
  short_description: "Under 60 characters"
  default_prompt: "Use $skill-name to ..."
policy:
  allow_implicit_invocation: true
```

## Descriptions and names

- Claude Code combines `description` and `when_to_use` and cuts the pair at 1,536 characters in its skill list. The API limit is 1,024. Keep descriptions under 1,024.
- Codex hides skill descriptions from the model by default since CLI 0.176.0 (tracked as openai/codex issue 67374). The model then mostly sees names. A user can restore descriptions with this line in `~/.codex/config.toml`:

```toml
[features]
omit_skill_descriptions = false
```

  So a name must trigger the skill alone, and test-skill reports whether descriptions were visible in its Codex runs.

## Size

- SKILL.md body under 500 lines.
- After compaction Claude Code keeps only the first part of a skill that ran (about the first 5,000 tokens), so put steps and gotchas first.

## Seeing whether a skill fired

- **Claude Code:** a `Skill` tool call naming the skill, visible in `claude -p --output-format stream-json --verbose` output and graded by `claude plugin eval` with a `tool_used` grader (`tool: Skill`).
- **Codex:** Codex names no "skill used" event. In `codex exec --json` output, count a run as fired when a `command_execution` item's command reads the skill's `SKILL.md` beyond a short peek. Count only the command, never its output, since a search that prints the path has not opened the skill.
