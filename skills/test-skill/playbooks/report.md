# Write the report and clean up

## Report

Write `test-report.md` beside the skill's SKILL.md in the layout `REFS/test-report.md` gives, and follow its rules.

Verdict:
- **PASS:** every check that applies passed in every app tested, on the full pass.
- **PASS WITH LIMITS:** the checks that ran passed, but something couldn't run, fidelity is low confidence, the interview stopped early, or only the quick pass ran. Say which.
- **FAIL:** any check failed after the fix rounds.

Show the user the verdict, the table and the failed checks in the chat, and say where the report is.

## After three fix rounds with failures left

Hand over the report, then ask once whether to try again. If yes: research the failure first (how others handle the same problem, what the failed answers had in common), then try a different approach rather than repeating the last fix, and run the fix loop again with a new estimate.

## Clean up

1. After the skill is installed (distill-method's last step), delete the work folder: cases, results, suites, the written copy of the skill and `held-back.md`. The map and report already ship in the installed skill.
2. Leave nothing else behind: no eval results folders, no temporary homes. The scripts delete their own temporary folders; check none remain under the system temp folder with a `method-distiller-` name.
3. Tell the user what was kept: the skill, its map and the test report.
