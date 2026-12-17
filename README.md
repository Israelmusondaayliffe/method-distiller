# Method Distiller

Method Distiller turns a method into a tested skill for Claude Code and Codex. The method can be a published framework, an expert's way of working, or your own know-how that has never been written down.

It researches the source, interviews you for what the source leaves out, maps what is known and what isn't, writes the skill, then tests that the skill starts when it should, stays out of the way when it shouldn't, and answers the way the source does.

## Who it's for

Anyone who wants an AI to do a job the way a particular method says, not the average way. Coaches, consultants, teachers and teams turning their playbooks into skills. You don't need to code.

## Install

### Claude Code

```
claude plugin marketplace add Israelmusondaayliffe/method-distiller
claude plugin install method-distiller@method-distiller
```

Or type `/plugin` in a session, add the marketplace `Israelmusondaayliffe/method-distiller`, and install Method Distiller from the list. Start a new session afterwards.

### Codex

```
codex plugin marketplace add Israelmusondaayliffe/method-distiller
```

Then open `/plugins` in the command line, or the Plugins tab in the desktop app, and install Method Distiller. Start a new chat afterwards.

### What you need

- Claude Code or Codex, on a plan that includes it.
- Python 3.9 or newer, for the checks. Method Distiller installs nothing else and needs no other skill or plugin.

## The three skills

One ask runs all three in order. Each also runs on its own.

- **distill-method** researches the method, interviews you, and writes a four-part map: what is known, what is unknown, the questions the method leaves open on purpose, and the gaps nobody had thought of. Every line names its source. It pauses so you can check the map before anything is written.
- **write-skill** writes the skill from the map: a short main file, one playbook per method, the map itself, and a source tag on every rule. It also updates a skill it made before, and fixes what a test failed.
- **test-skill** tests any skill, including ones you wrote by hand. It checks that the skill starts on about ten real asks, stays quiet on about ten near-misses, answers held-back examples the way the source does, says "unsure" where the method is silent, and keeps a clean shape. It writes a test report.

## How to start it

Ask in your own words:

> Turn my client onboarding checklist into a skill.

> Make a skill from the five whys method.

> Test the skill in .claude/skills/weekly-review.

Or start one by name: `/method-distiller:distill-method` in Claude Code, `$distill-method` in Codex.

## What happens

1. It asks once whether the skill is private or for sharing, and where it should go (your personal skills folder or this project).
2. It looks for your own material first (notes apps, docs, folders you point to) and asks before opening any of it. Then it finds the public sources, and compares the method with how others in the field do the job.
3. It sets aside about one in five worked examples from the sources. The skill is written without them, and the test checks whether the skill still answers them the way the source did.
4. It interviews you, one question at a time with its best guess. At least 15 questions, more when the source is thin. You can stop early; it then marks the gaps as unknown, and the skill says "unsure" there.
5. It shows you the map, the suggested skill and what is still open. Nothing is written until you approve.
6. It writes the skill and checks its shape and sources.
7. It tests the skill. Before any test runs, it tells you how many model sessions the test needs and suggests a dollar ceiling, and waits for your yes.
8. It copies the skill, its map and its test report to the place you chose, then deletes its work folder.

## What testing costs

The checks on shape and sources are free. The tests that start model sessions use your own Claude or Codex plan, or your API credit. A quick pass runs each case once and shows the real cost; the full pass (three runs per case) runs only after you've seen that and said yes. In Claude Code the run stops at the ceiling you agree. Nothing is published: Claude Code's eval report stays on your machine.

## Codex hides skill descriptions

Codex hides skill descriptions from the model by default, so it mostly sees skill names. Method Distiller names skills so the name alone says the job, and the test report says whether descriptions were visible in the Codex runs. To let Codex see descriptions, add this to `~/.codex/config.toml`:

```toml
[features]
omit_skill_descriptions = false
```

## What a made skill looks like

```
your-skill/
  SKILL.md            steps, rules, gotchas and a Not covered list, every rule tagged to its source
  playbooks/          one per method, when there is more than one
  references/map.md   the four-part map with its sources
  agents/openai.yaml  Codex display name and prompt
  test-report.md      the last test report
```

## Your material and its sources

- Public sources are written in the skill's own words and credited, with short quotes at most.
- A named person's method is taught and credited. The skill never speaks as that person.
- Private material is used only when you can open it and choose to share it. A skill marked for sharing keeps only its own wording and public sources, and the map lists what was left out.

## Tested so far

Live tests on 2026-12-17 with Claude Code 2.1.346 and Codex CLI 0.178.0-alpha.5: quick passes (one run per case) plus up to three fix rounds. All three skills Method Distiller made pass. The open items are listed so you know what to expect, and most come from Codex hiding skill descriptions by default.

| Skill | Source | Claude Code | Codex (descriptions hidden, its default) | Codex (descriptions shown) | Open items |
|---|---|---|---|---|---|
| [eisenhower-matrix](examples/eisenhower-matrix/) | Published method with worked examples | Fires 10/10, quiet 10/10, fidelity 5/5 (+0.40 over no skill) | Fires 10/10, quiet 9/10, fidelity 4/5 | not run | Codex only: one fidelity case got 1 of 3 judge votes; one near-miss loads by name (answer still right) |
| think-before-building | Rich Hickey's Hammock Driven Development: two talks and a few write-ups | Fires 10/10, quiet 10/10, fidelity 7/8 (+0.38) | Fires 1/10, quiet 10/10 | Fires 8/10 | Codex needs descriptions on; one case wants days of thinking where the source sets no length |
| A private guide-writing skill | The author's own workshop guides and interview | Fires 10/10, quiet 10/10, fidelity 4/5 | Fires 4/10, quiet 7/10 | Fires 9/10 | Codex needs descriptions on; one case expects a prompt-library link the skill left out |

What the runs taught, now in the skills' own rules:

- In Codex the name does most of the work. A name built on a word the near-misses share (`workshop-guide`) loaded the skill on every near-miss; a name that drops the asks' main word missed most asks. Turning descriptions on (see above) brought most missed asks back: 8 of 10 and 9 of 10.
- A fidelity case must carry everything its answer needs. Cases that said "from my notes" without the notes could not pass with or without the skill, because the skill rightly asked for them.
- The worked example in `examples/eisenhower-matrix/` holds the skill, its map and its full test report.

The Claude Code cost of each quick pass, as the app reported it, was $3.63 to $4.49 for 52 to 60 sessions plus judge calls. Codex does not report a cost.

## Credits

The writing standard draws on Matt Pocock's writing-for-agents skills (MIT licence) and Anthropic's skill authoring guidance, rewritten in our own words. Skill Distillery, a separate project with a similar aim, was an inspiration; no text or code was taken from it.

## Licence

MIT. See `LICENSE`.
