# Static checks and the cold read

## 1. Shape

```
python3 SCRIPTS/check_shape.py <skill folder>
```

Add `--hand-written` for a skill with no `references/map.md`. Record errors and warnings.

## 2. Sources

```
python3 SCRIPTS/check_sources.py <skill folder>
```

Skip for a hand-written skill and record "not applicable". Record the count of rule lines checked and every error.

## 3. Cold read

The cold read finds what a reader with no context would get wrong.

1. If the app can start a helper that has none of this conversation, give it only the skill folder and the eight review questions in `REFS/great-skill.md`, section 5. Ask for each answer with the line it rests on.
2. If it can't, answer the eight questions yourself from the files alone, and note in the report that the cold read was not done by a fresh reader.
3. Record each "no" as a shape finding with its line.

## Done when

Shape, sources and cold-read results are recorded for the report.
