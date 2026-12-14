# Research Fork

**English** · [简体中文](README.zh-CN.md)

**What should we investigate next? What evidence would change our minds?**

Research Fork is an agent skill for open-ended research. It helps you find hypotheses that make different predictions, give promising alternatives a fair test, and notice when a better score stops telling you anything about your original claim.

## When a better score leaves the question open

Suppose you want to know whether explaining mistakes helps students solve unfamiliar problems the next day. You add two things to a lesson: a prompt to explain each mistake and hints about the correct answer. In-class accuracy jumps from 62% to 80%. Should you spend the next round refining the hints?

Two explanations fit the result. Students may have learned a transferable skill, or the hints may simply have made the original problems easier.

Research Fork suggests checking existing records first. Compare students who explained their mistakes with students who spent the same time reviewing, holding hints constant. How did the groups perform **the next day, on new problems, without hints**? If nobody measured that outcome, record the gap and keep both explanations open.

You can replay this fictional example with the [sample log](references/example.jsonl).

## Four ways research can get stuck

| Symptom | What the skill asks you to do |
| --- | --- |
| **A · Every idea sounds alike** | Change a shared assumption. Find a case where the competing explanations predict different outcomes. |
| **B · Good ideas get cut too early** | Separate untested ideas from refuted ones. Give a promising alternative one test with a clear spending limit. |
| **C · The project drifts from its original claim** | Trace the first change that broke the link between results and evidence. Keep the later fixes and swap out just the proposed mechanism. |
| **D · The framing never changes** | Start again from observations. Look for a case where the metric and the real goal would rank two options in opposite orders. |

Several problems can arise at once. When you stop exploring, record whether the evidence settled the question or you ran out of resources.

## Install

The repository root is the skill directory. Clone it as `research-fork` under your agent's skills directory. For example, if your skills live in `~/.codex/skills`:

```sh
git clone https://github.com/zzzeal2026/research-fork.git ~/.codex/skills/research-fork
```

Alternatively, download the repository ZIP, extract it, and rename the top-level folder to `research-fork`. Place it in your skills directory so that `research-fork/SKILL.md` is directly inside it.

## Try it

> Use $research-fork to explore this topic from scratch. Find explanations that make different predictions about the same observation, then propose the cheapest test that could distinguish them.

> Use $research-fork to review our last few experiments. What was the original claim? When did the score start improving without the evidence getting stronger?

> Use $research-fork to reconsider the ideas we set aside. Starting with just the goal, constraints, and verifiable observations, would we make the same choice?

## Fork-and-Flush: restart without losing the work

> Use $research-fork to prepare two independent Fork-and-Flush branches. Keep the original requirements, verified results, and the exact limits of failed attempts. Leave out the previous conversation and its recommendations. Compare both branches against the same criterion.

If several linear models fail, the evidence may rule out a linear fit while leaving a quadratic solution open. Give a fresh conversation the observations and the actual failure boundary, not the verdict “no solution exists.”

1. **Freeze.** Save the best verified result. Agree on a common test and a total budget for the round.
2. **Fork and flush.** Give each branch a separate copy of the approved inputs in a new conversation. Supply only its own `START.md` and `workspace/`. Run branches in parallel when authorized, or use separate chats one after another.
3. **Compare.** Verify each result against the original requirements. Continue with the strongest eligible branch or keep the parent. Missing evidence leaves the question open.

Try the packet generator from the repository root with Python 3.9+ (on Windows use `py -X utf8` instead of `python3`):

```sh
python3 scripts/fork_flush.py prepare references/example.jsonl lesson-round --branches 2 --budget 6 --criterion "Test transfer on unfamiliar problems the next day without hints. Keep practice time fixed."
python3 scripts/fork_flush.py compare lesson-round
```

This creates a new `lesson-round/` with two packets and three checks per branch. The first comparison returns `pending`. After the independent runs, the coordinator fills in `reviews.json` and runs `compare` again. Use `--workspace` and repeated `--include` options to carry specific files. No project files are copied by default.

**The helper prepares the handoff; it cannot clear a live conversation or launch agents.** It does not merge any files. See the [full walkthrough](references/fork-and-flush.md) for the report format, numeric scoring, ties, and qualitative review. Adapted from [Fork-and-Flush](https://arxiv.org/abs/2610.07447).

## Optional: review a research log

For a one-off discussion, the agent only needs [SKILL.md](SKILL.md) and the relevant guides. For longer projects, keep your existing research notes or use the optional JSONL log.

Run these commands from the repository root. The tool uses only the Python 3.9+ standard library. On Windows, replace `python3` with `py -X utf8`.

```sh
python3 scripts/frontier.py check references/example.jsonl
python3 scripts/frontier.py brief references/example.jsonl
```

- `check` replays the log. The sample flags both **B** (the promised test of H2 is still pending) and **C** (two changes to H1 without testing its central claim).
- `brief` prints only the original goal, hard constraints, and observations marked as facts, with their line numbers. You still need to assess the reliability of those observations.

`frontier.py` reads the file you specify. It does not access the network, modify the log, or run experiments. Keep real logs in your own project to avoid publishing private research data.

[Explore alternatives](references/explore.md) · [Diagnose drift and reframe](references/recover.md) · [Log format and examples](references/ledger.md)

## Tests and license

```sh
python3 -m unittest discover -s tests -v
```

[MIT License](LICENSE)
