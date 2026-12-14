# Generate and select research directions

## A

### Find explanations that disagree on a prediction

Prepare a short brief containing only the goal, constraints, observations, counterexamples, and key unknowns. Temporarily omit method names, author reputations, sunk effort, and rankings. You can do this without another agent. Earlier context can still bias your judgment, so do not describe this exercise as an independent blind review.

Look for an assumption shared by the current candidates. If the proposals all vary the same detail, change the question at a different level.

| Shared assumption | Challenge | What to identify |
| --- | --- | --- |
| One mechanism causes the phenomenon. | Try to reproduce it without that mechanism, using a selection effect, a measurement artifact, or a simpler process. | Under what conditions would the explanations disagree? |
| The representation captures what matters. | Construct two cases that look identical in this representation but require different decisions. | What is the smallest extra observation that distinguishes them? If none is available, what limit can you establish? |
| Anomalies can be discarded. | Take the most reliable negative result the leading explanation struggles with. Treat it as the primary phenomenon to explain. | Can the alternative predict another anomaly in advance while still explaining ordinary cases? |
| The solution must come from this field. | Find a problem elsewhere with the same constraints or invariants. Map the objects, operations, and limits explicitly. | Which prediction carries over? Where does the analogy break down? |
| Progress requires another component. | Disable the central component or replace it with a cheap fixed rule at comparable cost and with the same inputs. | If the substitute works, what independent value remains in the original approach? |

Summarize the comparison as **explanations → shared test → distinct predictions → different decisions**. Check that a distinguishing condition exists before investing in implementation. If both mechanisms could operate together, look for conditions that change their relative contributions rather than forcing a single winner.

**Theory example.** Consider the conjecture that regrouping the same inputs leaves an operation's result unchanged. Separate changes to parentheses from changes to order. Matrix multiplication is associative but generally noncommutative. A single pair of noncommuting matrices rules out the stronger version while leaving the fixed-order claim intact. The next task is to characterize when the claim holds, rather than enumerate more examples.

**Empirical example (fictional).** In-class accuracy rises after a learning tool asks students to explain mistakes. Changing hint length, tone, or examples only varies the hint design. The question is whether students learned to transfer a skill or the hints gave away the answer. Hold time and feedback content constant. Give both groups unfamiliar problems without assistance the next day. Transfer predicts a persistent advantage; the hints-only account predicts a negligible gap. Define what difference matters and how to handle uncertainty before inspecting results. Keep both explanations if the sample is too small. If gains appear only on familiar formats, test whether students memorized those formats.

## B

### Give a promising alternative a fair test

**Audit past rejections.** Find the untested idea that would most change the conclusion if true. Try to finish this sentence: “It predicted X. With its assumptions satisfied, we saw Y, so we rejected Z.” If you cannot, find out why the idea was actually dropped. Prioritize candidates whose evidence could reverse the current choice.

| Reason for rejection | How to handle it |
| --- | --- |
| A valid counterexample or reproducible contradiction under the stated conditions | Identify the specific prediction it rules out, the scope, and the evidence location. Avoid generalizing to the entire family. |
| Broken implementation, unsuitable data, or insufficient statistical power | Record the outcome as undecided. Retry only if the repair is affordable. |
| Cost exceeds the budget, data are missing, or a hard constraint blocks the work | Park the idea and record the observable condition that would allow it to resume. |
| A competing method has more literature, mature code, or a head start | Compare the cost of obtaining one decisive piece of evidence before comparing the cost of two complete systems. |

**Check novelty.** If originality matters, identify the closest prior solution. Restate the proposal in that work's terminology. What prediction, guarantee, or explanation is still beyond the prior method? If only implementation differences remain, assess them as engineering improvements. Avoid claiming priority before checking prior work.

**Select in two passes.** First compare the importance of the question, the differences in predictions, and what success or failure would change. Then restore constraints, evidence quality, prior work, and cost. Keep the most dependable option for delivery and, when justified, one genuinely different alternative worth a small test. A single weighted score can hide the distinction. If no alternative qualifies, say why.

**Make the test a real commitment.** Schedule the alternative's test before the next discretionary optimization of the leading approach. Specify the test, spending cap, stopping condition, and action at the cap. Check whether existing material answers the question more cheaply. If only one test is affordable, look for an observation that probes both hypotheses. Stay within the user's time, compute, and spending limits.

For example: “Spend at most 30 minutes comparing performance on original problems and unfamiliar, unassisted variants in anonymized records from one lesson. If the records lack variants, stop until paired records are available. Use any observed differences only to decide whether a controlled experiment is worthwhile.” This comparison alone cannot establish causality.

The commitment covers one test. Afterward, advance, narrow, park, or drop the claim according to the evidence. If the result is inconclusive, invest again only when new information would change the design.
