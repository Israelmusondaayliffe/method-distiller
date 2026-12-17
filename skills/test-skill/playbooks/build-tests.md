# Build the test cases

Write `cases.json` in the work folder. After distill-method that is the folder it made; when test-skill runs alone, make `<system temp folder>/method-distiller/<skill-name>/`.

```json
{"skill": "<name>", "cases": [
  {"id": "A1", "kind": "ask", "prompt": "..."},
  {"id": "N1", "kind": "near-miss", "prompt": "..."},
  {"id": "F1", "kind": "fidelity", "prompt": "...", "expected": "...", "src": "S2"},
  {"id": "X1", "kind": "unsure", "prompt": "...", "map": "U1"}]}
```

## Asks and near-misses

- Make about ten asks and about ten near-misses, written as a user would type them. Never name the skill in a prompt.
- At most half of each come from the map's Real asks and Near-misses, since the description was written from those. Write the rest fresh: other wording, other situations, other kinds of user. This is what shows the skill fires beyond the asks it was built on.
- For a hand-written skill, or a map with few of either, write them all: asks that vary the wording and the situation, near-misses that share words with the skill but need something else. Show the user the ones you wrote and let them change any before running.

## Fidelity

- One case per held-back example: the prompt is the example's situation, put as a user would ask; `expected` is the source's answer in our own words; `src` is its source ID.
- Put everything the answer needs in the prompt. If the method would first ask the user for notes, a draft or a choice, include them, or the skill rightly asks back and the case can't pass.
- With fewer than five held-back examples, add cases from interview answers and mark fidelity "low confidence".
- Skip when there is no `held-back.md`, as for a hand-written skill or when test-skill runs alone: fidelity is "not applicable". Never take a fidelity case from the skill's own files or map.

## Unsure

- One case per Unknown line and per open Unknown unknown, up to five, picking the ones a user is most likely to ask. `map` is the line's ID.
- When the map has none, write two questions a user might ask that the map doesn't answer, with `map` set to `none`, and show them to the user with the asks you wrote.

## Done when

`cases.json` exists, every case has a unique ID, and the user has seen any asks or near-misses you wrote.
