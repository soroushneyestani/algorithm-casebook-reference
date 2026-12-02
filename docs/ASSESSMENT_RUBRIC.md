# Assessment rubric

Review one attempt at a time against the written contract. Record evidence with each score. Use `null` where there is no evidence for a judgment. A score of zero means observed evidence falls short of the criterion. It is different from an unassessed skill.

| Dimension | 0 | 1 | 2 |
| --- | --- | --- | --- |
| Problem comprehension | Retells a different problem or assumes an invalid input model. | Identifies the goal while missing a material constraint or output rule. | Restates the goal, valid input, output and boundary rules in their own words. |
| Correctness | Produces a failing contract case and cannot identify why. | Solves representative examples with a gap in reasoning or an unresolved counterexample. | Implements the contract with an invariant or proof and supporting tests for the important branches. |
| Algorithm selection | Uses an approach that cannot satisfy the contract. | Chooses a viable approach with limited justification of its data structures or assumptions. | Compares a working baseline and the chosen approach and justifies the trade-off under the stated constraints. |
| Complexity analysis | States incorrect bounds or mixes unrelated costs. | Gives a useful bound with an omitted structure, input parameter or auxiliary allocation. | Derives time and auxiliary space using the right input parameters and states the assumptions. |
| Edge-case handling | Misses a boundary that causes failure. | Covers ordinary boundaries with an unresolved task-specific corner case. | Selects adversarial and boundary fixtures that exercise the contract and explains their expected outcomes. |
| Communication quality | An explanation is too inconsistent to follow. | Explains the main steps with a material gap in proof, example or trade-off. | Gives a concise summary and a technically defensible walkthrough with a meaningful example. |
| Time management | The observed interval ended without a usable result and with no workable plan described. | Shows checkpoints or useful partial progress with an overrun or incomplete work. | Uses the agreed budget to reach an explainable, tested result while noting risks and unfinished follow-ups. |

An assessment counts toward a total out of 14 only when all seven scores are present with evidence. Enter scores from 0 to 2 with notes specific to this attempt. Examples of useful evidence include a counterexample, a version of the learner's own code or a spoken explanation transcribed with consent. A rehearsed explanation from an existing solution should be recorded as such.

A bundled demonstration measures a separate item, the observed result of executing known tests against the bundled AI-assisted solution. It assigns no numerical score. Correctness on exercised inputs does not establish a proof, complete coverage, independently derived reasoning, or time management. A successful demonstration can support an implementation review alongside manual inspection of the derivation. An unsuccessful invocation or timeout is recorded with its actual result. See the [practice protocol](PRACTICE_PROTOCOL.md) for the evidence boundary.
