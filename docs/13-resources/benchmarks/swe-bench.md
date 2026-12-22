---
tags: [evaluation, application, resource]
type: resource
status: published
updated: 2026-09-29
review_by: 2027-06-20
---

# SWE-bench

{% hint style="info" %}
**一句话**：编程 Agent 的黄金标准：2294 个真实 GitHub issue，产出通过测试的 patch 才算赢。
{% endhint %}

| 属性 | 内容 |
|---|---|
| 类型 | 基准测试 |
| 链接 | [官网](https://www.swebench.com/) · [仓库](https://github.com/princeton-nlp/SWE-bench) · [论文](https://arxiv.org/abs/2310.06770) |
| 来源 | Princeton NLP |
| 发布 | 2023-10；Verified 子集（500 题人工核验）2024 |
| 难度 | 高级 |
| 标签 | `#evaluation` `#application` |

## 推荐理由

- 编程 Agent 进步的标尺：2023 年最强系统解决率 ~4%，2026 年头部系统 Verified 上超过 70%——一年顶十年的领域加速器
- 评分完全客观（Fail-to-Pass 测试通过），无 LLM 评判偏差
- 是「模型 + harness」联合成绩，直接反映真实工程能力

## 机制一图看懂

每题的判分闭环，完全客观：

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#EDEEF0","primaryBorderColor":"#475569","primaryTextColor":"#1F2937","secondaryColor":"#D7DADE","tertiaryColor":"#F8F8F9","lineColor":"#9AA2AD","actorBkg":"#F0F1F3","actorBorder":"#475569","actorTextColor":"#1F2937","signalColor":"#7E8896","noteBkgColor":"#DEE0E4","noteBorderColor":"#475569","noteTextColor":"#1F2937","labelBoxBkgColor":"#EDEEF0","labelBoxBorderColor":"#475569"}}}%%
flowchart TB
  I["真实 GitHub issue"] --> B["Docker 环境<br/>停在 issue 之前的 base commit"]
  B --> A["Agent 阅读代码库<br/>产出 patch"]
  A --> H["测试 harness<br/>应用 patch 后重跑测试"]
```

*《图：题目侧——真实 GitHub issue 连同测试封进 Docker 环境，Agent 在容器里产出 patch》*

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#EDEEF0","primaryBorderColor":"#475569","primaryTextColor":"#1F2937","secondaryColor":"#D7DADE","tertiaryColor":"#F8F8F9","lineColor":"#9AA2AD","actorBkg":"#F0F1F3","actorBorder":"#475569","actorTextColor":"#1F2937","signalColor":"#7E8896","noteBkgColor":"#DEE0E4","noteBorderColor":"#475569","noteTextColor":"#1F2937","labelBoxBkgColor":"#EDEEF0","labelBoxBorderColor":"#475569"}}}%%
flowchart TB
  F{"FAIL_TO_PASS<br/>issue 相关测试全部转绿？"} -->|"是"| P{"PASS_TO_PASS<br/>其余测试无回归？"}
  F -->|"否"| Z["该题不得分"]
  P -->|"否"| Z
  P -->|"是"| W["该题解决，计入解决率"]
```

*《图：SWE-bench 的一题两阶段·判分侧——上图交来的 patch 要连过两道门禁：失败测试转通过、原有测试不回归，任一不过即不得分》*

## 上手建议

1. 用 [SWE-agent](https://github.com/SWE-agent/SWE-agent) 或 [OpenHands](../projects/openhands.md) 跑 lite 子集体验完整流程
2. 读 SWE-agent 论文（[arXiv:2405.15793](https://arxiv.org/abs/2405.15793)）理解 ACI 设计
3. 借鉴其协议建内部代码任务评测集

## 参考资料

- [SWE-bench 论文](https://arxiv.org/abs/2310.06770)（Jimenez et al., 2023）
- [SWE-bench 官网（榜单与提交口径）](https://www.swebench.com/)
- [SWE-bench 仓库（评测脚本与数据集）](https://github.com/princeton-nlp/SWE-bench)
- [SWE-agent 仓库（Agent-Computer Interface 设计）](https://github.com/SWE-agent/SWE-agent)

## 相关知识点

- [AgentBench、WebArena、SWE-bench、GAIA、ToolBench](../../10-evaluation-safety/agentbench-webarena-swebench-gaia-toolbench.md)
- [编程 Agent](../../12-applications/coding-agent.md)

