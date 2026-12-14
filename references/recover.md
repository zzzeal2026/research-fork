# Diagnose research drift and revisit the framing

## C

### Locate the first departure from the original claim

Reconstruct the shortest verifiable timeline: **original claim → first setback → pivotal fix → best result so far**. At each turning point, ask two separate questions: Did task performance change? What evidence changed our confidence in the proposed mechanism? Record improvements and explanations separately.

If the original rationale is missing, infer a provisional version from the earliest material and label the uncertainty. Check whether the data scope, exclusions, task difficulty, resources, baseline strength, or proxy metric changed at the same time. Find the earliest point where any of the following became true:

- The latest improvement would plausibly survive removal of the core mechanism.
- The evaluation target changed after a failure, and the original failure cases disappeared from the evaluation.
- A new component solves the task directly, leaving no way for the original hypothesis to fail the test.
- Several fixes improved the score without yielding an observation that distinguishes competing explanations.

**Start with the smallest fair comparison.** Keep the best current system and all later fixes. Substitute a simple control for the core mechanism, matching cost and access to information. Reuse existing results only if the conditions are comparable. If removal would break the system, try a cost-matched substitute, natural comparison, counterexample, or derivation. A drop caused by breaking the system reveals little about the proposed mechanism.

If you need to separate the effect of the fixes from the effect of the mechanism and have enough resources, complete this comparison:

| Condition | Without later fixes | With later fixes |
| --- | --- | --- |
| Simple control | S₀ | S₁ |
| Original mechanism | M₀ | M₁ |

Use the same target, comparable resources, and consistent evaluation conditions. Compare M₀ with S₀ and M₁ with S₁, then examine how the two differences compare. Comparing only M₁ with S₀ confounds the mechanism with the later fixes. Interpret the results using the agreed threshold for practical importance and the uncertainty in the estimates.

- **A consistent advantage in both comparisons:** retain the claim while continuing to check rival explanations.
- **An advantage only with the fixes:** propose a narrower claim about an interaction between the mechanism and the fixes, then test it separately.
- **The control plus fixes accounts for most of the gain:** keep the useful engineering work and narrow or withdraw the attribution to the original mechanism.
- **Sparse data, wide intervals, or incomparable conditions:** leave the question open and name the most valuable missing comparison.

**Allow a justified change of direction.** When a new finding explains more than the original claim, record the old prediction, the evidence against it, the new prediction, and the next test. Preserve useful engineering gains when the user needs a working system. Give contrary evidence its due even when it undermines the most original part of the proposal.

**Example.** The original claim was that explaining mistakes improves transfer. The tool later added more hints. Keep the hints and learning time the same, replace only the explanation step, and test on new problems without hints. If the only measure is in-class accuracy, address D first.

## D

### Check whether the framing hides a distinction that matters

1. **Set recommendations aside.** Retain the user's goal and hard constraints, observations, counterexamples, and measurement limitations. List prevailing methods, default metrics, previous conclusions, and team preferences separately. Distinguish user requirements from choices made by the researcher.
2. **Look for a ranking reversal.** Construct two plausible outcomes where the metric favors one but the real goal favors the other. Alternatively, find two situations that look identical in the available data yet call for different actions. Label this a thought experiment until you check whether it can occur in practice. An imagined case alone does not invalidate a metric.
3. **Change one consequential choice.** Switch from individual answers to the same student's performance over time. Replace “improve average scores” with “which feedback helps with which errors?” Or move from prediction to asking what the available observations cannot identify. State what new observation the alternative requires, which decision it would change, and what it costs.
4. **Recheck the original constraints.** Apply both frames to the same cases. Merge them if the difference is only verbal. Retain the original if the evidence favors it. When the alternative would change the user's goal or exceed the budget, present it for confirmation and continue only reversible work within the agreed scope.

For instance, a hint that gives away the answer could raise in-class pass rates without improving independent problem solving. That metric may still make sense if the goal is to reduce immediate effort. If the goal is transfer, existing records of delayed, unassisted performance on new problems may provide the cheapest test. Confirm the goal before changing the metric.

Repeat this check when a proxy conflicts with real outcomes, successive fixes fail to explain a counterexample, or the project is about to make a major investment or announce a conclusion. End the review when there is no new evidence and no remaining disagreement that would change a decision.
