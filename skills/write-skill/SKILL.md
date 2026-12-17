---
name: write-skill
description: Write or update a skill for Claude Code and Codex from a method map, or bring a hand-written skill up to standard. Use after distill-method, to rewrite a skill to that standard, to update a skill Method Distiller made, or to fix the checks test-skill failed. Not for gathering the method (distill-method) or testing (test-skill).
---

# Write a skill

Shared files are two folders up from this file:
- `REFS` = `<this skill's folder>/../../references/`
- `SCRIPTS` = `<this skill's folder>/../../scripts/`
- `TEMPLATE` = `<this skill's folder>/../../assets/made-skill/`

## Steps

Pick the job, then follow its playbook.

| The user has | Read |
|---|---|
| An approved map from distill-method | `playbooks/write.md`, then `playbooks/name-and-describe.md` |
| A skill Method Distiller made, and new material or changes | `playbooks/update.md` |
| A failed test report from test-skill | `playbooks/fix.md` |
| A hand-written skill to bring up to standard, no map | `playbooks/write.md`, section "No map" |

Read `REFS/great-skill.md` before writing anything. It is the standard every made skill meets.

## Rules

- Build only from the map. Never open `held-back.md`; it is the test of whether the skill carries the method.
- Every rule line in SKILL.md and the playbooks ends with its map ID or source ID in brackets, like `[K3]` or `[S2, I4]`.
- Every Unknown and open Unknown unknown goes in the skill's **Not covered** list. Every Gotcha goes in **Gotchas**.
- Write in the expert's own terms, in the plain grammar of an instruction manual. Teach a named person's method; never write as them.
- For a shareable skill, use only lines whose sources are public, named-person or the user's own interview answers, in our own words.
- Write a new skill in the work folder; it is installed after its test report. Overwrite nothing without showing what changes first.

## Done when

Both checks pass with no errors:

```
python3 SCRIPTS/check_shape.py <made skill folder>
python3 SCRIPTS/check_sources.py <made skill folder>
```

Then hand the skill to test-skill, or tell the user it is ready to test if they ran write-skill alone.

## Gotchas

- A description that summarises the steps makes the model follow the description and skip the file. Describe when to use it, not how it works.
- In Codex, descriptions are hidden by default, so the name alone must say what the skill is for. A clever name fails there.
- A playbook that repeats SKILL.md drifts out of step with it. Keep each fact in one place and point to it.

## Not covered

- Skills that need scripts beyond the plain checks a method calls for (an app, a server, an MCP tool). Write the method; say the tooling is the user's to build.
- Formats for apps other than Claude Code and Codex.
