# Fork-and-Flush: keep the work, reset the conversation

Use a round when repeated proposals share the same hidden assumption, the project is stuck refining one design, or an agent is about to generalize local failures into “no solution.” Skip it when the question is settled, the user wants only one fixed implementation, or no affordable test can change the decision.

**One round:** freeze a checkpoint → give each branch an independent copy and a fresh conversation → test under the same limits → compare against the parent → continue one line of work. The parent remains available throughout.

## 1. Freeze the checkpoint

- Recover the original goal and non-negotiable constraints. Specify what counts as a gain, how to verify it, and any disqualifying failure. Keep the current best verified result with the coordinator. Use a numeric score only when the same evaluator, data, direction, and resource limits apply. Otherwise use a qualitative rubric.
- Retain working code, definitions, verified observations, reproducible data, and **scoped** negative findings. Keep evidence references and outstanding commitments in the coordinator's records. With the [ledger](ledger.md), include critical exclusions explicitly as neutral `fact` observations: “No affine function fits all three points,” not “The problem is impossible.” Raw `run` and `refute` entries do not cross the boundary automatically.
- Leave out the conversation, rankings, recommended next steps, unsupported verdicts, and sunk-cost arguments. Inspect file contents, comments, names, free-text observations, and the criterion for bias or private information. Do not copy secrets or full logs. Preserve applicable project instructions, permission limits, and data-use rules in every context.
- Allocate the round **within** the remaining budget. Reserve resources for verification and follow-up before splitting the exploration budget. For a long investigation, consider scheduling a round at one-third and another at two-thirds of the original budget rather than waiting for a stalled agent to request help. Skip a round if the remaining budget cannot support meaningful work. Do not recursively fork a branch.

## 2. Start independent branches

Run two or more **new conversations with no inherited transcript**. Give each one only its own packet, the same reviewed inputs, and the same acceptance rule. Where the user and host authorize independent workers, use isolated contexts and separate working directories. Otherwise, provide the packets for separate new chats. Serial fresh chats are fine. A copied chat history, role-play in one conversation, or a new folder alone does not reset context. With only one context, label any fallback as a single-context reframe and do not certify a fresh branch.

For a read-only discussion, provide a copyable packet in chat instead of writing files: **goal; hard constraints; observations including the limits of prior failures; approved inputs; common test; branch budget; requested evidence**. Ask each branch to choose a mechanism independently, state a differentiating prediction, and carry out the smallest authorized check. When asked only to plan, compare designs and clearly label them as untested.

## 3. Prepare local packets (optional)

The [helper](../scripts/fork_flush.py) needs Python 3.9+ and no third-party packages. From the skill directory, run the following example. On Windows, replace `python3` with `py -X utf8`. Choose a **new** private directory; an existing round is never reused. Keep real rounds outside the skill installation and shared repositories.

```sh
python3 scripts/fork_flush.py prepare references/example.jsonl lesson-round --branches 2 --budget 6 --unit checks --criterion "Distinguish transfer from answer cues using matched practice time and next-day unassisted accuracy. Report missing evidence."
```

The example contains no paired next-day scores. A branch should flag the gap or propose a test; it must not invent scores. The coordinator is still responsible for the existing H2 commitment and its 30-minute limit. The script neither consumes nor clears it.

For real work, replace the log path and criterion. To carry files, append arguments such as `--workspace /path/to/project --include src/model.py --include data/observations.json`. The helper copies only individual, visible, workspace-relative regular files. It rejects the source log, absolute paths, upward traversal, and linked input paths. It creates independent byte copies with SHA-256 identifiers; it never scans the project. With no `--include` the branch receives the facts and an empty workspace. The copies do not recreate a runtime, install dependencies, or grant permission to run code.

For numerical comparisons, supply both `--direction max --baseline 0.72` or, for a loss, `--direction min --baseline 1.4`. Omit both for qualitative review. Only use scores with a defensible comparison rule. If noise or practical significance matters, include the required threshold in the criterion and exclude inconclusive results before comparing.

```text
lesson-round/
  round.json          frozen checkpoint and file hashes (coordinator only)
  reviews.json        independent assessments (coordinator only)
  b01/
    START.md          fresh-chat packet, cap, and exact result heading
    workspace/        branch-local copies; edit only these inputs
    RESULT.md         written later by the branch
  b02/                same layout, independent copies
```

Use only a successfully prepared round. The integer budget is divided evenly across 2–8 branches. The remainder stays unallocated. A local `.gitignore` excludes the generated round by default. Directories do not enforce isolation: share only the intended branch directory, and use the host's access controls when necessary. The helper cannot open chats, clear context, police spending, or check the truth of a report.

## 4. Review and select

Wait for each branch to return its report or document an actual blocker. Each report must use the exact first line from its own `START.md`. Check evidence against the frozen goal, independently reproduce important results when feasible, and reject relaxed constraints or changed evaluation conditions. Do not show sibling results to a branch while it is exploring.

The coordinator edits only the appropriate entries in `reviews.json`. Preserve the generated checkpoint and branch IDs. One illustrative entry for a **qualitative** round:

```json
{
  "status": "verified",
  "fresh": true,
  "spent": 2,
  "note": "Verified the construction against all three original points in workspace/check.py.",
  "score": null
}
```

- `pending`: not reviewed. A pending review prevents selection.
- `verified`: the coordinator confirmed a fresh context, the evidence, and eligibility under the original constraints. A nonempty matching report is required. Use a finite numeric `score` for a scored round, otherwise `null`. Never infer `fresh: true` from a folder or a report alone.
- `inconclusive`, `blocked`, or `rejected`: record the limitation, missing prerequisite, or failed requirement. These branches cannot win. For every completed review give actual nonnegative integer `spent` and a specific `note`. Do not invent missing expenditure; leave the review pending if it cannot be established.

```sh
python3 scripts/fork_flush.py compare lesson-round
```

| State | Decision |
| --- | --- |
| `pending` / `over_budget` | Do not promote. Resolve missing reviews or report a budget breach; do not silently increase the cap. |
| `review` / `tie` | Qualitative decision or tied best improvements. Set top-level `choice` to an eligible ID or `keep`, supply `reason`, then compare again. |
| `keep` | No verified improvement, no eligible branch, or an explicit decision to keep the parent. This says nothing about global impossibility. |
| `advance` | The selected branch passed review. In numeric mode a unique best score must strictly improve on the parent. Check `next_workspace` before continuing. |

Review outcomes are JSON on stdout; inspect `state`, not just the exit code. Malformed inputs exit with code 2. A coordinator can veto a numeric improvement with `choice: "keep"` and a reason. The checkpoint digest detects accidental mismatches, not malicious edits. The helper does not merge files, delete alternatives, or verify scientific claims.

## 5. Resume one line of research

Record the parent checkpoint, tested differences, evidence, selected branch or reason for keeping the parent, and remaining resources. Preserve useful negative observations with their scope and source. Update the original log only with actual events, resolving any prior commitments explicitly. Continue from the selected workspace or the parent. Restore missing context required for verification without importing the losing branches' opinions. A later round starts from a new checkpoint, never by modifying the old one.

## Method

Adapted from Cai et al., [Fork-and-Flush: Escaping Idea Basins in Autoresearch Agents](https://arxiv.org/abs/2610.07447), Sections 4–5. The paper studies parallel branches with a task grader. This skill also supports manual handoffs, curated files, qualitative decisions, and retaining the parent when evidence is weak.
