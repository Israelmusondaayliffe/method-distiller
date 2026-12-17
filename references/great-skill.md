# What makes a great skill

Method Distiller's own definition. write-skill builds to it and test-skill's review checks against it.

## Contents
1. Shape
2. Writing rules
3. Naming and description
4. Size the skill to the source
5. Review questions

## 1. Shape

A great skill has what its job needs, nothing more and nothing less.

- **SKILL.md** stays lean: what the skill does in one line, the steps, the gotchas, what it does not cover, and worded pointers to everything else. Under 500 lines always; aim for under 150.
- **playbooks/** hold one file per method: the ordered how-to for one way of doing the job.
- **references/** hold sourced material a step looks up when it needs it. The four-part map lives here as `references/map.md`.
- **assets/** hold templates and examples the skill fills or copies. Only when the method uses them.
- **scripts/** hold checks that must give the same answer every time, or work a model does badly or expensively. Only when a step needs one.
- **agents/openai.yaml** carries the Codex display name and turns implicit invocation on.

Load in layers. SKILL.md is read whenever the skill fires, so it carries only what every run needs. A playbook or reference is opened only by the step that points to it. References sit one level below the skill; a reference over 100 lines starts with a contents list.

## 2. Writing rules

- **Delete test.** Remove a sentence and ask whether the agent would act any differently. If not, the sentence goes. Cut whole sentences, not words.
- **Leading words.** Use short terms the model already knows that carry a lot of behaviour, and use the method's own named concepts as those terms. Repeat each term the same way every time.
- **Say what to do.** State the action. A list of things not to do tends to put the forbidden action in front of the model.
- **Steps or reference.** A step is an action in order. A reference is a fact looked up when needed. Keep steps in SKILL.md or a playbook, and move reference material down: from the step, to the bottom of the file, to a reference file behind a pointer.
- **Every step has a done-condition** that a reader can check. A vague done-condition makes the agent stop early; sharpen it before splitting the step.
- **Pointers are worded.** Say when to open a file and what it holds, not just its name. A skill's description is itself a pointer.
- **One place for each fact.** Never state the same rule in two files. Prune text left over from earlier versions.
- **Most important first.** After a long session Claude Code keeps only the start of a skill, so steps and gotchas come before pointers.
- **Explain why only where the reason changes what the agent does.** Words in capitals to force obedience are a sign the instruction needs a reason instead.
- **One run is not a rule.** Keep a single run as evidence, then write for the whole class of task.
- **Voice.** The expert's terms in an instruction manual's grammar: imperative, addressed to the agent, no "I", no "you can". A named person is taught and credited, never spoken as.
- **Every rule carries its source ID** in square brackets at the end of its line, such as `[S2]` or `[I4]`, so anyone can trace it to the map.

## 3. Naming and description

- **Name:** lowercase letters, digits and hyphens, at most 64 characters, a leading word that says the job (`plan-usability-interview`, never `helper`). Codex hides descriptions by default since CLI 0.176.0, so in a default Codex setup the name is most of what the model sees: the name must carry the trigger alone.
- **Description:** third person, what the skill does and when to use it, trigger words first, under 1,024 characters. Build it from the real asks gathered in the interview. Do not summarise the workflow in it: agents tend to follow the summary instead of the skill. Name the nearest near-miss and say the skill is not for it.
- **Frontmatter:** only `name` and `description`, plus optional `license` and `metadata`. App-only fields stay out, so the skill behaves the same in both apps.

## 4. Size the skill to the source

| Source | SKILL.md | Playbooks | References |
|---|---|---|---|
| One short method (a page or two) | 40 to 80 lines | 1 | map only |
| A full method with variants | 80 to 150 lines | one per variant | map plus one sourced reference per topic |
| Several methods in one field | split into separate skills, or one skill with a playbook per method, as the map pause suggests | | |

When the source is thin, the skill is short and its Not covered list is long. Never pad a thin source.

## 5. Review questions

1. Does the name alone say the job?
2. Does the description start with trigger words, stay under 1,024 characters and avoid a workflow summary?
3. Does every step have a checkable done-condition?
4. Does every rule line end with a source ID that exists in the map?
5. Is there a Gotchas list and a Not covered list, both taken from the map?
6. Would deleting any sentence leave the agent's behaviour unchanged?
7. Is anything stated twice?
8. Does any file exist that no step points to?

## Credits

Writing ideas adapted, in our own words, from Matt Pocock's writing-for-agents skill (MIT) and Anthropic's skill authoring guide.
