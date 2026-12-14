# Review research decisions across rounds

## When to use a log

If the project already has a research record, map the fields below to it. If a standalone project needs persistent state and writing is allowed, keep one UTF-8 JSONL file per research question in the project's research directory. Append one object per line in chronological order. Keep project data outside the installed skill. For a one-off consultation, record the decision in the conversation.

The tool uses only the Python 3.9+ standard library. Run the commands from the skill directory. For real projects, substitute the absolute path to your log. On Windows, use `py -X utf8` in place of `python3`.

```sh
python3 scripts/frontier.py check references/example.jsonl
python3 scripts/frontier.py brief references/example.jsonl
```

- **check** replays decisions before the next investment. Read `reserved` and `flags`, then follow the line numbers back to the evidence. The report includes the original predictions, latest assessment, and reasons for parking a route. The example flags B and C: H2 still has a pending test, and H1 has undergone two changes without a test of transfer.
- **brief** prints the original goal, hard constraints, and observations explicitly recorded as `fact`, with their line numbers. Try generating alternatives from that brief, then compare them to the existing routes. The brief omits rankings, proxy metrics, source paths, and run notes. It cannot undo prior exposure to the full context. Check the observations for hidden preferences, sensitive details, and missing negative results.
- A malformed log returns exit code 2. Successful replay returns 0 even if there are reminders. The tool does not write files, conduct experiments, or track actual spending. You must assess whether the mechanisms are distinct, comparisons are fair, and evidence is sufficient.

To use the facts in separate fresh conversations, follow [Fork-and-Flush](fork-and-flush.md). First record the precise scope of any verified failure as a neutral `fact`. Keep the authoritative log, remaining budget, and outstanding commitments with the coordinator. The separate round helper never edits this log.

## Event format

Start with the [seven-line fictional example](example.jsonl). Record only events that happened. Never invent a `run` for a proposed test. To reconstruct an existing project, use verified records and cite their sources. The `op` field identifies the event:

| op | Fields and meaning |
| --- | --- |
| `frame` | Must be first and appear exactly once. `goal` is the intended outcome. `constraints` is an array of hard constraints, possibly empty. `proxy` is the current metric; use “undetermined” if unknown. If the user changes the underlying goal, start a separate log and retain a reference to the previous project. |
| `fact` | `obs` is a neutral, verifiable observation. `source` identifies its origin. Include the key observations needed to reframe the problem, including anomalies. Keep explanations separate. |
| `route` | Give each hypothesis a unique `id`. Reuse the same `family` label for the same mechanism. Record the original `claim`, minimal test (`probe`), prediction (`expect`), and observation that would weaken it (`against`). Use a new ID if the prediction changes materially. |
| `reserve` | `id` identifies the route whose probe gets priority. `cap` states the cost limit and stopping condition. Only one commitment can be outstanding at a time; other routes may remain active. |
| `run` | Include `id`, `kind`, `action`, `obs`, and `source`. The kind is `patch` (engineering change), `invalid` (failed execution), or `probe` (a test of a prediction). Only a probe accepts and requires `effects`. Point the source to a raw record, proof, or reproducible analysis. |
| `park` | Give the route `id`, the reason (`why`), and an observable condition for resumption (`reopen_if`). |
| `refute` | Give the route `id` and `why`. The integer `evidence` is the **file line number** of a probe marked `against` for this route since its latest activation. First verify that the evidence actually rules out the prediction within its stated scope. |
| `reopen` | Give the `id` of a parked or refuted route and explain `why` new evidence or changed conditions justify reopening it. Use a new route if the claim has changed. |
| `review` | Describe the potential conflict between the metric and goal in `counterexample`. Record the reason for keeping or changing the framing in `decision`. Optionally set a new `proxy`. Do not log an empty review to clear a reminder. |

Include in `effects` only the active routes actually tested, including the run's own `id`. Each value is `support`, `against`, or `unclear`. Use `unclear` for a valid but inconclusive test. A valid probe fulfills the commitment for any route it tests. A patch or failed run does not. At the spending limit, park an unresolved route and record its reopening condition. A single comparison can test several routes; log it as one run.

## Play through two possible outcomes

**The records exist.** Copy the seven sample lines to a temporary file, then append these four fictional events without adding blank lines. The probe must land on line 8 so the next event can cite it. Use real evidence in your own work.

```jsonl
{"op":"run","id":"H2","kind":"probe","action":"Review existing randomized records for four groups with equal practice time.","obs":"Hints raised in-class accuracy by 16 percentage points. With and without hints, the uncertainty intervals for the next-day effect of explanation fell entirely within ±2 percentage points.","source":"Fictional example: four-group report T3","effects":{"H1":"against","H2":"support"}}
{"op":"refute","id":"H1","evidence":8,"why":"For this sample and practice duration, the results rule out the specified gain of at least 5 percentage points. Smaller effects remain possible."}
{"op":"review","counterexample":"Giving away answers can raise in-class accuracy without improving next-day transfer.","decision":"Measure transfer on new problems without hints. Retain in-class accuracy as a secondary metric.","proxy":"Next-day accuracy on new problems without hints"}
{"op":"fact","obs":"In the randomized comparison with equal practice time, the interval for the effect of explanation on next-day accuracy lay within ±2 percentage points in both hint conditions.","source":"Fictional example: four-group report T3"}
```

**The records are missing.** Instead of those four lines, append this event to the original sample. Missing data justify parking the route, not refuting it.

```jsonl
{"op":"park","id":"H2","why":"The 30-minute limit was reached without finding next-day scores.","reopen_if":"Authorized paired records become available with scores for the same students on new problems the next day."}
```

## Interpret the reminders

| Flag | Trigger |
| --- | --- |
| A | Fewer than two distinct mechanism families are active. |
| B | A promised test is still outstanding. |
| C | A route has had at least two engineering changes since its last probe or initial registration. |
| D | Five or more runs have occurred since the last framing review or the start of the log. |

These thresholds are reminders. A single remaining route can be justified by strong evidence. Review obvious drift immediately, even before a threshold is reached. The tool never drops an idea automatically or treats counterevidence as a conclusive refutation.
