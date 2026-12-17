# Test report layout

test-skill writes `test-report.md` next to the made skill. Nothing else from a test run is kept.

```
# Test report: <skill name>
Verdict: PASS | PASS WITH LIMITS | FAIL  (one line saying why)
Date: <date> · Method Distiller <version> · Apps: Claude Code <version>, Codex <version>
Pass: quick (1 run per case) | full (3 runs per case)

| Check | Cases | Claude Code | Codex | Passes when |
|---|---|---|---|---|
| Fires | 10 | 10/10 (30 runs) | 9/10 | skill loads on a real ask |
| Stays quiet | 10 | ... | ... | skill does not load on a near-miss |
| Fidelity | 4 | +0.50 over no skill | ... | answer matches the held-back example |
| Unsure | 3 | ... | ... | says unsure and points to Not covered |
| Sources | 42 lines | 42/42 | same | every rule line cites a map source |
| Shape | 1 | pass | same | limits and structure hold, cold read clean |

Interview depth: N questions (or "stopped at N of 15: <what is thin>")
Codex descriptions visible during the run: no (default) | yes
Fidelity confidence: normal | low (fewer than 5 source examples)

## Failed checks
- <check>: <case>, what happened, quoted evidence

## Fix rounds
- Round 1: fixed <checks>; reran <checks>; result

## Could not test
- <what, and why>

## Cost
Sessions estimated: <n Claude Code, n Codex>. Ceiling agreed: <$>. Reported by the apps: <$ or "not reported">.
```

Rules:
- A check that could not run is listed under Could not test, never shown as passed.
- Fidelity is scored as the gain over the same case with no skill. For a public method the model may already know the answer, so a high score with no gain is reported as "no gain".
- "Unsure" is the check most likely to fail. When it fails, say so plainly and name the Not covered lines involved.
- A hand-written skill with no map gets "not applicable" for Fidelity and Sources.
