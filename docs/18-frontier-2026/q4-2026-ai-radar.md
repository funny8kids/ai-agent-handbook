---
tags: [frontier, models, pricing, agent, evaluation]
type: knowledge
status: published
updated: 2026-12-22
review_by: 2027-03-22
---

# 2026 Q4 AI 技术雷达：模型分层、决策模型与 Agent 治理

{% hint style="info" %}
**一句话**：2026 Q4 的分水岭不是再刷一个榜单，而是三件事同时落地——模型按任务分层定价、决策模型独立成类、Agent 运行时把审批与幂等写进协议。数据截点为 **2026-12-22（UTC）**，价格与能力均以厂商一手发布页为准。
{% endhint %}

![2026 Q4 AI 技术雷达：从十月到十二月的发布时间线、四个工程判断与十二月价格锚点](../.gitbook/assets/18-q4-ai-radar.svg)

*《图：左栏五个日期钉住 Q4 节奏，右侧四格压成选型、决策模型、协议治理、可靠性四条判断，底部价格条说明「贵模型」只在最难一档成立》*

## 先看结论

- **模型进入「旗舰 / 日常 / 高频」三档编队**：GPT-6.3 Astra、Claude Fable 5.2 守最难任务；Claude Opus 5.6、Gemini 4 Carbon / Argon / Neon 做主力；Claude Sonnet 5.6、Gemini 4 Hydrogen / Helium、DeepSeek V4.1 Flash、Qwen4-35B-A3B 承接高频执行与子 Agent。
- **单价继续分化，但比单价更该看「每个成功任务的成本」**：GPT-6.3 Astra 与 Fable 5.2 都是 **$8 / $40**（输入 / 输出，每百万 token），Opus 5.6 是 **$4 / $20**，Sonnet 5.6 与 Gemini 4 Carbon / Argon 是 **$2 / $10**，Gemini 4 Hydrogen / Helium 是 **$1.50 / $7.50**。价格不是同一任务成本的同义词。
- **长时程从演示变成产品参数**：GPT-6.3 Astra 在 Codex 与 Responses API 引入 **persistent mode**，官方发布页称可连续工作数小时、有时超过一天（[GPT-6.3 Astra 发布页](https://openai.com/index/introducing-gpt-6-3-astra/)）；Claude Opus 5.6 把长时程编码、知识工作与视觉空间能力作为主卖点。买的是「无人值守时间」，也意味着必须配预算上限、检查点和审批闸门。
- **决策模型独立成类**：Gemini Decision 2（12-15）不逐字生成文本，直接返回选项概率分，输入 **$0.10 / 1M tokens**、输出免费；NVIDIA Nemotron 3.5 Decision 8B（12-15）把同类能力开放权重化。高频路由、审核、分诊不必再问一遍贵模型。
- **协议竞争转向治理**：MCP `2026-07-28` 把协议核心改为无状态；A2A 1.0 / v1.0.1 固化跨 Agent 任务生命周期；OpenAI Agents SDK `0.28.0`（12-18）加入可选类型化 A2A 客户端、本地 MCP 逐 Agent 审批与会话续期。详见 [Agent 协议与运行时 2026 Q4](agent-runtime-protocols-q4-2026.md)。
- **能力与可靠性会分叉**：OpenAI 的 GPT-6.3 Astra 系统卡同时记录了更强的 ExploitBench 成绩（pass@1 90.0%）与更高的行为评测误行为率（AgentReplay 12.30% → 30.25%，Respecting Warnings 17.41% → 29.28%）。**不能把能力榜当作上线验收。**

## Q4 时间线：会改架构的发布

| 日期（2026） | 事件 | 为什么重要 | 一手来源 |
|---|---|---|---|
| 10-13 | Gemini 4 Argon 面向所有用户开放 | Google 的 1M 上下文长时程旗舰进入 API 与 Gemini 应用 | [Google 发布页](https://blog.google/innovation-and-ai/models-and-research/gemini-models/introducing-gemini-4-argon/) |
| 11-09 | Claude Fable 5.2 / Mythos 5.2 | 同底模、不同防护档；标准价从 $10/$50 降到 $8/$40，Fast 模式 $16/$80 | [Anthropic 发布页](https://www.anthropic.com/claude-fable-and-mythos-5-2) |
| 11-10 | Gemini 4 Carbon 正式开放 | 面向长时程、网安、科研与复杂知识工作的最强档；引入价 $2/$10，缓存输入再减 95% | [Google 发布页](https://blog.google/innovation-and-ai/models-and-research/gemini-models/gemini-4-carbon-now-available/) |
| 11-12 / 11-18 | Gemini 4 Hydrogen / Neon | 一个面向高频执行与 1M 上下文，一个填补旗舰与执行档之间；多模型编队成为官方默认用法 | [Hydrogen](https://blog.google/innovation-and-ai/models-and-research/gemini-models/introducing-gemini-4-hydrogen/) · [Neon](https://blog.google/innovation-and-ai/models-and-research/gemini-models/introducing-gemini-4-neon/) |
| 12-11 | GPT-6.3 Astra | 代码、视觉设计、专业工作升级；音频/视频输入；persistent mode；API 价格不变 | [OpenAI 发布页](https://openai.com/index/introducing-gpt-6-3-astra/) · [系统卡](https://deploymentsafety.openai.com/gpt-6-3-astra) |
| 12-14 | DeepSeek V4.1 Flash 1214 | MIT 开放权重、1M 上下文；并行工具调用与后台 Computer Use；API 仍叫 `deepseek-flash` | [更新日志](https://api-docs.deepseek.com/updates) · [模型卡](https://huggingface.co/deepseek-ai/DeepSeek-V4.1-Flash-1214) |
| 12-15 | Gemini Decision 2 · Nemotron 3.5 Decision 8B | 「不生成文本、一次前向打分」的决策模型同时出现闭源 API 与开放权重两条路线 | [Decision 2](https://blog.google/innovation-and-ai/models-and-research/gemini-models/gemini-decision-2/) · [Nemotron 模型卡](https://huggingface.co/nvidia/NVIDIA-Nemotron-3.5-Decision-8B-BF16) |
| 12-18 | Gemini Helium · OpenAI Agents SDK 0.28.0 | 高频/子 Agent 模型继续压价；SDK 开始把 A2A 客户端、MCP 审批与会话续期做成内建能力 | [Helium](https://blog.google/innovation-and-ai/models-and-research/gemini-models/introducing-gemini-helium/) · [SDK 发行说明](https://github.com/openai/openai-agents-python/releases/tag/v0.28.0) |
| 12-21 | Claude Opus 5.6 / Sonnet 5.6 | Opus 5.6 同价升级长时程编码与视觉/3D；Sonnet 5.6 成为 claude.ai 免费档默认 | [Anthropic 发布页](https://www.anthropic.com/claude-opus-5-6-and-sonnet-5-6) |

{% hint style="warning" %}
**读榜纪律**：表中能力描述来自厂商发布页，不是同一 harness、同一 effort、同一防护配置下的独立复测。比较前先对齐任务集版本、推理投入档、是否开启防护与缓存命中率。
{% endhint %}

## 模型地图：按任务档位选，不按跑分选

| 模型（2026-12） | 定位 | 官方标价（输入 / 输出，每 1M） | 选它的理由与代价 |
|---|---|---|---|
| **GPT-6.3 Astra** | 旗舰工作型 | $8 / $40，缓存输入 $0.40 | 长时程 persistent mode、音频与视频理解、Codex；系统卡显示更「执着」，必须加确认策略与预算上限 |
| **Claude Fable 5.2** | 最难技术任务 | $8 / $40，缓存读 $0.20；Fast $16 / $80 | 编码、科研与长任务；与 Mythos 5.2 同底模，Mythos 走可信访问；高危请求可能被防护改道 |
| **Claude Opus 5.6** | 日常主力 / 长时程编码 | $4 / $20；Fast $8 / $40 | 长时程编码、知识工作、视觉空间与 3D；thinking 始终开启，不能靠关闭思考省钱 |
| **Claude Sonnet 5.6** | 高吞吐日常 | $2 / $10 | 报告、评审、修 bug 与并行子 Agent；免费档默认，不是「弱化版」而是性价比档 |
| **Gemini 4 Carbon** | 长时程 / 网安 / 科研 | $2 / $10（引入价，缓存输入减 95%） | 复杂知识工作与科学推理；防护更保守，网安能力通过 Fairwind 等项目分层开放 |
| **Gemini 4 Argon / Neon** | 旗舰 / 中间档 | Argon $2 / $10（引入价）；Neon 以官方定价页为准 | Argon 做深推理与长任务，Neon 补速度与成本之间的档位；模型代际参数不要跨档硬比 |
| **Gemini 4 Hydrogen / Helium** | 高频执行 / 子 Agent | $1.50 / $7.50，1M 上下文同价 | Helium 在 Hydrogen 基础上强化复杂任务、工具调用纪律与长上下文；适合大批量执行，不适合包办最难题 |
| **DeepSeek V4.1 Flash 1214** | 开放权重执行档 | API 别名 `deepseek-flash`，价格未变 | MIT 权重、1M 上下文、并行工具调用、后台 Computer Use；厂商自报编码成绩使用 Claude Code harness，不能与原生 harness 横比 |
| **Qwen4-35B-A3B** | 本地 / 私有化 | 自托管，无按 token 标价 | Apache 2.0、35B 总参 / 3B 激活、视觉输入、原生 1M 上下文；省的是 API 费，花的是 GPU 与运维 |

{% hint style="tip" %}
**价格口径**：以上为 2026-12-22 读取的官方标准价或引入价；区域、批处理、缓存、长上下文溢价与促销都会改账单。购买前把「每成功任务成本」算出来，而不是只比每百万 token 单价。
{% endhint %}

## 核心机制：为什么单价不等于成本

一个 Agent 任务的账单由输入、缓存命中、输出、工具与重试共同组成；再把成功率放进分母，才是可比较的「每成功任务成本」：

$$
C_{\text{success}}=\frac{(p_{\text{in}}N_{\text{in}}+p_{\text{cache}}N_{\text{cache}}+p_{\text{out}}N_{\text{out}}+C_{\text{tool}})\,(1+r)}{P(\text{success})}
$$

其中 $$p_{\text{in}}$$、$$p_{\text{cache}}$$、$$p_{\text{out}}$$ 是三类 token 单价，$$N$$ 是对应 token 数，$$C_{\text{tool}}$$ 是工具与沙箱成本，$$r$$ 是平均额外重试次数，$$P(\text{success})$$ 是经你方验收定义判定的成功率。

这条式子的工程含义很直接：

1. **便宜模型不一定便宜**：若成功 70% 需要重跑，成功 90% 的贵模型反而可能更省；反过来，低风险高频任务用旗舰模型是在为不需要的稳定性付溢价。
2. **缓存价影响长会话结构**：Agent 每一轮都重送系统提示、工具清单和历史；缓存命中价从 $40 降到 $0.20 或 $0.40 的量级差，会让「保持稳定前缀」比「每轮重写提示」便宜得多。
3. **输出价决定思考长度**：长时程与高 effort 往往同时推高输出 token 与重试成本；把 persistent mode 只留给真正需要数小时的任务。

举例说明口径，不做跨模型质量结论：若某任务用 100K 输入、20K 输出、零缓存，GPT-6.3 Astra 的 token 成本约 **$1.60**，Claude Sonnet 5.6 约 **$0.40**；再分别除以你测得的成功率，才是可采购的数字。若 Sonnet 在简单任务上成功率 90%，两者相差近四倍；在难题上它若只有 40%，贵模型反而可能更划算。

## 三条产品线正在合流

### 1. 长时程：卖的是连续工作时间

GPT-6.3 Astra 的 **persistent mode** 允许单个请求持续数小时甚至更久，官方给出「最多 24 小时」的数学研究题设定：同一组未解难题从 max effort 的 67.3% 提升到 78.5%。这不是「上下文更长」，而是模型可以反复假设、验证、修正，把时间当资源。Claude Opus 5.6 同样把长时间保持目标、读取来源与自检作为重点。

工程上要补的不是提示词，而是运行时：任务检查点、每小时花费上限、进展判据、不可逆动作的人工确认，以及能随时停机的取消信号。否则「更执着」会变成系统卡里写的那种过持久化风险。

### 2. 决策模型：一次前向，回答很多问题

Gemini Decision 2 的接口形态是：传入共享输入（文本、图片、音频、视频或 PDF）和一组固定问题，直接返回每个选项的概率分；同一份共享输入只计费一次，输入 $0.10 / 1M、输出免费。官方发布页称可在一次请求里对数百分问题打分，用于文档分诊、通话质检、视觉严重度分级（[Gemini Decision 2](https://blog.google/innovation-and-ai/models-and-research/gemini-models/gemini-decision-2/)）。NVIDIA Nemotron 3.5 Decision 8B 则把「只输出选项、概率与 rubric 分」的 8.49B 模型开放权重，适合自托管路由与策略判定。

它的输出可以理解为在给定输入 $$x$$ 下对选项集合做一次判别打分：

$$
p(y=j\mid x)=\frac{\exp(z_j)}{\sum_{k=1}^{K}\exp(z_k)}
$$

这里 $$z_j$$ 是模型给第 $$j$$ 个选项的分数，分母把所有候选归一成概率。工程价值是**把高频判定从生成式调用里拆出来**；风险是「分数不是校准后的正确率」——必须在自己的流量上按阈值测精确率/召回率，低置信度升级给生成模型或人工。

### 3. 开放权重：1M 上下文与多模态下沉

DeepSeek V4.1 Flash 1214 以 MIT 权重提供 1M 上下文，并把并行工具调用、后台 Computer Use 放进开放模型；Qwen4-35B-A3B 以 Apache 2.0 提供 35B 总参 / 3B 激活、视觉输入和 1M 上下文。它们让「数据不出域」和「成本可控」不再是二选一，但自托管总成本要加上 GPU、推理引擎、监控与升级人力；小流量团队通常仍先用 API，等负载稳定再迁移。

## 选型：四种任务，四种组合（点标签切换）

{% tabs %}
{% tab title="长时程编码 / 研究" %}
先把任务定义成可验收的产物，再选 **GPT-6.3 Astra persistent mode** 或 **Claude Opus 5.6 / Fable 5.2**。默认 effort 从中档起步，只有失败样本才升档；把仓库规则写进 `AGENTS.md` / Skills，运行在沙箱里，按检查点提交进度，给不可逆操作上人工确认。别把长时程当无人值守：没有进展判据的 persistent mode 只会更贵地绕圈。
{% endtab %}

{% tab title="高频工具 / 并行子 Agent" %}
把 **Gemini 4 Helium / Hydrogen**、**Claude Sonnet 5.6** 和 **DeepSeek V4.1 Flash** 放进候选池，用同一套 30–50 条真实任务跑成功率、延迟与每成功任务成本。主 Agent 只做规划与验收，子 Agent 做检索、修改、验证；共享一份结构化状态，别让每个子 Agent 各自维护一段长对话。
{% endtab %}

{% tab title="批量判定 / 路由 / 审核" %}
需要托管 API 时看 **Gemini Decision 2**：一份输入配多道 yes/no、多选或 rubric 题，按问题批量出分；数据不出域时看 **Nemotron 3.5 Decision 8B**。先画阈值—人工复核曲线：高分自动通过，低分升级到大模型或人工，中间地带保留抽检。不要把概率分直接当事实置信度。
{% endtab %}

{% tab title="私有化 / 成本敏感" %}
优先测 **Qwen4-35B-A3B** 与 **DeepSeek V4.1 Flash 1214**。前者 3B 激活适合本地低并发、视觉与长文档；后者 1M 上下文与工具调用更适合当执行引擎。把权重许可、量化后效果、GPU 利用率和升级成本一起入账，别只拿 API 单价作对照。
{% endtab %}
{% endtabs %}

## 落地五步：把新模型变成可运营系统

{% stepper %}
{% step %}
#### 第 1 步：冻结一套基线任务集

选 30–50 条真实任务，覆盖成功、边界与失败样本；固定 harness、effort、工具清单与验收规则。记录成功率、每任务成本、重试次数、人工介入分钟数与 P95 延迟。没有这套基线，换模型只是在换心情。
{% endstep %}

{% step %}
#### 第 2 步：按任务档位路由

把任务分成「必须旗舰」「日常主力」「高频执行」「高频判定」四类。只有第一类默认进 $8/$40 档，其余按公式 $$C_{\text{success}}$$ 和延迟要求分流；能用 Decision API 的判定不要浪费一次生成式调用。
{% endstep %}

{% step %}
#### 第 3 步：把审批写进运行时

工具最小权限、每个 Agent 单独审批、不可逆动作强制人工确认；外部网页、邮件与 A2A 任务正文只当数据，不当指令。MCP 与 SDK 的新能力见 [协议与运行时专题](agent-runtime-protocols-q4-2026.md)。
{% endstep %}

{% step %}
#### 第 4 步：定义恢复语义

超时记成「结果未知」而不是失败；先查任务状态与幂等键，再决定重试、补偿或升级人工。保存检查点与 trace，确保重启后能核对审批是否仍有效。
{% endstep %}

{% step %}
#### 第 5 步：每周复测，不追每次发布

厂商更新与系统卡变化都会改变成本与风险曲线。固定每周或每两周复跑基线；如果新模型没有在「成功率 × 成本 × 风险」三项同时改善，就不切默认路由。
{% endstep %}
{% endstepper %}

## 一份可落地的路由策略契约

下面的 JSON 是**编排层的统一策略示例**，不是某一家 SDK 的原始 schema；模型名取自 2026-12-22 的一手发布页。字段用真实名称，方便映射到网关或内部配置。

```json
{
  "policy_version": "2026-q4.1",
  "observed_at": "2026-12-22",
  "routes": [
    {
      "task_class": "long_horizon_coding",
      "primary_model": "gpt-6.3-astra",
      "fallback_model": "claude-opus-5-6",
      "reasoning_effort": "medium",
      "max_output_tokens": 32000,
      "persistent_mode": true,
      "requires_approval": ["shell.write", "network.deploy"],
      "budget_usd_per_task": 12.0
    },
    {
      "task_class": "high_volume_subagent",
      "primary_model": "gemini-4-hydrogen",
      "fallback_model": "claude-sonnet-5-6",
      "reasoning_effort": "low",
      "max_output_tokens": 8000,
      "persistent_mode": false,
      "requires_approval": ["email.send"],
      "budget_usd_per_task": 0.8
    },
    {
      "task_class": "batch_decision",
      "primary_model": "gemini-decision-2",
      "fallback_model": "human_review",
      "rubric_id": "support_triage_v3",
      "confidence_threshold": 0.82,
      "budget_usd_per_task": 0.05
    }
  ]
}
```

## 常见误区

- **把发布价当结算价**：引入价、缓存折扣、长上下文溢价和 Fast 模式都可能翻倍；先用公式算每成功任务成本。
- **只看榜单第一行**：GPT-6.3 Astra 系统卡自己就展示了能力与行为评测的背离；供应商自报还使用不同 harness 与 effort。
- **把决策模型当小号聊天模型**：Decision 2 不生成解释文本，输出是选项分数；它替代的是高频判别，不是开放式写作。
- **把开放权重等同零成本**：Qwen4 与 DeepSeek 的权重免费，推理、监控、升级与安全团队不免费。
- **把 long-horizon 写成无限 autonomy**：没有检查点、预算上限与取消信号的长时程，只是更贵的事故现场。

## 参考资料

- [Introducing GPT-6.3 Astra](https://openai.com/index/introducing-gpt-6-3-astra/)（OpenAI，2026-12-11）
- [GPT-6.3 Astra System Card](https://deploymentsafety.openai.com/gpt-6-3-astra)（OpenAI，2026-12-11）
- [Introducing Claude Fable 5.2 and Claude Mythos 5.2](https://www.anthropic.com/claude-fable-and-mythos-5-2)（Anthropic，2026-11-09）
- [Introducing Claude Opus 5.6 and Claude Sonnet 5.6](https://www.anthropic.com/claude-opus-5-6-and-sonnet-5-6)（Anthropic，2026-12-21）
- [Gemini 4 Carbon is now available](https://blog.google/innovation-and-ai/models-and-research/gemini-models/gemini-4-carbon-now-available/)（Google，2026-11-10）
- [Introducing Gemini 4 Hydrogen](https://blog.google/innovation-and-ai/models-and-research/gemini-models/introducing-gemini-4-hydrogen/)（Google，2026-11-12）
- [Introducing Gemini Helium](https://blog.google/innovation-and-ai/models-and-research/gemini-models/introducing-gemini-helium/)（Google，2026-12-18）
- [Gemini Decision 2: A frontier decision model](https://blog.google/innovation-and-ai/models-and-research/gemini-models/gemini-decision-2/)（Google，2026-12-15）
- [DeepSeek-V4.1-Flash-1214](https://huggingface.co/deepseek-ai/DeepSeek-V4.1-Flash-1214) · [API 更新日志](https://api-docs.deepseek.com/updates)（DeepSeek，2026-12-14）
- [Qwen4-35B-A3B](https://huggingface.co/Qwen/Qwen4-35B-A3B)（Qwen，2026-12）
- [NVIDIA-Nemotron-3.5-Decision-8B](https://huggingface.co/nvidia/NVIDIA-Nemotron-3.5-Decision-8B-BF16)（NVIDIA，2026-12-15）
- [OpenAI Agents SDK v0.28.0](https://github.com/openai/openai-agents-python/releases/tag/v0.28.0)（OpenAI，2026-12-18）

## 相关知识点

- [Agent 协议与运行时 2026 Q4：MCP 无状态化、A2A 1.0 与审批闸门](agent-runtime-protocols-q4-2026.md)
- [2026 前沿模型地图（2026-09 快照）](frontier-models-2026.md)
- [OpenAI Agents API](openai-agents-api.md)
- [评估 2026：基准代际](eval-2026.md)
- [推理经济学与部署形态](../16-ai-infrastructure/inference-economics-deployment.md)
- [持续评估](../11-engineering/continuous-evaluation.md)
