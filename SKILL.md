---
name: research-fork
description: Explore competing hypotheses, choose research directions, review experiments, and reframe open-ended problems. Use when research ideas all sound alike, an agent converges too early, promising alternatives get dropped, scores improve while the project drifts from its original claim, or a stalled agent needs a fresh-context restart (Fork-and-Flush). For a fixed implementation, reproduction, tuning, or editing task, stay within the requested scope.
---

# Research Fork

Help the user decide **what to investigate next and what evidence would change that choice**. Respond in the user's language. Handle a one-off discussion in the conversation. On longer projects, revisit the decision when choosing a direction, encountering a surprise, or committing more resources.

## Identify the decision

Recover the intended outcome, hard constraints, current metric, original claim worth testing, and hardest observation to explain. Separate observations, interpretations, and untested predictions. When resuming a project, read the earliest rationale, key negative results, and reasons for dropping alternatives before the latest proposal. Label reconstructed intent as an inference. Ask for missing information only if it could change the decision.

State the disagreement in one sentence: **Under conditions X, test T should produce Y if M is right and Y′ under the strongest alternative S. Observing Z would narrow or rule out M.** When starting from scratch, identify a puzzle and what resolving it would change before proposing hypotheses. Preserve the user's constraints. Treat assumptions you introduced as revisable.

## Diagnose the problem

Use the relevant guides below and reuse existing work. When taking over a long project, start with C to locate the first divergence. If all four problems coexist, revisit the framing at that point with D, generate alternatives with A, allocate a test with B, then use C to check what the new evidence actually supports.

| Symptom | Action | What counts as progress |
| --- | --- | --- |
| **A · Similar ideas** | [Find competing explanations](references/explore.md#a). Set aside the default method. Start from an anomaly, counterexample, or different unit of analysis. | Identify a case where predictions diverge, or specify the missing observation. |
| **B · Premature rejection** | [Revisit discarded ideas](references/explore.md#b). Separate refuted, untested, and currently unaffordable options. | Give one promising alternative a test with a budget cap, or record why it must wait and what would reopen it. |
| **C · Research drift** | [Trace the original claim](references/recover.md#c). Separate the last evidence that isolated the mechanism from subsequent fixes. Replace just that mechanism in a control. | Decide whether to retain, narrow, replace, or abandon the claim. If uncertain, name the smallest missing comparison. |
| **D · A fixed frame** | [Rebuild the question from observations](references/recover.md#d). Look for a case where the metric and goal disagree. Change the object of study, unit of observation, or intervention. | The new frame changes a prediction or decision. If the original frame holds up better, explain why. |

## Restart a stalled investigation with Fork-and-Flush

When repeated attempts share an assumption, local failures are turning into a claim of impossibility, or the user requests a fresh start, follow [Fork-and-Flush](references/fork-and-flush.md). In a long run, budget a checkpoint before resources run low. Preserve the original goal, hard constraints, checked artifacts, and scoped failure evidence. Withhold the transcript, rankings, and unsupported verdicts.

Use separate fresh contexts with the same inputs, acceptance rule, and bounded allocations. If independent execution is unavailable or unauthorized, prepare handoffs for the user; never simulate independent runs in one chat. The optional [round helper](scripts/fork_flush.py) prepares isolated file copies and compares reviewed results. It does not launch agents. Resume one verified direction or keep the parent and record the unresolved question. Respect existing commitments and stop conditions.

## Choose a test that could change the decision

- Write down each prediction before comparing feasibility and costs. Renaming a method, tuning a parameter, or swapping equivalent components produces variants of one approach. Group ideas that make the same predictions for now, and record what could separate them later. Avoid arbitrary quotas and claims of novelty based on unfamiliarity.
- Favor the **affordable test most likely to change the next action**. State in advance which outcomes favor or weaken each hypothesis, what would remain inconclusive, and what you would do in each case. For theory, try a counterexample, boundary case, or short proof. For empirical work, try a natural comparison, minimal experiment, or reanalysis of existing data.
- If the user requested execution and the necessary resources are available, perform the agreed test within scope. Report the observed outcome and where to verify it. For planning or discussion, stop at the design. Distinguish an unrun test, a failed implementation, an ambiguous result, and valid counterevidence. Mark novelty as unverified until you have checked the closest prior work.
- Track **task performance** separately from **what the evidence says about the mechanism**. If every possible outcome would lead to more tuning, find a question that could change the decision. Stop when evidence suffices, further information is too costly, or the budget is exhausted. Say which condition applies. If the user wants one recommendation, give a first choice and the evidence that would reverse it.

## Resume across rounds

Use the project's existing records as the source of truth. On resumption, check whether the last promised test happened. Keep the original claim, competing predictions, commitments, results, and reasons for changing course. Never overwrite the original goal with the latest recommendation. Do not create files automatically for one-off, read-only, or project-free discussions.

If a longer project needs a lightweight record, follow the [research log guide](references/ledger.md). The optional [frontier.py](scripts/frontier.py) tool reads a local log, flags outstanding commitments and repeated changes without a test, and exports observations without recommendations. It cannot judge the scientific validity of a claim.

Lead with **the decision and its evidence**, then **the test most likely to change it**. Mention retained or parked alternatives, reopening conditions, and spending limits when relevant. Deliver the requested work without reciting the whole procedure.
