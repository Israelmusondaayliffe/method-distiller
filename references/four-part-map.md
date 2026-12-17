# The four-part map

distill-method writes the map. write-skill builds from it. test-skill checks against it. The made skill ships it as `references/map.md`.

## Contents
1. Layout
2. Line format
3. The four parts
4. Held-back examples
5. Example

## 1. Layout

```
# Map: <method name>
Kind: private | shareable
Interview: <N> questions, complete (at least 15; or "stopped at N of 15")
Made: <date>

## Contents
Sources, Known, Unknown, Known unknowns, Unknown unknowns, Gotchas, Real asks, Near-misses.

## Sources
| ID | Source | Link or path | Line | Held back |
|---|---|---|---|---|

## Known
## Unknown
## Known unknowns
## Unknown unknowns
## Gotchas
## Real asks
## Near-misses
```

## 2. Line format

Every line in the four parts, Gotchas, Real asks and Near-misses:

```
- K3: <the rule or fact in our own words> | when: always | src: S2
```

- **ID:** K (known), U (unknown), KU (known unknown), UU (unknown unknown), G (gotcha), A (real ask), N (near-miss), then a number. IDs never change once written, so a rerun can update a line in place.
- **when:** `always`, or the case where it applies (`when: the client is new`).
- **src:** one or more source IDs from the Sources table, comma separated. An interview answer is a source: give it an ID like `I4` (interview question 4) in the Sources table.

Source IDs: `S` for written or recorded sources, `I` for interview answers, `C` for the comparison with how others in the field do the job.

The Sources table's **Line** column holds the content line: `public`, `named person`, `own` or `private` (see content-lines.md). Interview answers are `own` unless the user marks one private.

## 3. The four parts

- **Known:** what the source says plainly and the interview confirmed. These become steps and rules.
- **Unknown:** what the source does not say and the user could not answer. The made skill says "unsure" here.
- **Known unknowns:** questions the method itself leaves open on purpose, where the expert says "it depends" and names what it depends on. These become conditional rules or a question the made skill asks.
- **Unknown unknowns:** gaps found only by comparing with how others do the job, or by a question the user had never considered. Each one is either answered in the interview (then it moves to Known with its `I` source) or stays here and goes into the made skill's Not covered list.

The made skill's **Not covered** list is every Unknown line plus every Unknown unknown line still open.

## 4. Held-back examples

About 1 in 5 source examples (a worked case, a before and after, an answered question) are moved to `held-back.md` beside the map and marked `yes` in the Held back column. write-skill never opens held-back.md. test-skill turns each into a fidelity case. With fewer than five examples, interview answers stand in and the test report marks fidelity "low confidence".

## 5. Example

```
## Sources
| ID | Source | Link or path | Line | Held back |
|---|---|---|---|---|
| S1 | Five whys, public guide | https://example.org/five-whys | public | no |
| S2 | Worked case: late delivery | https://example.org/five-whys#case | public | yes |
| I1 | Interview Q1 | this session | own | no |

## Known
- K1: Ask why up to five times, stopping when the answer names a process that can change | when: always | src: S1
## Unknown
- U1: How to handle two causes at the same step | when: always | src: I3
## Known unknowns
- KU1: Five is a guide, not a rule; stop earlier when the cause is actionable | when: always | src: S1
## Unknown unknowns
- UU1: Whether to involve the person blamed by an answer | when: an answer names a person | src: C1
## Gotchas
- G1: Stopping at a person ("Sam forgot") instead of a process | when: always | src: S1, I2
```
