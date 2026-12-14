# Research Fork · 研究路线探索

[English](README.md) · **简体中文**

**下一轮该研究什么？什么证据会让我们改变选择？**

Research Fork 是一个面向开放式研究的 Agent Skill。它帮助你找出真正有分歧的研究假设，给有潜力的方向留出验证机会，并检查连续迭代有没有偏离最初的问题。

## 一个例子

假设你在研究一种教学方法：让学生解释错因，能否让他们第二天独立解出陌生题目？加入解释环节和答题提示后，当堂正确率从 62% 升到了 80%。下一轮应该继续优化提示吗？

这个结果同时符合两种解释：学生学会了迁移，或者提示让原题变得更容易。继续提高当堂分数，很难分清二者。

Research Fork 会建议先查已有记录：在练习时长和提示条件相同的情况下，比较解释错因与普通复习两组**次日、无提示、陌生题**的表现。如果缺少这项观测，就明确记录证据缺口，保留两种解释。

这个虚构案例可以用仓库自带的[示例日志](references/example.jsonl)回放。

## 四种常见困境

| 困境 | 研究动作 |
| --- | --- |
| A · 所有想法都差不多 | 改变一个关键假设，寻找候选解释会给出不同预测的情境。 |
| B · 好想法总在评审时落选 | 区分“已被反驳”和“还没测过”，给值得验证的挑战者一次预算明确的测试。 |
| C · 开始很好，越做越平庸 | 找出第一次偏离原主张的改动，保留后续补丁，只替换核心机制，检查收益来自哪里。 |
| D · 研究很深，却跳不出框架 | 从已知事实重新出发，构造代理指标与真实目标会给出相反排序的案例。 |

四种情况可以并存。证据充分时可以收敛，也可以因为成本停止探索；两者应当分别记录。

## 安装

仓库根目录就是 Skill 目录。将仓库克隆到 Agent 使用的技能目录，文件夹名保留为 `research-fork`。例如，使用 `~/.codex/skills` 时：

```sh
git clone https://github.com/zzzeal2026/research-fork.git ~/.codex/skills/research-fork
```

也可以下载仓库 ZIP，解压并将最外层目录重命名为 `research-fork`。将它放到 Agent 的技能目录下，确认入口文件的路径为 `research-fork/SKILL.md`。

## 试用

Skill 的指令和参考资料使用英文，你可以直接用中文提问：

> 用 $research-fork 从零探索这个选题。找出几个会对同一现象给出不同预测的解释，再挑一个最便宜的区分方法。

> 用 $research-fork 复盘最近几轮研究。我们最初想证明什么？从哪一次改动开始，指标在进步，证据却没变强？

> 用 $research-fork 重新评估被搁置的方向。只保留原始目标、硬约束和可核查事实，看看会不会做出不同的选择。

## Fork-and-Flush：保留研究成果，换新对话探索

> 用 $research-fork 准备两个独立的 Fork-and-Flush 分支。保留原始要求、已验证的结果和此前失败的具体条件，不带入旧对话和推荐结论。按同一标准比较两个分支。

例如，试过几种线性模型都失败了，证据可能只排除了线性解，二次函数仍有可能满足要求。新对话应该拿到观测数据和线性方法失败的条件，避免把“整个问题无解”当作已知事实。

1. **固定起点。** 保存当前最好的已验证结果，约定共同的验收标准和本轮总预算。
2. **独立探索。** 每个分支用一个全新对话，只接收自己的 `START.md` 和 `workspace/`。获得授权后可以并行，也可以用不同的新对话依次研究。
3. **比较结果。** 按原始要求复核证据，选择合格且表现更好的分支继续研究。没有明确改进就保留原方案，证据不足的问题仍然待解。

在仓库根目录试用，要求 Python 3.9+。Windows 下将 `python3` 换成 `py -X utf8`：

```sh
python3 scripts/fork_flush.py prepare references/example.jsonl lesson-round --branches 2 --budget 6 --criterion "次日用无提示的陌生题检验学习迁移，练习时长保持一致。"
python3 scripts/fork_flush.py compare lesson-round
```

命令会新建 `lesson-round/`，生成两份交接材料，每个分支最多做三次检查。首次比较会显示 `pending`。独立探索结束后，由复核人填写 `reviews.json`，再运行 `compare`。如需携带代码和数据，通过 `--workspace` 指定来源目录，用多个 `--include` 逐个选择文件。默认不复制项目文件。

**脚本只准备交接材料和比较结果，无法清空当前对话、启动 Agent 或自动合并代码。** [英文操作指南](references/fork-and-flush.md) 包含报告格式、定量评分、平局和定性复核流程。方法参考 [Fork-and-Flush](https://arxiv.org/abs/2610.07447)。

## 可选：跨轮次复盘

单次讨论只需要 [SKILL.md](SKILL.md) 和相关参考资料。长期项目可以沿用已有研究记录，也可以使用 JSONL 日志。下列命令在仓库根目录运行，脚本仅使用 Python 3.9+ 标准库。Windows 下将 `python3` 换成 `py -X utf8`。

```sh
python3 scripts/frontier.py check references/example.jsonl
python3 scripts/frontier.py brief references/example.jsonl
```

- `check` 回放事件。示例会同时提示 **B**（H2 的验证承诺尚未兑现）和 **C**（H1 连续两次改动没有检验核心主张）。
- `brief` 只输出原始目标、硬约束，以及标为事实的观测和对应行号，便于重新构思。它不替你判断哪些观测可靠。

`frontier.py` 只读取指定文件，不联网、不写入日志、不自动执行实验。请把真实研究日志保存在自己的项目中，避免将未公开数据提交到公开仓库。

[方向生成与筛选](references/explore.md) · [主张漂移与问题重构](references/recover.md) · [日志格式与示例](references/ledger.md)

## 测试与许可

```sh
python3 -m unittest discover -s tests -v
```

[MIT License](LICENSE)
