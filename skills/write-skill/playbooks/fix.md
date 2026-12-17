# Fix what test-skill failed

1. Read the test report's Failed checks. Fix only those. Leave passing parts alone.
2. For each failure, find the cause before changing text:
   - **Didn't fire:** the name or description doesn't match the real asks. Use the asks' own words; in Codex, check the name alone carries the job.
   - **Fired on a near-miss:** the description is too wide. Name the near-miss in "Not for", or narrow the opening words.
   - **Fidelity:** the skill lacks or misstates a rule. Find the map line the held-back example depends on. If the map has it, carry it into the skill with its tag. If the map lacks it, report the gap; don't add a rule with no source.
   - **Unsure:** the skill answered a Not covered question. Make sure the item is in Not covered and the line above the list tells the model to say unsure.
   - **Sources or Shape:** follow the check's message.
3. Run both checks, then hand back to test-skill to rerun only the failed checks.
4. Count the round. After three rounds with failures left, stop and hand the user the report. test-skill asks whether to try again.
