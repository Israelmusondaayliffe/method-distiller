# Name and describe the skill

The name and description decide whether the skill is chosen at all.

## Name

- Lowercase letters, digits and hyphens, 64 characters at most, the same as the folder name.
- Lead with the word a user would say for the job (`client-onboarding`, not `onboarding-helper-v2`). In Codex the name may be all the model sees.
- Check the name against the near-misses. A word that most near-misses also use (`workshop` in `workshop-guide`) makes Codex load the skill on all of them; name the output instead (`participant-and-presenter-guides`). A name that drops the asks' commonest word can miss asks in Codex, so test both.
- No brand or person's name unless the user asks for it and the content line allows it.

## Description

Build it from the map's Real asks and Near-misses:

1. Open with what the skill does, in third person, using the words the real asks use most.
2. Add "Use when ..." with three to six of the commonest phrasings.
3. End with "Not for ..." naming the nearest near-miss and what handles it.
4. Stay under 1,024 characters. Don't summarise the steps.

## Check

Read the ten near-misses against the description. If a near-miss fits the description as well as a real ask does, sharpen the "Not for" line. test-skill measures this properly; this is a first pass.
