# Run the tests

## Which apps

```
command -v claude
command -v codex
```

Test in each app that is found. If this session can't run an app's tests itself (the app is missing or not signed in here, or the session can't start its command line), ask the user first. On their yes, run the tests with whatever is available: a subagent, another session, or the app's own command line on a machine where it is set up. Install nothing. If nothing is available, list the app under Could not test.

## Cost

Before any run, show:

```
python3 SCRIPTS/make_suite.py estimate --cases <work>/cases.json --runs 1
python3 SCRIPTS/codex_triggers.py count <work>/cases.json --runs 1
```

Each prints the number of model sessions and judge calls. Say plainly that each session uses the user's own plan or API credit, that the apps print a list-price cost after a run, and that the quick pass is how the full pass gets priced.

Then suggest a dollar ceiling and ask the user to agree to it or name their own. For a first quick pass, suggest about $5 for up to 50 Claude Code sessions. For the full pass, suggest the quick pass's reported cost times three, plus a quarter. Claude Code stops at the ceiling (`--max-cost-usd`). Codex has no ceiling setting, so its yes covers the session count shown. Wait for the user's yes, and note the ceiling for the report.

## Claude Code

1. Build the suite:

```
python3 SCRIPTS/make_suite.py <skill folder> --cases <work>/cases.json --out <work>/claude-suite-quick --runs 1
```

2. Run the command it prints. It runs `claude plugin eval` with `--no-publish`, so the report stays on this machine, and `--trust-plugin`, since the suite was built here. Add `--max-cost-usd <amount>` with the amount the user agreed.
3. Read the JSON result. For each case: ask and near-miss pass on the skill grader; fidelity and unsure take the rubric grader's score, and `delta` is the gain over no skill.

## Codex

1. Run the cases with descriptions hidden, as Codex ships:

```
python3 SCRIPTS/codex_triggers.py run <skill folder> --cases <work>/cases.json --runs 1 --out <work>/codex-quick.json
```

2. Judge the fidelity and unsure answers (three votes each, no skills loaded):

```
python3 SCRIPTS/codex_triggers.py judge <work>/codex-quick.json --cases <work>/cases.json --out <work>/codex-quick-judged.json
```

3. If asks fail to fire with descriptions hidden, offer one more run of the ask cases with `--show-descriptions`, so the report can say whether the name alone is the problem. That run needs its own yes.

To pick a model, pass it as the user would to Codex, for example `--app-arg=-m --app-arg=<model>`. Change no Codex settings files.

## Full pass and reruns

- Full pass: the same commands with `--runs 3`, a new suite folder (`<work>/claude-suite-full`) and new result names (`codex-full.json`), after a new estimate and the user's yes. make_suite refuses a folder that isn't empty.
- After fix round N, the skill has changed, so build a new suite (`<work>/claude-suite-fix-N`) and run only the failed cases: Claude Code with one eval command per failed case (`--case` takes one ID; a second `--case` replaces the first), each with `--max-cost-usd` set to what is left of the ceiling; Codex with a cases file holding only the failed cases (`codex-fix-N.json`). The Claude Code reruns need no new yes while they stay inside the agreed ceiling. Show the Codex rerun's session and judge-call count and wait for a yes, since Codex has no ceiling.

## Done when

Every case has a result in each app tested, or a reason it couldn't run.
