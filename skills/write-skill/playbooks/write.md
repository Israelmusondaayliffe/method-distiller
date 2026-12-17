# Write the skill from the map

## 1. Lay out the folder

Copy `TEMPLATE` to `<work>/skill/<skill-name>/`, where `<work>` is the work folder distill-method made. The skill moves to the place the user chose only after its test report. When write-skill runs alone on a skill that already exists, edit it where it is, after showing what changes. Read `REFS/app-formats.md` for what each app reads. It holds `SKILL.md`, `agents/openai.yaml` and `references/map.md` to fill. Add `playbooks/` when the skill has more than one method or a method longer than about 30 lines. Add `assets/` or `scripts/` only when a method needs a template or an exact operation.

Put the approved map at `references/map.md`. Remove its `## Left out (private)` section if it has one.

## 2. Write SKILL.md

Keep it under 150 lines if you can, never 500. In this order:

1. **Frontmatter:** `name` and `description` only (see `name-and-describe.md`). Add `license` only for a shareable skill the user licenses.
2. **What it is for:** one or two sentences.
3. **Steps:** the Known lines that form the method, in order, as numbered steps. Each ends with its tag. When there are several methods, a table that says which playbook to read for which job.
4. **Rules:** Known lines that apply throughout, and Known unknowns written as conditions ("If the client is new, ...") or as the question the skill asks. Each ends with its tag.
5. **Gotchas:** every G line, in our words, with its tag.
6. **Not covered:** every U line and open UU line, one each, with its ID. Above the list: "If asked about any of these, say you are unsure and that the method doesn't cover it." When the map has none, write one plain sentence instead of a list: "The map has no open questions. If asked about something the method doesn't cover, say you are unsure."
7. **Map:** one line: "The source of every rule is in `references/map.md`. Read it only to trace or update a rule."

## 3. Write playbooks

One playbook per method. Each opens with when to use it, then numbered steps with tags, then what done looks like. A playbook never repeats SKILL.md; it points back.

## 4. Write agents/openai.yaml

`display_name` in plain words, `short_description` under 60 characters, `default_prompt` from the first real ask, `allow_implicit_invocation: true`.

## 5. Check

Run both checks from SKILL.md's "Done when". Fix every error. Read every warning and fix it unless there is a reason, which you tell the user.

## No map

For a hand-written skill with no map, apply `REFS/great-skill.md` to its shape and wording only. Don't invent sources or a map. Run the shape check with `--hand-written`. Tell the user the source check doesn't apply, and that fidelity can't be tested without source examples.
