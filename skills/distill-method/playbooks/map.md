# Write the map

Write `map.md` in the work folder in the layout `REFS/four-part-map.md` gives.

1. Fill the header: method name, Kind (private or shareable), Interview line, today's date.
2. Fill the Sources table from research and the interview. Every `S`, `I` and `C` ID used below must be in it.
3. Sort every finding into one part:
   - Said plainly in a source and confirmed: **Known** (K).
   - Open and the user couldn't answer: **Unknown** (U).
   - Left open on purpose, "it depends" with what it depends on: **Known unknown** (KU).
   - Found only by comparison or a question the user hadn't considered, still open: **Unknown unknown** (UU). If the interview answered it, it is Known with its `I` source.
4. Add **Gotchas** (G), **Real asks** (A) and **Near-misses** (N). A near-miss line names what should handle the ask instead.
5. Write every line in our own words, one rule or fact per line, with `when:` and `src:`.
6. For a shareable skill, check every source's content line. Interview answers are `own` and stay, minus any client, colleague or private detail. Drop lines whose only source is private, and list them under a final heading `## Left out (private)` so the user sees what was removed. This section never ships.
7. Run the source check on the map alone before the pause:

```
python3 SCRIPTS/check_sources.py --map <work folder>/map.md
```

   Fix every error it names (a line with no source, a source ID not in the table).

## Done when

- Every line has an ID, `when:` and a source that is in the Sources table.
- The source check reports no errors for the map.
