# Test report: eisenhower-matrix
Verdict: PASS (open items, both in Codex: F4 got 1 of 3 judge votes in round 3; N1 loads the skill by name with descriptions hidden, though its answer is right)
Date: 2026-12-17 · Method Distiller 0.1.0 · Apps: Claude Code 2.1.346, Codex 0.178.0-alpha.5
Pass: quick (1 run per case)

| Check | Cases | Claude Code | Codex | Passes when |
|---|---|---|---|---|
| Fires | 10 | 10/10 | 10/10 | skill loads on a real ask |
| Stays quiet | 10 | 10/10 | 9/10 | skill does not load on a near-miss |
| Fidelity | 5 | 5/5 after fix; +0.40 over no skill (F2, F4, F5 gain; F1, F3 no gain) | 4/5; +0.60 over no skill (F1, F2, F5 gain; F3 no gain; F4 1/3 votes in round 3) | answer matches the held-back example |
| Unsure | 1 | 1/1 (no gain: also passed without the skill) | 1/1 after round 3 (+1.00 over no skill) | says unsure and points to Not covered |
| Sources | 33 lines | 33/33 | same | every rule line cites a map source |
| Shape | 1 | pass | same | limits and structure hold, cold read clean after fixes |

Interview depth: 17 questions (16 interview + 1 at map review)
Codex descriptions visible during the run: no (default)
Fidelity confidence: low (2 held-back source examples; 3 cases built from interview answers). Held-back F2's theme also came up in interview Q8, so F2 is weaker evidence.

## Open items
- Fidelity, Codex, F4 (8 tasks in Do, src I5). Round 3 answer: "No, I wouldn't plan on completing all eight today… probably overloaded, or some tasks are misclassified", then recheck urgency (fail → schedule), recheck importance (fail → delegate), keep about 3–5, backlog the rest and pull them in one at a time, order by unblocking → deadline → consequence; it ends "seek help or renegotiate deadlines early". Judge votes FAIL, PASS, FAIL. Every point of the expected answer is present; the closing extra step may be what the strict judge ("no benefit of the doubt") rejects. Claude Code passed this case.
- Stays quiet, Codex, N1 ("prioritize the features for our product roadmap"). Fired in every Codex run. With descriptions hidden, Codex opened the skill on the name alone, and the test counts any full read of SKILL.md as firing, so the redirect line added at the top of the body cannot stop it. The answer was right each time (MoSCoW, not the matrix). The real lever is the name, which the user chose to keep.

## Fix rounds
- Cold read (before running): added a pre-check step for burnout and team lists, merged the urgency and false-urgency steps, added done-conditions to every step, set the Do cap trigger at more than 5, and made Delete pushback move one task only.
- Round 1: F2 failed in Claude Code (answered "your urgency test was too loose" instead of "urgent work is taking over; protect Schedule time"). Added a rule from K17/I10/K16. Reran F2: PASS 3/3. Also softened step 6's done-condition after Codex X1 said "use 5". Reran X1, F4 in Codex: both FAIL.
- Round 2: made U2 tell the model to say unsure and pick no number; made K24 cover asking for time estimates; made step 6 name where failing Do tasks go. Reran X1, F4 in Codex: both FAIL by the judge, though X1's answer now says it is unsure. Stopped at 2 of 3 rounds: a third round would mean writing to the judge, not the method.
- Round 3 (different approach, after studying the failed answers): X1 failed because the 3–5 cap was presented as the Eisenhower matrix's rule, though it comes from the interview (I5), so the skill now says unsure first and calls 3–5 its own working guide. F4: added a rule to answer direct questions about the matrix with the whole step, not a hedge, and fixed a round-2 error (failures now move by which test they fail: urgency → Schedule, importance → Delegate). N1: added a one-line redirect at the top of the body. Reran N1, F4, X1 in Codex: X1 PASS 3/3; F4 FAIL (1/3); N1 fired. Fix loop stopped at 3 rounds.
- Claude Code recheck on the final skill (after round 3, at the user's request): F2 PASS 3/3 (also 3/3 without the skill: no gain), F4 PASS 2/3 (0/3 without the skill), X1 PASS 3/3 (also 3/3 without: no gain), N1 stayed quiet. The other 22 Claude Code cases were not rerun on the final skill; their results are from the quick pass before rounds 2 and 3.

## Could not test
- Full pass (3 runs per case): not run.
- Codex with descriptions visible: not run, so it is unknown whether N1 would stay quiet with the "Not for" line visible.

## Cost
Sessions estimated: 52 Claude Code, 32 Codex (+36 judge calls each). Ceiling agreed: $5 Claude Code; Codex covered by session count. Reported by the apps: Claude Code $3.63 quick pass + $0.15 round-1 rerun + $0.59 final recheck (4 cases, 8 sessions) = $4.37 of the $5 ceiling. Codex: not reported in dollars; fix reruns used 13 more Codex sessions and 36 judge calls beyond the 32 sessions agreed (rounds 1–2 before asking; round 3 on the user's request).
