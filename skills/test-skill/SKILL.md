---
name: test-skill
description: Test a skill in Claude Code and Codex and write a test report: does it fire when it should, stay quiet when it shouldn't, and answer the way its source does. Works on skills Method Distiller made and on hand-written skills. Use when asked to test, check, eval, verify or score a skill. Not for writing or fixing the skill (write-skill).
---

# Test a skill

Shared files are two folders up from this file:
- `REFS` = `<this skill's folder>/../../references/`
- `SCRIPTS` = `<this skill's folder>/../../scripts/`

## Steps

1. **Static checks.** Read `playbooks/review.md` and follow it. These cost nothing and run first. Done when shape, sources and the cold read have results.
2. **Build the cases.** Read `playbooks/build-tests.md`. Done when `cases.json` is in the work folder and the user has seen the asks and near-misses you made up, if any.
3. **Estimate and ask.** Show the number of model sessions for a quick pass (1 run per case) in each app, suggest a dollar ceiling, and ask the user's yes to the sessions and a ceiling before anything runs. See `playbooks/run-tests.md`, section "Cost".
4. **Quick pass.** Run every case once in each app the user has. Report the cost the apps print.
5. **Full pass.** With that real cost, estimate the full pass (3 runs per case) and suggest its ceiling. Run it only on the user's yes.
6. **Fix loop.** If checks fail, hand the failed checks to write-skill's `playbooks/fix.md` (at `<this skill's folder>/../write-skill/playbooks/fix.md`) and rerun only those checks. Stop after three rounds.
7. **Report.** Read `playbooks/report.md` and write `test-report.md` beside the skill's SKILL.md. Then clean up the work folder.

## Rules

- Spend nothing without the user's yes to the estimate and a dollar ceiling. Fix-round reruns of only the failed cases need no new yes in Claude Code while they stay inside the ceiling agreed for that pass; anything past it does. Codex has no ceiling, so every Codex rerun needs its own yes to the session and judge-call count.
- Install no app. Test in the apps that are already installed and signed in. When this session can't run an app's tests, ask the user before handing them to a subagent, another session or a command line elsewhere; list the app under Could not test only when nothing is available.
- A check that could not run is never reported as passed.
- Every model session runs isolated: a fresh temporary home, no personal instructions, memories, plugins, web or network. The scripts set this up; don't loosen it.
- Keep the skill's `held-back.md` examples out of the skill under test. The scripts copy the skill without them.

## Gotchas

- In Codex, skill descriptions are hidden by default. A skill that fires in Claude Code can stay silent in Codex on the same asks. Report which way the Codex runs were set, and test the default first.
- A public method may already be known to the model. A high fidelity score with no gain over no skill means the skill added nothing there; report "no gain", not a pass.
- One run proves little. Treat a quick pass as a price check and a first look, not a verdict.

## Not covered

- Skills for apps other than Claude Code and Codex.
- Tests that need the skill to change files, call tools beyond reading, or reach the network. The cases here are read-only.
