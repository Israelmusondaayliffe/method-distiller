# Interview the user

The interview finds what no source holds: the user's judgement, exceptions, mistakes they've seen, and how real people will ask for the skill.

## How to ask

- One question at a time. Put your best guess with it, so the user can answer "yes", "no" or correct you.
- Ask at least 15 questions. Stop sooner only when the user says enough.
- Record each answer as a source `I<n>` (interview question n) in the Sources table, then update the draft map.
- Move on when an answer is clear. Ask a follow-up when it raises a new gap.
- Use the user's own words for the method. Don't correct their terms; ask what they mean if it changes the rule.
- Ask about the method itself. If the user says a question is beside the point, drop it and move on.
- When the user says "go with the guess" or "yes", the guess is their answer. Record it with that question's `I` source.
- When the user adds something after answering ("also ..."), record it as its own line with the same `I` source.
- When an answer says a source is out of date ("I no longer do that"), the answer wins. Drop the source's line from the map and note in the Sources table that the source is out of date on that point.
- A rule you only remember from elsewhere (an earlier chat, another session, a summary) is not a source. Put it to the user as a question and add it only if they confirm it.

## What to ask about, in this order

1. **Gaps in the sources:** each part of the draft map with no source.
2. **Comparison gaps:** each `C` line from research ("Others in the field do X. Does your method? If not, why not?").
3. **When it applies:** the cases where a rule changes ("Is this always true, or does it depend on something?"). Answers that say "it depends" become Known unknowns with what they depend on. For rules from older sources, ask whether they still hold.
4. **Mistakes:** what beginners get wrong, what the user corrects most often, what goes badly when a step is skipped. These become Gotchas.
5. **Unwritten habits:** "What do you do that you've never written down?" "What would surprise someone watching you do this?" These find Unknown unknowns.
6. **Real asks:** how someone would ask an assistant for this help, in their own words. Collect at least ten. These become Real asks and feed the description. Listen for them in every answer too: how the user describes doing the work is often how they would ask for it.
7. **Near-misses:** asks that sound close but should not use this skill, and what should handle them instead. Collect at least ten.
8. **Limits:** what the method doesn't cover, where it should say unsure or hand off.
9. **Where it runs:** where the output is saved (guess: wherever the user keeps their work, such as notes, docs or a repo), and what to do when a step needs something the session may not have, such as an app, a command line or a browser (guess: ask the user first, then use whatever is available, such as a subagent, another session or a command line elsewhere; if nothing is, say the step wasn't done and never report a result that wasn't run).

## When the user says enough before 15

1. Say in one or two lines which parts of the map are still thin.
2. Offer once to go on.
3. If they decline, mark every open gap Unknown, write "stopped at N of 15" in the map's Interview line, and move to the map.

## Done when

- At least 15 questions asked, or the user stopped early and the map records it.
- Every part of the draft map has a source or is marked Unknown.
- There are at least ten real asks and ten near-misses, or the map notes how many.
